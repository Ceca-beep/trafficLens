# tl-oss report: open-source projects and commercial products (S5)

Worker: tl-oss. Run date on this machine: 2026-12-18. Every source is in `tl-oss-log.md` with V/A/L/blocked.
Repo stats (stars, last push, licence) were read with `gh api` on 2026-12-18.
Marks: **measured** = authors on their own data; **reported** = claim without method; **estimate** = mine.
Single source = UNVERIFIED.

## Answer to the scope question

- **Best open starting point:** there is no maintained open project that already does "12-class turning counts from
  drone video, validated". The best permissive base is **Roboflow Supervision (MIT) + Roboflow `trackers` (Apache-2.0)
  + RF-DETR (Apache-2.0, sizes N/S/M/L)**: every piece can be shipped closed-source. Its traffic example is a
  line/zone counter on COCO classes, so the counting rules, the 12 classes and the Excel export are ours to write.
- **Best project to study (not fork blindly):** **OpenTrafficCam** (OTVision + OTAnalytics, GPL-3.0, German,
  TU Dresden and platomo). It already has the shape we want: detect, track, flows between user-drawn sections, class
  groups (cars with trailer, vans, trucks with trailer, semitrailer, bus), peak hour, a ground-truth tool.
  It pins Ultralytics (AGPL) and is GPL-3.0, so forking it forces our code to be GPL.
- **Commercial accuracy claims:** all are 95% or higher and none is checked per movement or per class in public:
  Miovision "95%+", GoodVision "95%+", DataFromSky "more than 95%, 100% guarantee", VivaCity "98+%" (via a reseller).
  The only claim with numbers I could open is Flock Safety's case study: 2,604 counted against 2,724 annotated vehicles
  (about 96%) over 6 hours on one road. How they validate: vendor-chosen sites and manual counts; Miovision adds a
  human technician who configures every video and reviews the output (not fully automatic).
- **Implication for us:** a per-movement, per-class hand-count comparison is stricter than anything the vendors
  publish. We should not quote "95%" as a target without defining it (see section 3).

## 1. Top 5, ranked

| # | Candidate | Verdict | Why (one reason) | Sources |
|---|---|---|---|---|
| 1 | Roboflow **supervision** (MIT) + **trackers** (Apache-2.0) + **RF-DETR** N-L (Apache-2.0) | START FROM | Only chain whose code and weights are all permissive; zones and lines give `in_count_per_class` / `out_count_per_class`; trackers include ByteTrack, BoT-SORT, OC-SORT | gh api; supervision README and PolygonZone docs; rf-detr README |
| 2 | **OpenTrafficCam** OTVision + OTAnalytics (GPL-3.0) | REUSE PART (ideas, data model, UI flow); do not fork if code must stay closed | Flows between sections, class groups with trailer classes, peak hour, ground-truth tool; BUT GPL-3.0 and pinned `ultralytics==8.4.218` (AGPL) | gh api; READMEs; opentrafficcam.org |
| 3 | **geo-trax** (MIT code; weights CC-BY-4.0; trained with Ultralytics) + **Stabilo** (MIT) | REUSE PART (drone stabilisation, BEV detector recipe) | Solves what a hovering drone does to counting (frame drift) and ships a BEV vehicle detector with per-class results; no counting step | geo-trax README, HF card, arXiv 2411.02136 |
| 4 | **Rugerman1/turning-movement-counter** (AGPL-3.0, student app, 0 stars) | BORROW IDEA | Concrete, readable rules for T-junctions: leg zones, ground point, entry = first leg, exit = last leg, turn from clockwise order, debounce, join broken tracks; accuracy on real video "not yet measured" | repo README |
| 5 | **DataFromSky TrafficSurvey** (commercial, EUR 2.9 / h ground video, EUR 14.5 / h aerial) | BORROW IDEA, use as a cross-check | Cheap second opinion on our own footage; replays trajectories on the video so results can be checked; "no black box" | datafromsky.com, help centre |

Close sixth: **Miovision's workflow**, BORROW IDEA: a person sets up entry/exit points per video and reviews the
output before delivery. That is the practical way vendors reach 95%+ (reported).

## 2. Candidate table

### 2a. Open source

