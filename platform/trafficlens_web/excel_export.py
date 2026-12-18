"""Excel export for step 1: fills a copy of the engineer's Raport_zilnic.xlsx.

The template's pictograms are in-cell pictures, and openpyxl loses them when it saves. So only
the count cells and the stored SUM results are changed, directly in the XML of the two sheets.
Every other part of the file is copied as it is.
"""

import io
import posixpath
import zipfile
from pathlib import Path

from lxml import etree

from trafficlens_contracts.categories import CATEGORIES, GROUPS, columns_for

from .results import HourlyResults

SHEETS = {1: "Sensul 1 de circulatie", 2: "Sensul 2 de circulatie"}
CATEGORY_COLUMNS = tuple(c.column for c in CATEGORIES)  # C to N
TOTAL_COLUMN = "O"
NAMES_ROW = 3
FIRST_HOUR_ROW = 6
HOUR_ROWS = range(FIRST_HOUR_ROW, FIRST_HOUR_ROW + 24)
TOTAL_ROW = 30
SAMPLE_LABEL = "SAMPLE DATA: made-up numbers, not a real count"

_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


class ExportError(ValueError):
    """The Excel file can't be made. The message is shown to the user."""


def export_problem(
    results: HourlyResults, template: Path | None, group_columns: dict[str, str]
) -> str | None:
    """Why the export is not possible, if that is known without opening the template."""
    if template is None:
        return "Set TRAFFICLENS_TEMPLATE to the path of Raport_zilnic.xlsx."
    if not template.is_file():
        return "The template set in TRAFFICLENS_TEMPLATE was not found."
    groups = {g.id for g in GROUPS}
    used = [c.category_id for c in results.columns if c.category_id in groups]
    if missing := [group for group in used if group not in group_columns]:
        return (
            f"The template has no column for these groups: {', '.join(missing)}. "
            "Choose one for each in TRAFFICLENS_GROUP_COLUMNS."
        )
    return None


def fill_template(
    template: Path, results: HourlyResults, group_columns: dict[str, str], is_sample: bool
) -> bytes:
    """Return a filled copy of the template. The template itself is only read."""
    if problem := export_problem(results, template, group_columns):
        raise ExportError(problem)
    try:
        with zipfile.ZipFile(template) as source:
            sheets = _sheet_paths(source)
            texts = _shared_strings(source)
            output = io.BytesIO()
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
                for item in source.infolist():
                    data = source.read(item)
                    if item.filename in sheets:
                        values = _cell_values(results, sheets[item.filename], group_columns)
                        data = _fill_sheet(data, values, texts, is_sample)
                    target.writestr(item, data)
    except (OSError, KeyError, zipfile.BadZipFile, etree.XMLSyntaxError) as error:
        raise ExportError("The template could not be read as an Excel file.") from error
    return output.getvalue()


def _cell_values(
    results: HourlyResults, direction: int, group_columns: dict[str, str]
) -> dict[str, int]:
    """The numbers of one sheet by cell, including the results of its SUM formulas."""
    values = {f"{c}{r}": 0 for r in (*HOUR_ROWS, TOTAL_ROW) for c in (*CATEGORY_COLUMNS, TOTAL_COLUMN)}
    for row_number, row in zip(HOUR_ROWS, results.directions[direction], strict=True):
        for column, count in zip(results.columns, row.counts, strict=True):
            letter = group_columns.get(column.category_id) or columns_for(column.category_id)[0]
            for cell in (
                f"{letter}{row_number}",
                f"{TOTAL_COLUMN}{row_number}",
                f"{letter}{TOTAL_ROW}",
                f"{TOTAL_COLUMN}{TOTAL_ROW}",
            ):
                values[cell] += count
    return values


def _parse(data: bytes) -> etree._Element:
    return etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))


def _sheet_paths(source: zipfile.ZipFile) -> dict[str, int]:
    """Where the sheets for direction 1 and 2 are in the file."""
    targets = {
        rel.get("Id"): rel.get("Target")
        for rel in _parse(source.read("xl/_rels/workbook.xml.rels"))
    }
    names = {
        sheet.get("name"): targets[sheet.get(_REL_ID)]
        for sheet in _parse(source.read("xl/workbook.xml")).iter(f"{_MAIN}sheet")
    }
    if missing := [name for name in SHEETS.values() if name not in names]:
        raise ExportError(f"The template has no sheet named {missing[0]!r}.")
    # A target is relative to xl/, or absolute from the root of the file.
    return {posixpath.join("/xl", names[name]).lstrip("/"): d for d, name in SHEETS.items()}


def _shared_strings(source: zipfile.ZipFile) -> list[str]:
    root = _parse(source.read("xl/sharedStrings.xml"))
    return ["".join(t.text or "" for t in item.iter(f"{_MAIN}t")) for item in root]


def _fill_sheet(data: bytes, values: dict[str, int], texts: list[str], is_sample: bool) -> bytes:
    root = _parse(data)
    cells = {cell.get("r"): cell for cell in root.iter(f"{_MAIN}c")}
    _check_layout(cells, values, texts)
    for reference, number in values.items():
        cell = cells[reference]
        if not _is_formula(reference):
            for child in list(cell):
                cell.remove(child)
        cell.attrib.pop("t", None)  # a plain number
        value = cell.find(f"{_MAIN}v")
        if value is None:
            value = etree.SubElement(cell, f"{_MAIN}v")
        value.text = str(number)
    if is_sample:
        _label_as_sample(root, cells)
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)


def _is_formula(reference: str) -> bool:
    return reference.startswith(TOTAL_COLUMN) or reference.endswith(str(TOTAL_ROW))


def _check_layout(
    cells: dict[str, etree._Element], values: dict[str, int], texts: list[str]
) -> None:
    """Refuse a file that isn't laid out like Raport_zilnic.xlsx, instead of filling it wrongly."""
    for category in CATEGORIES:
        reference = f"{category.column}{NAMES_ROW}"
        cell = cells.get(reference)
        is_text = cell is not None and cell.get("t") == "s"
        if not is_text or texts[int(cell.findtext(f"{_MAIN}v"))] != category.name_ro:
            raise ExportError(f"Cell {reference} of the template should be {category.name_ro!r}.")
    for reference in values:
        if reference not in cells:
            raise ExportError(f"The template has no cell {reference}.")
        if _is_formula(reference) != (cells[reference].find(f"{_MAIN}f") is not None):
            expected = "a SUM formula" if _is_formula(reference) else "a number, not a formula"
            raise ExportError(f"Cell {reference} of the template should hold {expected}.")


def _label_as_sample(root: etree._Element, cells: dict[str, etree._Element]) -> None:
    """Write the label in A2, in the empty row under the title."""
    cell = cells.get("A2")
    if cell is None:
        rows = root.find(f"{_MAIN}sheetData")
        row = next((row for row in rows if row.get("r") == "2"), None)
        if row is None:
            row = etree.Element(f"{_MAIN}row", r="2")
            rows.insert(sum(int(other.get("r")) < 2 for other in rows), row)
        cell = etree.Element(f"{_MAIN}c", r="A2")
        row.insert(0, cell)
    for child in list(cell):
        cell.remove(child)
    cell.set("t", "inlineStr")
    text = etree.SubElement(etree.SubElement(cell, f"{_MAIN}is"), f"{_MAIN}t")
    text.text = SAMPLE_LABEL
