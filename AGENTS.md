# AGENTS.md

Instructions for every coding agent and contributor in this repository. `CLAUDE.md` points here, so add shared rules to this file only.

## Project

TrafficLens counts vehicles from video by category and direction for a Romanian traffic engineer, replacing manual counts.

- **Step 1, peak hour:** a 24-hour count at a fixed point, per hour, category and direction, written to `Raport_zilnic.xlsx` (one sheet per direction). The peak hour is the hourly row with the highest total for both directions combined.
- **Step 2, turning movements:** counts per category at a T-intersection with legs Timișoara (west), Cenad (east) and Arad (south). The six movements are Cenad → Timișoara, Cenad → Arad, Timișoara → Cenad, Timișoara → Arad, Arad → Timișoara and Arad → Cenad.

## Source of truth

If sources conflict, the one higher in this list wins:

1. [`docs/requirements.md`](docs/requirements.md): what the engineer asked for
2. [`docs/technical-plan.md`](docs/technical-plan.md): ground truth, architecture, tools, datasets
3. [`docs/roadmap.md`](docs/roadmap.md): milestones, roles, open decisions

**Do not invent requirements.** If something is not in these files, say so and ask.

## Fixed design decisions

Do not change these without agreement from both teammates.

- **One pipeline for both steps:** detector → tracker → counting rule → event log → aggregation → Excel report. The review video is also made from the event log. Only the counting rule differs: a line for step 1, entry/exit zones for step 2.
- **Two contracts** connect the platform, the pipeline and the reports:
  - **Event log:** one row per vehicle, with id, time and category, plus from and to (step 2) or direction (step 1). Save the log, not only the totals. Format: [`docs/event-log.md`](docs/event-log.md).
  - **Site config:** one file per camera view, with lines, zones, leg names, optional movements and the class map. These values never go in code. Format: [`docs/site-config.md`](docs/site-config.md).
- If a contract must change, update the docs and every part that uses it in the same PR.
- **Pretrained models first.** Fine-tune only where measured errors show it is needed.
- **Measure accuracy against a hand count,** per movement and per category, not only with mAP.

## Excel report

- **Always fill a copy of `Raport_zilnic.xlsx`. Never rebuild it** and never edit the original. Rows 4–5 hold pictograms stored as in-cell pictures.
- **Do not save the template with openpyxl.** Tested with 3.1.5 on Dec 12, 2026: load and save removed all 22 images, even on a copy. Reading with openpyxl is fine.
- The export edits only the cell values in the sheet XML, with lxml: `platform/trafficlens_web/excel_export.py`. Checked in Excel for the web on Dec 18, 2026: no repair message, pictograms on both sheets.
- Every export needs a test that the pictograms are still in the output file.
- Keep the SUM formulas (column O and row 30) and the Romanian category names exactly as in the template.
- The sample numbers in the template are not ground truth. Their videos no longer exist.

## File ownership

| Path | Owner |
| --- | --- |
| `platform/` | Ceca-beep |
| `research/` and agent orchestration | madabotos |
| `pipeline/` | shared |
| `configs/`, `docs/`, `.github/`, root files | shared |

Rules for orchestrated agents:

- **Write only in your assigned folders.** Reading elsewhere is fine.
- **Briefs in:** each worker starts from a written brief file that names its task and the folders it may write to.
- **Reports out:** each worker reports back in a file, not only in chat.
- If the task needs a change outside your folders, put it in the report instead of making it.

Where brief and report files live is not decided yet. Until it is, the brief must name the report path.

## Data, privacy and security

- **This repository is public.** Never commit secrets, `.env` files, credentials or private storage links.
- Never commit videos, model weights, `data/` or `runs/`. See [`docs/data.md`](docs/data.md).
- **GDPR: no unblurred frames in the repo,** including issues, PRs and test fixtures.
- Check licenses before use. Ultralytics is AGPL-3.0, and several datasets are non-commercial.

## Honest results

- Label mock data as mock. It must never look like a real result.
- Do not invent accuracy figures, data or capabilities. Mark estimates.
- Be clear about limits, especially for rare classes and for categories defined by axles, mass or seats.

## Commands

Python 3.12 and pip 25.1 or newer:

```bash
pip install --group dev
ruff check .
pytest
uvicorn trafficlens_web.app:create_app --factory --app-dir platform
```

The last one runs the platform at <http://127.0.0.1:8000>. See [`platform/README.md`](platform/README.md).

## Git workflow

[`CONTRIBUTING.md`](CONTRIBUTING.md) has the full rules.

- One branch per issue, from the latest `main`. PRs go only into `main`. Never push to `main` directly.
- The other teammate reviews. No self-approval.
- Agents commit, push or open PRs only when asked.
- Stay in scope of the issue. List other problems in your final message instead of fixing them.
- Code changes come with tests. CI tests must not need network access, credentials or real footage.

## Before finishing work

1. Run `ruff check .` and `pytest`, and report the actual results.
2. Update the docs or this file if behaviour, commands or decisions changed.
3. Report what you verified, what you could not verify and any remaining risk.
