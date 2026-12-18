"""Mock pipeline: writes a made-up event log. It never looks at the video.

All numbers here are invented. They don't come from the engineer's report or any recording.
"""

import random
import time
from datetime import timedelta

from trafficlens_contracts.categories import RARE_CATEGORIES
from trafficlens_contracts.event_log import (
    SAMPLE_ID_PREFIX,
    Event,
    EventLog,
    RunInfo,
    write_event_log,
)

from .pipeline import PipelineInput

# Invented share of each category, in percent.
CATEGORY_WEIGHTS = {
    "bicycle_motorcycle": 2,
    "car": 75,
    "minibus": 7,
    "light_truck": 7,
    "truck_2_axles": 2,
    "truck_3_4_axles": 2,
    "articulated_truck": 2,
    "bus": 1.5,
    "tractor": 0.5,
    "truck_with_trailer": 0.4,
    "light_vehicle_with_trailer": 0.4,
    "animal_drawn": 0.2,
}
# Invented vehicles per direction for each clock hour, from 00-01 to 23-24.
HOURLY_VEHICLES = (
    (10, 10, 10, 10, 20, 50, 100, 200, 250, 200, 200, 200)
    + (200, 200, 200, 250, 300, 300, 250, 150, 100, 50, 30, 20)
)
CLIP_SECONDS = 600
CLIP_MOVEMENTS = 120
CLIP_U_TURNS = 2
CLIP_INCOMPLETE = 3


class MockPipeline:
    def __init__(self, seconds: float = 5, seed: int | None = None) -> None:
        self.seconds = seconds  # pretend to work, so the job status can be seen changing
        self.random = random.Random(seed)

    def __call__(self, job: PipelineInput) -> None:
        time.sleep(self.seconds)
        is_line = job.count_type == "line"
        run = RunInfo(
            schema_version=1,
            site_id=job.site.site_id,
            view_id=job.site.view_id,
            count_type=job.count_type,
            line_id=job.site.lines[0].id if is_line else None,
            recording_start=job.recording_start,
            is_sample=True,
        )
        rows = self._crossings(job) if is_line else self._movements(job)
        rows.sort(key=lambda row: row["video_time_s"])
        events = tuple(
            Event.model_validate(row | {"id": f"{SAMPLE_ID_PREFIX}{number}"})
            for number, row in enumerate(rows, start=1)
        )
        write_event_log(job.output_dir, EventLog(run, events))

    def _vehicle(self) -> dict:
        [category] = self.random.choices(list(CATEGORY_WEIGHTS), CATEGORY_WEIGHTS.values())
        confidence = round(self.random.uniform(0.4, 1), 2)
        return {
            "category": category,
            "class_confidence": confidence,
            "needs_review": category in RARE_CATEGORIES or confidence < 0.5,
        }

    def _crossings(self, job: PipelineInput) -> list[dict]:
        """24 hours of traffic in both directions, whatever the length of the video."""
        rows = []
        for second in range(0, 24 * 3600, 3600):
            hour = (job.recording_start + timedelta(seconds=second)).hour
            for direction in (1, 2):
                for _ in range(round(HOURLY_VEHICLES[hour] * self.random.uniform(0.8, 1.2))):
                    time_s = second + self.random.randrange(36000) / 10
                    rows.append(self._vehicle() | {"video_time_s": time_s, "direction": direction})
        return rows

    def _movements(self, job: PipelineInput) -> list[dict]:
        legs = list(job.site.legs)
        pairs = [(a, b) for a in legs for b in legs if a != b]
        routes = self.random.choices(pairs, k=CLIP_MOVEMENTS)
        routes += [(leg, leg) for leg in self.random.choices(legs, k=CLIP_U_TURNS)]
        routes += [(leg, None) for leg in self.random.choices(legs, k=CLIP_INCOMPLETE)]
        rows = []
        for from_leg, to_leg in routes:
            t_in = self.random.randrange(CLIP_SECONDS * 10) / 10
            row = self._vehicle() | {"video_time_s": t_in, "t_in": t_in}
            row |= {"from": from_leg, "to": to_leg}
            if to_leg is not None:
                row["t_out"] = round(t_in + self.random.uniform(5, 20), 1)
            if to_leg in (from_leg, None):
                row["needs_review"] = True
            rows.append(row)
        return rows
