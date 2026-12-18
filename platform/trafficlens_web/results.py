"""Counts for the results page and the exports, always calculated from the event log."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from trafficlens_contracts.categories import CATEGORIES, GROUPS
from trafficlens_contracts.event_log import Event, EventLog
from trafficlens_contracts.site_config import SiteConfig

DAY_SECONDS = 24 * 3600
# The 24 rows of the report, from 06-07 to 05-06.
REPORT_HOURS = tuple(hour % 24 for hour in range(6, 30))


class ResultsError(ValueError):
    """The log is valid, but can't be shown as this kind of result."""


@dataclass(frozen=True)
class Column:
    category_id: str
    name: str
    template_columns: str  # "D", or "E + F" for a group


@dataclass(frozen=True)
class Row:
    label: str
    counts: tuple[int, ...]  # one per column

    @property
    def total(self) -> int:
        return sum(self.counts)


@dataclass(frozen=True)
class MovementResults:
    columns: tuple[Column, ...]
    movements: tuple[Row, ...]
    movements_total: Row
    u_turns: Row
    incomplete: Row
    everything: Row


@dataclass(frozen=True)
class HourlyResults:
    columns: tuple[Column, ...]
    directions: dict[int, tuple[Row, ...]]  # direction 1 and 2, each with the 24 report hours
    direction_totals: dict[int, Row]
    both: tuple[Row, ...]  # the 24 report hours, both directions combined
    both_total: Row
    peaks: tuple[int, ...]  # positions of the busiest rows: several if tied, none if all are 0


def hour_label(hour: int) -> str:
    """As in the template, where midnight is written as 24."""
    return f"{hour or 24:02}–{hour + 1:02}"


def _columns(log: EventLog) -> tuple[Column, ...]:
    """The 12 template categories, plus any group the log uses.

    A group gets its own column, because its count can't be split between its categories.
    """
    used = {event.category for event in log.events}
    columns = [Column(c.id, c.name_ro, c.column) for c in CATEGORIES]
    columns += [Column(g.id, g.name_en, " + ".join(g.columns)) for g in GROUPS if g.id in used]
    return tuple(columns)


def _row(label: str, columns: tuple[Column, ...], events: Iterable[Event]) -> Row:
    counts = Counter(event.category for event in events)
    return Row(label, tuple(counts[column.category_id] for column in columns))


def _sum(label: str, rows: Iterable[Row]) -> Row:
    return Row(label, tuple(map(sum, zip(*(row.counts for row in rows), strict=True))))


def _leg_pairs(site: SiteConfig) -> list[tuple[str, str]]:
    """Every movement between two legs, in the order of the config's movements if it has them."""
    listed = [(m.from_leg, m.to_leg) for m in site.movements]
    every = [(a, b) for a in site.legs for b in site.legs if a != b]
    return list(dict.fromkeys(listed + every))


def movement_results(log: EventLog, site: SiteConfig) -> MovementResults:
    columns = _columns(log)

    def row(label: str, kind: str, pair: tuple[str, str] | None = None) -> Row:
        events = (
            event
            for event in log.events
            if event.track_kind == kind and pair in (None, (event.from_leg, event.to_leg))
        )
        return _row(label, columns, events)

    movements = tuple(
        row(f"{site.legs[a].name} → {site.legs[b].name}", "movement", (a, b))
        for a, b in _leg_pairs(site)
    )
    total = _sum("Total, movements", movements)
    u_turns = row("U-turns", "u_turn")
    incomplete = row("Incomplete", "incomplete")
    everything = _sum("All vehicles", (total, u_turns, incomplete))
    return MovementResults(columns, movements, total, u_turns, incomplete, everything)


def hourly_results(log: EventLog) -> HourlyResults:
    if any(event.video_time_s >= DAY_SECONDS for event in log.events):
        raise ResultsError(
            "The recording is longer than 24 hours, so one row would mix hours of different days."
        )
    columns = _columns(log)
    slots: dict[tuple[int, int], list[Event]] = {}
    for event in log.events:
        slots.setdefault((event.direction, log.clock_time(event).hour), []).append(event)
    directions = {
        direction: tuple(
            _row(hour_label(hour), columns, slots.get((direction, hour), ()))
            for hour in REPORT_HOURS
        )
        for direction in (1, 2)
    }
    both = tuple(_sum(a.label, (a, b)) for a, b in zip(*directions.values(), strict=True))
    busiest = max(row.total for row in both)
    return HourlyResults(
        columns=columns,
        directions=directions,
        direction_totals={d: _sum("TOTAL", rows) for d, rows in directions.items()},
        both=both,
        both_total=_sum("TOTAL", both),
        peaks=tuple(i for i, row in enumerate(both) if busiest and row.total == busiest),
    )


def review_count(log: EventLog) -> int:
    return sum(event.needs_review for event in log.events)
