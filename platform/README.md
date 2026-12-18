# platform/

The web platform: upload a video, see the job status, view the counts and export them. It starts with mock data (M2) and switches to the real pipeline in M7.

**Owner:** Ceca-beep

The platform reads only the event log and the site config. It does not depend on pipeline internals.

## Run it

From the repo root:

```bash
pip install --group platform
uvicorn trafficlens_web.app:create_app --factory --app-dir platform
```

Open <http://127.0.0.1:8000>. The platform has no login, so keep it on this address. Run it as a single process, without `--workers`.

| Environment variable | Default | Meaning |
| --- | --- | --- |
| `TRAFFICLENS_DATA_DIR` | `data/` in the repo | Where videos, event logs and the job list are stored |
| `TRAFFICLENS_MAX_UPLOAD_MB` | `2048` | Largest video accepted |

In PowerShell: `$env:TRAFFICLENS_MAX_UPLOAD_MB = "4096"`, then start it.

## How it works

1. An upload is checked: MP4, MOV, AVI or MKV, by name and by the first bytes of the file, and the size limit. The video is stored as `data/jobs/<job id>/video.<type>`. The original name is only shown, never used as a path.
2. One background worker runs the jobs in order: `queued`, `running`, then `done` or `failed`. After a restart, queued jobs run, and a job that was running is marked failed.
3. The pipeline writes the event log into the job's folder. A job is `done` only if that log is valid.
4. The job page shows the results, calculated from the event log on every visit by `results.py`. No count is stored.

**Step 2** shows the six movements by category with totals. U-turns and incomplete tracks have their own rows below them, so no vehicle is left out.

**Step 1** shows the peak hour, the hourly totals, and each direction by category, with the 24 rows of the template (06–07 to 05–06). The peak hour is the row with the highest total for both directions combined. If several rows tie, all are shown.

If a log uses a group such as `truck`, the group gets its own column. Its count is not split between the template's categories.

The pipeline is a function, described in `trafficlens_web/pipeline.py`. For now it is `mock_pipeline.py`, which **never looks at the video** and writes made-up events marked as sample data. Step 1 always gets 24 made-up hours, whatever the length of the video.

Videos stay in `data/` until you delete them. While uploading, a video also takes the same space again in the system's temp folder.

## Contracts

`trafficlens_contracts/` holds both formats as code, without web code, so the pipeline can import it. Documented in [docs/event-log.md](../docs/event-log.md) and [docs/site-config.md](../docs/site-config.md). pytest finds it through `pyproject.toml`. To use it elsewhere, put `platform/` on `PYTHONPATH`.

**Never add an `__init__.py` directly in `platform/`.** It would replace Python's own `platform` module and break other packages.
