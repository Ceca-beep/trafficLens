# tl-track (S2): multi-object tracking for counting
Date 2026-12-18. Sources are in `tl-track-log.md` (one line per opened source). Marks: **measured** / **reported** / **estimate**. A single source is UNVERIFIED.

## Answer to the scope question (short)
- **No source I opened relates HOTA/IDF1 to count error.** I searched for it and found nothing: not found. HOTA balances detection, association and localisation (HOTA paper, measured). A line count needs only: the vehicle is detected, and its identity stays unbroken across the line. Identity breaks away from the line do not change the count. So HOTA/IDF1 are rough guides only. This is an **estimate**. Measure **count error per movement and category against your hand count**, with the metrics as a diagnostic.
- **Best-supported combination for us (estimate, no head-to-head test exists):** a ByteTrack or BoT-SORT-class tracker (BoT-SORT adds camera-motion compensation) + a counting rule with a confirmation window and a long lost-track buffer. Step 1 (line): `supervision.LineZone` with `minimum_crossing_threshold` and `max_absent_frames` matched to the tracker buffer. Step 2 (entry/exit zones): count per **track** (first zone seen, last zone seen) and repair broken tracks by stitching before counting.
- **Frame rate:** no traffic source gives a number. Only FAPS (measured, no figures read) says all tested trackers degrade when the frame rate drops. My **estimate**: keep ≥10 fps for fixed CCTV and drone; below ~5 fps a car at 50 km/h moves about one car length per frame (13.9 m/s ÷ 5 = 2.8 m vs a 4.5 m car), and IoU matching breaks. Test it on our clips by subsampling.
- Dense, occluded intersections: the strongest published evidence is on pedestrian/sports data, not vehicles. There is no vehicle-intersection head-to-head benchmark in what I found.

