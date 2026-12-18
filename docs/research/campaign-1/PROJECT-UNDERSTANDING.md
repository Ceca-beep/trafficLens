# Project understanding (written 2026-12-18 by the research orchestrator)

Marks: **[repo]** = read in the repository; **[owner §1]** = from Madalina's campaign prompt of 2026-12-18.

## Where the project really lives
- The local checkout is on `dev` (3 commits: initial commit plus `AGENTS.md`/`CLAUDE.md` copied from Land Check).
  `origin/dev` is the same. **[repo]**
- The real TrafficLens setup is on `origin/main`, merged as PR #33 (`chore/m0-setup`, commit 4625370, by Ceca-beep):
  README, a TrafficLens `AGENTS.md`, `CONTRIBUTING.md`, `docs/requirements.md`, `docs/technical-plan.md`,
  `docs/roadmap.md`, `docs/data.md`, folder stubs (`platform/`, `pipeline/`, `research/`, `configs/`), CI (ruff +
  pytest) and 32 GitHub issues (M0-M9). **[repo]** So `dev` is stale; `main`'s `AGENTS.md` already replaces the Land
  Check one, and `CONTRIBUTING.md` says PRs go into `main`.
- No code exists yet beyond a placeholder test. No models, no zone/line definitions, no site config schema
  (`configs/README.md`: "The schema is not defined yet. That is part of M2."). **[repo]**

## What the project does (decided in the repo)
- Customer: a Romanian traffic engineer. Goal: replace his manual counts. **[repo: docs/requirements.md, 2026-12-06]**
- **Step 1, peak hour:** 24 h count from one fixed point seeing both directions; count each vehicle once at a
  virtual line; direction decides the sheet; per clock hour; fill a copy of `Raport_zilnic.xlsx`; report the peak
  hour. **[repo]**
- **Step 2, turning movements:** a T-intersection, legs Timișoara (W), Cenad (E), Arad (S); six movements
  (Cenad→Timișoara straight, Cenad→Arad left, Timișoara→Cenad straight, Timișoara→Arad right, Arad→Timișoara left,
  Arad→Cenad right); totals per whole clip, per category. **[repo]**
- **Classes:** the 12-category Romanian CNAIR census scheme from the template (bicycles+motorcycles; cars; minibuses
  ≤8+1 seats; light trucks/special vehicles ≤3.5 t; 2-axle trucks; 3-4-axle trucks; articulated/>4 axles;
  buses/coaches; tractors; trucks >3.5 t with trailers; cars/≤3.5 t with trailer; animal-drawn). Several boundaries
  depend on axles, mass or seats, which a camera can't see directly. Engineer has not yet confirmed this list for
  step 2. Sample sheet: cars ~81 %; columns G, K-N almost empty. **[repo]** Pedestrians are NOT in the template.
- **Fixed design decisions [repo: AGENTS.md on main]:** one pipeline detector → tracker → counting rule (line for
  step 1, entry/exit zones for step 2) → event log (id, time, category, from, to) → aggregation → Excel + review
  video; per-site YAML config (lines, zones, leg names, class map); pretrained models first, fine-tune only where
  measured errors demand it; accuracy measured against a hand count per movement and category, not only mAP.
- **Planned stack [repo: technical-plan.md]:** Ultralytics YOLO26 (YOLO11 fallback), BoT-SORT/ByteTrack built into
  Ultralytics, Roboflow Supervision for lines/zones, CVAT or Roboflow for labelling, pandas; Colab/Kaggle GPU. The
  plan itself flags Ultralytics as AGPL-3.0 and names RT-DETR (original repo) as a permissive alternative.
- **Excel:** openpyxl load+save destroyed all 22 in-cell pictograms (tested 3.1.5, 2026-12-12); export needs
  another way. **[repo]** (Out of this campaign's scope; noted.)
- **Datasets already listed [repo]:** VisDrone (research), inD (non-commercial, by application), DroneVehicle,
  MIO-TCD (research). Rare classes are expected to need rules or a "flag for manual review" path.

## What data exists
- In this checkout: **none**. No `data/` folder, no videos, no frames, no annotations, no count sheets, and no
  `Raport_zilnic.xlsx` in git. **[repo]**
- Described in docs: two short drone videos of the T-intersection, one nadir, one oblique (resolution, fps, length
  and whether filmed simultaneously are unknown); the Excel template with sample numbers whose videos no longer
  exist. No 24 h footage yet. Footage lives in the team's private storage. **[repo]**

## Disagreements between the repo and §1 (questions for the owner)
1. **Camera type.** §1 says "security-camera video of a road intersection"; the repo's step 2 data is **drone**
   footage (nadir + oblique), and step 1 is a fixed camera seeing a road. Which is the target: drone, fixed CCTV, or
   both?
2. **Class list.** §1 proposes car/van/truck/bus/motorcycle/bicycle/pedestrian; the repo fixes the 12 CNAIR
   categories (no pedestrians; bicycles and motorcycles merged; trucks split by axles; trailers, tractors,
   animal-drawn). Are pedestrians wanted?
3. **Scope of generalisation.** §1 wants many intersection types (4-way, roundabout, multi-lane, night, weather);
   the repo targets one T-intersection plus one fixed-camera road. Is generality a goal now or later?
4. **Output interval.** §1: table per time interval; repo step 2: totals per clip; step 1: per hour.
5. **Licence.** Repo leans on Ultralytics (AGPL). Will the engineer's company use it commercially?
6. **Branch.** Local `dev` is stale vs `main`; `main`'s CONTRIBUTING says branches come from `main`.
7. **Research location.** `main`'s README puts research in `research/` (owner madabotos); this campaign writes to
   `docs/research/campaign-1/` as instructed.

## Consequences for the scopes
- Don't re-research "use YOLO + ByteTrack + Supervision" as a choice: research its **alternatives and risks**
  (AGPL, permissive detectors, tracker count error, zone-rule failures).
- Weight drone/aerial (nadir and oblique) as heavily as fixed CCTV.
- The class problem is the 12 CNAIR categories: axles, trailers, tractors, seat counts, rare classes.
- Validation must be per movement and per category against a hand count.
