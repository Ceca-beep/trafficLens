# Traffic Counting — Claude Project Setup and Roadmap

Dec 12, 2026 · @ceca

## Setup

The Claude project is for research, planning and discussion. Implementation happens in Claude Code, inside herdr workspaces, using its own `CLAUDE.md` in the repo. Both read from the same source documents, so they don't drift apart.

**Team**

- **Ceca:** GitHub setup (repo, milestones, issues) and the simple platform with mock data (upload a video → get counts → export).
- **Mada:** the agent orchestration (an orchestrator that hands written briefs to worker agents, which report back in files) and the research: existing tools like ours, and strategies for the research plugin.

**Files to add to the Claude project**

| File | What it gives Claude |
| --- | --- |
| Intersection Traffic Counting — Requirements from Engineer (export as PDF or Markdown) | What the engineer asked for: the two steps, the six movements, open questions |
| Traffic Counting Project — Technical Plan (export) | Ground-truth method, pipeline, tools, public datasets |
| This doc (export) | Roadmap and open decisions |
| `Raport_zilnic.xlsx` | The output template and the 12 categories |
| Intersection image | Leg names and lane layout |
| A short note on the two videos | Resolution, frame rate, length, and whether they were filmed at the same time |

Re-export a doc to the project whenever it changes, so Claude doesn't plan from an old version. Videos stay out of the project and out of git. Keep them in shared storage (see Decisions to make).

## Project instructions

Paste this block into the Claude project's instructions field.

```markdown
# Traffic counting from video — research and planning project

## What this project is
Ceca and Mada (CS students, Timisoara) are building a system for a Romanian traffic engineer that counts vehicles from video, replacing his manual counts. This Claude project is for research, planning, design discussion and reviewing results. Implementation happens separately in Claude Code (run in herdr workspaces) - do not write full implementations here unless asked; small snippets to explain an idea are fine.

## Source of truth (project files)
- Requirements from Engineer: what he asked for. Takes priority over everything else.
- Technical Plan: ground-truth method, pipeline, tools, datasets.
- Setup and Roadmap: team roles, milestones, open decisions.
- Raport_zilnic.xlsx: output template, 12 vehicle categories. Rows 4-5 hold in-cell pictograms (openpyxl reads #VALUE!); always fill a copy, never rebuild it.
- Intersection image: T-intersection, legs Timisoara (west), Cenad (east), Arad (south).
If something is not in these files, say so and ask; do not invent requirements.

## The two steps
1. Peak hour: 24-hour count at a fixed point, per hour, per category, per direction -> Raport_zilnic.xlsx (one sheet per direction) -> busiest hour.
2. Turning movements at the T-intersection, per category, for 6 movements: Cenad->Timisoara, Cenad->Arad, Timisoara->Cenad, Timisoara->Arad, Arad->Timisoara, Arad->Cenad.
Available data: two short drone videos of the intersection (nadir and oblique). The sample numbers in the template have no matching video, so they are not ground truth.

## Team
- Ceca: GitHub repo, milestones and issues; simple platform with mock data (upload video -> counts -> export).
- Mada: agent orchestration (orchestrator + worker agents with written briefs and file reports); research on existing tools and the research plugin.
When helping one of them, keep the other's work and interfaces in mind.

## Fixed design decisions
- One pipeline: detector -> tracker -> counting rule (line for step 1, entry/exit zones for step 2) -> event log -> aggregation -> Excel + review video.
- The event log (one row per vehicle: id, time, category, from, to) and the per-site config (lines, zones, leg names, class map) are the contracts between the platform, the pipeline and the reports.
- Start with pretrained models (Ultralytics YOLO26 or YOLO11 + BoT-SORT/ByteTrack, Roboflow Supervision); fine-tune only where measured errors show it's needed.
- Accuracy is measured against a hand count, per movement and per category, not only with mAP.

## How to answer
- Research current tools, versions, prices and licenses before recommending them; cite sources and mark estimates.
- Be honest about limits, especially for categories defined by axles, mass or seats, and for rare classes.
- Flag licensing (Ultralytics is AGPL-3.0; several datasets are non-commercial) and privacy (footage shows plates and people; GDPR applies).
- When a decision is made, say which doc should be updated, so the project files stay current.
- Explain in English; keep Romanian category names exactly as in the template.
```

## Roadmap

The roadmap has 10 milestones in three phases. Milestones 0–2 run in parallel; the pipeline milestones follow; data and compute come once the pipeline works. Items marked *(added)* are suggestions beyond the original plan.

