import platform
import re
from datetime import datetime
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from trafficlens_contracts.categories import CATEGORIES, GROUPS, RARE_CATEGORIES, columns_for
from trafficlens_contracts.event_log import (
    EVENTS_FILE,
    RUN_FILE,
    Event,
    EventLog,
    EventLogError,
    RunInfo,
    read_event_log,
    write_event_log,
)
from trafficlens_contracts.site_config import Line, SiteConfig, load_site_config

ROOT = Path(__file__).parent.parent
EXAMPLE = ROOT / "configs" / "t-intersection.example.yaml"
HEADER = "id,video_time_s,category,from,to,direction,t_in"
SITE = {"schema_version": 1, "site_id": "t-intersection", "view_id": "example"}
MOVEMENT_RUN = RunInfo(**SITE, count_type="movement", is_sample=False)
LINE_RUN = RunInfo(
    **SITE,
    count_type="line",
    line_id="cenad_leg",
    recording_start=datetime(2026, 12, 1, 6, 0),
    is_sample=False,
)


def movement(**changes):
    row = {"id": "v1", "video_time_s": 42, "category": "car", "from": "arad", "to": "cenad"}
    return Event.model_validate(row | {"t_in": 42, "t_out": 50.5} | changes)


def crossing(**changes):
    row = {"id": "v1", "video_time_s": 3600, "category": "car", "direction": 1}
    return Event.model_validate(row | changes)


def read_csv(folder, text, run=MOVEMENT_RUN):
    (folder / EVENTS_FILE).write_text(text, encoding="utf-8")
    (folder / RUN_FILE).write_text(run.model_dump_json(), encoding="utf-8")
    return read_event_log(folder)


# Repo layout


def test_platform_folder_does_not_replace_the_standard_library():
    assert not (ROOT / "platform" / "__init__.py").exists()
    assert platform.system()


# Categories


def test_names_and_columns_match_the_requirements():
    text = (ROOT / "docs" / "requirements.md").read_text(encoding="utf-8")
    documented = re.findall(r"^\| ([C-N]) \| (.+?) \|", text, re.MULTILINE)
    assert [(c.column, c.name_ro) for c in CATEGORIES] == documented
    assert len(documented) == 12


def test_groups_and_single_categories_cover_every_column_once():
    test_classes = ["bicycle_motorcycle", "car", "light_vehicle", "truck", "bus"]
    test_classes += ["tractor", "light_vehicle_with_trailer", "animal_drawn"]
    columns = [column for c in test_classes for column in columns_for(c)]
    assert sorted(columns) == list("CDEFGHIJKLMN")


def test_group_columns():
    assert columns_for("light_vehicle") == ("E", "F")
    assert columns_for("truck") == ("G", "H", "I", "L")


# Event log


def test_round_trip_movements(tmp_path):
    events = (
        movement(),
        movement(id="v2", category="truck", class_confidence=0.4, needs_review=True),
        movement(id="v3", to="arad", needs_review=True),
        movement(id="v4", to=None, t_out=None, needs_review=True),
    )
    log = EventLog(MOVEMENT_RUN, events)
    write_event_log(tmp_path, log)
    assert read_event_log(tmp_path) == log


def test_round_trip_line_crossings(tmp_path):
    log = EventLog(LINE_RUN, (crossing(), crossing(id="v2", direction=2)))
    write_event_log(tmp_path, log)
    assert read_event_log(tmp_path) == log


@pytest.mark.parametrize("category", [c.id for c in CATEGORIES] + [g.id for g in GROUPS])
def test_categories_and_groups_are_accepted(category):
    assert movement(category=category, needs_review=True).category == category


@pytest.mark.parametrize(
    "changes",
    [
        {"category": "unknown"},
        {"category": "Autoturisme"},
        {"id": "=1+1"},
        {"video_time_s": -1, "t_in": -1},
        {"video_time_s": "nan"},
        {"class_confidence": 1.5},
        {"t_in": None},
        {"t_out": 41},
        {"video_time_s": 50.5},
        {"direction": 1},
    ],
)
def test_invalid_movement(changes):
    with pytest.raises(ValidationError):
        movement(**changes)


@pytest.mark.parametrize("changes", [{"direction": 3}, {"direction": None}, {"from": "arad"}])
def test_invalid_crossing(changes):
    with pytest.raises(ValidationError):
        crossing(**changes)


def test_rare_categories_are_columns_k_m_n():
    assert {columns_for(c) for c in RARE_CATEGORIES} == {("K",), ("M",), ("N",)}


@pytest.mark.parametrize("make_row", [movement, crossing])
@pytest.mark.parametrize("category", sorted(RARE_CATEGORIES))
def test_rare_categories_need_a_review(make_row, category):
    assert make_row(category=category, needs_review=True).category == category
    with pytest.raises(ValidationError, match="rare category"):
        make_row(category=category)


