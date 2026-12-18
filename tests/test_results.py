from datetime import datetime

import pytest
from web_helpers import client, upload, wait_for

from trafficlens_contracts.categories import CATEGORIES
from trafficlens_contracts.event_log import Event, EventLog, RunInfo, write_event_log
from trafficlens_contracts.site_config import load_site_config
from trafficlens_web.results import (
    REPORT_HOURS,
    ResultsError,
    hour_label,
    hourly_results,
    movement_results,
)
from trafficlens_web.settings import Settings

SITE = load_site_config(Settings().site_config)
IDS = {"schema_version": 1, "site_id": SITE.site_id, "view_id": SITE.view_id}


def movement_log(*rows):
    """Rows are (from, to, category)."""
    run = RunInfo(**IDS, count_type="movement", is_sample=False)
    return EventLog(
        run,
        tuple(
            Event.model_validate(
                {"id": f"v{i}", "video_time_s": i, "t_in": i, "from": a, "to": b}
                | {"category": category, "needs_review": True}
            )
            for i, (a, b, category) in enumerate(rows)
        ),
    )


def line_log(counts, start=datetime(2026, 12, 1, 6, 0), category="car"):
    """Counts are {(seconds from the start, direction): vehicles}."""
    run = RunInfo(
        **IDS, count_type="line", line_id="cenad_leg", recording_start=start, is_sample=False
    )
    events = []
    for (second, direction), vehicles in counts.items():
        for _ in range(vehicles):
            row = {"video_time_s": second, "direction": direction, "category": category}
            events.append(Event.model_validate(row | {"id": f"v{len(events)}"}))
    return EventLog(run, tuple(events))


def cells(results, row):
    """The non-zero counts of a row, by category id."""
    pairs = zip(results.columns, row.counts, strict=True)
    return {column.category_id: count for column, count in pairs if count}


# Step 2


def test_movement_table():
    log = movement_log(
        ("cenad", "timisoara", "car"),
        ("cenad", "timisoara", "car"),
        ("arad", "cenad", "bus"),
        ("arad", "cenad", "car"),
        ("arad", "arad", "car"),
        ("arad", None, "tractor"),
        (None, "cenad", "car"),
        (None, None, "car"),
    )
    results = movement_results(log, SITE)
    assert [row.label for row in results.movements] == [
        "Cenad → Timișoara",
        "Cenad → Arad",
        "Timișoara → Cenad",
        "Timișoara → Arad",
        "Arad → Timișoara",
        "Arad → Cenad",
    ]
    assert [row.total for row in results.movements] == [2, 0, 0, 0, 0, 2]
    assert cells(results, results.movements[5]) == {"bus": 1, "car": 1}
    assert cells(results, results.movements_total) == {"car": 3, "bus": 1}
    assert cells(results, results.u_turns) == {"car": 1}
    assert cells(results, results.incomplete) == {"tractor": 1, "car": 2}
    assert results.everything.total == len(log.events)


def test_movement_rows_without_movements_in_the_config():
    site = SITE.model_copy(update={"movements": []})
    results = movement_results(movement_log(("cenad", "arad", "car")), site)
    assert len(results.movements) == 6
    assert results.movements_total.total == 1


def test_columns_are_the_12_template_categories_in_order():
    results = movement_results(movement_log(), SITE)
    assert [c.name for c in results.columns] == [c.name_ro for c in CATEGORIES]
    assert "".join(c.template_columns for c in results.columns) == "CDEFGHIJKLMN"
    assert results.everything.total == 0


def test_a_group_gets_its_own_column():
    log = movement_log(("arad", "cenad", "truck"), ("arad", "cenad", "truck_2_axles"))
    results = movement_results(log, SITE)
    assert len(results.columns) == 13
    assert results.columns[-1].template_columns == "G + H + I + L"
    assert cells(results, results.movements[5]) == {"truck": 1, "truck_2_axles": 1}


# Step 1


