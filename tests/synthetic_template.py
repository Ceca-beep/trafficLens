"""Builds a small workbook laid out like Raport_zilnic.xlsx, with in-cell pictures.

The engineer's file can't be in this public repo. The pictures here are generated squares, linked
to their cells the same way as in the real file: cell (vm) → metadata → rich value → image.
"""

import struct
import zipfile
import zlib
from pathlib import Path
from xml.sax.saxutils import escape

from trafficlens_contracts.categories import CATEGORIES

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE = "http://schemas.openxmlformats.org/package/2006"
RICH = "http://schemas.microsoft.com/office/spreadsheetml/2017/richdata"
RICH_REL = "http://schemas.microsoft.com/office/spreadsheetml/2022/richvaluerel"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
SPREADSHEET = "application/vnd.openxmlformats-officedocument.spreadsheetml"
# In the file, the first sheet is direction 2, so a test notices if the names are ignored.
SHEET_PATHS = {1: "xl/worksheets/sheet2.xml", 2: "xl/worksheets/sheet1.xml"}
PICTURE_CELLS = ("C4", "D4", "C5")
OLD_NUMBER = 7  # in every count cell, as the real template has the engineer's numbers


def _png(shade: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        crc = struct.pack(">I", zlib.crc32(kind + data))
        return struct.pack(">I", len(data)) + kind + data + crc

    pixels = b"".join(b"\x00" + bytes([shade]) * 8 for _ in range(8))
    header = struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)
    image = chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b"")
    return b"\x89PNG\r\n\x1a\n" + image


def _relationships(*items: tuple[str, str]) -> str:
    rows = "".join(
        f'<Relationship Id="rId{i}" Type="{kind}" Target="{target}"/>'
        for i, (kind, target) in enumerate(items, start=1)
    )
    return f'{HEAD}<Relationships xmlns="{PACKAGE}/relationships">{rows}</Relationships>'


def _sheet(texts: list[str], blank_counts: bool) -> str:
    def text(reference: str, value: str) -> str:
        if value not in texts:
            texts.append(value)
        return f'<c r="{reference}" s="0" t="s"><v>{texts.index(value)}</v></c>'

    columns = [c.column for c in CATEGORIES]
    names = "".join(text(f"{c.column}3", c.name_ro) for c in CATEGORIES)
    pictures = {
        row: "".join(
            f'<c r="{cell}" t="e" vm="{i}"><v>#VALUE!</v></c>'
            for i, cell in enumerate(PICTURE_CELLS, start=1)
            if cell.endswith(row)
        )
        for row in "45"
    }
    rows = [
        f'<row r="1">{text("A1", "RAPORT TRAFIC ZILNIC")}</row>',
        f'<row r="3">{text("A3", "Interval orar")}{names}{text("O3", "Total vehicule")}</row>',
        f'<row r="4">{text("A4", "de la")}{text("B4", "la")}{pictures["4"]}</row>',
        f'<row r="5">{pictures["5"]}</row>',
    ]
    number = "" if blank_counts else f"<v>{OLD_NUMBER}</v>"
    for row in range(6, 30):
        hour = row % 24
        hours = text(f"A{row}", f"{hour or 24:02}") + text(f"B{row}", f"{hour + 1:02}")
        counts = "".join(f'<c r="{c}{row}" s="0">{number}</c>' for c in columns)
        # A shared formula, as Excel writes them: only the first cell has the text.
        formula = '<f t="shared" ref="O6:O29" si="0">SUM(C6:N6)</f>'
        formula = formula if row == 6 else '<f t="shared" si="0"/>'
        rows.append(f'<row r="{row}">{hours}{counts}<c r="O{row}">{formula}<v>84</v></c></row>')
    totals = "".join(
        f'<c r="{c}30"><f>SUM({c}6:{c}29)</f><v>{2016 if c == "O" else 168}</v></c>'
        for c in [*columns, "O"]
    )
    rows.append(f'<row r="30">{text("A30", "TOTAL")}{totals}</row>')
    return (
        f'{HEAD}<worksheet xmlns="{MAIN}" xmlns:r="{OFFICE}"'
        ' xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
        ' mc:Ignorable="x14ac"'
        ' xmlns:x14ac="http://schemas.microsoft.com/office/spreadsheetml/2009/9/ac">'
        f"<sheetData>{''.join(rows)}</sheetData>"
        '<mergeCells count="1"><mergeCell ref="A1:O1"/></mergeCells></worksheet>'
    )


