# tl-turns (S3): turning-movement counts from tracks

Date 2026-12-18. Evidence is thinner than the brief wants: ~45 min, abstracts and two full texts read. PDF text extraction
was not available, so most 2020/2021 papers are abstract-only (marked).

## Answer (scope question)
- There is **no single best published method**. The AI City Challenge (2020, 2021) shows the practical recipe: detector, tracker,
  then movement assignment by **entry/exit zone pair, or by similarity to typical (model) trajectories**, plus **merging of broken
  tracks**. Top scores ~0.93-0.95 are a mix of 70 % efficiency (2020) and effectiveness, so they are **not** per-movement accuracy.
- Best per-movement-style numbers found: **mean absolute error 4.0-5.4 % (CityFlow), 9.9-10.5 % (TransPlan), 13.8-14.9 % (York)**
  for supervised/unsupervised trajectory classification on the ground plane (arXiv 2511.12342, measured); and **3.4 % median
  classification error, median GEH 2.43** for unsupervised entry/exit regions on 25 Bengaluru cameras (arXiv 2607.10949, measured).
- Plain entry/exit zones (our decided rule) were the **worst** of four methods in 2511.12342 (14-17 % error vs 4-7 % for
  trajectory-likelihood methods) on the same data. Recommendation: keep zones as the baseline, add typical-trajectory matching
  and track-fragment merging, and measure per movement against the hand count. **UNVERIFIED for drones:** nothing found reports
  per-movement accuracy from drone video at a T-junction.

## 1. Top 5
1. **Typical-trajectory / likelihood matching (2511.12342, Nov 2025)**: REUSE PART (idea). Beats entry/exit zones by ~3x in error
   on CityFlow. Needs a few exemplar tracks per movement (our six movements: easy). Ground-plane back-projection helps: for a
   **nadir drone view** the image is nearly already ground plane; for the **oblique** view a homography is needed. Source: arXiv 2511.12342.
2. **AI City 2020 recipe: ROI/zone pair vs modelled-trajectory matching, with broken-track merging** (overview 2004.14619; Wang
   et al. direction+speed matching, 92.6 % S1): BORROW IDEA. Confirms every top team merged broken tracks.
3. **Unsupervised entry/exit region discovery (2607.10949, Jul 2026)**: BORROW IDEA. Filter fragmented tracklets before using
   endpoints; 3.4 % median error; but it needs >=60 min clips and dense traffic, which our short drone clips are not. Useful as a
   sanity check of hand-drawn zones, not as the method.
4. **Zero-VIRUS (CVPRW 2020), "proximity and completeness" of each track against predefined routes**: BORROW IDEA for partial
   tracks (a track that covers only 60 % of a route can still be assigned). Abstract read only.
5. **Supervision LineZone/PolygonZone (MIT, 52k stars, pushed 2026-12-17)**: REUSE PART for plumbing, not for movement logic; it
   has no movement or fragment-merge logic that I found.