def test_report_hours_match_the_template():
    labels = [hour_label(hour) for hour in REPORT_HOURS]
    assert len(labels) == 24
    assert labels[0] == "06–07"
    assert labels[17:19] == ["23–24", "24–01"]
    assert labels[-1] == "05–06"


def test_crossings_go_to_their_clock_hour():
    # The recording starts at 08:30.
    counts = {(0, 1): 1, (1799.9, 1): 2, (1800, 2): 4, (15.5 * 3600, 1): 8}
    results = hourly_results(line_log(counts, start=datetime(2026, 12, 1, 8, 30)))
    by_hour = {row.label: row.total for row in results.both if row.total}
    assert by_hour == {"08–09": 3, "09–10": 4, "24–01": 8}
    assert results.direction_totals[1].total == 11
    assert results.direction_totals[2].total == 4
    assert results.both_total.total == 15


def test_peak_hour_uses_both_directions_combined():
    # 13-14 and direction 2's own peak (381) are from docs/requirements.md. 400 is made up.
    eleven, thirteen = 5 * 3600, 7 * 3600
    counts = {(eleven, 1): 400, (eleven, 2): 381, (thirteen, 1): 472, (thirteen, 2): 351}
    results = hourly_results(line_log(counts))
    [peak] = results.peaks
    assert results.both[peak].label == "13–14"
    assert results.both[peak].total == 823
    assert max(results.directions[2], key=lambda row: row.total).label == "11–12"


def test_tied_and_missing_peak_hours():
    results = hourly_results(line_log({(0, 1): 3, (3600, 2): 3, (7200, 1): 1}))
    assert [results.both[i].label for i in results.peaks] == ["06–07", "07–08"]
    assert hourly_results(line_log({})).peaks == ()


def test_recordings_over_24_hours_are_refused():
    hourly_results(line_log({(86399.9, 1): 1}))
    with pytest.raises(ResultsError, match="24 hours"):
        hourly_results(line_log({(86400, 1): 1}))


# Page


@pytest.mark.parametrize(
    ("log", "expected"),
    [
        (
            movement_log(("cenad", "arad", "car"), ("arad", "arad", "car")),
            ["Cenad → Arad", "U-turns", "Incomplete", "2 vehicles", "Biciclete şi motociclete"],
        ),
        (
            line_log({(0, 1): 3, (0, 2): 4, (3600, 1): 1}),
            ["<strong>06–07</strong> with 7 vehicles", "Sensul 2), eastbound", "05–06"],
        ),
        (line_log({}), ["No vehicles were counted"]),
        (line_log({(90000, 1): 1}), ["The results can't be shown", "longer than 24 hours"]),
    ],
)
def test_results_page(settings, log, expected):
    with client(settings, lambda job: write_event_log(job.output_dir, log)) as web:
        url = upload(web).url.path
        wait_for(web, url, "done")
        page = web.get(url).text
    for text in expected:
        assert text in page
    assert "(sample data)" not in page


@pytest.mark.parametrize("count_type", ["movement", "line"])
def test_mock_results_are_labelled_as_sample_data(settings, count_type):
    with client(settings) as web:
        url = upload(web, count_type=count_type, recording_start="2026-12-01T06:00").url.path
        wait_for(web, url, "done")
        assert "Results (sample data)" in web.get(url).text


def test_counts_follow_the_event_log(settings):
    log = movement_log(("cenad", "arad", "car"))
    with client(settings, lambda job: write_event_log(job.output_dir, log)) as web:
        url = upload(web).url.path
        wait_for(web, url, "done")
        assert "1 vehicle in" in web.get(url).text
        folder = settings.data_dir / url.strip("/")
        write_event_log(folder, movement_log(*[("cenad", "arad", "car")] * 5))
        assert "5 vehicles in" in web.get(url).text
        (folder / "events.csv").unlink()
        page = web.get(url)
        assert page.status_code == 200
        assert "The results can't be shown" in page.text
