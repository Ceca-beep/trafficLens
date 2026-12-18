"""The web app. How to run it: platform/README.md."""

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

from .jobs import Job, JobStore, Worker
from .mock_pipeline import MockPipeline
from .pipeline import Pipeline
from .settings import Settings
from .uploads import (
    VIDEO_TYPES,
    UploadError,
    check_video,
    display_name,
    parse_recording_start,
    save_video,
)

HERE = Path(__file__).parent
COUNT_TYPES = {"movement": "Step 2: turning movements", "line": "Step 1: peak hour"}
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
        return templates.TemplateResponse(request, "job.html", {"job": find_job(job_id)})

    @app.get("/jobs/{job_id}/status")
    def job_status(job_id: str) -> dict[str, str]:
        return {"status": find_job(job_id).status}

    return app