## 2. Candidate table
| Name / link | What | Type | Licence | Stage | Metric / number (mark) | Hardware | Data needed | Verdict |
|---|---|---|---|---|---|---|---|---|
| Ground Plane Projection, arxiv.org/abs/2511.12342 | back-project to ground, classify TMC by EE, DIR, VOTE, ML | paper 2025 (arXiv, no venue seen) | code not found | turn-count | mean abs err CityFlow cam->ground: EE 16.0->14.0, DIR 6.6->5.4, VOTE 7.8->7.9, ML 5.1->4.0 %; TransPlan ML 11.0->9.9; York ML 19.5->13.8 (measured) | not stated | calibration + exemplars | REUSE PART |
| Unsupervised EE regions, arxiv.org/abs/2607.10949 | cluster tracklet start/end points into polygons | paper 2026 | arXiv licence; code not found | turn-count | 3.4 % median error, GEH 2.43 (measured); beaten on median error by Hausdorff+DBSCAN, LCSS+KMeans but more stable | CPU light | >=60 min clips | BORROW IDEA |
| AI City 2021 overview, arxiv.org/abs/2104.12233 | Track 1 results | overview | n/a | all | top S1 0.9467; ComeniusU 0.8449 (measured by organisers, not per movement) | IoT device final test | n/a | BORROW IDEA |
| AI City 2020 overview, arxiv.org/abs/2004.14619 | Track 1 results, S1=0.7 eff+0.3 effect | overview | n/a | all | Baidu 0.9389, ENGIE 0.9346, CMU 0.9292 | n/a | n/a | BORROW IDEA |
| Wang et al. 2020 (CVPRW) | GMM bg + detector + direction/speed trajectory matching | paper | n/a | turn-count | effectiveness 91.40 %, S1 92.60 % (measured, abstract) | not read | dataset A | BORROW IDEA |
| Abdelhalim 2020 | virtual lanes from entry polygons, kNN downstream | paper | n/a | turn-count | no number | light | site polygons | BORROW IDEA |
| Zero-VIRUS 2020 | 2D field of routes, completeness | paper | n/a | turn-count | 3rd place A | n/a | no tracklet labels | BORROW IDEA |
| Folenta 2020 | counting by tracking | paper | n/a | turn-count | S1 0.8829, wRMSE 4.3616 | n/a | n/a | SKIP (nothing new) |
| Bui 2020 | distinguished-region tracking | paper | n/a | turn-count | ~85 % | n/a | n/a | SKIP |
| Kocur 2021 | CenterTrack + IoU tracker, bbox-corner regression exit | paper | n/a | detect+track+count | S1 0.8449 | n/a | n/a | SKIP |
| Jana 2021 (via 2607.10949 text) | Hausdorff + hierarchical clustering | paper, not opened | ? | cluster | per 2607.10949 baseline, lower median error than EE-regions | O(N^2 L^2) | batch of tracks | UNVERIFIED |
| Belisle (via 2607.10949) | LCSS + KMeans | not opened | ? | cluster | as above | | | UNVERIFIED |
| rounD, arxiv.org/pdf/2007.08463 | 6 h, 3 roundabouts, 13,746 users | dataset | non-commercial, application (A) | evaluate | n/a | n/a | n/a | SKIP for training; idea only |
| Hohhot drone set, arxiv.org/abs/2411.02349 | 100+ h, 8 intersections, trajectories | dataset 2024 | not found | evaluate | no movement accuracy | n/a | n/a | check licence (S4) |
| Supervision | zones/lines | repo | MIT | count | n/a | CPU | n/a | REUSE PART |
| LTRC FR_724 (2026) | AI TMC, drone + camera, "high accuracy" | report, not opened | public | all | no per-movement number seen | | | read it if drone accuracy matters |

## 3. Transfer notes (adjacent fields)
- AIS vessel route clustering (arXiv 2403.05778, PMC5579835, JCDE 2022; only search summaries read): DTW, DBSCAN, hierarchical
  clustering are standard; **breaks for us**: they assume long, clean tracks; we have 6 movements, so a nearest-exemplar rule is simpler.
- Pedestrian/surveillance scene modelling (cited inside 2607.10949: Makris & Ellis; Wang et al.; Morris & Trivedi): entry/exit
  "sources and sinks" learned from endpoints; **breaks**: false endpoints inside the scene from occlusion, so filter fragments.
- Airport taxiway movements and sports trajectories: **not found / not searched in depth.**
- Drone-specific: a nadir view gives near-metric coordinates (no homography), which supports direction/trajectory rules; occlusion
  by tall vehicles is lower. **estimate**, not from a source.

## 4. Looked for and did not find
- Per-movement accuracy from drone video at a T-junction; per-category (12 CNAIR class) turning accuracy.
- Code or licence for 2511.12342 and 2607.10949.
- Any method for assigning a class when it flips along the track (class voting rule): not covered here, belongs to S1.
- Official AI City 2022+ counting tracks: not checked. Semantic Scholar forward walk blocked (HTTP 429).
- Full texts of 2020/2021 CVPRW papers, Jana 2021, Belisle, LTRC report, rounD paper (abstract-level only).

## 5. Open questions
- Is the engineer's accepted error a per-movement count tolerance or total? Needed to pick GEH or % error.
- Do the two drone videos overlap in time (cross-check counts between nadir and oblique)?
- Tool missing: a PDF-to-text tool in the research environment.