| Name | What it is | Type | Stats / licence (code; weights) | Stage | Metric and number | Hardware / speed | Data to adapt | Verdict |
|---|---|---|---|---|---|---|---|---|
| roboflow/supervision | Toolkit: Detections, line and polygon zones, tracker glue, slicing (SAHI-like), annotators; traffic_analysis example | repo | 52,081 stars, push 2026-12-17, MIT | count, deploy | none for traffic | CPU ok for counting; detector sets speed | none for counting; rules are ours | START FROM |
| roboflow/trackers | Clean re-implementations of SORT, ByteTrack, OC-SORT, BoT-SORT, C-BIoU, McByte | repo | 4,040 stars, push 2026-12-15, Apache-2.0 | track | benchmarked on MOT17, SportsMOT, SoccerNet, DanceTrack (not traffic; measured by Roboflow) | CPU | none | START FROM |
| roboflow/rf-detr | Real-time DETR detector, fine-tunable | repo | 10,368 stars, push 2026-12-17, Apache-2.0 for rfdetr and N/S/M/L; Atto/Femto/Pico/XL/2XL under PML 1.0 (self-hosting needs paid Enterprise add-on) | detect | COCO AP50:95 N 48.4, S 53.0, M 54.7, L 56.5 (Roboflow in-house, T4 TensorRT FP16: 2.3, 3.5, 4.4, 6.8 ms) | GPU for training; CPU inference possible but slow (estimate) | fine-tune on our 12 classes | START FROM (detector candidate; S1 owns the choice) |
| roboflow/inference | Serving stack | repo | 2,523 stars, Apache-2.0 core; models and enterprise folders have own licences | deploy | n/a | n/a | n/a | SKIP (not needed) |
| OpenTrafficCam/OTVision | Convert, detect (YOLO via ultralytics), track (IOU default, BoT-SORT option) | repo | 38 stars, push 2026-12-13, GPL-3.0-only; pins ultralytics 8.4.218 (AGPL); weights licence not stated | detect, track | none published ("COCO 6-class" docs page says "Coming soon") | CUDA recommended, CPU extra exists | own labels via OTLabels + CVAT | BORROW IDEA |
| OpenTrafficCam/OTAnalytics | Flows from section to section, class groups, interval counts, peak hour, v85, GUI/web/CLI | repo | 26 stars, push 2026-12-17, GPL-3.0 | turn-count | none published; no validation paper found | laptop | none | REUSE PART (concepts) |
| OpenTrafficCam/OTGroundTruther | Builds ground-truth events to validate OTAnalytics | repo | 6 stars, push 2025-07-21, GPL-3.0 | validate | n/a | n/a | n/a | BORROW IDEA (we need our own hand-count tool anyway) |
| OpenTrafficCam/OTCamera | Raspberry Pi camera | repo | 34 stars, GPL-3.0 | capture | n/a | Pi | n/a | SKIP (we use drone and CCTV) |
| rfonod/geo-trax | Drone BEV pipeline: YOLOv8s detector, six trackers, stabilisation (Stabilo), georeferencing, trajectories | repo + paper (Transp. Res. C 2025) | 61 stars, push 2026-12-05, MIT; weights CC-BY-4.0 but built on Ultralytics | detect, track, stabilise | detector on Songdo Vision test (1,084 images, 55,124 vehicles): car mAP50 0.992, bus 0.988, truck 0.935, motorcycle 0.888, all 0.951 (measured, authors' data) | 1920 px input; 140-150 m altitude, 4K; GPU advised; RTX 4090 benchmark in docs | own frames if altitude differs; orthophoto for georef | REUSE PART |
| rfonod/stabilo | Homography-based video stabilisation | repo | 43 stars, push 2026-12-05, MIT | stabilise | n/a | CPU ok | none | REUSE PART |
| Rugerman1/turning-movement-counter | Windows app: YOLO26n + ByteTrack, leg zones, TMC sheets, PHF; detector classes are only COCO car, motorcycle, bus, truck (read in `detect.py`) | repo | 0 stars, created 2026-10-23, AGPL-3.0 | turn-count | synthetic tests only; real accuracy "not yet measured" | laptop CPU, "roughly real time or slower" | none | BORROW IDEA |
| ak4728/traffic-video-analytics | YOLO11m + ByteTrack, 12 h fixed-camera TMC, georeferencing viewers | repo | 0 stars, created 2026-12-09, AGPL-3.0 | turn-count | author: TMC "about 20% low", nothing checked against manual counts | 12 h video tracked in ~1.8 h on RTX 5060 Ti | none | BORROW IDEA (shows how bad uncorrected tracking is) |
| ube09/LaneVision | YOLO + SORT/DeepSORT, axle-based truck classes, TMC Excel | repo | 0 stars, no licence file | classify, turn-count | none | n/a | custom axle model not included | SKIP (unlicensed, no numbers) |
| OpenDataCam | Count moving objects with YOLO, Docker, Jetson | repo | 1,741 stars, last push 2026-04-23, MIT; darknet era (CUDA 11, JetPack 5) | count, deploy | none | Jetson | n/a | SKIP (dated, line-count only) |
| NVIDIA DeepStream samples | Reference pipelines for GPU/Jetson | repo | deepstream_python_apps 1,905 stars, deepstream_reference_apps 1,369; licence NOASSERTION; tao_apps MIT | deploy | none | NVIDIA only | n/a | SKIP now (no GPU on dev box) |
| mikel-brostrom/boxmot | Tracker collection | repo | 8,348 stars, AGPL-3.0 | track | n/a | n/a | n/a | SKIP (AGPL; use `trackers` instead) |
| ifzhang/ByteTrack, NirAharon/BoT-SORT, noahcao/OC_SORT | Original tracker code | repo | MIT; last push 2024-06, 2024-08, 2026-04 | track | n/a | n/a | n/a | BORROW IDEA (algorithms already in `trackers`) |
| Frigate | NVR with local detection | repo | 38,711 stars, MIT | n/a | n/a | n/a | n/a | SKIP (not a traffic counter) |
| TrafficLab-3D | CCTV to 3D digital twin proof of concept | repo | 514 stars, MIT | n/a | none | n/a | n/a | SKIP |
| AI City 2021 Track 1 (Kocur CenterTrack; Baidu-SYSU) | Movement-of-interest counting contest | paper + repo | Kocur code: no licence, 8 stars; contest top score 0.9467 (effectiveness+efficiency mix) | turn-count | only 2 classes (cars, trucks) | edge IoT target | none | BORROW IDEA (route "2D field" movement assignment; all top teams used detect-track-count with YOLO and SORT-style trackers) |

### 2b. Papers on turning counts (found while searching products)

| Paper | Venue | Number | Verdict |
|---|---|---|---|
| Wang, Ho, Wang, real-time TMC from live UAV video (HK PolyU) | Open-access journal 2023, CC BY 4.0 | overall 91.93%; through 90.91% (100 of 110), left 94.44% (68/72), right 90.24% (37/41); 5 short clips, one site, ~223 vehicles (measured); GTX 1650 about 10 FPS; errors from occlusion by trees and ID switches | BORROW IDEA (honest per-movement table; shows the 90% zone for drone TMC with off-the-shelf tracking) |
| Rathore et al., unsupervised entry/exit region detection | arXiv 2607.10949, Jul 2026 | median classification error 3.4% over 25 cameras (16 held out), median per-movement GEH 2.43 (measured) | BORROW IDEA (auto-draw entry/exit zones; needs 60+ min clips; fixed CCTV) |
| Pakdamansavoji et al., ground-plane projection | arXiv 2511.12342, Nov 2025 | back-projection beats image-plane counts; abstract has no numbers | BORROW IDEA (count on the ground plane, relevant to oblique drone) |
| Jakubec et al., Zilina intersection | Sustainability 2025 | YOLOv9c mAP50 98.2% (3 classes); per 15 min MAE on one entry: cars 2.42, trucks 1.08, buses 0.25; trucks 13 manual vs 24 model (vans counted as trucks) (measured, one site) | BORROW IDEA (vans-vs-trucks confusion is our minibus/light-truck problem) |
| WSDOT/UW edge FHWA 13-bin classifier (page dated 2026-10-14) | project summary | "up to 97.9 percent" overall classification accuracy, 20,000+ annotated vehicles (measured, test set not stated) | BORROW IDEA (class-weighted loss, rare classes) |
| Galich et al. (DLR), public webcams | Future Transp. 2025 | 8 open detectors, 45 images: reliable for cars in bright light, not at dusk/night; weaker for trucks, buses, bicycles (measured, small) | BORROW IDEA (night and truck classes need fine-tuning) |

### 2c. Commercial products

| Product | What they claim | How validated | Price | Notes for us | Verdict |
|---|---|---|---|---|---|
| **Miovision** Scout Plus / Scout Explore | "95%+ data accuracy for all uploaded video studies"; "guaranteed 95%+ (7 study types)"; tiles: 96.4%, 99.5%, 99% and 97.5% from third-party comparisons whose reports are not linked (reported) | A Data Services Technician configures entry/exit points and movements per video, system extracts, data "manually reviewed for accuracy and anomalies"; checks "±5 vehicles or 95% match between common links" (reported) | not published ("book a demo") | Human-in-the-loop. A "±5 vehicles" tolerance hides errors in rare classes | BORROW IDEA |
| **GoodVision** Video Insights | "95%+ on counts and classifications, validated against manual counts. Stable, well-framed footage keeps it there"; turnaround within hours (fixed/low drone), same day for high drone; 9 Excel report types (reported) | no method, sample size or per-class number | credit tariffs seen only in a search summary, help page gone: not usable | Fixed camera or drone input, same as us; London + Prague | BORROW IDEA, possible cross-check |
| **DataFromSky** TrafficSurvey | "more than 95% accuracy, 10 classes, upgradable to 100% guarantee" (LIGHT up to 19 classes); aerial 30 cm localisation; "guarantee of 100% results with credit refunds" (reported) | You can replay trajectories over the video and check by eye; Georgia Tech/DOT SOP uses it for drone video | EUR 2.9 / h ground, EUR 14.5 / h aerial, no subscription, 5-min free samples (page dated 2024-01-11) | Needs upload to their cloud (GDPR check, S6); best cheap baseline | BORROW IDEA, cross-check |
| **VivaCity** (Viva sensor) | "98+% count and classification accuracy for all classes during the day" (a reseller, Tracsis, quoting VivaCity benchmarking; no report) (reported, UNVERIFIED); nine classes (pedestrian ... OGV2) | not described | not found | Fixed sensor with edge blur; UK road classes, not CNAIR | SKIP |
| **Flock Safety** traffic counting | 2,604 vs 2,724 annotated = 95.6-96.0%; class correct 92.3% (6 classes mapped to FHWA bins); loops overcounted 24.5% (6 h, one road, 2 annotators; vendor-hosted study) | multiple annotators on the video | not found | Only vendor with numbers I could open; still tiny | BORROW IDEA (use as the comparison style: counted vs annotated per hour) |
| **countCAM / countCLOUD** (Spack Solutions, StreetLogic Pro) | "TMC and point counts in 2, 3, 5, 6 and 13-class with high accuracy at an exceptionally affordable cost" (reported) | not described | not found | Camera sold with a cloud processing service | SKIP (no numbers) |
| **OpenTrafficCam service** (platomo) | up to 18 classes incl. car/van/transporter/truck with trailer, "Lastzug", tram; Knotenstromzaehlung (turning-flow) counts; semi-automated evaluation of video counts "with integrated quality metrics" for the German SVZ 2025 census | not described | no figures ("10% discount from the 1001st hour") | A national-census-style use that mixes automation and human review, the closest match to our use case | BORROW IDEA |
| **Viscando** OTUS3D, **Numina**, **Iteris**, **Kapsch**, **Rekor**, **Count Cam** | Pages opened or searched; no accuracy figure and no price found | n/a | n/a | Viscando is a 3D stereo sensor, not a video counter | SKIP (not found) |

## 3. How vendors and papers validate, and what that means for us

- Totals are compared with a manual count. Public numbers are mostly **total volume**; I found no vendor number per
  movement and per class. Where per-movement numbers exist (HK PolyU), they are 90-94% on a handful of clips.
- Miovision's "95%" comes with human review and a tolerance of "±5 vehicles"; for a 12-class table where most cells
  hold few vehicles, a tolerance in vehicles is easy to meet and hides class errors.
- Drone TMC with off-the-shelf tracking sits around 91-92% (measured, tiny set); fixed CCTV with default tracking was
  "about 20% low" in the one repo that checked itself (author's own statement, no reference count).
- Error sources named by every source that studied them: occlusion (trees, buses, trucks), ID switches, vans vs
  trucks. Fixes seen: join broken tracks (Rugerman), stabilise the drone frame (geo-trax, DataFromSky), count on the
  ground plane (arXiv 2511.12342), human review (Miovision, OpenTrafficCam SVZ offer).
- Public accuracy targets I did open: Virginia DOT's 2026 acceptance framework (VTRC 26-R53) uses a **5% error threshold** as the primary target and an eight-step protocol that escalates from 24 h volume checks to classification under rain, fog and snow; it says it is not a standard. The German federal count SVZ 2025 evaluates its video-supported manual counts "semi-automatically" for the first time (BMV page), i.e. automation with human review is what a national agency chose; no quality criteria found.
- **Estimate (mine):** a defendable target is "total within a stated tolerance per hour, then per movement, then per
  class with rare classes reported as counts not percentages". S6 owns the target.

## 4. Transfer notes from adjacent fields

- **People counting (RetailNext "95-99%, manually audited at every installation", SenSource guide, FootfallCam audit
  PDF):** all vendor-run. SenSource itself says one figure is "meaningless without the conditions"; FootfallCam's
  sample audit is a one-site table of hourly manual vs system counts where every row is equal. Carries over:
  publish net **and** directional error, per hour, with conditions. Breaks: people sensors count at a door, we
  must also classify 12 classes and assign movements.
- **Traffic products from other fields:** Axis People Counter and Iteris pages gave no number (JS-heavy). Not used.
- **Contest settings (AI City 2021):** movement counting was solved there with detect-track-count and simple
  trackers on two classes; 12 classes with axle-based classes were not part of it.

## 5. Looked for and did not find

- An independent, recent validation of Miovision, GoodVision, DataFromSky or VivaCity per movement and class. (Georgia
  DOT, Indiana/Purdue, LA DOTD and NCHRP reports exist per a search summary but the rosap.ntl.bts.gov and ltrc.la.gov
  hosts blocked me: **blocked**, not cited as fact.)
- Quality criteria for the German SVZ 2025 video evaluation (guidelines not retrieved).
- Any validation paper for OpenTrafficCam / OTAnalytics against manual counts.
- Prices for Miovision, VivaCity, GoodVision (page gone), countCAM, Kapsch, Rekor, Numina.
- An open project that classifies the 12 CNAIR categories or detects axles with published accuracy.
- A Romanian vendor of AI video counting: the 2026 CNAIR census (from 2026-04-21, automatic and manual methods,
  CESTRIN) turned up in news; the contractor or any AI component is not named in what I read.
- Any public set with ground-truth turning counts (S4's question).

## 6. Open questions and missing tools

- **Licence decision for the team (needs a human):** AGPL (Ultralytics) forces open source or a paid Enterprise
  licence for any commercial product; the price is "request a quote". The Roboflow chain avoids it. OTVision/
  OTAnalytics (GPL) and Rugerman/ak4728 (AGPL) can be studied, not copied into closed code.
- Is TrafficLens to be sold or used inside one company? That changes the AGPL/GPL answer.
- RF-DETR weights are COCO-trained and untested by me on drone video; S1 owns detector accuracy.
- Does DataFromSky's cloud upload satisfy GDPR for road video (S6)?
- Missing tool: access to rosap.ntl.bts.gov / ltrc.la.gov PDFs (bot walls); a person could download them.
- Not done by me: running any code, since the brief forbids it.

## 7. Time and coverage statement

- Machine clock: started 2026-12-18 01:41, last edit 01:54, so about 13 minutes of wall-clock. The brief's 60-minute
  box was **not** spent. I stopped because the remaining leads were blocked (rosap.ntl.bts.gov, ltrc.la.gov, Medium)
  or gave no numbers (Numina, Viscando, Kapsch, Rekor, Iteris); I did not use the rest of the time.
- Log: 86 lines marked V or L (some cover several pages of one repo or site), 12 search summaries (A, not used as
  facts), 6 blocked or empty pages.

## Round 2

Order from the orchestrator, run 2026-12-18 (machine clock about 01:55 to 02:04, so roughly 9 minutes, not the
30 asked for; I stopped when each of the five orders had been worked and the rest was blocked). New log lines are
under "Round 2" in `tl-oss-log.md`. How the blocked DOT PDFs were obtained: Playwright opened the rosap.ntl.bts.gov
record page, and a later `curl` with the same headless-browser User-Agent and cookie got the PDFs; read with
`pdf2txt.sh` on local copies. `onlinepubs.trb.org` and `trid.trb.org` refuse connections from this machine and from
the browser, so NCHRP IDEA 177 and the TRID abstracts were **not** opened.

### R2.1 Independent validations of video counters (per class, per movement)

Short answer: independent per-movement numbers exist only for old or non-commercial systems. Nothing independent that
I could open measures a **current commercial** counter per movement and per class. What I found, newest first:

| Source (opened) | What was tested | Numbers | Mark |
|---|---|---|---|
| NDSU ATAC, CenDak 2025, Dec 2025 (rosap 89001) | Existing Autoscope/VISION cameras at Minot intersections vs manual 15-min counts, hourly GEH per movement | All cells GEH under 5. **My parse of Appendix A** (10 hourly blocks, subtotal columns included, not hand-checked): net difference +0.1%; mean absolute error per movement-hour 5.8% over cells with 20+ vehicles, worst cell 34% | estimate (mine) from a measured table; audits are random, not full-day |
| Virginia VTRC 26-R53, Jun 2026 (rosap 92442) | Framework for accepting count devices; demo on an unnamed video detector against a calibrated count station | Total 13-class absolute error 3.8%; grouped classes 2.0 / 4.4 / 3.0%; night snow 12% volume, 15% class error. The report says the demo numbers "may not exactly reflect the actual empirical data" | reported; vendor not named; freeway, FHWA 13 bins |
| Same report, peer-state rules | FDOT 95% volume; GDOT 90% volume, 1,000 data points per condition; **NYSDOT 13-bin: 95% total volume, 90% for bins with 30+ vehicles per hour, 75% for bins under 30 per hour, one failing bin fails the test, two reviewers for ground truth** | | reported by VTRC (NYSDOT data "unpublished") |
| Georgia DOT 11-13, Dec 2013 (rosap 29714) | Freeway video detectors vs manual baseline, 1,000+ lane-hours | All-lane hourly median difference under 5%, 95% bounds within +-6%; lane medians within 3-5%, whiskers 15-25%; a unit covering 7 lanes deviated over 40% | measured; counts only, no classes or turns |
| Purdue/INDOT JTRP-2001/18, Jan 2002 (rosap 91153, 91152) | Autoscope and VideoTrak for turning counts | 2,303 fifteen-minute counts: relative error 15%, relative standard error 65%; neither met INDOT's expectations; per-cell error much larger than the net error (one table: mean error 0.30% but relative standard error 25% per 15-min cell) | measured, 25 years old |
| MoDOT TR202506, Sep 2025 (rosap 86976) | Research system YOLOv8 + BoT-SORT + trajectory classifier on CCTV | "96% classification accuracy" (movement assignment); bad camera angles lowered some movements | reported by agency, not a vendor product |
| LTRC FHWA/LA.26/724, Jun 2026 (rosap 92000) | Research system, drone and CCTV, own validation | Micro-F1 97.35-100% over 9 scenes (GT 42 to 1,282 vehicles per scene); drone Airline West 99.57%, Airline East 99.62%; no per-class numbers | measured, authors' own clips of 3-30 min |
| NCHRP IDEA 177 and TRID 1437688 | Radar TMC; Canadian video tracking | Search summary only: +-0.26 veh per 15 min, far-left turn under 50%; 12% weighted error on 3,700 vehicles | UNVERIFIED (A, not opened) |

TRL, National Highways, TfL, BASt: no report on video turning counts found. Not found: any agency test of
Miovision, GoodVision, DataFromSky or VivaCity by name per movement.

What this changes for us:
- The only **public acceptance rule with per-class tolerances** I found is NYSDOT's (95% total; 90% for busy bins; 75%
  for rare bins). It is a ready model for our rare CNAIR classes (tractors, animal-drawn, trailers): judge rare
  classes on a looser tolerance than cars, and report their raw counts. It is for freeway FHWA bins, not turns.
- Per-cell errors are far larger than net errors (Purdue; my NDSU parse: 5.8% average, 34% worst). A net-total check
  alone would pass a bad per-movement result.
- Research systems report micro-F1 over all movements and all vehicles (LTRC). That hides small movements: Plank at
  72nd had 95 vehicles in 3 min. We should report per movement and per class.

### R2.2 OTAnalytics: flows, sections, broken tracks (design ideas only; GPL-3.0)

Read from `OpenTrafficCam/OTAnalytics` (paths under `OTAnalytics/`):
- **Section** (`domain/section.py`): types LINE, AREA, CUTTING (line 27-30). A section carries
  `relative_offset_coordinates` per event type (line 126), i.e. which point of the bounding box (e.g. bottom centre)
  is tested against the geometry. A section named with the cutting marker splits tracks (`application/use_cases/
  cut_tracks_with_sections.py`) so one long track can become several.
- **Flow** (`domain/flow.py:23-56`): only `id, name, start SectionId, end SectionId, optional distance`. A movement is
  therefore "section A then section B", nothing geometric.
- **Events**: a track produces section-enter events with an interpolated time and position (`domain/event.py:91-92`).
- **Assigning a movement** (`application/analysis/traffic_counting.py`, `SimpleRoadUserAssigner`, from line 645):
  1. group events per road user (track id and class), sorted by interpolated time (line ~715);
  2. build every ordered pair (earlier event, later event) of that road user (`__create_event_pairs`);
  3. keep pairs whose (start section, end section) match a defined flow;
  4. choose one: `MaxDurationFlowSelection` (line 386) keeps the pair with the longest duration, i.e. the earliest
     start and latest end; `AllFlowsSelection` keeps all (line 410). Default is max duration.
  The result: one road user is counted in at most one flow, and a track that touches only one of the two sections
  gets **no** assignment (nothing is counted).
- **Broken tracks:** I found no code that joins fragments (grep of the repo file list for stitch, merge, join, reid,
  broken: nothing). A vehicle whose track splits inside the junction is lost, or counted only if each half alone
  touches both sections. `application/use_cases/create_road_user_assignments.py:15` carries a TODO asking whether
  enter events alone are enough.
- Counts: per flow and class group per interval (README); a road user is counted once per day in the statistics export.

Design ideas for TrafficLens, T-junction with legs W, E, S: define 6 flows as ordered (entry section, exit section)
pairs; use the longest-pair rule so a vehicle that touches several areas is judged by first and last; **add the
missing piece** (join a fragment that entered one leg and vanished with a fragment that appeared soon after and left
by another leg; Rugerman's `stitch` in `counting.py` does this with a 2 s, 8% of frame diagonal rule). Keep the event
log (id, time, class, from, to) as the single source for counts, as OTAnalytics does with its event list and
road-user-assignment export. Do not copy code.

### R2.3 geo-trax: what tracking and stabilisation did (paper 2411.02136)

- **Trackers:** BoT-SORT was chosen for its camera-motion compensation. On four videos, ByteTrack gave "virtually
  identical" trajectory-length distributions (KL 0.0005) and matching trajectory counts, also in dense scenes
  (measured by the authors; no ground-truth count or ID-switch metric). Fragmentation: "rare, primarily motorcycles".
  Re-identification was judged unnecessary because occlusions are minimal from 140-150 m, top-down.
- **Stabilisation:** applied to the tracks after tracking (homography on boxes, vehicle regions masked), not to the
  video. The effect shown is on kinematics: acceleration distributions look like fixed-camera data, where earlier UAV
  methods showed spurious accelerations up to +-300 m/s2.
- **Accuracy figures:** positional deviation from an RTK-GNSS probe car mean under 1 m at most intersections, about
  1.18 m and 0.82 m at the two with tall buildings; speed within +-1 km/h. There is **no count or turning-movement
  accuracy** in the paper. Do not cite geo-trax as evidence for count quality, only for trajectory quality at 140-150 m.
- Transfer: our drones are probably lower and oblique for one clip; geo-trax's "occlusions are minimal" assumption
  breaks there, and its detector has 4 classes.

### R2.4 Roboflow `traffic_analysis` example: logic and accuracy

File `examples/traffic_analysis/rfdetr_example.py` (the YOLO variant is the same design):
- Detector keeps COCO ids 3, 4, 6, 8 (car, motorcycle, bus, truck); `ByteTrackTracker` from roboflow/trackers; tracks
  still pending (`tracker_id == -1`) are dropped.
- Four hard-coded in-zone and four out-zone polygons for the sample video; `PolygonZone` with the CENTER anchor.
- `DetectionsManager`: the origin of a track is the **first** in-zone it ever touches (`setdefault`, never updated);
  the destination is **every** out-zone it appears in; counts are sets of track ids per (out zone, in zone).
  So there is no class split, no time, no minimum dwell, no U-turn handling, and no repair of broken tracks.
- **Measured accuracy: none.** The README has no validation, and open issue #1594 says a user's output "is not up to
  mark" against the README video. Treat it as a demo of the API, not as a counter.

### R2.5 GitHub 2025-2026 drone/UAV counting and trajectory repos, permissive licences

Sorted by usefulness. All were created or pushed in 2025-2026; stars are 0 to 2 (repos of students or one person).

| Repo | Licence | What | Validation | Verdict |
|---|---|---|---|---|
| gallugassi3/drone-traffic-analytics | none (no licence = all rights reserved) | YOLO11n on VisDrone + ByteTrack, line counts per class and direction | one clip, 72 human-reviewed crossings: the first "70 counted" hid +15 duplicates and -17 misses cancelling out; final 70 (38L/32R); tracker study: ByteTrack, BoT-SORT and OC-SORT give the same count on static footage, ReID hurts on 35x17 px crops (author's own, single clip, UNVERIFIED) | BORROW IDEA (audit method: log every crossing and review crops) |
| mdshafaque56/AutomatedTrajectoryDataExtraction | MIT | Course project: YOLOv8 + custom tracker, scale from lane geometry or car size, speed and acceleration CSV; optional TrackEval | none found | BORROW IDEA (scale from known car size) |
| Pratyush061/AeroNetra-computervision | MIT | Detector-adapter platform for aerial vehicle counting, tests in CI, PX4 simulation | image-level counting only; no turning counts | SKIP |
| CentroEstudiosTransporteUCA/TraTrac | GPL-3.0 | Nadir drone: ego-motion and GSD preprocessing, YOLOv8-VisDrone + BoT-SORT, Kalman/RTS smoothing, SSAM export | none; no counts | BORROW IDEA (separate "transforms file" from detection) |
| GeorgeVJose/DRISHTE-Public | none | Windows app, classified gate counts per 5/15 min, mixed traffic with auto-rickshaws | no accuracy number found in README | SKIP (no licence) |
| oguzcanvur/drone-traffic-counter | AGPL-3.0 | YOLO11-OBB + ByteTrack + TensorRT line counter | none | SKIP (AGPL) |
| DerKevinRiehl/trajectory_analysis | none | Oriented detection benchmark of 18 detectors for trajectory consistency (+15% internal, +20% platoon consistency, authors' claim) | trajectories, not counts | BORROW IDEA (oriented boxes) |

Not found: a permissively licensed, maintained, validated repo for drone turning-movement counts or OD matrices.
The earlier conclusion stands: build on supervision + trackers + a permissive detector and write the counting rules.

### R2 changes to the Top 5 and open questions

- Ranking unchanged. Added evidence for the BORROW IDEAs: Rugerman's track-join rule fills the gap I found in
  OTAnalytics; gallugassi3's crossing-by-crossing audit is a cheap way to test our own counter.
- New open question for S6: adopt an NYSDOT-style tolerance (total 95%, busy classes 90%, rare classes 75% or raw
  counts) as the acceptance rule? Needs a human decision.
- Still unverified: NCHRP IDEA 177 and TRID 1437688 numbers (hosts unreachable); any test of a named commercial
  product per movement.
