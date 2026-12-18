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

**Settings** are environment variables, listed in [.env.example](../.env.example): the Excel template, the columns for category groups, the data folder and the upload limit. To use them, copy `.env.example` to `.env`, edit it, and add `--env-file .env` to the command.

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

## Exports

- **CSV**, for both steps: the same numbers as the page. It is separated by semicolons, because the engineer's Excel is set to Romanian, and encoded as UTF-8 with a byte-order mark. If another Excel puts everything in one column, open it with Data > From Text/CSV. The event log, `events.csv`, still uses commas.
- **Excel**, for step 1 only: a filled copy of `Raport_zilnic.xlsx`. Set its path in `TRAFFICLENS_TEMPLATE`. How step 2 fits the template is still open with the engineer.

openpyxl removes the template's pictograms when it saves, so `excel_export.py` changes only the counts and the stored SUM results, in the XML of the two sheets. A template with another layout is refused.

A log that uses a group such as `truck` is refused until `TRAFFICLENS_GROUP_COLUMNS` names a template column for it. The whole group count then goes into that column.

Sample data is marked in the file name, in cell A2 of both Excel sheets and in the CSV's last column.

## Contracts

`trafficlens_contracts/` holds both formats as code, without web code, so the pipeline can import it. Documented in [docs/event-log.md](../docs/event-log.md) and [docs/site-config.md](../docs/site-config.md). pytest finds it through `pyproject.toml`. To use it elsewhere, put `platform/` on `PYTHONPATH`.

**Never add an `__init__.py` directly in `platform/`.** It would replace Python's own `platform` module and break other packages.
