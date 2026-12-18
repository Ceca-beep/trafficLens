"""Checks and stores an uploaded video. Nothing the user sends is used as a path."""

import shutil
from datetime import datetime
from pathlib import Path, PureWindowsPath
from typing import BinaryIO

VIDEO_TYPES = (".mp4", ".mov", ".avi", ".mkv")


class UploadError(Exception):
    """The upload is refused. The message is shown to the user."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def _signature_matches(suffix: str, head: bytes) -> bool:
    if suffix == ".mp4":
        return head[4:8] == b"ftyp"
    if suffix == ".mov":  # older QuickTime files have no "ftyp" at the start
        return head[4:8] in (b"ftyp", b"moov", b"mdat", b"wide", b"free", b"skip")
    if suffix == ".avi":
        return head[:4] == b"RIFF" and head[8:12] == b"AVI "
    return head[:4] == b"\x1a\x45\xdf\xa3"  # .mkv


def check_video(name: str, file: BinaryIO) -> str:
    """Return the file type, e.g. ".mp4", or raise UploadError."""
    suffix = PureWindowsPath(name).suffix.lower()
    if suffix not in VIDEO_TYPES:
        raise UploadError("Choose a video file: MP4, MOV, AVI or MKV.")
    file.seek(0)
    head = file.read(12)
    file.seek(0)
    if not _signature_matches(suffix, head):
        raise UploadError(f"This file is not a valid {suffix[1:].upper()} video.")
    return suffix


def display_name(name: str) -> str:
    return PureWindowsPath(name).name[:200]


def parse_recording_start(text: str, count_type: str) -> datetime | None:
    if not text:
        if count_type == "line":
            raise UploadError("Step 1 needs the recording's start time, to find the clock hours.")
        return None
    try:
        start = datetime.fromisoformat(text)
    except ValueError:
        start = None
    if start is None or start.tzinfo is not None:
        raise UploadError("The recording's start time is not valid.")
    return start


def save_video(file: BinaryIO, folder: Path, suffix: str) -> str:
    """Copy the video into a new folder. Leaves nothing behind if that fails."""
    folder.mkdir()
    name = f"video{suffix}"
    try:
        with (folder / name).open("wb") as target:
            shutil.copyfileobj(file, target, 1024 * 1024)
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return name
