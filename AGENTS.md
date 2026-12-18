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
  - **Event log:** one row per vehicle, with id, time, category, from and to. Save the log, not only the totals.
  - **Site config:** one file per site, with lines, zones, leg names and the class map. These values never go in code.
- If a contract must change, update the docs and every part that uses it in the same PR.
- **Pretrained models first.** Fine-tune only where measured errors show it is needed.
- **Measure accuracy against a hand count,** per movement and per category, not only with mAP.

## Excel report

- **Always fill a copy of `Raport_zilnic.xlsx`. Never rebuild it** and never edit the original. Rows 4–5 hold pictograms stored as in-cell pictures.
- **Do not save the template with openpyxl.** Tested with 3.1.5 on Dec 12, 2026: load and save removed all 22 images, even on a copy. Reading with openpyxl is fine.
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

## Agent orchestration

madabotos's orchestrator runs worker agents in herdr workspaces. Workers get a written brief and answer with a written report, so work survives restarts and usage limits.

```text
.agents/HANDOFF.md          Orchestrator state: workers, what is done, what is next. Timestamped updates.
.agents/briefs/_common.md   Rules every worker shares: branch, owned files, checks, report format.
.agents/briefs/<name>.md    One brief per worker: mission, files it may write, checks to run, report path, when it is done.
.agents/<name>.md           The worker's report.
.agents/research/           Research notes. Research workers write only here.
```

`.agents/` is gitignored. Anything worth keeping moves into `docs/` or `research/` through a PR.

**Orchestrator**

- Write the brief before starting a worker.
- Never give two workers the same file. A change to the event log or site-config schema goes to one worker only.
- Review every report before marking a task done, and record it in `HANDOFF.md`.
- When the user changes a decision, append a dated `## Change` section to the affected brief and tell the worker.
- Record the user's standing instructions in `HANDOFF.md` (for example "no commits until I say so").

**Workers**

- Read your brief and `_common.md` first, then the docs they name.
- **Write only in the files and folders your brief names.** Reading elsewhere is fine. If another file must change, put it in your report and stop on that point.
- Several workers can share one working tree. Never run `git stash`, `checkout`, `restore`, `reset` or `clean`, never switch branches, and never format or lint-fix the whole repo. Run `ruff` only on your own files.
- No commits, push, PRs or issue posts unless your brief says so.
- Every change gets a test that fails without it. Never skip or weaken a test to get green.
- One heavy job at a time (video processing, training).
- No downloads bigger than 50 MB without asking, and nothing downloaded goes into the repo.
- When done, write the report: what changed (`file:line`), how you verified it (exact commands and results), what still needs a live check, and issues for other owners. Then reply with a 5-line summary and stop.

**Research workers** write only under `.agents/research/` or `research/`. For every tool, dataset or product, record the URL, the licence (read from the source, not a search snippet), the price, what it counts, and any accuracy figure marked as claimed. Mark estimates as estimates.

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
```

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