def build_template(path: Path, blank_counts: bool = False) -> Path:
    count = len(PICTURE_CELLS)
    texts: list[str] = []
    sheets = {SHEET_PATHS[d]: _sheet(texts, blank_counts) for d in (1, 2)}
    overrides = {
        "xl/workbook.xml": f"{SPREADSHEET}.sheet.main+xml",
        "xl/worksheets/sheet1.xml": f"{SPREADSHEET}.worksheet+xml",
        "xl/worksheets/sheet2.xml": f"{SPREADSHEET}.worksheet+xml",
        "xl/styles.xml": f"{SPREADSHEET}.styles+xml",
        "xl/sharedStrings.xml": f"{SPREADSHEET}.sharedStrings+xml",
        "xl/metadata.xml": f"{SPREADSHEET}.sheetMetadata+xml",
        "xl/richData/richValueRel.xml": "application/vnd.ms-excel.richvaluerel+xml",
        "xl/richData/rdrichvalue.xml": "application/vnd.ms-excel.rdrichvalue+xml",
        "xl/richData/rdrichvaluestructure.xml": (
            "application/vnd.ms-excel.rdrichvaluestructure+xml"
        ),
    }
    parts: dict[str, str | bytes] = {
        "[Content_Types].xml": (
            f'{HEAD}<Types xmlns="{PACKAGE}/content-types">'
            '<Default Extension="png" ContentType="image/png"/><Default Extension="rels"'
            ' ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            + "".join(
                f'<Override PartName="/{name}" ContentType="{kind}"/>'
                for name, kind in overrides.items()
            )
            + "</Types>"
        ),
        "_rels/.rels": _relationships((f"{OFFICE}/officeDocument", "xl/workbook.xml")),
        "xl/workbook.xml": (
            f'{HEAD}<workbook xmlns="{MAIN}" xmlns:r="{OFFICE}"><sheets>'
            '<sheet name="Sensul 1 de circulatie" sheetId="3" r:id="rId2"/>'
            '<sheet name="Sensul 2 de circulatie" sheetId="1" r:id="rId1"/>'
            "</sheets></workbook>"
        ),
        "xl/_rels/workbook.xml.rels": _relationships(
            (f"{OFFICE}/worksheet", "worksheets/sheet1.xml"),
            (f"{OFFICE}/worksheet", "/xl/worksheets/sheet2.xml"),
            (f"{OFFICE}/styles", "styles.xml"),
            (f"{OFFICE}/sharedStrings", "sharedStrings.xml"),
            (f"{OFFICE}/sheetMetadata", "metadata.xml"),
            (
                "http://schemas.microsoft.com/office/2022/10/relationships/richValueRel",
                "richData/richValueRel.xml",
            ),
            (
                "http://schemas.microsoft.com/office/2017/06/relationships/rdRichValue",
                "richData/rdrichvalue.xml",
            ),
            (
                "http://schemas.microsoft.com/office/2017/06/relationships/rdRichValueStructure",
                "richData/rdrichvaluestructure.xml",
            ),
        ),
        **sheets,
        "xl/styles.xml": (
            f'{HEAD}<styleSheet xmlns="{MAIN}"><fonts count="1"><font><sz val="11"/>'
            '<name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill'
            ' patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
            '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
            '<cellXfs count="1"><xf xfId="0"/></cellXfs><cellStyles count="1"><cellStyle'
            ' name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'
        ),
        "xl/sharedStrings.xml": (
            f'{HEAD}<sst xmlns="{MAIN}">'
            + "".join(f"<si><t>{escape(text)}</t></si>" for text in texts)
            + "</sst>"
        ),
        "xl/metadata.xml": (
            f'{HEAD}<metadata xmlns="{MAIN}" xmlns:xlrd="{RICH}"><metadataTypes count="1">'
            '<metadataType name="XLRICHVALUE" minSupportedVersion="120000" copy="1" pasteAll="1"'
            ' pasteValues="1" merge="1" splitFirst="1" rowColShift="1" clearFormats="1"'
            ' clearComments="1" assign="1" coerce="1"/></metadataTypes>'
            f'<futureMetadata name="XLRICHVALUE" count="{count}">'
            + "".join(
                '<bk><extLst><ext uri="{3e2802c4-a4d2-4d8b-9148-e3be6c30e623}">'
                f'<xlrd:rvb i="{i}"/></ext></extLst></bk>'
                for i in range(count)
            )
            + f'</futureMetadata><valueMetadata count="{count}">'
            + "".join(f'<bk><rc t="1" v="{i}"/></bk>' for i in range(count))
            + "</valueMetadata></metadata>"
        ),
        "xl/richData/richValueRel.xml": (
            f'{HEAD}<richValueRels xmlns="{RICH_REL}" xmlns:r="{OFFICE}">'
            + "".join(f'<rel r:id="rId{i + 1}"/>' for i in range(count))
            + "</richValueRels>"
        ),
        "xl/richData/_rels/richValueRel.xml.rels": _relationships(
            *((f"{OFFICE}/image", f"../media/image{i + 1}.png") for i in range(count))
        ),
        "xl/richData/rdrichvalue.xml": (
            f'{HEAD}<rvData xmlns="{RICH}" count="{count}">'
            + "".join(f'<rv s="0"><v>{i}</v><v>5</v></rv>' for i in range(count))
            + "</rvData>"
        ),
        "xl/richData/rdrichvaluestructure.xml": (
            f'{HEAD}<rvStructures xmlns="{RICH}" count="1"><s t="_localImage">'
            '<k n="_rvRel:LocalImageIdentifier" t="i"/><k n="CalcOrigin" t="i"/></s></rvStructures>'
        ),
        **{f"xl/media/image{i + 1}.png": _png(60 * (i + 1)) for i in range(count)},
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as file:
        for name, data in parts.items():
            file.writestr(name, data)
    return path
