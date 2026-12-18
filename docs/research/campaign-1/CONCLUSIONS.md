# Conclusions, campaign 1: automatic traffic and turning-movement counts from video

Orchestrator, 2026-12-18. Built from seven worker reports (`reports/`, 407 reading-log lines in total), one follow-up
round each, and the orchestrator's own re-checks (`verification.md`). Read with
[PROJECT-UNDERSTANDING.md](PROJECT-UNDERSTANDING.md) and [triage.md](triage.md).

Only three kinds of statement appear here:
- **[published]** a source states it (rules, licences, specs, claims);
- **[measured]** someone measured it, named with its source; ✓ = the orchestrator reopened the source;
- **[estimate]** our reasoning, not measured.

Nobody on the team has measured anything yet. Every number below comes from someone else's data, almost none of it
from a Romanian T-junction filmed by drone.

## The one-paragraph answer

Keep the planned pipeline shape: detector → tracker → counting rule → event log. Make the counting rule the main
engineering effort, and measure everything against a hand count before choosing models. The published evidence points
to the counting rule, not the detector or tracker, as the place where count error is won or lost:
- With the same detector and tracker, entry/exit zones gave 16.0 % mean TMC error, against 5.1 % for whole-track
  matching to movement prototypes (2511.12342 ✓).
- Merging broken tracks added 6.87 effectiveness points (Wang 2020 ✓).
- Tracker variants changed MOTA by about 0.1 (tl-track).

For a stack we can ship closed-source, the permissive chain is supervision (MIT) + roboflow/trackers (Apache-2.0) +
RF-DETR N/S/M/L (Apache-2.0) ✓. Ultralytics stays usable for the research prototype, but it is AGPL ✓.

## Proposed starting architecture

```text
video (drone clip or CCTV file)
 → [stabilise: register each frame to the first; stabilo (MIT) or OpenCV homography]   drone only
 → detector (RF-DETR-S/M fine-tuned; YOLO26 baseline beside it; SAHI slices for nadir if small vehicles are missed)
 → tracker (roboflow/trackers BoT-SORT, CMC on/off as a switch; ByteTrack as control)
 → track repair (join fragments: gap ≤ ~2 s, position and velocity consistent)            [estimate thresholds]
 → class per track (vote over frames with large, unoccluded boxes; top-2 margin → "needs review")
 → movement per track (step 2: zone pair as baseline → prototype-trajectory matching on the ground plane;
                       step 1: LineZone with crossing threshold and absent-frame memory)
 → reject bin ("unassigned / review": partial tracks, U-turns, low score)
 → event log (id, t_in, t_out, class, class_confidence, from, to, flags)   ← the repo's contract
 → aggregation per interval → Excel copy of Raport_zilnic.xlsx + review video
```

Site config: zones, lines, movement prototypes drawn by hand per site, and the class map. This matches the repo's
fixed decisions. Movement prototypes are the one new config field.

## Stage by stage

### 1. Detect
- **First:** RF-DETR-S or -M (Apache-2.0 for N/S/M/L; avoid the `rfdetr[plus]` sizes, which are PML 1.0 ✓).
  - Run COCO-pretrained first, then fine-tune on our frames.
  - Keep Ultralytics YOLO26 as the baseline in the same scoring script. The repo already plans it; it is AGPL ✓.
- **Fallback:** D-FINE COCO-only checkpoints (52.3 AP for M ✓; the Objects365 checkpoints are not commercially
  cleared ✓) or RT-DETRv4 (Apache-2.0 ✓, but its DINOv3 teacher licence is an open question).
- **Expected accuracy:**
  - [measured] COCO AP 53.0 (S) and 54.7 (M) on a T4 GPU ✓.
  - [measured, single community uploader, UNVERIFIED] VisDrone, the closest public drone set: RF-DETR-M mAP50 39.6.
    Per-class AP50 for RT-DETRv4-L: car 83.5, van 51.4, truck 58.1, bus 71.9 (tl-detect, tl-adapt).
  - Van and truck are the weak classes in every model.
  - [measured] Cross-camera shift is large. Trained on UA-DETRAC, RT-DETRv2-X scores 0.336 mAP50:95 on new CCTV
    cameras, against 0.838 in-domain (BMD-45 ✓).
  - [measured] Fine-tuning on a mismatched dataset can be worse than not fine-tuning at all: 37.86 against 64.8
    (2204.07442 ✓).
