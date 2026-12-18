"""Shared by the platform tests."""

import time

import pytest
from fastapi.testclient import TestClient

from trafficlens_web.app import create_app
from trafficlens_web.mock_pipeline import MockPipeline

# Only file signatures, no footage.
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100
MOV = b"\x00\x00\x00\x08wide" + b"\x00" * 100
AVI = b"RIFF\x00\x00\x00\x00AVI " + b"\x00" * 100
MKV = b"\x1a\x45\xdf\xa3" + b"\x00" * 100
MB = 1024 * 1024


def client(settings, pipeline=None):
    return TestClient(create_app(settings, pipeline or MockPipeline(seconds=0, seed=1)))


def upload(web, name="clip.mp4", content=MP4, **fields):
    fields = {"count_type": "movement", "recording_start": ""} | fields
    return web.post("/jobs", files={"video": (name, content)}, data=fields)


def wait_for(web, url, *statuses):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        status = web.get(f"{url}/status").json()["status"]
        if status in statuses:
            return status
        time.sleep(0.01)
    pytest.fail(f"the job is still {status}")
