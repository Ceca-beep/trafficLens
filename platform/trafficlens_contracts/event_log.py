"""Event log: events.csv (one row per counted vehicle) and run.json (facts about the run)."""

import csv
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NaiveDatetime,
    ValidationError,
    model_validator,
)

from .categories import RARE_CATEGORIES, CategoryId
from .site_config import SiteConfig, Slug

EVENTS_FILE = "events.csv"
RUN_FILE = "run.json"
SAMPLE_ID_PREFIX = "MOCK-"

REQUIRED_COLUMNS = ("id", "video_time_s", "category", "from", "to", "direction", "t_in")
OPTIONAL_COLUMNS = ("t_out", "class_confidence", "needs_review")

Seconds = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class EventLogError(ValueError):
    """The event log breaks the contract. The message says where."""


class RunInfo(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal[1]
    site_id: Slug
    view_id: Slug
    count_type: Literal["line", "movement"]
    line_id: Slug | None = None
    recording_start: NaiveDatetime | None = None  # local wall-clock time at the site
    is_sample: bool

    @model_validator(mode="after")
    def _fields_for_count_type(self) -> Self:
        if self.count_type == "line":
            if self.line_id is None or self.recording_start is None:
                raise ValueError("a line count needs line_id and recording_start")
        elif self.line_id is not None:
            raise ValueError("a movement count has no line_id")
        return self


class Event(BaseModel):
    # Unknown columns are ignored, so the pipeline can add its own.
    model_config = ConfigDict(extra="ignore", frozen=True, populate_by_name=True)

    id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
    video_time_s: Seconds
    category: CategoryId
    from_leg: Slug | None = Field(default=None, alias="from")
    to_leg: Slug | None = Field(default=None, alias="to")
    direction: Literal[1, 2] | None = None
    t_in: Seconds | None = None
    t_out: Seconds | None = None
    class_confidence: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    needs_review: bool = False

    @model_validator(mode="after")
    def _line_or_movement(self) -> Self:
        if self.direction is not None:
            movement = (self.from_leg, self.to_leg, self.t_in, self.t_out)
            if any(value is not None for value in movement):
                raise ValueError("a row with a direction must leave from, to, t_in and t_out empty")
            return self
        if self.t_in is None:
            raise ValueError("a row needs either direction or t_in")
        if self.t_out is not None and self.t_out < self.t_in:
            raise ValueError("t_out is before t_in")
        if self.video_time_s != self.t_in:
            raise ValueError("video_time_s must equal t_in")
        return self

    @model_validator(mode="after")
    def _review_flag(self) -> Self:
        if self.needs_review:
            return self
        if self.category in RARE_CATEGORIES:
            raise ValueError(f"{self.category} is a rare category, so needs_review must be true")
        if self.track_kind in ("u_turn", "incomplete"):
            raise ValueError(f"{self.track_kind} track, so needs_review must be true")
        return self

    @property
    def track_kind(self) -> Literal["movement", "u_turn", "incomplete"] | None:
        """How step 2 reports this row. None for a step 1 row.

        Only "movement" rows belong in the six movements. The others get their own rows.
        """
        if self.direction is not None:
            return None
        if self.from_leg is None or self.to_leg is None:
            return "incomplete"
        return "u_turn" if self.from_leg == self.to_leg else "movement"


@dataclass(frozen=True)
class EventLog:
    run: RunInfo
    events: tuple[Event, ...]

    def __post_init__(self) -> None:
        seen = set()
        for event in self.events:
            if event.id in seen:
                raise EventLogError(f"duplicate id {event.id!r}")
            seen.add(event.id)
            if (event.direction is not None) != (self.run.count_type == "line"):
                raise EventLogError(f"{event.id}: not a {self.run.count_type} row")
            if event.id.startswith(SAMPLE_ID_PREFIX) != self.run.is_sample:
                raise EventLogError(
                    f"{event.id}: ids start with {SAMPLE_ID_PREFIX} in sample data, and only there"
                )

    def clock_time(self, event: Event) -> datetime | None:
        """Local clock time of an event, or None if the recording's start is unknown."""
        if self.run.recording_start is None:
            return None
        return self.run.recording_start + timedelta(seconds=event.video_time_s)

    def check_site(self, site: SiteConfig) -> None:
        """Check that the log only uses the ids of this site config."""
        if (self.run.site_id, self.run.view_id) != (site.site_id, site.view_id):
            raise EventLogError("the log belongs to another site or camera view")
        if self.run.line_id is not None and self.run.line_id not in {x.id for x in site.lines}:
            raise EventLogError(f"unknown line {self.run.line_id!r}")
        for event in self.events:
            for leg in (event.from_leg, event.to_leg):
                if leg is not None and leg not in site.legs:
                    raise EventLogError(f"{event.id}: unknown leg {leg!r}")


def _parse_rows(lines: Iterable[str]) -> list[Event]:
    reader = csv.DictReader(lines, strict=True)
    header = reader.fieldnames or []
    if missing := [c for c in REQUIRED_COLUMNS if c not in header]:
        raise EventLogError(f"{EVENTS_FILE}: missing columns: {', '.join(missing)}")
    if len(header) != len(set(header)):
        raise EventLogError(f"{EVENTS_FILE}: duplicate column names")
    events = []
    for row in reader:
        where = f"{EVENTS_FILE} line {reader.line_num}"
        if None in row or None in row.values():
            raise EventLogError(f"{where}: wrong number of cells")
        try:
            # An empty cell means "no value", so the field's default applies.
            values = {k: v for k, v in row.items() if v != ""}
            # Literal[1, 2] does not accept the text "1".
            if values.get("direction") in ("1", "2"):
                values["direction"] = int(values["direction"])
            events.append(Event.model_validate(values))
        except ValidationError as error:
            raise EventLogError(f"{where}: {error}") from error
    return events


def read_event_log(folder: Path) -> EventLog:
    """Read and validate events.csv and run.json from a run's folder."""
    try:
        run = RunInfo.model_validate_json((folder / RUN_FILE).read_text(encoding="utf-8"))
    except ValidationError as error:
        raise EventLogError(f"{RUN_FILE}: {error}") from error
    # utf-8-sig also accepts the byte-order mark Excel adds.
    with (folder / EVENTS_FILE).open(encoding="utf-8-sig", newline="") as file:
        try:
            events = _parse_rows(file)
        except csv.Error as error:
            raise EventLogError(f"{EVENTS_FILE}: {error}") from error
    return EventLog(run, tuple(events))


def write_event_log(folder: Path, log: EventLog) -> None:
    """Write events.csv and run.json into an existing folder."""
    with (folder / EVENTS_FILE).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, REQUIRED_COLUMNS + OPTIONAL_COLUMNS, lineterminator="\n")
        writer.writeheader()
        for event in log.events:
            row = event.model_dump(by_alias=True)
            row["needs_review"] = "true" if event.needs_review else "false"
            writer.writerow(row)
    (folder / RUN_FILE).write_text(log.run.model_dump_json(indent=2) + "\n", encoding="utf-8")
