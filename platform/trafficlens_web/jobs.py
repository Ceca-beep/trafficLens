"""Jobs: a SQLite table and one worker thread that runs them in order.

Run the platform as a single process. A second one would treat the first one's running job
as interrupted.
"""

import logging
import sqlite3
import threading
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from trafficlens_contracts.event_log import read_event_log
from trafficlens_contracts.site_config import load_site_config

from .pipeline import CountType, Pipeline, PipelineInput

log = logging.getLogger(__name__)

INTERRUPTED = "The platform stopped while this job was running. Upload the video again."

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    original_name TEXT NOT NULL,
    video_file TEXT NOT NULL,
    count_type TEXT NOT NULL,
    recording_start TEXT,
    status TEXT NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued', 'running', 'done', 'failed')),
    error TEXT
)
"""


@dataclass(frozen=True)
class Job:
    """One row of the table, with the columns in the same order."""

    id: str
    created_at: str  # UTC
    original_name: str  # only shown to the user, never used as a path
    video_file: str
    count_type: CountType
    recording_start: str | None
    status: str
    error: str | None

    @property
    def is_active(self) -> bool:
        return self.status in ("queued", "running")

    @property
    def uploaded(self) -> str:
        """Upload time in this computer's time zone."""
        return datetime.fromisoformat(self.created_at).astimezone().strftime("%Y-%m-%d %H:%M")


class JobStore:
    def __init__(self, data_dir: Path) -> None:
        self.jobs_dir = data_dir / "jobs"
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self._database = data_dir / "jobs.sqlite3"
        self._execute(_SCHEMA)

    def _execute(self, sql: str, values: tuple = ()) -> list[Job]:
        with closing(sqlite3.connect(self._database)) as connection, connection:
            connection.row_factory = lambda _, row: Job(*row)
            return connection.execute(sql, values).fetchall()

    def folder(self, job_id: str) -> Path:
        return self.jobs_dir / job_id

    def add(
        self,
        job_id: str,
        original_name: str,
        video_file: str,
        count_type: CountType,
        recording_start: datetime | None,
    ) -> None:
        start = recording_start.isoformat() if recording_start else None
        self._execute(
            "INSERT INTO jobs (id, created_at, original_name, video_file, count_type,"
            " recording_start) VALUES (?, ?, ?, ?, ?, ?)",
            (job_id, datetime.now(UTC).isoformat(), original_name, video_file, count_type, start),
        )

    def get(self, job_id: str) -> Job | None:
        jobs = self._execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
        return jobs[0] if jobs else None

    def newest_first(self) -> list[Job]:
        return self._execute("SELECT * FROM jobs ORDER BY rowid DESC")

    def next_queued(self) -> Job | None:
        jobs = self._execute("SELECT * FROM jobs WHERE status = 'queued' ORDER BY rowid LIMIT 1")
        return jobs[0] if jobs else None

    def set_status(self, job_id: str, status: str, error: str | None = None) -> None:
        self._execute("UPDATE jobs SET status = ?, error = ? WHERE id = ?", (status, error, job_id))

    def fail_interrupted(self) -> None:
        self._execute(
            "UPDATE jobs SET status = 'failed', error = ? WHERE status = 'running'", (INTERRUPTED,)
        )


class Worker:
    def __init__(self, store: JobStore, pipeline: Pipeline, site_config: Path) -> None:
        self._store = store
        self._pipeline = pipeline
        self._site_config = site_config
        self._wake = threading.Event()
        self._stopping = False
        # A daemon thread, so a long job can't keep the platform from closing.
        self._thread = threading.Thread(target=self._loop, name="jobs", daemon=True)

    def start(self) -> None:
        self._store.fail_interrupted()
        self._thread.start()

    def stop(self) -> None:
        self._stopping = True
        self._wake.set()
        self._thread.join(timeout=1)

    def wake(self) -> None:
        """Tell the worker that a job was added."""
        self._wake.set()

    def _loop(self) -> None:
        while not self._stopping:
            self._wake.clear()
            try:
                job = self._store.next_queued()
                if job:
                    self._run(job)
                    continue
            except Exception:
                # For example a locked database. Keep the worker alive and try again.
                log.exception("The job worker hit an error")
                self._wake.wait(timeout=5)
                continue
            if not self._stopping:
                self._wake.wait()

    def _run(self, job: Job) -> None:
        self._store.set_status(job.id, "running")
        folder = self._store.folder(job.id)
        start = job.recording_start
        try:
            site = load_site_config(self._site_config)
            self._pipeline(
                PipelineInput(
                    video=folder / job.video_file,
                    site=site,
                    count_type=job.count_type,
                    recording_start=datetime.fromisoformat(start) if start else None,
                    output_dir=folder,
                )
            )
            # "Done" means there is a valid event log.
            read_event_log(folder).check_site(site)
        except Exception as error:
            log.exception("Job %s failed", job.id)
            self._store.set_status(job.id, "failed", str(error) or type(error).__name__)
        else:
            self._store.set_status(job.id, "done")