### Phase 1: foundations (in parallel)

1. **M0 — Setup and ways of working** (Ceca)
   - Repo structure: `platform/`, `pipeline/`, `research/`, `configs/`, `docs/`
   - Branch and PR rules, issue templates, labels (step-1, step-2, platform, research, data)
   - `.gitignore` for videos and model weights; a convention for where data lives *(added)*
   - `CLAUDE.md` for Claude Code, plus the agent rules (file ownership, briefs, reports) shared with Mada's orchestration *(added)*
   - Basic CI: lint + tests on every PR *(added)*
2. **M1 — Research** (Mada)
   - Existing tools: commercial traffic-video analytics products and open-source counting projects. What they count, how accurate they claim to be, pricing.
   - Strategies for the research plugin and agent orchestration
   - Public datasets and their licenses (VisDrone, inD, MIO-TCD, Kaggle sets)
   - Camera angle: nadir vs oblique, from the literature *(added)*
3. **M2 — Platform with mock data** (Ceca)
   - Upload a video and show the job status (processing runs in the background, because real videos take minutes)
   - Results page: six-movement × category table, and hourly counts per direction
   - Export: CSV and Excel in the `Raport_zilnic` layout
   - Fix the event-log schema and site-config schema first, so the mock pipeline can be swapped for the real one without changing the platform *(added)*

### Phase 2: the pipeline

4. **M3 — Ground truth and evaluation** *(added: before detection)*
   - Hand-count one video into the ground-truth sheet
   - A scoring script: count error per movement and category, for any pipeline run
   - Without this, there's no way to tell whether a change in M4–M6 made things better or worse.
5. **M4 — Vehicle detection and tracking**
   - Pretrained YOLO + tracker on both videos
   - Review video with boxes and track IDs
   - Measure missed and duplicated vehicles; compare nadir vs oblique
6. **M5 — Vehicle classification (car, truck, bicycle, …)**
   - Map the 12 template categories to what the detector can see
   - Fine-tune where needed (VisDrone; a few hundred labelled frames from the engineer's footage)
   - A "flag for manual review" path for rare classes (tractors, animal-drawn vehicles, trailers)
7. **M6 — Movement and direction counting**
   - Step 2: entry/exit zones → left / right / straight per approach
   - Step 1: counting line → direction, time intervals, peak hour
   - Zones and lines come from the site config, not code
8. **M7 — Excel report and platform integration** *(added)*
   - Fill a copy of `Raport_zilnic.xlsx` from the event log, keeping the pictograms
   - Replace the platform's mock data with the real pipeline

### Phase 3: data and scale

9. **M8 — Data**
   - Find and test public data (image datasets and Kaggle sets) for fine-tuning
   - A filming spec for the engineer: angle, height, duration, resolution and frame rate, time of day *(send early: footage takes time to collect)*
   - Find out whether he can get footage from existing traffic cameras, and under what terms
10. **M9 — Compute and deployment**
    - Benchmark processing speed on one clip (laptop CPU vs free GPU) before paying for anything *(added)*
    - Choose hosting: platform server, video storage, GPU for processing
    - Processing of hourly camera files

## Decisions to make

Four decisions shape the later milestones. None of them blocks phase 1.

**Compute.** A regular VPS usually has no GPU, and detection on a CPU is slow for long videos. A split setup is cheaper than one big server:

- A small VPS for the platform (web app, job queue, database)
- Object storage (S3-compatible) for videos, instead of the VPS disk
- A GPU only while processing: free Colab or Kaggle at first, then a GPU rented by the hour, or a university GPU if UVT can offer one

The M9 benchmark decides how much GPU is really needed. For example, if one hour of video processes in a few minutes on a rented GPU, processing a 24-hour recording is cheap.

**Data sources.** Image datasets and Kaggle sets are fine for fine-tuning the detector, but they don't replace video. Counting and evaluation need real video from the target viewpoint, because a model tuned on one camera angle does worse on another. Ask the engineer early whether he can get footage from existing traffic cameras, from whom, and under what terms.

**Privacy.** Traffic and drone footage shows license plates and people, so GDPR applies. Keep raw videos in private storage, never in git or a public bucket, and don't publish frames without blurring.

**Licensing.** Ultralytics YOLO is AGPL-3.0, and several datasets (VisDrone, inD) are non-commercial only. That's fine for a student prototype. Ask the engineer early whether his company would use the system commercially. If so, settle the license (Ultralytics Enterprise, or a permissively licensed detector) before M5.