- **Experiment that settles it:** on one hand-counted drone clip, compare YOLO26 and RF-DETR-S/M, each COCO-pretrained
  and each fine-tuned on 0/25/50/100/200 corrected frames from the other clip. Score missed and duplicated vehicles
  and count error per movement × class, not mAP.
- **Data:** a few hundred corrected frames per camera setup [estimate]. Nobody has measured this for a new
  intersection. Analogues:
  - satellite video: 5 images gave F1 0.81 (tl-adapt, worker);
  - camera traps: about 150 crops per class matched full data (worker).
- **Licence:** use CC BY 4.0 drone sets for warm-up: Roundabout Aerial Images and Aerial Multi-Vehicle Detection ✓.
  VisDrone, UA-DETRAC and UAVDT have no authors' licence text, so use them for research benchmarking only (✓ repo
  licence null). MIO-TCD, inD and DOTA are non-commercial.

### 2. Classify (the 12 CNAIR categories)
- **Published rules (AND 557-2025 ✓):**
  - The 12 categories are unchanged from 2019 (tl-practice).
  - When unsure between category 4 and category 5, record category 5 ✓.
  - Tractors with or without a trailer count as one line.
  - Minibuses over 8+1 seats count as buses.
  - Animal-drawn vehicles are not counted on motorways, expressways or European national roads ✓.
- **First:** split the work in two stages, as the camera-trap pattern does (tl-adapt).
  - The detector uses coarse visual classes: two-wheeler, car, van/minibus, light truck, rigid truck, articulated,
    bus, tractor/agricultural, trailer as a part, animal-drawn.
  - A track-level vote plus rules map them to CNAIR: trailer attached → 10 or 11; doubt 4/5 → 5.
  - When the vote is close, the track gets "needs review". Report the confusable groups (3+8, 4+5, 6+7) merged as
    well as split.
- **Fallback:** a crop classifier on DINOv2 features, Apache-2.0 (tl-adapt), for the van, minibus and light-truck
  boundary.
- **Expected accuracy:** none is published for the CNAIR scheme.
  - [measured, side-view roadside cameras, about 7k images, same site] An FHWA 13-class detector reached mAP@50
    0.979 (WSDOT report, tl-detect).
  - [measured] Axle counting from side views: 92 % on long vehicles (TRAX, tl-detect).
  - A nadir view shows no axles and no seats [estimate]. Classes 5-7 and 3-vs-4 must come from length, width and the
    oblique view, or go to review.
- **Experiment:** confusion matrix on the hand count's class labels, once per view (nadir and oblique). The view that
  separates 4/5/6/7 better decides the filming spec.
- **Data:** no public set labels tractors, animal-drawn carts or trailers on European roads (tl-data, looked for).
  FLUID and TRANSSET have a trailer class, but their licences are unclear. So rare classes need our own footage, a
  rule and the review path.

### 3. Track
- **First:** roboflow/trackers BoT-SORT (Apache-2.0 ✓), with ByteTrack as the control.
  - [measured] UA-DETRAC with the same YOLO11-m detector: BoT-SORT HOTA .681 and 662 ID switches; ByteTrack .664 and
    998; OC-SORT .667 and 1,853 (Sensors 2026, tl-track, worker).
  - [measured, single author] On drone video the BoT-SORT gain comes from camera-motion compensation. On static
    footage the trackers tie.
- **Fallback:** Ultralytics' built-in trackers (AGPL).
- **Frame rate:** at least 10 fps [estimate: 50 km/h moves a car 1.4 m per frame]. [measured] One line counter
  (2608.07643) saturated near 40 % error at 5 fps.
- **Experiment:** subsample our clips to 25, 10 and 5 fps, run BoT-SORT with CMC on and off and ByteTrack, and report
  fragments per true vehicle and count error. HOTA and IDF1 are diagnostics only: no source links them to count
  error (tl-track, looked for).

### 4. Turn-count
- **First (baseline, already planned):** entry/exit zones with the first-entry and last-exit rule, after stabilising
  the video.
  - Add fragment joining and a reject bin from day one.
  - OTAnalytics counts a track by its longest (entry, exit) pair. It has no fragment joining (tl-oss read the code; it
    is GPL, so copy the idea only).
