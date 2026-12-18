"""Site config: legs, zones, lines, movements and class map for one camera view."""

from pathlib import Path
from typing import Annotated, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .categories import CategoryId

Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+([_-][a-z0-9]+)*$")]
Fraction = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Point = tuple[Fraction, Fraction]  # x from the left edge, y from the top edge
Direction = Literal[1, 2]  # Sensul 1 or Sensul 2
Compass = Literal["northbound", "eastbound", "southbound", "westbound"]

# Image x and y steps when the top of the frame points north (Line.north_up).
_HEADINGS = {"northbound": (0, -1), "eastbound": (1, 0), "southbound": (0, 1), "westbound": (-1, 0)}


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Leg(_Model):
    name: str = Field(min_length=1)
    side: Literal["north", "east", "south", "west"]


class Zone(_Model):
    leg: Slug
    kind: Literal["entry", "exit"]
    polygon: list[Point] = Field(min_length=3)


class Line(_Model):
    id: Slug
    start: Point
    end: Point
    north_up: bool  # the top of the frame points north
    directions: dict[Direction, Compass]

    @model_validator(mode="after")
    def _directions_cross_the_line(self) -> Self:
        if not self.north_up:
            raise ValueError(
                "north_up is false: compass directions need the top of the frame to point north, "
                "a rotated view isn't supported yet"
            )
        if self.start == self.end:
            raise ValueError("start and end are the same point")
        if self.directions.keys() != {1, 2}:
            raise ValueError("directions needs both 1 and 2")
        if self._side(_HEADINGS[self.directions[1]]) * self._side(_HEADINGS[self.directions[2]]) >= 0:
            raise ValueError("directions 1 and 2 must cross the line in opposite ways")
        return self

    def _side(self, step: tuple[float, float]) -> float:
        """Sign tells which side of the line a step from `start` leads to. 0 is along the line."""
        dx, dy = self.end[0] - self.start[0], self.end[1] - self.start[1]
        return dx * step[1] - dy * step[0]

    def direction_towards(self, point: Point) -> Direction | None:
        """Direction of a vehicle that crosses to the side `point` is on. None if on the line."""
        side = self._side((point[0] - self.start[0], point[1] - self.start[1]))
        if side == 0:
            return None
        return 1 if side * self._side(_HEADINGS[self.directions[1]]) > 0 else 2


class Movement(_Model):
    model_config = ConfigDict(populate_by_name=True)

    id: Slug
    from_leg: Slug = Field(alias="from")
    to_leg: Slug = Field(alias="to")
    path: list[Point] | None = Field(default=None, min_length=2)

    @model_validator(mode="after")
    def _different_legs(self) -> Self:
        if self.from_leg == self.to_leg:
            raise ValueError("from and to are the same leg")
        return self


class SiteConfig(_Model):
    schema_version: Literal[1]
    site_id: Slug
    view_id: Slug
    placeholder_coordinates: bool = False
    legs: dict[Slug, Leg] = Field(min_length=1)
    zones: list[Zone] = []
    lines: list[Line] = []
    movements: list[Movement] = []
    class_map: dict[str, CategoryId] = Field(min_length=1)

    @model_validator(mode="after")
    def _references(self) -> Self:
        used = {z.leg for z in self.zones}
        used |= {leg for m in self.movements for leg in (m.from_leg, m.to_leg)}
        if unknown := used - self.legs.keys():
            raise ValueError(f"unknown legs: {', '.join(sorted(unknown))}")
        for name, items in (("line", self.lines), ("movement", self.movements)):
            ids = [item.id for item in items]
            if len(ids) != len(set(ids)):
                raise ValueError(f"duplicate {name} id")
        return self


def load_site_config(path: Path) -> SiteConfig:
    return SiteConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
