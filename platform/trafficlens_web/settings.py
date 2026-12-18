"""Settings, read from environment variables. Documented in .env.example."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Self

from trafficlens_contracts.categories import GROUPS

REPO = Path(__file__).resolve().parents[2]


def _group_columns(text: str) -> dict[str, str]:
    """Parse "light_vehicle=F,truck=G"."""
    allowed = {group.id: group.columns for group in GROUPS}
    chosen = {}
    for part in filter(None, (part.strip() for part in text.split(","))):
        group, _, column = (piece.strip() for piece in part.partition("="))
        if column not in allowed.get(group, ()) or group in chosen:
            options = "; ".join(f"{g}: {', '.join(c)}" for g, c in allowed.items())
            raise ValueError(f"TRAFFICLENS_GROUP_COLUMNS: {part!r} is not valid. Use {options}")
        chosen[group] = column
    return chosen


@dataclass(frozen=True)
class Settings:
    data_dir: Path = REPO / "data"
    max_upload_mb: int = 2048
    site_config: Path = REPO / "configs" / "t-intersection.example.yaml"
    template: Path | None = None
    group_columns: dict[str, str] = field(default_factory=dict)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @classmethod
    def from_env(cls) -> Self:
        data_dir = os.environ.get("TRAFFICLENS_DATA_DIR")
        template = os.environ.get("TRAFFICLENS_TEMPLATE")
        limit = os.environ.get("TRAFFICLENS_MAX_UPLOAD_MB") or str(cls.max_upload_mb)
        if not limit.isdecimal() or int(limit) == 0:
            raise ValueError("TRAFFICLENS_MAX_UPLOAD_MB must be a whole number above 0")
        return cls(
            data_dir=Path(data_dir) if data_dir else cls.data_dir,
            max_upload_mb=int(limit),
            template=Path(template) if template else None,
            group_columns=_group_columns(os.environ.get("TRAFFICLENS_GROUP_COLUMNS", "")),
        )