- **Next:** whole-track matching to hand-drawn movement prototypes (direction or max-likelihood), on the ground plane
  for the oblique view.
  - [measured ✓] Mean absolute TMC error on CityFlow (training partition): entry/exit 16.0→14.0 %, direction
    6.6→5.4 %, max-likelihood 5.1→4.0 % (camera plane → ground plane). TransPlan: max-likelihood 11.0→9.9 %.
  - No code was published for this method, so we reimplement it. Six movements make the prototypes cheap to draw.
- **Expected accuracy:**
  - [measured] Drone TMC with off-the-shelf tracking (PolyU, 223 vehicles): 91.9 % overall; through 90.9, left 94.4,
    right 90.2. Every error was an undercount, from occlusion, ID switches, van/car confusion and drone shake.
  - [measured] Louisiana LTRC 2026, drone and CCTV: micro-F1 97.35-100 % over 9 scenes, no per-class numbers
    (tl-oss, worker).
  - [measured] Unsupervised entry/exit regions: median error 3.4 %, GEH 2.43 (2607.10949 ✓). That method needs clips
    of 60 minutes or more, so it suits step-1 CCTV later, not the short drone clips.
- **U-turns and roundabouts:** no published error number was found. Log entry leg = exit leg as "U-turn/other"
  rather than dropping it.
- **Experiment:** on the hand-counted clip, compare four rules, each with and without fragment joining: zone pair,
  zone pair with the longest pair, direction prototypes, likelihood prototypes. Report error per movement and per
  class.

### 5. Generalise and adapt
- **First:** at each new site, pre-label frames offline on Colab, have a human correct them in self-hosted CVAT, and
  fine-tune the small detector. Choose frames that cover day, night and every class (active-learning style).
  - Pre-labellers: SAM 3 with a box exemplar, or OWLv2.
  - [measured ✓] SAM 3 on the aerial-maritime-drone set: 20.9 AP at 0-shot, 39.1 at 10-shot.
  - [measured] Grounding DINO is close to useless zero-shot on vehicles: 0.13 mAP50:95 on CCTV (BMD-45 ✓) and
    0.5-5.5 AP50 on overhead views (tl-adapt).
- **Never in the counting loop:** VLMs and open-vocabulary detectors. VLMs "cannot reliably count in complex scenes"
  (tl-adapt, worker), and the best VLM scored 57 % on traffic VideoQA.
- **Licence:**
  - The SAM License is custom: limited and non-transferable, with an indemnity to Meta, terms Meta may change, and
    gated weights (tl-adapt read the text). Using it for offline labelling is the low-risk path.
  - Grounding DINO and OWLv2 are Apache-2.0; Florence-2 is MIT (worker).
  - CVAT Community is free, but its SAM 2 tracker is paid (Enterprise) (worker).
- **Experiment:** a label-budget curve of 0/25/50/100/200 frames on site A, tested on a held-out clip from site A and
  on site B (the other camera view).

### 6. Deploy and validate
- **Hardware:**
  - Dev box: offline batch processing on CPU with OpenVINO INT8.
  - [estimate] Between 7-20 fps (RF-DETR-N) and 50-100 fps (YOLO-nano INT8 with the iGPU), so 24 h at 10 fps takes
    hours, which is fine for post-processing.
  - [measured, vendor] Core Ultra CPU: YOLO26n 14.4 ms FP32. EPYC with OpenVINO: RF-DETR-N 44.9 ms.
  - Train on Colab or Kaggle.
  - Field box, if one is ever needed: [measured, vendor] Jetson Orin Nano Super runs YOLO26n in 4.6 ms; Raspberry
    Pi 5 CPU takes about 90 ms (tl-practice).
- **Experiment:** export to OpenVINO on the dev box, run one minute of video, and record ms per frame for each
  candidate detector. That one benchmark replaces both estimates above.
- **Validation protocol:** ground truth is a timestamped manual video log made by two people (NYSDOT ✓ via VDOT;
  VDOT ✓). Report per class, per movement and per interval: bias, WAPE and Bland-Altman limits. Use GEH only on
  hourly volumes.
- **Privacy:**
  - The counts are anonymous; the footage is not.
  - The Romanian DPIA list (ANSPDCP 174/2018) includes large-scale monitoring of public areas (worker).
  - Write a DPIA screening note. Keep raw video for a short time, blur the review video and never read plates.
  - A cloud GPU or a vendor cross-check needs blurred footage or a processor agreement.
  - EU drones: at most 120 m in the open category, and operators must register a drone that carries a camera
    (EU 2019/947, worker).

