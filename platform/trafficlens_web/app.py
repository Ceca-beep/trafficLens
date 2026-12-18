"""The web app. How to run it: platform/README.md."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from trafficlens_contracts.event_log import EventLog, read_event_log
from trafficlens_contracts.site_config import SiteConfig, load_site_config

from .csv_export import hourly_csv, movements_csv
from .excel_export import export_problem, fill_template
from .jobs import Job, JobStore, Worker
from .mock_pipeline import MockPipeline
from .pipeline import Pipeline
from .results import (
    HourlyResults,
    MovementResults,
    hourly_results,
    movement_results,
    review_count,
)
from .settings import Settings
from .uploads import (
    VIDEO_TYPES,
    UploadError,
    check_video,
    display_name,
    parse_recording_start,
    save_video,
)

logger = logging.getLogger(__name__)

HERE = Path(__file__).parent
COUNT_TYPES = {"movement": "Step 2: turning movements", "line": "Step 1: peak hour"}
XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
FORM_OVERHEAD = 64 * 1024  # room for the other form fields around the video


def create_app(settings: Settings | None = None, pipeline: Pipeline | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    store = JobStore(settings.data_dir)
    worker = Worker(store, pipeline or MockPipeline(), settings.site_config)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        worker.start()
        yield
        worker.stop()

    # The automatic API docs load scripts from the internet, so they are off.
    app = FastAPI(title="TrafficLens", lifespan=lifespan, openapi_url=None)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    templates = Jinja2Templates(directory=HERE / "templates")
    templates.env.globals["count_types"] = COUNT_TYPES
    too_large = f"The video is larger than the limit of {settings.max_upload_mb} MB."

    def home_page(request: Request, error: UploadError | None = None) -> Response:
        context = {
            "jobs": store.newest_first(),
            "error": error,
            "video_types": ",".join(VIDEO_TYPES),
            "max_mb": settings.max_upload_mb,
            "max_bytes": settings.max_upload_bytes,
            "too_large": too_large,
        }
        status = error.status_code if error else 200
        return templates.TemplateResponse(request, "home.html", context, status_code=status)

    def find_job(job_id: str) -> Job:
        job = store.get(job_id)
        if job is None:
            raise HTTPException(404, "This job does not exist.")
        return job

    def load_results(job: Job) -> tuple[EventLog, SiteConfig, MovementResults | HourlyResults]:
        """Calculate the results from the event log on every visit. Nothing is stored."""
        log = read_event_log(store.folder(job.id))
        site = load_site_config(settings.site_config)
        log.check_site(site)
        if log.run.count_type == "movement":
            return log, site, movement_results(log, site)
        return log, site, hourly_results(log)

    def results_context(job: Job) -> dict:
        try:
            log, site, results = load_results(job)
        except (OSError, ValueError) as error:
            logger.exception("Can't show the results of job %s", job.id)
            return {"results_error": str(error)}
        context = {"log": log, "review": review_count(log)}
        if isinstance(results, MovementResults):
            return context | {"movements": results}
        [line] = [line for line in site.lines if line.id == log.run.line_id]
        return context | {
            "hourly": results,
            "headings": {d: f"Direction {d} (Sensul {d}), {line.directions[d]}" for d in (1, 2)},
            "excel_problem": export_problem(results, settings.template, settings.group_columns),
        }

    def job_response(request: Request, job: Job, export_error: str | None = None) -> Response:
        context = {"job": job, "export_error": export_error}
        if job.status == "done":
            context |= results_context(job)
        status = 409 if export_error else 200
        return templates.TemplateResponse(request, "job.html", context, status_code=status)

    def finished_job(job_id: str) -> Job:
        job = find_job(job_id)
        if job.status != "done":
            raise HTTPException(409, "This job has no results.")
        return job

    def add_job(video: object, count_type: object, recording_start: object) -> str:
        if not isinstance(video, UploadFile) or not video.filename:
            raise UploadError("Choose a video file.")
        if count_type not in COUNT_TYPES:
            raise UploadError("Choose what to count.")
        if video.size is None or video.size > settings.max_upload_bytes:
            raise UploadError(too_large, 413)
        start = parse_recording_start(str(recording_start or ""), count_type)
        suffix = check_video(video.filename, video.file)
        job_id = uuid4().hex
        video_file = save_video(video.file, store.folder(job_id), suffix)
        store.add(job_id, display_name(video.filename), video_file, count_type, start)
        worker.wake()
        return job_id

    @app.get("/", response_class=HTMLResponse)
    def home(request: Request) -> Response:
        return home_page(request)

    @app.post("/jobs")
    async def upload(request: Request) -> Response:
        try:
            # Checked before the body is read, so an oversized upload never reaches the disk.
            length = request.headers.get("content-length")
            if length is None:
                raise UploadError("The upload has no size.", 411)
            if int(length) > settings.max_upload_bytes + FORM_OVERHEAD:
                raise UploadError(too_large, 413)
            async with request.form(max_files=1, max_fields=5) as form:
                job_id = await run_in_threadpool(
                    add_job, form.get("video"), form.get("count_type"), form.get("recording_start")
                )
        except UploadError as error:
            return await run_in_threadpool(home_page, request, error)
        return RedirectResponse(f"/jobs/{job_id}", status_code=303)

    @app.get("/jobs/{job_id}", response_class=HTMLResponse)
    def job_page(request: Request, job_id: str) -> Response:
        return job_response(request, find_job(job_id))

    @app.get("/jobs/{job_id}/status")
    def job_status(job_id: str) -> dict[str, str]:
        return {"status": find_job(job_id).status}

    @app.get("/jobs/{job_id}/export.csv")
    def export_csv(request: Request, job_id: str) -> Response:
        job = finished_job(job_id)
        try:
            log, _, results = load_results(job)
        except (OSError, ValueError) as error:
            return job_response(request, job, str(error))
        if isinstance(results, MovementResults):
            data, name = movements_csv(results, log.run.is_sample), "movements"
        else:
            data, name = hourly_csv(results, log.run.is_sample), "hourly-counts"
        return _download(data, log, name, "csv", "text/csv; charset=utf-8")

    @app.get("/jobs/{job_id}/export.xlsx")
    def export_excel(request: Request, job_id: str) -> Response:
        job = finished_job(job_id)
        if job.count_type != "line":
            raise HTTPException(404, "The Excel export is only for step 1.")
        try:
            log, _, results = load_results(job)
            data = fill_template(
                settings.template, results, settings.group_columns, log.run.is_sample
            )
        except (OSError, ValueError) as error:
            logger.exception("Can't export job %s to Excel", job.id)
            return job_response(request, job, str(error))
        return _download(data, log, "Raport_zilnic", "xlsx", XLSX_TYPE)

    return app


def _download(data: bytes, log: EventLog, name: str, extension: str, media_type: str) -> Response:
    parts = ["SAMPLE"] if log.run.is_sample else []
    parts.append(name)
    if log.run.recording_start:
        parts.append(log.run.recording_start.date().isoformat())
    disposition = f'attachment; filename="{"-".join(parts)}.{extension}"'
    return Response(data, media_type=media_type, headers={"Content-Disposition": disposition})
