import threading
import time
from collections import Counter
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from trafficlens_contracts.event_log import read_event_log
from trafficlens_contracts.site_config import load_site_config
from trafficlens_web.app import create_app
from trafficlens_web.jobs import INTERRUPTED, JobStore
from trafficlens_web.mock_pipeline import (
    CLIP_INCOMPLETE,
    CLIP_MOVEMENTS,
    CLIP_U_TURNS,
    MockPipeline,
)
from trafficlens_web.pipeline import PipelineInput
from trafficlens_web.settings import Settings

# Only file signatures, no footage.
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100
MOV = b"\x00\x00\x00\x08wide" + b"\x00" * 100
AVI = b"RIFF\x00\x00\x00\x00AVI " + b"\x00" * 100
MKV = b"\x1a\x45\xdf\xa3" + b"\x00" * 100
MB = 1024 * 1024


@pytest.fixture
def settings(tmp_path):
    return Settings(data_dir=tmp_path / "data", max_upload_mb=1)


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


# Upload and job status


@pytest.mark.parametrize(
    "fields",
    [{"count_type": "movement"}, {"count_type": "line", "recording_start": "2026-12-01T06:00"}],
)
def test_upload_runs_in_the_background_and_writes_an_event_log(settings, fields):
    with client(settings) as web:
        page = upload(web, **fields)
        assert page.status_code == 200
        url = page.url.path
        assert wait_for(web, url, "done", "failed") == "done"
        assert "done" in web.get(url).text
        assert "clip.mp4" in web.get("/").text
    folder = settings.data_dir / url.strip("/")
    log = read_event_log(folder)
    assert log.run.is_sample
    assert log.run.count_type == fields["count_type"]
    assert log.events
    assert (folder / "video.mp4").read_bytes() == MP4


def test_status_goes_from_queued_to_running_to_done(settings):
    release = threading.Event()
    mock = MockPipeline(seconds=0)

    def slow(job):
        assert release.wait(10)
        mock(job)

    with client(settings, slow) as web:
        first = upload(web).url.path
        wait_for(web, first, "running")
        second = upload(web).url.path
        assert web.get(f"{second}/status").json() == {"status": "queued"}
        assert "Waiting" in web.get(second).text
        release.set()
        wait_for(web, first, "done")
        wait_for(web, second, "done")


def test_failed_job_shows_the_error_and_the_next_job_still_runs(settings):
    mock = MockPipeline(seconds=0)
    calls = []

    def fails_once(job):
        calls.append(job)
        if len(calls) == 1:
            raise RuntimeError("no <b>frames</b> found")
        mock(job)

    with client(settings, fails_once) as web:
        failed = upload(web).url.path
        wait_for(web, failed, "failed")
        assert "no &lt;b&gt;frames&lt;/b&gt; found" in web.get(failed).text
        wait_for(web, upload(web).url.path, "done")


def test_job_without_a_valid_event_log_fails(settings):
    def broken(job):
        MockPipeline(seconds=0)(job)
        (job.output_dir / "events.csv").write_text("id\n1\n", encoding="utf-8")

    with client(settings, broken) as web:
        url = upload(web).url.path
        wait_for(web, url, "failed")
        assert "missing columns" in web.get(url).text


def test_after_a_restart_running_jobs_fail_and_queued_jobs_run(settings):
    store = JobStore(settings.data_dir)
    for job_id in ("interrupted", "waiting"):
        store.folder(job_id).mkdir()
        (store.folder(job_id) / "video.mp4").write_bytes(MP4)
        store.add(job_id, "clip.mp4", "video.mp4", "movement", None)
    store.set_status("interrupted", "running")
    with client(settings) as web:
        wait_for(web, "/jobs/waiting", "done")
    assert store.get("interrupted").status == "failed"
    assert store.get("interrupted").error == INTERRUPTED


def test_unknown_job(settings):
    with client(settings) as web:
        assert web.get("/jobs/nope").status_code == 404
        assert web.get("/jobs/nope/status").status_code == 404


def test_every_page_says_sample_data(settings):
    with client(settings) as web:
        assert "Sample data" in web.get("/").text
        assert "Sample data" in upload(web).text
        assert "Sample data" in upload(web, name="notes.txt").text


# Upload checks


@pytest.mark.parametrize(
    ("name", "content", "stored"),
    [
        ("CLIP.MP4", MP4, "video.mp4"),
        ("clip.mov", MOV, "video.mov"),
        ("clip.avi", AVI, "video.avi"),
        ("clip.mkv", MKV, "video.mkv"),
    ],
)
def test_accepted_video_types(settings, name, content, stored):
    with client(settings) as web:
        url = upload(web, name, content).url.path
        wait_for(web, url, "done")
    assert (settings.data_dir / url.strip("/") / stored).read_bytes() == content


