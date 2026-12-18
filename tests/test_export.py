import csv
import io
import re
import zipfile
from dataclasses import replace
from datetime import datetime

import openpyxl
import pytest
from synthetic_template import PICTURE_CELLS, SHEET_PATHS, build_template
from web_helpers import client, upload, wait_for

from trafficlens_contracts.categories import CATEGORIES
from trafficlens_contracts.event_log import Event, EventLog, RunInfo, write_event_log
from trafficlens_contracts.site_config import load_site_config
from trafficlens_web.csv_export import hourly_csv, movements_csv
from trafficlens_web.excel_export import SAMPLE_LABEL, SHEETS, ExportError, fill_template
from trafficlens_web.results import hourly_results, movement_results
from trafficlens_web.settings import Settings

SITE = load_site_config(Settings().site_config)
IDS = {"schema_version": 1, "site_id": SITE.site_id, "view_id": SITE.view_id}
# (hour after 06:00, direction, category): vehicles
COUNTS = {
    (0, 1, "car"): 3,
    (0, 1, "bus"): 2,
    (7, 1, "car"): 4,
    (7, 2, "truck_2_axles"): 5,
    (23, 2, "animal_drawn"): 1,
}


def line_log(counts=COUNTS, is_sample=False):
    run = RunInfo(
        **IDS,
        count_type="line",
        line_id="cenad_leg",
        recording_start=datetime(2026, 12, 1, 6, 0),
        is_sample=is_sample,
    )
    rows = [key for key, vehicles in counts.items() for _ in range(vehicles)]
    prefix = "MOCK-" if is_sample else "v"
    events = (
        Event(
            id=f"{prefix}{i}",
            video_time_s=hour * 3600,
            direction=direction,
            category=category,
            needs_review=True,
        )
        for i, (hour, direction, category) in enumerate(rows)
    )
    return EventLog(run, tuple(events))


def movement_log():
    run = RunInfo(**IDS, count_type="movement", is_sample=False)
    rows = [("cenad", "arad", "car"), ("arad", "arad", "bus"), ("arad", None, "car")]
    events = (
        Event.model_validate(
            {"id": f"v{i}", "video_time_s": i, "t_in": i, "from": a, "to": b}
            | {"category": category, "needs_review": True}
        )
        for i, (a, b, category) in enumerate(rows)
    )
    return EventLog(run, tuple(events))


@pytest.fixture
def template(tmp_path):
    return build_template(tmp_path / "template.xlsx")


def export(template, log=None, group_columns=None, is_sample=False):
    results = hourly_results(log or line_log())
    return fill_template(template, results, group_columns or {}, is_sample)


def parts(data):
    with zipfile.ZipFile(io.BytesIO(data)) as file:
        assert file.testzip() is None
        return {name: file.read(name) for name in file.namelist()}


def sheets(data, stored_results=False):
    """The sheets for direction 1 and 2, read by another library than the one that wrote them."""
    workbook = openpyxl.load_workbook(io.BytesIO(data), data_only=stored_results)
    return {direction: workbook[name] for direction, name in SHEETS.items()}


def picture_links(sheet_xml):
    return dict(re.findall(r'<c r="(\w+)"[^>]* vm="(\d+)"', sheet_xml.decode()))


# Excel: what must survive


@pytest.mark.parametrize("is_sample", [False, True])
def test_pictures_survive(template, is_sample):
    before, after = parts(template.read_bytes()), parts(export(template, is_sample=is_sample))
    assert sum(name.startswith("xl/media/") for name in after) == len(PICTURE_CELLS)
    for path in SHEET_PATHS.values():
        assert set(picture_links(after[path])) == set(PICTURE_CELLS)
        assert picture_links(after[path]) == picture_links(before[path])
    # The images and the files that link them to cells are the same, byte for byte.
    changed = {name for name in before if before[name] != after.get(name)}
    assert changed == set(SHEET_PATHS.values())
    assert before.keys() == after.keys()


def test_sum_formulas_and_names_survive(template):
    before, after = sheets(template.read_bytes()), sheets(export(template))
    for direction in (1, 2):
        for row in range(6, 30):
            assert after[direction][f"O{row}"].value == f"=SUM(C{row}:N{row})"
        for column in "CDEFGHIJKLMNO":
            assert after[direction][f"{column}30"].value == f"=SUM({column}6:{column}29)"
        for cells in before[direction].iter_rows(max_row=5):
            for cell in cells:
                assert after[direction][cell.coordinate].value == cell.value
        assert after[direction]["A24"].value == "24"


