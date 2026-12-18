# platform/

The web platform: upload a video, see the job status, view the counts and export them. It starts with mock data (M2) and switches to the real pipeline in M7.

**Owner:** Ceca-beep

The platform reads only the event log and the site config. It does not depend on pipeline internals.

`trafficlens_contracts/` holds both formats as code, without web code, so the pipeline can import it. Documented in [docs/event-log.md](../docs/event-log.md) and [docs/site-config.md](../docs/site-config.md). pytest finds it through `pyproject.toml`. To use it elsewhere, put `platform/` on `PYTHONPATH`.

**Never add an `__init__.py` directly in `platform/`.** It would replace Python's own `platform` module and break other packages.
