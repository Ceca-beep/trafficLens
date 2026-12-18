"""CSV exports of the two results tables, for Excel set to Romanian.

Separated by semicolons, and UTF-8 with a byte-order mark, so Excel shows ş and ă.
"""

import csv
import io

from .results import Column, HourlyResults, MovementResults, Row


def _write(
    first: list[str], columns: tuple[Column, ...], rows: list[tuple[list[str], Row]], sample: bool
) -> bytes:
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow([*first, *(column.name for column in columns), "Total", "Sample data"])
    for labels, row in rows:
        writer.writerow([*labels, *row.counts, row.total, "yes" if sample else "no"])
    return output.getvalue().encode("utf-8-sig")


def movements_csv(results: MovementResults, is_sample: bool) -> bytes:
    rows = (
        *results.movements,
        results.movements_total,
        results.u_turns,
        results.incomplete,
        results.everything,
    )
    return _write(["Movement"], results.columns, [([row.label], row) for row in rows], is_sample)


def hourly_csv(results: HourlyResults, is_sample: bool) -> bytes:
    tables = {
        **{str(d): (*rows, results.direction_totals[d]) for d, rows in results.directions.items()},
        "both": (*results.both, results.both_total),
    }
    rows = [([name, row.label], row) for name, table in tables.items() for row in table]
    return _write(["Direction", "Hour"], results.columns, rows, is_sample)
