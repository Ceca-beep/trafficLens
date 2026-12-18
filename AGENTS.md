# AGENTS.md

Instructions for every coding agent and contributor working in this repository. `CLAUDE.md` imports this file, and Codex reads it directly, so add shared rules here only.

## Project

TrafficLens counts vehicles from video by category and direction for a Romanian traffic engineer, replacing his manual counts. It covers the two steps of his intersection studies:

1. **Peak hour.** Count every vehicle crossing a fixed line over 24 hours, per clock hour, per category and per direction. Fill in a copy of `Raport_zilnic.xlsx` (sheet `Sensul 1 de circulatie` or `Sensul 2 de circulatie`, 24 rows from 06–07 to 05–06) and report the hour with the highest total for both directions combined.
2. **Turning movements.** At the T-intersection in the drone videos, count vehicles per category for the six movements, as totals for the whole clip: Cenad → Timișoara, Cenad → Arad, Timișoara → Cenad, Timișoara → Arad, Arad → Timișoara, Arad → Cenad. Legs: Timișoara (west), Cenad (east), Arad (south).

- **Team:** Ceca (repo, milestones, issues, the platform), Mada (agent orchestration, research). The pipeline is shared.
- **Now:** prove the pipeline on the two drone videos. Processing hourly camera files, locally or in the cloud, comes only after that.

## Read first

| Need | Source |
|---|---|
| What the engineer asked for (authoritative if sources conflict) | `docs/Requirements.md` |
| Ground-truth method, pipeline, tools, datasets | `docs/Technical_Plan.md` |
| Team roles, milestones M0–M9, open decisions | `docs/Roadmap.md` |
| The two videos: resolution, fps, length, open questions | `docs/videos.md` |
| Output template and the 12 categories | `Raport_zilnic.xlsx` (see "Data and privacy" for where it lives) |
| T-intersection layout and lane markings | `docs/intersection.png` |

If something is not in these files, say so and ask. Do not invent requirements, thresholds, accuracy figures or engineer decisions.

## Current state

- The repo holds only `README.md`, `AGENTS.md` and `CLAUDE.md`. Milestone M0 (structure, labels, milestones, issues, CI) is in progress.
- Nothing is built yet. Update this section whenever a milestone lands.

## Planned layout

```text
platform/     Upload a video -> job status -> results -> export (Ceca). Mock pipeline first.
pipeline/     Detector -> tracker -> counting rule -> event log -> aggregation -> reports
research/     Notes, comparisons, dataset and tool findings (Mada)
configs/      One site config per location (lines, zones, leg names, class map)
docs/         Requirements, plan, roadmap, schemas, decisions
tests/        Pytest suite, with small synthetic fixtures only
data/         Videos, frames, model weights, real outputs. Gitignored, never committed.
.agents/      Orchestrator briefs, worker reports, handoff. Gitignored.
```

Setup commands, the platform stack and the CI commands are not chosen yet. Add them here when M0 and M2 decide them, and verify each command before writing it down.

## Pipeline and contracts

One pipeline serves both steps. Only the counting rule changes: a line across the road for step 1, an entry zone and an exit zone per leg for step 2.

```text
video -> detector -> tracker -> counting rule -> event log -> aggregation -> Excel report + review video
```

Two contracts connect the platform, the pipeline and the reports. Changing either one needs both teammates' review, and the schema doc, the producer, the consumers and their tests change in the same PR.

1. **Event log:** one row per counted vehicle: `id`, `time`, `category`, `from`, `to`. Every total and every report is regenerated from it, never stored on its own. The log is what gets compared with the hand count, vehicle by vehicle.
2. **Site config:** counting lines, entry/exit zones, leg names and the class map (detector class -> template category). A new site needs a new config file, not new code. Never hard-code coordinates, leg names or class mappings in Python.

The platform must work against the mock pipeline and the real one without changes. The mock writes the same event log format and labels its output as sample data.

## Counting and category rules

These rules are mandatory.

1. **Category names stay exactly as in the template**, in Romanian, with their diacritics (for example `Autoturisme`, `Biciclete şi motociclete`, `Vehicule cu tractiune animala`). Map them to columns C–N by the template, not by a list typed in code.
2. **Count each vehicle once.** Step 1: when its track crosses the line; the crossing direction picks the sheet. Step 2: from its entry zone to its exit zone. A track that never reaches an exit zone is reported as incomplete, never guessed.
3. **Assign hours by the recording's timestamp**, not by processing time. Midnight is written as `24`, and hours are stored as text, as in the template.
4. **Be honest about what a camera can't see.** Several categories depend on axle count, authorized mass (MTMA) or seat count. Document every mapping rule in the site config or `docs/`, and send uncertain or rare cases (tractors, animal-drawn vehicles, trailers) to a "flag for manual review" list instead of forcing a class.
5. **Accuracy is measured against a hand count**, per movement and per category. mAP alone is not evidence that counting works. Never report an accuracy figure that was not measured, and say which video and which hand count it came from.
6. **The template's sample numbers are not ground truth.** No video exists for them. Use them only as the output format and a rough class-mix check.
7. **Sample data must be labelled.** Mock or illustrative numbers must never look like real results in the platform, in reports or in screenshots.
8. **Fail loudly.** No silent fallbacks, default categories or filled-in gaps. A frame, track or file that can't be processed is reported.

## Excel report rules

- Always write into a **copy** of `Raport_zilnic.xlsx`. Never rebuild the sheet, and never save over the original.
- Rows 4–5 hold in-cell pictograms. openpyxl reads them as `#VALUE!` and can drop them on save. Before relying on any writer, check that the saved copy still opens with the pictograms in Excel, and add a test that the copy keeps the template's cells outside the data range unchanged.
- Write only counts into the data cells. The template's `SUM` formulas (column O, row 30) compute the totals.
- How step 2's six movements map onto this layout is an open question for the engineer. Don't decide it in code.