@pytest.mark.parametrize(
    ("changes", "status", "message"),
    [
        ({"name": "notes.txt"}, 400, "Choose a video file"),
        ({"name": "clip"}, 400, "Choose a video file"),
        ({"content": b"not a video at all"}, 400, "valid MP4"),
        ({"content": b""}, 400, "valid MP4"),
        ({"name": "clip.avi"}, 400, "valid AVI"),
        ({"count_type": "other"}, 400, "Choose what to count"),
        ({"count_type": "line"}, 400, "start time"),
        ({"recording_start": "yesterday"}, 400, "start time"),
        ({"recording_start": "2026-12-01T06:00+02:00"}, 400, "start time"),
        ({"content": MP4 + b"\x00" * MB}, 413, "larger than the limit of 1 MB"),
        ({"content": MP4 + b"\x00" * 3 * MB}, 413, "larger than the limit of 1 MB"),
    ],
)
def test_refused_uploads_leave_nothing_behind(settings, changes, status, message):
    with client(settings) as web:
        page = upload(web, **changes)
        assert page.status_code == status
        assert message in page.text
    assert list((settings.data_dir / "jobs").iterdir()) == []
    assert JobStore(settings.data_dir).newest_first() == []


def test_upload_without_a_file(settings):
    with client(settings) as web:
        assert web.post("/jobs", data={"count_type": "movement"}).status_code == 400


def test_upload_without_a_size_is_refused(settings):
    with client(settings) as web:
        assert web.post("/jobs", content=iter([b"x"])).status_code == 411


@pytest.mark.parametrize("name", ["../../evil.mp4", "..\\..\\evil.mp4", "C:\\evil.mp4"])
def test_the_file_name_is_never_a_path(settings, tmp_path, name):
    with client(settings) as web:
        url = upload(web, name).url.path
        wait_for(web, url, "done")
        assert "<h1>evil.mp4</h1>" in web.get(url).text
    assert not list(tmp_path.rglob("evil*"))
    assert (settings.data_dir / url.strip("/") / "video.mp4").exists()


def test_the_file_name_is_escaped(settings):
    with client(settings) as web:
        assert "<img" not in upload(web, "<img src=x>.mp4").text


# Mock pipeline


def run_mock(tmp_path, count_type, start):
    site = load_site_config(Settings().site_config)
    job = PipelineInput(tmp_path / "video.mp4", site, count_type, start, tmp_path)
    MockPipeline(seconds=0, seed=1)(job)
    log = read_event_log(tmp_path)
    log.check_site(site)
    return log


def test_mock_line_count_covers_24_hours_in_both_directions(tmp_path):
    log = run_mock(tmp_path, "line", datetime(2026, 12, 1, 6, 0))
    assert {(log.clock_time(e).hour, e.direction) for e in log.events} == {
        (hour, direction) for hour in range(24) for direction in (1, 2)
    }
    assert max(e.video_time_s for e in log.events) < 24 * 3600


def test_mock_movement_count_has_every_kind_of_row(tmp_path):
    log = run_mock(tmp_path, "movement", None)
    assert Counter(e.track_kind for e in log.events) == {
        "movement": CLIP_MOVEMENTS,
        "u_turn": CLIP_U_TURNS,
        "incomplete": CLIP_INCOMPLETE,
    }
    assert len({(e.from_leg, e.to_leg) for e in log.events if e.track_kind == "movement"}) == 6


# Settings


def test_settings_from_the_environment(monkeypatch, tmp_path):
    monkeypatch.delenv("TRAFFICLENS_DATA_DIR", raising=False)
    monkeypatch.delenv("TRAFFICLENS_MAX_UPLOAD_MB", raising=False)
    assert Settings.from_env() == Settings()
    assert Settings().max_upload_bytes == 2 * 1024**3
    monkeypatch.setenv("TRAFFICLENS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("TRAFFICLENS_MAX_UPLOAD_MB", "10")
    assert Settings.from_env() == Settings(data_dir=tmp_path, max_upload_mb=10)
    for bad in ("0", "-1", "2GB", ""):
        monkeypatch.setenv("TRAFFICLENS_MAX_UPLOAD_MB", bad)
        with pytest.raises(ValueError, match="whole number"):
            Settings.from_env()
