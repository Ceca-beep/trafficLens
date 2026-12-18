"""What the platform needs from a pipeline. The real one replaces the mock in M7 (#26)."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

from trafficlens_contracts.site_config import SiteConfig

CountType = Literal["line", "movement"]


@dataclass(frozen=True)
class PipelineInput:
    video: Path
    site: SiteConfig
    count_type: CountType
    recording_start: datetime | None  # local clock time of the first frame
    output_dir: Path  # exists; the pipeline writes the event log here


# Writes events.csv and run.json into output_dir, or raises.
Pipeline = Callable[[PipelineInput], None]