## Models, tools and licences

- Start with pretrained models: Ultralytics YOLO26 (YOLO11 as fallback) with BoT-SORT or ByteTrack, and Roboflow Supervision for lines, zones and overlays. Fine-tune only where measured errors show it is needed.
- **Ultralytics is AGPL-3.0.** Fine for the student prototype. Whether the engineer's company will use the system commercially is still open, so don't add code that would make switching detectors hard: keep the detector behind one small interface.
- VisDrone, inD and several other datasets are non-commercial or research-only. Read the licence on the source itself, not in a search snippet, and record it in `research/` before using a dataset.
- For any training or evaluation, hold out whole videos or recording days. Never split frames of one video randomly between train and test.
- Check a library's licence before adding it. Prefer MIT, Apache-2.0 or BSD.

## Data and privacy

- Footage shows licence plates and people, so **GDPR applies**.
- **This repository is public.** Never commit videos, frames, crops, screenshots of real footage, model outputs on real footage, or files the engineer sent (template, recordings, his reports). They live in the shared Drive folder and in `data/`, which is gitignored.
- `Raport_zilnic.xlsx` stays in `data/` until the engineer agrees to it being public. Tests use a synthetic copy with the same layout.
- Never upload footage or frames to external websites or services, including online demos, labelling tools and AI chat tools, without the engineer's agreement.
- Images in docs, PRs and issues must be synthetic or blurred.

## Git workflow

- Work from a GitHub issue, on one branch per issue from the latest `main`: `feature/12-event-log-schema`, `fix/31-hour-boundary`, `docs/8-filming-spec`.
- **Never push directly to `main`.** Changes reach `main` only through a reviewed PR.
- One person writes, the other reviews. No self-approval. Ceca and Mada review each other.
- PRs must pass CI. CI tests must not need network access, real footage or credentials.
- PRs include the issue reference, the tests run, and synthetic screenshots for UI changes.
- Keep PRs reviewable within a day. Rebase on the latest `main` before merging.
- Agents commit, push or open PRs only when asked.
- Stay in scope of the issue. List other problems in your final message instead of fixing them.
- Every change comes with tests.
- If one checkout is shared between Windows and WSL, run `git config core.autocrlf true` in it or keep a separate clone inside WSL. Do not commit line-ending-only changes.

## Agent orchestration

Mada's orchestrator runs worker agents in herdr workspaces. Workers get a written brief and answer with a written report, so work survives restarts and usage limits.

```text
.agents/HANDOFF.md          Orchestrator state: workers, panes, what is done, what is next. Timestamped updates.
.agents/briefs/<name>.md    One brief per worker: mission, files it owns, checks to run, report path, when it is done.
.agents/briefs/_common.md   Rules every worker shares (branch, owned files, checks, report format).
.agents/<name>.md           The worker's report.
.agents/research/           Research notes. Research workers write only here.
```

`.agents/` is gitignored. Anything worth keeping moves into `docs/` or `research/` through a PR.

**Orchestrator rules**

- Write a brief before starting a worker. Name the files it owns, the exact checks, the report path, and when it is done.
- Never give two workers the same file. Changes to the event log or site-config schema go to one worker only.
- Review every report before marking a task done, and record the decision in `HANDOFF.md`.
- When the user changes a decision, append a dated `## Change` section to the affected brief and tell the worker.
- Record the user's standing instructions in `HANDOFF.md` (for example "no commits until I say so").

**Worker rules**

- Read your brief and `_common.md` first, then the docs they name.
- Edit **only** the files your brief owns. If another file must change, write it in your report and stop on that point.
- Several workers can share one working tree. Never run `git stash`, `checkout`, `restore`, `reset` or `clean`, never switch branches, and never format or lint-fix the whole repo. Run formatters only on your own files.
- No commits, no push, no PRs, no issue or board posts unless your brief says so.
- Every change gets a test that fails without it. Never skip or weaken a test to get green. When a test checks behaviour that the brief removes, rewrite it to check the new behaviour.
- One heavy job at a time (video processing, training). Cap memory on shared machines, for example `nice -n 15 systemd-run --user --scope -q -p MemoryMax=4G <cmd>`.
- No downloads bigger than 50 MB without asking. Nothing downloaded goes into the repo.
- When done, write the report: what changed (`file:line`), how you verified it (exact commands and their results), what still needs a live check, and issues for other owners. Then reply with a 5-line summary and stop.

**Research workers** write only under `.agents/research/` or `research/`. For every tool, dataset or product: URL, licence (read from the source), price if any, what it counts, and claimed accuracy marked as claimed. Estimates are marked as estimates. Update the notes as you go, at least every 30 minutes.

## Security

- Secrets live only in `.env`, never in code, tests, commits or logs. `.env.example` lists every variable name with safe example values.
- Never commit server IPs, internal URLs, storage bucket names or access keys.
- Validate uploads in the platform: allowed video types, size limit, no user-supplied file paths.
- Return safe API errors. Log internal details server-side only.
- Don't run agents in approval-bypass modes on shared machines.

## Before finishing work

1. Run the tests and checks for the parts you changed, and report the actual results.
2. For counting changes, run the pipeline on a video, compare with the hand count per movement and category, and report both numbers.
3. For Excel changes, open the saved copy and check the pictograms and formulas.
4. For platform changes, run the app and check the affected states with mock data.
5. Update `docs/` or this file if behaviour, commands, contracts or decisions changed.
6. Report what you verified, what you could not verify and any remaining risk.