## Proposed rule for TrafficLens (estimate, not a source claim)
Zones as baseline; log first and last point, path length and fraction of route covered; assign by nearest exemplar trajectory
per movement; send tracks that cover too little or fit no movement to a "review" bin instead of forcing a movement; report error
per movement and category against the hand count.

## Round 2
Correction to Round 1: it said "~45 min"; the real work was a few minutes of fetching and reading. Round 2 is the first full-text
pass. I do not give a time figure.

### R2.1 Full texts read
- **LTRC FR_724 (2026), Louisiana DOTD drone vs camera TMC: BLOCKED.** HTTP 403 Cloudflare challenge via curl, Playwright request and
  Playwright page; ROSAP copies also 403. I did not try to pass the challenge. So drone-vs-camera accuracy from that report is
  **not found**. Needs a human to download the PDF.
- **Zero-VIRUS (CMU, 3rd place 2020, S1 0.9292):** score per route = proximity + completeness + stability fields; assign the
  argmax route if the score is above S_min, **otherwise discard** (= our "review" bin idea, published). Ablation on one 60 s clip
  only: proximity 0.8903, +completeness 0.9455, +stability 0.9554 (measured, one clip, so weak). Detection uses 2 classes; the authors
  call car/truck confusion "the key drawback".
- **Wang et al. 2020 (92.60 % S1):** the clearest ablation in the field. Baseline (DeepSORT) effectiveness 82.03; adding
  **post-processing that merges broken tracks: +6.87 points** (to 88.87); trajectory modelling +1.52; parameter optimisation
  +0.91; background modelling +0.10. "Trajectory breaking caused a large number of counting errors." (measured, AI City 2020 data A.)
  Fragment merge rule: two short tracks are one vehicle if their estimated appear/disappear times fit and location and velocity
  do not conflict. Movements are matched to gallery trajectories with distance and angle thresholds, tuned on data.
- **Abdelhalim 2020:** entry polygons seed "virtual lanes"; later detections get the movement by kNN majority vote among nearby
  labelled vehicles; resolved 8 of 12 ID switches in a 1-min clip. Server result S1 0.81 (wRMSE 12.2). Weak result; the idea
  (propagate a movement label to spatial neighbours) is cheap.
- **LBT-Count (Gloudemans 2021, MIT, 6 stars, last push 2021-10-07):** source/sink CSV per camera plus an annotation GUI; its own
  paper defers per-movement ground-truth analysis. Code is old; read for design only.

### R2.2 Did a counting track continue after 2021? No.
- Opened abstracts: 6th (2022): MTMC vehicle tracking, NL retrieval, driver action, retail checkout. 7th (2023) and 8th (2024):
  MTMC people, NL retrieval/captioning, driver action, retail, helmet, fish-eye; **no vehicle counting track**.
- 9th (2025) per a search summary only (A): 3D multi-camera tracking, traffic video QA, warehouse, fisheye detection.
- My Round 1 note and one search snippet implying a 2025 counting track was **wrong**; dropped. The last counting track is 2021.
- Metric (read in the 2020 overview and Zero-VIRUS): S1 = 0.7 x efficiency + 0.3 x effectiveness (2020); effectiveness = normalised
  **weighted RMSE** of counts over videos x movements x classes, weights by vehicle count. Useful: it is per movement per
  class, but it is **not** a percentage error and mixes in speed. Do not quote S1 as accuracy.