def test_sheet_xml_keeps_its_namespaces(template):
    for path in SHEET_PATHS.values():
        head = parts(export(template))[path].decode()[:1000]
        assert 'mc:Ignorable="x14ac"' in head
        assert "xmlns:x14ac=" in head


def test_the_template_is_not_changed(template):
    before = template.read_bytes()
    export(template, is_sample=True)
    assert template.read_bytes() == before


# Excel: the numbers


@pytest.mark.parametrize("blank_counts", [False, True])
def test_counts_and_stored_totals(tmp_path, blank_counts):
    template = build_template(tmp_path / "template.xlsx", blank_counts)
    columns = {c.id: c.column for c in CATEGORIES}
    result = sheets(export(template), stored_results=True)
    for direction in (1, 2):
        expected = {f"{c}{r}": 0 for c in columns.values() for r in range(6, 30)}
        for (hour, d, category), vehicles in COUNTS.items():
            if d == direction:
                expected[f"{columns[category]}{6 + hour}"] = vehicles
        sheet = result[direction]
        assert {cell: sheet[cell].value for cell in expected} == expected
        # Viewers that don't recalculate show the stored results of the formulas.
        for row in range(6, 30):
            assert sheet[f"O{row}"].value == sum(expected[f"{c}{row}"] for c in columns.values())
        for c in columns.values():
            assert sheet[f"{c}30"].value == sum(expected[f"{c}{r}"] for r in range(6, 30))
        assert sheet["O30"].value == sum(expected.values())


def test_only_sample_files_are_labelled(template):
    for sheet in sheets(export(template, is_sample=True)).values():
        assert sheet["A2"].value == SAMPLE_LABEL
    for sheet in sheets(export(template)).values():
        assert sheet["A2"].value is None


# Excel: what is refused


def test_groups_need_a_column(template):
    log = line_log({(0, 1, "truck"): 2, (0, 1, "truck_2_axles"): 1, (1, 2, "light_vehicle"): 4})
    with pytest.raises(ExportError, match="light_vehicle, truck"):
        export(template, log)
    with pytest.raises(ExportError, match="groups: light_vehicle"):
        export(template, log, {"truck": "G"})
    result = sheets(export(template, log, {"truck": "G", "light_vehicle": "F"}), True)
    assert result[1]["G6"].value == 3
    assert result[1]["O30"].value == 3
    assert result[2]["F7"].value == 4


def change_sheets(template, old, new):
    content = parts(template.read_bytes())
    with zipfile.ZipFile(template, "w") as file:
        for name, data in content.items():
            changed = data.replace(old, new) if name != "[Content_Types].xml" else data
            file.writestr(name, changed)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        (b"Autoturisme<", b"Cars<", "Cell D3"),
        (b"Sensul 2 de circulatie", b"Other", "no sheet named 'Sensul 2"),
        (b'<c r="C6" s="0"><v>7</v></c>', b"", "no cell C6"),
        (b"<f>SUM(D6:D29)</f>", b"", "D30 of the template should hold a SUM"),
        (b'<c r="C6" s="0">', b'<c r="C6" s="0"><f>1+1</f>', "C6 of the template should hold a n"),
        (b"</worksheet>", b"", "could not be read"),
    ],
)
def test_another_layout_is_refused(template, old, new, message):
    change_sheets(template, old, new)
    with pytest.raises(ExportError, match=message):
        export(template)


def test_a_file_that_is_not_excel_is_refused(tmp_path):
    path = tmp_path / "template.xlsx"
    path.write_text("not a workbook")
    with pytest.raises(ExportError, match="could not be read"):
        export(path)


# CSV