@pytest.mark.parametrize(
    ("changes", "kind"),
    [
        ({"to": "arad"}, "u_turn"),
        ({"from": None}, "incomplete"),
        ({"to": None}, "incomplete"),
        ({"from": None, "to": None}, "incomplete"),
    ],
)
def test_u_turns_and_incomplete_tracks_are_kept_for_review(changes, kind):
    assert movement(**changes, needs_review=True).track_kind == kind
    with pytest.raises(ValidationError, match=f"{kind} track"):
        movement(**changes)


def test_track_kind_of_other_rows():
    assert movement().track_kind == "movement"
    assert crossing().track_kind is None


def test_hand_count_with_one_time_per_vehicle(tmp_path):
    log = read_csv(tmp_path, f"{HEADER}\nv1,42,car,arad,cenad,,42\n")
    assert log.events == (movement(t_out=None),)


def test_optional_columns_may_be_missing_and_extra_columns_are_ignored(tmp_path):
    log = read_csv(tmp_path, f"{HEADER},track_length\nv1,42,car,arad,cenad,,42,17\n")
    assert log.events == (movement(t_out=None),)
    assert log.events[0].needs_review is False


def test_csv_saved_by_excel_with_a_byte_order_mark(tmp_path):
    assert read_csv(tmp_path, f"\ufeff{HEADER}\nv1,42,car,arad,cenad,,42\n").events


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "missing columns"),
        (HEADER.replace(",", ";"), "missing columns"),
        (f"{HEADER},id\n", "duplicate column"),
        (f"{HEADER}\nv1,42,car\n", "line 2: wrong number"),
        (f"{HEADER}\nv1,42,car,arad,cenad,,42,x\n", "line 2: wrong number"),
        (f"{HEADER}\nv1,42,plane,arad,cenad,,42\n", "line 2.*\n.*\n.*unknown category"),
        (f"{HEADER}\n" + "v1,42,car,arad,cenad,,42\n" * 2, "duplicate id"),
    ],
)
def test_broken_csv_says_what_is_wrong(tmp_path, text, message):
    with pytest.raises(EventLogError, match=message):
        read_csv(tmp_path, text)


def test_rows_must_match_the_count_type():
    with pytest.raises(EventLogError, match="not a line row"):
        EventLog(LINE_RUN, (movement(),))
    with pytest.raises(EventLogError, match="not a movement row"):
        EventLog(MOVEMENT_RUN, (crossing(),))


def test_sample_ids_are_marked_and_real_ids_are_not():
    sample = MOVEMENT_RUN.model_copy(update={"is_sample": True})
    EventLog(sample, (movement(id="MOCK-1"),))
    with pytest.raises(EventLogError, match="MOCK-"):
        EventLog(sample, (movement(),))
    with pytest.raises(EventLogError, match="MOCK-"):
        EventLog(MOVEMENT_RUN, (movement(id="MOCK-1"),))


@pytest.mark.parametrize(
    "changes",
    [
        {"line_id": None},
        {"recording_start": None},
        {"recording_start": "2026-12-01T06:00:00+02:00"},
        {"count_type": "movement"},
        {"schema_version": 2},
    ],
)
def test_invalid_run(changes):
    with pytest.raises(ValidationError):
        RunInfo.model_validate(LINE_RUN.model_dump() | changes)


def test_run_must_say_whether_it_is_sample_data():
    with pytest.raises(ValidationError, match="is_sample"):
        RunInfo(**SITE, count_type="movement")


def test_clock_time():
    assert EventLog(LINE_RUN, ()).clock_time(crossing()) == datetime(2026, 12, 1, 7, 0)
    assert EventLog(MOVEMENT_RUN, ()).clock_time(movement()) is None


def test_log_is_checked_against_the_site():
    site = load_site_config(EXAMPLE)
    EventLog(MOVEMENT_RUN, (movement(),)).check_site(site)
    EventLog(LINE_RUN, (crossing(),)).check_site(site)
    with pytest.raises(EventLogError, match="unknown leg"):
        EventLog(MOVEMENT_RUN, (movement(to="oradea"),)).check_site(site)
    with pytest.raises(EventLogError, match="unknown line"):
        EventLog(LINE_RUN.model_copy(update={"line_id": "other"}), ()).check_site(site)
    with pytest.raises(EventLogError, match="camera view"):
        EventLog(MOVEMENT_RUN.model_copy(update={"view_id": "nadir"}), ()).check_site(site)


# Site config


def example(**changes):
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8")) | changes