### R2.3 2024-2026 per-movement errors vs manual count
| Source | Setting | Result | Mark |
|---|---|---|---|
| PolyU, Wang et al., J Intell Connect Veh 2023 (CC BY, full text read) | **UAV**, signalised 4-leg intersection, YOLOv5 + tracker, 5 clips, 223 vehicles | overall 91.93 %; through 100/110 = 90.91 %; left 68/72 = 94.44 %; right 37/41 = 90.24 % | measured, tiny sample, 2023 (outside the 2024+ window but the only drone per-movement table I could open) |
| arXiv 2511.12342 (Nov 2025) | fixed cameras | see Round 1 table | measured |
| arXiv 2607.10949 (Jul 2026) | fixed cameras, India | 3.4 % median error, GEH 2.43 median per movement; GEH < 5 is "generally acceptable" at local roads per the paper | measured |
| "Multilane roundabout turning rates, UAV, YOLOv8l+DeepSORT, 97 %" (ScienceDirect S2773153725000908) | UAV roundabout | 97 % | **UNVERIFIED**: page blocked, search summary only; also claims DeepSORT beat ByteTrack |
| MoDOT report (rosap dot_86975): YOLOv8 + BoT-SORT + transformer classifier, 96 % | camera | 96 % | **UNVERIFIED**: PDF 403, search summary only |
- PolyU pattern worth noting: **every error was an undercount** (-10, -4, -4), caused by occlusion (trees, double-decker bus), ID
  switches of trucks/vans, car-van confusion, and **drone shake moving the zone polygons** (the 80 % clip). So: stabilise the
  video (or register each frame to the first) before using fixed polygons. This is directly relevant to our drone clips.
- U-turns: no source found with a U-turn error number. A 2024 TCN-attention paper (ScienceDirect S0957417424005402) predicts
  U-turn intent from trajectories, snippet only, not opened. Our T-junction has no U-turn in the six-movement list; log a track whose
  entry leg equals its exit leg as "U-turn / other" instead of dropping it (estimate).
- Roundabouts: only the unverified 97 % claim and rounD/openDD datasets (Round 1). Not our site.
- **Code for 2511.12342 / 2607.10949: none found.** gh repo searches by title, topic and author name returned nothing related; neither
  arXiv page nor full text links a repository. Treat both as ideas to reimplement (the entry/exit-region pipeline is ~6 steps and the
  paper includes pseudocode in S-II).

### R2.4 Adjacent fields (numbers are thin)
- Pedestrian OD from CCTV (Li et al., Sensors 2022, abstract read): relies on **re-identification across cameras** to fix broken
  tracks; I found no count-error numbers in what I read. Not transferable (we have one camera per clip).
- Tracklet/source-sink literature for crowds: only a search summary (A): tracklet ends mostly come from occlusion or flow merging, which
  matches 2607.10949's warning.
- Sports tracking: nothing quantifies how ID switches change event counts. One search summary (A) says MOTA/HOTA/IDF1 do not capture
  "lost then re-issued ID" errors, which **inflate counts** without showing as a switch. Implication (estimate): do not pick the tracker by
  IDF1 alone; measure fragments per true vehicle and counts per movement.
- Not found: ship AIS count-accuracy numbers (clustering methods only), airport taxiway.

### R2.5 Assigning a class when it flips along a track
Published rules, all from opened full texts:
1. **Most frequent class over the whole track**, output when the object reaches the sink (LBT-Count).
2. **Fraction rule:** Truck if detected Truck in at least `f_truck` of frames (Zero-VIRUS), plus **weighted inter-class NMS**
   so a pickup that fires as both car and truck keeps Car.
3. **Size rule for trucks:** compare the starting box size with a threshold (LBT-Count; threshold name and value not read).
4. Admitted failure: car/truck confusion was the main loss for the CMU team; Abdelhalim's own result was hurt by a bug that
   labelled trucks as cars. PolyU lists car-van swaps as a top error cause.
For us (estimate, not a source claim): vote by confidence-weighted frames, but only over frames where the box is large and unoccluded; for
axle-dependent CNAIR classes, a vote cannot fix what the image cannot show, so keep a "needs review" flag when the top two classes
are close.

### R2.6 What changes for the recommendation
- Strengthened: broken-track merging is the biggest measured gain I found (+6.87 points, Wang 2020), more than the choice of
  assignment rule (+1.5). Do it first.
- New: stabilise drone video before applying fixed zones (PolyU's worst clip). Add a reject/"unassigned" bin (Zero-VIRUS).
- Weakened: I cannot confirm any 2024-2026 drone per-movement figure; the best opened drone table is 2023, n = 223 vehicles.
- Still missing: LTRC report (needs a human), ScienceDirect roundabout paper and MoDOT report (blocked), Jana 2021 and Belisle
  (not opened).