def read_csv(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"))


def test_movements_csv():
    data = movements_csv(movement_results(movement_log(), SITE), is_sample=False)
    assert data.startswith(b"\xef\xbb\xbf")  # so Excel reads it as UTF-8
    # Semicolons, for Excel set to Romanian. The commas in the names need no quotes.
    header = data.decode("utf-8-sig").splitlines()[0]
    assert header.startswith("Movement;Biciclete şi motociclete;Autoturisme;")
    assert ";Autocamionete şi autospeciale cu MTMA ≤ 3,5t;" in header
    rows = read_csv(data)
    assert list(rows[0]) == ["Movement", *(c.name_ro for c in CATEGORIES), "Total", "Sample data"]
    assert {row["Movement"]: row["Total"] for row in rows} == {
        "Cenad → Timișoara": "0",
        "Cenad → Arad": "1",
        "Timișoara → Cenad": "0",
        "Timișoara → Arad": "0",
        "Arad → Timișoara": "0",
        "Arad → Cenad": "0",
        "Total, movements": "1",
        "U-turns": "1",
        "Incomplete": "1",
        "All vehicles": "3",
    }
    assert {row["Sample data"] for row in rows} == {"no"}


def test_hourly_csv():
    rows = read_csv(hourly_csv(hourly_results(line_log()), is_sample=True))
    assert len(rows) == 3 * 25
    totals = {(row["Direction"], row["Hour"]): row["Total"] for row in rows}
    assert totals["1", "06–07"] == "5"
    assert totals["both", "13–14"] == "9"
    assert totals["2", "05–06"] == "1"
    assert totals["both", "TOTAL"] == "15"
    assert {row["Sample data"] for row in rows} == {"yes"}


# Downloads


def finished(web, **fields):
    url = upload(web, **fields).url.path
    wait_for(web, url, "done")
    return url


LINE = {"count_type": "line", "recording_start": "2026-12-01T06:00"}


def test_mock_downloads_say_sample(settings, template):
    with client(replace(settings, template=template)) as web:
        url = finished(web, **LINE)
        assert f"{url}/export.xlsx" in web.get(url).text
        excel = web.get(f"{url}/export.xlsx")
        assert 'filename="SAMPLE-Raport_zilnic-2026-12-01.xlsx"' in (
            excel.headers["content-disposition"]
        )
        assert sheets(excel.content)[1]["A2"].value == SAMPLE_LABEL
        table = web.get(f"{url}/export.csv")
        assert 'filename="SAMPLE-hourly-counts-2026-12-01.csv"' in (
            table.headers["content-disposition"]
        )
        assert {row["Sample data"] for row in read_csv(table.content)} == {"yes"}


def test_real_downloads_do_not_say_sample(settings, template):
    def pipeline(job):
        write_event_log(job.output_dir, line_log())

    with client(replace(settings, template=template), pipeline) as web:
        excel = web.get(f"{finished(web, **LINE)}/export.xlsx")
    assert 'filename="Raport_zilnic-2026-12-01.xlsx"' in excel.headers["content-disposition"]
    assert sheets(excel.content)[1]["A2"].value is None


def test_step_2_has_csv_but_no_excel(settings, template):
    with client(replace(settings, template=template)) as web:
        url = finished(web)
        assert "export.xlsx" not in web.get(url).text
        assert web.get(f"{url}/export.xlsx").status_code == 404
        assert "SAMPLE-movements.csv" in (
            web.get(f"{url}/export.csv").headers["content-disposition"]
        )


def test_excel_without_a_template(settings, tmp_path):
    for path, message in ((None, "Set TRAFFICLENS_TEMPLATE"), (tmp_path / "x", "was not found")):
        with client(replace(settings, template=path)) as web:
            url = finished(web, **LINE)
            page = web.get(url).text
            assert message in page
            assert "export.xlsx" not in page
            assert web.get(f"{url}/export.xlsx").status_code == 409
            assert web.get(f"{url}/export.csv").status_code == 200


def test_excel_with_a_group_without_a_column(settings, template):
    def pipeline(job):
        write_event_log(job.output_dir, line_log({(0, 1, "truck"): 1}))

    with client(replace(settings, template=template), pipeline) as web:
        url = finished(web, **LINE)
        assert "no column for these groups: truck" in web.get(url).text
        assert web.get(f"{url}/export.xlsx").status_code == 409


def test_a_wrong_template_shows_the_reason(settings, template):
    change_sheets(template, b"Autoturisme<", b"Cars<")
    with client(replace(settings, template=template)) as web:
        page = web.get(f"{finished(web, **LINE)}/export.xlsx")
    assert page.status_code == 409
    assert "The export failed. Cell D3" in page.text


def test_no_downloads_before_the_job_is_done(settings):
    def broken(job):
        raise RuntimeError("no")

    with client(settings, broken) as web:
        url = upload(web).url.path
        wait_for(web, url, "failed")
        assert web.get(f"{url}/export.csv").status_code == 409
        assert web.get("/jobs/nope/export.csv").status_code == 404