## 1. Top 5
1. **Roboflow `trackers` (Apache-2.0) + `supervision` LineZone/PolygonZone (MIT): REUSE PART.** Clean-room ByteTrack, OC-SORT, BoT-SORT, McByte, C-BIoU under Apache-2.0. This removes the AGPL problem on the **tracker** side (the detector is a separate question). It takes `supervision.Detections` directly, so any detector plugs in, and it has Optuna tuning and `trackers eval` (HOTA/CLEAR/IDF1). Sources: README and `line_zone.py`.
2. **BoT-SORT (MIT original) / ByteTrack (MIT original): START FROM.** The README table below (default params, measured by the library's maintainers on YOLOX detections) puts BoT-SORT above ByteTrack on all four datasets. A hovering drone jitters, so camera-motion compensation may matter; unproven on our clips. Ultralytics' built-in versions are AGPL (see item 5).
3. **Counting rule: `LineZone` confirmation + occlusion memory: START FROM for step 1.** `minimum_crossing_threshold` (consecutive frames on the far side) and `max_absent_frames` ("an object occluded while it crosses the line is still counted"). Set `max_absent_frames` equal to the tracker's lost buffer. For step 2, **BORROW IDEA** from arXiv 2607.10949 (entry/exit regions learned from track starts and ends; median classification error 3.4 % on 25 fixed cameras, measured, fixed CCTV only) and arXiv 2511.12342 (counting on the ground plane beats the image plane; abstract only). For a nadir drone clip the image already is close to the ground plane. For the oblique clip, project to the ground plane first.
4. **FastTracker (MIT, arXiv 2508.14370): REUSE PART / BORROW IDEA.** Built for multi-class vehicle scenes. It adds an occlusion-aware ReID and a road-structure-aware tracklet refinement using lane directions and crosswalks. The authors' own numbers (reported): HOTA 66.4 MOT17, 65.7 MOT20. Their vehicle benchmark is on Hugging Face. Only 170 stars. UNVERIFIED on our data. Ultralytics also ships a `fasttrack` preset.
5. **Ultralytics built-in trackers (botsort, bytetrack, ocsort, deepocsort, fasttrack, tracktrack, ultralytics-tracker): START FROM only if AGPL is acceptable.** They are already in the planned stack and the code is free to use under AGPL-3.0. The newest, `ultralytics-tracker` (arXiv 2612.14102, December 2026), is written by the vendor and claims the lead on IDF1/HOTA (reported, MOT17-style data, not traffic). **Flag AGPL.** BoxMOT is also **AGPL-3.0** (README + LICENSE): SKIP unless AGPL is accepted anyway.

Also noted: **SAM2MOT** (Apache-2.0) as a slow, offline second opinion (BORROW IDEA). Zero-shot on UAVDT-MOT test it beat ByteTrack with the same detector (MOTA/IDF1 55.6/74.4 vs 52.4/67.8 at iou0.5; measured by its authors). The authors state inference speed is its main limit; with no GPU, it is a poor fit for 24 h video.

## 2. Candidate table
Stars and push dates are from `gh api` on 2026-12-18.

| Candidate | Type / stage | Stars, last push, code licence | Metric, number | Hardware / data | Verdict |
|---|---|---|---|---|---|
| ByteTrack (2110.06864) | repo, track | 6865, 2024-06, MIT | HOTA 60.1 MOT17 / 73.0 SportsMOT / 84.0 SoccerNet / 53.3 DanceTrack (default, measured by `trackers` maintainers) | CPU-light association; detector dominates | START FROM (baseline) |
| BoT-SORT | repo, track | 1596, 2024-08, MIT | HOTA 63.7 / 73.8 / 84.5 / 57.8 (same table); +ReID 63.9 / 75.5 / 84.3 / 57.0 (default), tuned up to 88.4 SoccerNet | GMC for moving camera; ReID needs an encoder | START FROM |
| OC-SORT | repo, track | 1170, 2026-04, MIT | HOTA 61.9 / 71.7 / 78.4 / 54.1 | recovers lost tracks | REUSE PART (compare) |
| Deep OC-SORT | repo | 287, 2023-05, MIT | not read | needs ReID | BORROW IDEA (stale) |
| C-BIoU | in `trackers` | via roboflow/trackers, Apache-2.0 | HOTA 63.0 / 73.1 / 82.6 / 56.7 | fast, irregular motion | REUSE PART |
| McByte (2506.01373) | repo, track | 145, 2026-09, MIT | HOTA 64.1 / 76.5 / 85.0 / 67.2 (default; heavy: SAM + Cutie) | torch, SAM; slow | BORROW IDEA (pedestrian/sports data) |
| roboflow/trackers | library | 4040, 2026-12, Apache-2.0 | see above | pip; speaks `supervision.Detections` | REUSE PART |
| supervision LineZone/PolygonZone | library, count | 52081, 2026-12, MIT | no accuracy claim | CPU | START FROM |
| BoxMOT | library | 8348, 2026-12, **AGPL-3.0** | MOT17 ablation, SportsMOT, MMOT OBB tables | needs ultralytics | SKIP (AGPL; no traffic table seen) |
| Ultralytics trackers | library | 64340, 2026-12, **AGPL-3.0** | vendor claim only | already in plan | START FROM if AGPL is accepted |
| FastTracker (2508.14370) | repo+paper, track | 170, 2025-12, MIT | HOTA 66.4 MOT17, 65.7 MOT20 (authors, reported); vehicle benchmark | not read | REUSE PART (test) |
| TrackTrack (CVPR 2025) | repo | 149, 2025-09, MIT | not read | iterative assignment + track-aware init | BORROW IDEA |
| Hybrid-SORT | repo | 279, 2024-04, MIT | not read; used in a Hohhot drone-intersection paper (search summary only, UNVERIFIED) | | BORROW IDEA |
| SparseTrack | repo | 168, 2025-03, MIT | not read | crowded scenes | BORROW IDEA |
| StrongSORT | repo | 957, 2024-05, **GPL-3.0** | not read | | SKIP (GPL, old) |
| norfair | library | 2711, 2025-04, BSD-3 | no benchmark read | Kalman, any detector | BORROW IDEA (simple fallback) |
| MOTIP (2403.16848) | repo, CVPR 2025 | 591, 2026-07, Apache-2.0 | abstract says "state-of-the-art"; no numbers read | trained on domain data, GPU | SKIP for now (needs labelled tracks) |
| MOTRv2 | repo | 489, 2023-02, licence NOASSERTION | not read | | SKIP (stale, licence unclear) |
| SAM2MOT (2504.04519) | repo+paper, AAAI | 188, 2025-11, Apache-2.0 | UAVDT-MOT test MOTA/IDF1 55.6/74.4 (iou0.5), 66.1/79.3 (iou0.4), DanceTrack HOTA 75.8 (measured, authors) | big detector + SAM 2, slow | BORROW IDEA (offline check) |
| SAMURAI | repo | 7130, 2025-03, Apache-2.0 | single-object tracker; no paper read | | SKIP |
| Detector-integrated multi-cue (2611.00105) | paper, 2026-10 | no repo found | UAVDT MOTA 28.33, HOTA 31.16, IDF1 38.18 at 82.59 FPS; IDSW −58.4 % vs DeepSORT (reported) | YOLOv8n + heads | BORROW IDEA (shows how hard UAVDT is) |
| OA-SORT (2603.06034) | paper, CVPR 2026 | no repo checked | DanceTrack test HOTA 63.1 | plug-in for other trackers | BORROW IDEA |
| FAPS / FraMOT (2209.11404) | paper, 2022 | n/a | all tested trackers drop "dramatically" at changed frame rate (measured, no numbers read) | | BORROW IDEA (test low fps) |
| UA-DETRAC / TrafficMOT (2311.18839) / DynUAV (2603.05970) / VisDrone-MOT / UAVDT | datasets | licences not checked | tracking benchmarks, none with count error | | see tl-data scope |
| ROI vehicle counting (2604.12470) | paper, 2026-04 | n/a | "most videos 100 %" on UA-DETRAC, GRAM etc. (reported, abstract only) | | SKIP (clean benchmarks) |
| Visual-rhythm counting (2501.04534) | paper, SIBGRAPI | n/a | 99.15 % mean count accuracy, 3× faster than tracking (authors, one-direction flow) | | SKIP (needs unidirectional flow) |
| Geometric class-agnostic counter (2608.07643) | paper, 2026-08 | n/a | 91 % vs 37.5 % blob tracker in field; frame-rate and resolution floors (no numbers in abstract) | Raspberry Pi | BORROW IDEA (frame-rate floor) |
| Entry/exit region discovery (2607.10949) | paper, 2026-07 | n/a | median 3.4 % classification error, GEH 2.43 (measured) | fixed CCTV | BORROW IDEA (step 2) |
| Ground-plane projection (2511.12342) | paper, ITSC 2024 | n/a | better TMC than image plane; abstract only | | BORROW IDEA |
| UAV system with classical tracker (2509.04624) | paper, 2025-09 | n/a | MOTA 92.1 %, MOTP 93.7 %, ~200 m altitude (single source, UNVERIFIED) | | SKIP |
| Tracking Effort Measure (2212.08536) | paper | repo vpulab/MOT-evaluation | detector-independent tracker score | | BORROW IDEA (judge tracker apart from detector) |

## 3. Transfer notes from adjacent fields
- **Fish counting** (Byte-OCSORT, MDPI 2025, abstract read): merges ByteTrack two-stage matching into OC-SORT to cut ID switches in occluded, small-object scenes. Carries over: count by **unique track**, not per frame. Breaks: fish swim in all directions at a depth, vehicles stay on a lane graph. I did not read its count-error numbers.
- **Sports and pedestrian MOT** (McByte, OA-SORT): nearly all published tracker gains are measured on people (DanceTrack, SportsMOT, MOT17). Vehicles move linearly with little shape change, so linear-motion trackers (ByteTrack/OC-SORT) do well on them, but the pedestrian tables cannot predict vehicle count error.
- **Cell tracking and people counting at doors:** I looked and found no usable source (see section 4). Idea from general knowledge, not a source: counting at a door is a line-crossing problem with the same confirmation need.
- **Geometric counting** (2608.07643): when objects are known only as blobs, a line rule works on a Raspberry Pi, but it reports a frame-rate floor where vehicles "alias past the counting line". It supports a minimum fps for our line rule.
- **What breaks for us:** (1) the 12 CNAIR classes: a track must give one final class, so use **track-level class voting** across frames, not per-frame class. (2) Queues at a junction: stopped vehicles are close and occlude each other; tracks may swap IDs between cars at a stop line. (3) Drone nadir: small objects, vehicle top-down looks alike, so appearance ReID helps little; motion cues carry more. (4) 24 h footage includes night: no tracker evidence found.

## 4. Looked for and did not find
- Any study of **tracker count error vs HOTA/IDF1/MOTA** in traffic, people or fish (several searches, incl. arXiv API and web search).
- A **vehicle** benchmark that reports tracker **count error** for ByteTrack vs BoT-SORT vs OC-SORT at intersections or from drones.
- Traffic-specific numbers for **tracking at low frame rate** (only general MOT evidence).
- The count-error figures in the Byte-OCSORT fish paper (abstract only read).
- Cell-tracking comparisons of ByteTrack/OC-SORT (search found only the Cell Tracking Challenge as a benchmark name).
- Anything on **night** tracking, **trailers** (a vehicle plus trailer can be split into two tracks) or **animal-drawn** vehicles.
- Papers I did not open and therefore do not cite: StrongSORT, SparseTrack, Hybrid-SORT, TrackTrack papers, VisDrone-MOT / UAVMOT results.

## 5. Open questions and missing tools
- Our drone clips' fps, altitude and resolution are unknown; they decide whether a car is ~10 or ~100 px.
- Is AGPL acceptable? If yes, the Ultralytics trackers are simplest. If no, use `trackers` (Apache-2.0) with a permissive detector.
- Needed: a small **hand-counted evaluation clip set** and a script that reports count error per movement/category plus HOTA/IDF1 side by side. That produces the missing evidence on how metrics relate to count error. I suggest running ByteTrack, BoT-SORT, OC-SORT from `trackers` on the same detections.
- Tools: arXiv API rate-limits at about 20 requests (HTTP 429); Semantic Scholar forward walks were not done; papers were read as abstracts, not full text, except where the log says otherwise.

## Round 2 (2026-12-18)
Corrections to Round 1 first: (a) FAPS and 2608.07643 were abstract-only in Round 1; both are now read in full. (b) The "Hybrid-SORT in a Hohhot drone paper" line in the Round 1 table stays UNVERIFIED (search summary only). (c) FastTracker's own text and table disagree on its benchmark score (63.8/61.0 vs 64.4/61.5); I use the table.

### R2.1 arXiv 2511.12342 (ground plane): venue, tracker, count error
- **Venue/year:** arXiv v1 was posted 15 Nov 2025. The arXiv record's journal reference says "2024 IEEE ITSC, Edmonton, pp. 741-748". The PDF itself carries no venue stamp. So both tl-turns ("Nov 2025") and my "ITSC 2024" are right: ITSC 2024 paper, posted to arXiv Nov 2025. I take the venue from arXiv metadata only.
- **Pipeline:** InternImage detector + **ByteTrack**. They chose it from a comparison on their Region of York data that is "under review for another conference", so that evidence is not available to us.
- **Count error** (measured, mean absolute error over all movement classes; camera plane → ground plane):

| Dataset | entry-exit (EE) | direction | voting | max-likelihood (ML) |
|---|---|---|---|---|
| CityFlow | 16.0 → 14.0 % | 6.6 → 5.4 % | 7.8 → 7.9 % | 5.1 → 4.0 % |
| TransPlan | 17.7 → 14.3 % | 12.6 → 10.5 % | 14.2 → 13.8 % | 11.0 → 9.9 % |
| Region of York | n/a | 20.0 → 14.9 % | 38.2 → 38.2 % | 19.5 → 13.8 % |

- **What it means for us:** with the same tracker, the **counting rule** moves error from 16 % (entry/exit endpoints only) to 5 % (whole-track likelihood against learned movement prototypes). That is a bigger effect than any tracker swap in this report. Entry/exit-only (our planned step-2 rule) was the worst of the four. Fixed infrastructure cameras, not drones; ground-plane gain is 1-6 points.

### R2.2 Frame rate vs tracking and counting error
- **FAPS (2209.11404, measured, pedestrians MOT17/MOT20, source 25 fps):** frame rates tested 25, 12.5, 6.25, 3.1, 1.6, 1, 0.7, 0.5 fps. Per-fps values are only in plots, not text, so I have no per-fps numbers. Text: ByteTrack "drops significantly due to less reliable motion" at lower rates; at ≥6.25 fps (k ≤ 4) an appearance-based tracker was no better than ByteTrack in HOTA, i.e. appearance does not help at high rates. Averaged over all rates ByteTrack scores mHOTA 52.5 / mIDF1 61.3 on MOT17 and 43.5 / 49.9 on MOT20 (the FAPS method: 57.0 / 67.3 and 50.8 / 58.3). Pedestrians, so the thresholds do not transfer.
- **2608.07643 (measured, its own geometric line counter, fixed highway camera):** at 5 fps count error saturates near 40 % at every resolution; the cause is aliasing. Rule (their Eq. 7): fps ≥ Vmax [m/s] × s [px/m] / w [px], with w the counting-band thickness in pixels. 100 % on two short clips, 83.3-85.6 % on two long uncontrolled recordings.
- **Tracking-based baseline in the same paper** (Dahms blob tracker, 32 s clip, true count 51): 720p/30 fps 51; 480p/30 59 (+16 %); 120p/30 30; 720p/15 55 (+8 %); 480p/15 49; 120p/15 14. Count error is not monotone in fps or resolution: lowering them degrades association before detection. This is a blob tracker on one clip: indicative only.
- **Limit for us:** the Eq. 7 floor applies to rules that need an object seen inside a thin band. A tracker-based line rule (box centre changes side between frames) is less strict, but a track must still survive. My **estimate**: for tracker + line crossing, aim at displacement per frame under about a third of a car length: 50 km/h = 13.9 m/s, so 10 fps gives 1.4 m/frame (30 % of a 4.5 m car), 5 fps gives 2.8 m (62 %). So ≥10 fps for traffic at urban speeds; test by subsampling our own clips.

### R2.3 AI City 2020/2021 Track 1 (movement-specific counting)
| Year | Winner (S1 score) | Detector | Tracker | Counting rule |
|---|---|---|---|---|
| 2020 | Baidu, Liu et al. (0.9389; 2nd 0.9346, 3rd 0.9292) | Faster R-CNN R50 | DeepSORT variant (colour/motion/shape features, detection augmentation, Mahalanobis smoothing, single-object-tracker gap fill) | Hausdorff shape match to typical trajectories, + direction + spatial constraints |
| 2021 | Baidu-SYSU, Lu et al. (0.9467; 2nd HCMIU 0.9459) | PP-YOLO R50 | same DeepSORT family, ROI mask, track ended when Kalman prediction leaves ROI | same Hausdorff + angle |
- Overview papers (opened): in 2021 all top four used YOLO-family detectors and SORT-style trackers with IoU or colour/motion/shape cost, no CNN ReID. In 2020 DeepSORT was the most-used tracker; HCMUS showed plain IoU tracking is "simple yet very effective". Overview text: "in all cases, teams developed effective techniques that can merge broken trajectories and reduce identity switches", with no numbers and no named method. The winners' papers do not describe a tracklet-merging step; they use filters instead.
- **What the numbers say (measured by the winners, S1 effectiveness, a weighted nwRMSE-based score, not plain count error):** In 2020 Table 2, three tracking variants have the same MOTA (88.76 / 88.69 / 88.90 / 88.81) and ID switches fall 492 → 431 (-12 %), while Table 3 shows the counting rule changes S1 from 86.44 (start/end lines) to 92.06 (shape match) to 93.44 (with direction and spatial rules). Swapping Faster R-CNN for YOLOv3 changes S1 by 0.004. In 2021, ROI-mask filtering and ending tracks at the ROI boundary gave 86.44 → 92.06 (+5.6), and dropping short tracks and tracks last seen in the traffic-light wait zone gave → 93.44.
- **Take-away (estimate):** at intersections, **how a track becomes a count** (trajectory match + filters for fragments) mattered about 7 S1 points; tracker details changed ID switches by 12 % and MOTA by 0.1. Same direction as R2.1. These are fixed cameras, vehicles only, and the score is not our per-class count error.
- Not opened: top-4 papers other than the two winners; Gloudemans LBT-Count read for speed claim only (52 % faster than a tracking-by-detection counter, authors; 7th on the first half of the data).

### R2.4 FastTracker vehicle benchmark (Hugging Face)
- **Contents:** 12 videos, 800K boxes, 43.5 objects/frame, 9 classes, 1920×1080 at 30 fps, MOT-format ground truth (frame, id, box, conf, class, visibility). Scenes: day and night, left/right turn, occlusion, pedestrian crossing, far objects, tunnel. Card lists the camera view of none (no statement found about CCTV vs drone). Revised version March 2026 by a third party.
- **Licence:** card says `bigscience-openrail-m` (a RAIL licence with use restrictions; I did not read its text); code is MIT. Check before use. 711 downloads.
- **Results per tracker** (paper Table XI, authors' own, "internal benchmark"): ByteTrack MOTA 56.8 / HOTA 60.0 / IDF1 77.5 / IDs 533; StrongSORT 61.1 / 58.0 / 77.0 / 422; FeatureSORT 61.4 / 59.7 / 77.4 / 390; FastTracker 64.4 / 61.5 / 79.2 / 251. BoT-SORT and OC-SORT are not in the table. Gain over ByteTrack: +1.5 HOTA but -53 % ID switches (author-measured, single source: UNVERIFIED). Verdict: **useful only as a free test set with ID ground truth**; do not trust its rankings.

### R2.5 Same-detector tracker comparisons on vehicles, 2024-2026
| Source | Data / camera | Detector | ByteTrack | BoT-SORT | OC-SORT | Note |
|---|---|---|---|---|---|---|
| Sensors 2026, 26(21) 6815 (opened) | UA-DETRAC 40 test seqs, fixed | YOLO11-m, COCO weights, default params | HOTA .664 IDF1 .785 IDSW 998 | **HOTA .681 IDF1 .790 IDSW 662** | HOTA .667 IDF1 .773 IDSW 1853 | measured; also on 14 fixed-camera speed videos BoT-SORT keeps 83.8 % of vehicle pairs vs 70-75 % |
| drone-vehicle-tracking repo (opened) | VisDrone val, drone (panning) | YOLO11s COCO, cached boxes, no ReID | HOTA 45.1 IDF1 52.6 IDsw 360 | **50.8 / 60.6 / 161** | 44.6 / 51.6 / 416 | 0 stars, one author, AGPL-3.0: UNVERIFIED, but the numbers are in the README tables |
- **Mechanism, drone repo (author-measured):** BoT-SORT without camera-motion compensation scores 45.6 HOTA (same as ByteTrack); Deep OC-SORT with it scores 49.3. The author says with a still camera trackers behave about the same. So the gain is **camera-motion compensation**. This matters: **if our drone hovers still, the BoT-SORT advantage may mostly disappear**; for a hand-held or drifting drone it applies. On fixed UA-DETRAC BoT-SORT still wins, mainly in ID switches (662 vs 998 vs 1853); the paper does not give the reason.
- OC-SORT had the **most** ID switches on UA-DETRAC (1853), contrary to its reputation; its default confidence gating there was changed (0.1) and it ran from BoxMOT (AGPL), so setup differences could matter.
- No table found for **UAVDT** with all three trackers on one detector; SAM2MOT (R1) gives ByteTrack vs its own method only. Not found: any 2024-2026 count-error table for these trackers.

### R2 summary for the Top 5
1. The tracker order BoT-SORT > ByteTrack ≈ OC-SORT is supported on two vehicle sets (fixed UA-DETRAC; panning drone VisDrone), but the drone gain is tied to camera motion. Keep BoT-SORT with `gmc_method` as a switch, and measure with it on and off.
2. The counting rule moves error more than the tracker does (R2.1: 16 % → 5 %; R2.3: +7 S1 points vs ±0.1 MOTA). Step 2 should use whole-track matching to movement prototypes plus fragment filters, with entry/exit only as the fallback. We have only the two drone clips to learn prototypes from, so the prototypes can be drawn by hand as AI City teams did.
3. Frame rate: keep ≥10 fps (estimate); do not drop below ~5 fps for counting (measured floor in 2608.07643 for a different counter).