def test_example_config():
    site = load_site_config(EXAMPLE)
    assert site.placeholder_coordinates
    assert {k: (v.name, v.side) for k, v in site.legs.items()} == {
        "timisoara": ("Timișoara", "west"),
        "cenad": ("Cenad", "east"),
        "arad": ("Arad", "south"),
    }
    assert {(z.leg, z.kind) for z in site.zones} == {
        (leg, kind) for leg in site.legs for kind in ("entry", "exit")
    }
    assert {(m.from_leg, m.to_leg) for m in site.movements} == {
        (a, b) for a in site.legs for b in site.legs if a != b
    }
    assert site.class_map["truck"] == "truck"


def test_movements_and_their_paths_are_optional():
    config = example()
    del config["movements"]
    assert SiteConfig.model_validate(config).movements == []
    config["movements"] = [{"id": "a", "from": "arad", "to": "cenad"}]
    assert SiteConfig.model_validate(config).movements[0].path is None


TOP, BOTTOM, LEFT, RIGHT = (0.5, 0.1), (0.5, 0.9), (0.1, 0.5), (0.9, 0.5)


def line(start, end, first, second):
    directions = {1: first, 2: second}
    return Line.model_validate(
        {"id": "a", "start": start, "end": end, "north_up": True, "directions": directions}
    )


@pytest.mark.parametrize(("start", "end"), [(TOP, BOTTOM), (BOTTOM, TOP)])
def test_vertical_line(start, end):
    west_first = line(start, end, "westbound", "eastbound")
    assert west_first.direction_towards(LEFT) == 1
    assert west_first.direction_towards(RIGHT) == 2
    assert west_first.direction_towards((0.5, 0.5)) is None
    assert line(start, end, "eastbound", "westbound").direction_towards(LEFT) == 2


@pytest.mark.parametrize(("start", "end"), [(LEFT, RIGHT), (RIGHT, LEFT)])
def test_horizontal_line(start, end):
    north_first = line(start, end, "northbound", "southbound")
    assert north_first.direction_towards(TOP) == 1
    assert north_first.direction_towards(BOTTOM) == 2
    assert line(start, end, "southbound", "northbound").direction_towards(TOP) == 2


@pytest.mark.parametrize(
    ("start", "end", "first", "second"),
    [
        (TOP, BOTTOM, "northbound", "southbound"),
        (LEFT, RIGHT, "eastbound", "westbound"),
        (TOP, BOTTOM, "eastbound", "eastbound"),
        (TOP, BOTTOM, "eastbound", "northbound"),
        ((0, 0), (1, 1), "eastbound", "northbound"),
    ],
)
def test_directions_must_cross_the_line_in_opposite_ways(start, end, first, second):
    with pytest.raises(ValidationError, match="opposite ways"):
        line(start, end, first, second)


LINE = {"id": "a", "start": [0.5, 0], "end": [0.5, 1], "north_up": True}
DIRECTIONS = {1: "westbound", 2: "eastbound"}


def test_rotated_view_is_rejected():
    with pytest.raises(ValidationError, match="rotated view isn't supported yet"):
        Line.model_validate(LINE | {"directions": DIRECTIONS, "north_up": False})


def test_north_up_must_be_stated():
    config = LINE | {"directions": DIRECTIONS}
    del config["north_up"]
    with pytest.raises(ValidationError, match="north_up\n.*Field required"):
        Line.model_validate(config)


@pytest.mark.parametrize(
    "changes",
    [
        {"view_id": None},
        {"typo": 1},
        {"class_map": {"car": "plane"}},
        {"zones": [{"leg": "oradea", "kind": "entry", "polygon": [[0, 0], [1, 0], [1, 1]]}]},
        {"zones": [{"leg": "arad", "kind": "entry", "polygon": [[0, 0], [1, 0]]}]},
        {"zones": [{"leg": "arad", "kind": "entry", "polygon": [[0, 0], [1920, 0], [1, 1]]}]},
        {"movements": [{"id": "a", "from": "arad", "to": "oradea"}]},
        {"movements": [{"id": "a", "from": "arad", "to": "arad"}]},
        {"movements": [{"id": "a", "from": "arad", "to": "cenad", "path": [[0, 0]]}]},
        {"movements": [{"id": "a", "from": "arad", "to": "cenad"}] * 2},
        {"lines": [LINE | {"directions": {1: "westbound"}}]},
        {"lines": [LINE | {"directions": {1: "westbound", 2: "left"}}]},
        {"lines": [LINE | {"end": [0.5, 0], "directions": DIRECTIONS}]},
        {"lines": [LINE | {"directions": DIRECTIONS}] * 2},
    ],
)
def test_invalid_site_config(changes):
    with pytest.raises(ValidationError):
        SiteConfig.model_validate(example(**changes))