## Accuracy target to beat (draft for the engineer to confirm)

No Romanian accuracy rule exists for counts (tl-practice, tl-data: AND 557 says how to tally, not how accurately).
Published acceptance rules:
- **NYSDOT** [published ✓ via VDOT]: at least 95 % on total volume, 90 % on each class bin with 30 or more vehicles an
  hour, 75 % on smaller bins. One failing bin fails the test. Ground truth is checked by two reviewers.
- **VDOT 2026** [published ✓]: a 5 % error target.
- **Queensland MRTS251** [published ✓]: volume ±2 / ±5 / ±10 % and classification above 95 / 90 / 85 % for Levels
  A / B / C. A temporary 12-bin classifier must meet Level B.
- **Vendors** [published claims]: "95 %+" (Miovision, GoodVision, DataFromSky), validated by their own staff, with a
  human technician per video at Miovision. None publishes per-movement or per-class numbers.

**Proposed target** [estimate, adapted from the above]. Per clip and per movement:
- total |error| ≤ 5 %;
- classes with 30 or more vehicles in the period: ≥ 90 %;
- smaller classes: ≥ 75 % or ≤ 5 vehicles absolute;
- rare CNAIR classes 9-12: reported as counts and always reviewed.

Measure two humans on the same clip as well. The machine should be no worse than the second human.

## First dataset and first benchmark

- **First evaluation data:** the engineer's two drone clips, hand-counted once into the event-log format (repo M3).
  No public set has per-movement ground truth we may use: AI City Track 1 is closed and its terms cover trained
  models (tl-data). This is the benchmark.
- **First training and warm-up data:** our own corrected frames, plus Roundabout Aerial Images (15,474 frames) and
  Aerial Multi-Vehicle Detection (9,048 top-down images), both CC BY 4.0 ✓.
- **Counting-logic test without video:** Swiss roundabout trajectories (CC BY 4.0 ✓).

## Risks
1. **Classes the camera cannot see.** Axles, mass and seats cannot be seen from nadir. Classes 3/4/5/6/7 may never
   reach 90 % from the drone views. Mitigations: merged groups, the doubt rule and review.
2. **Too little evaluation data.** Two short clips give few vehicles per movement × class, so per-cell percentages
   will be noisy. Use absolute tolerances and get more footage early (filming spec).
3. **Domain shift.** Every new camera or site loses a large part of its accuracy without its own labels (BMD-45 ✓).
   A label budget per site is not optional.
4. **Licences.** The pipeline must avoid an AGPL detector or tracker if it is to be sold. Dataset terms may reach
   into trained weights (AI City, possibly VisDrone).
5. **Drone shake and partial tracks.** These cause systematic undercounts (PolyU).
6. **Night and weather.** No CCTV night evidence is usable for us. One driving-camera study (2611.00071, worker)
   reported performance falls of up to 63 % at night. Step 1 covers 24 h, so night clips must be tested separately.

## Questions only the owner (or the engineer) can answer
1. Target camera: drone clips, fixed CCTV, or both? §1 says CCTV; the repo says drone for step 2.
2. Class list: the 12 CNAIR classes (repo), or §1's list with pedestrians? Who confirms the mapping and the merged
   groups with the engineer?
3. Commercial use: will this be sold or used inside a company? That decides AGPL (Ultralytics) against the permissive
   chain, and whether VisDrone, UA-DETRAC or AI City data may be used at all.
4. The acceptance table: will the engineer sign the draft target above, or give his own?
5. Footage: were the two clips filmed at the same time? What are their resolution, fps, drone height and drone class?
   Can more footage be filmed to a spec (lower altitude, oblique angle below 55°, night)?
6. Privacy: who is the controller? May footage go to Colab, Kaggle or a vendor (DataFromSky) for a cross-check?
7. Generality: are many intersection types a goal now, or after the T-junction works?

## Gaps in this research
- Two documents were never obtained: NCHRP IDEA 177 and the German BASt TLS tolerances.
- No independent per-movement test of any named commercial product was found.
- No measured vehicle inter-observer (human) error was found.
- No study of count error against frame rate for traffic, and none relating HOTA or IDF1 to count error, was found.
- Workers worked fast: Round 1 took 4-13 minutes, not 60. Coverage is broad but not exhaustive. Reading logs:
  tl-turns 32 lines, tl-oss 121.
