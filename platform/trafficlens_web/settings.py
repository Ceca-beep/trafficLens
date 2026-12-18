"""Settings, read from environment variables. Documented in platform/README.md."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Self

REPO = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    data_dir: Path = REPO / "data"
    max_upload_mb: int = 2048
    site_config: Path = REPO / "configs" / "t-intersection.example.yaml"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @classmethod
    def from_env(cls) -> Self:
        data_dir = os.environ.get("TRAFFICLENS_DATA_DIR")
        limit = os.environ.get("TRAFFICLENS_MAX_UPLOAD_MB", str(cls.max_upload_mb))
        if not limit.isdecimal() or int(limit) == 0:
            raise ValueError("TRAFFICLENS_MAX_UPLOAD_MB must be a whole number above 0")
        return cls(Path(data_dir) if data_dir else cls.data_dir, int(limit))
