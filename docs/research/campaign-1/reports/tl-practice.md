# tl-practice (S6): validation standards, hardware, privacy

Date 2026-12-18. Honest effort note: wall clock was about 9 minutes (01:41 to 01:50), not 60. I opened about 40 sources
(see the log; ~12 more were blocked or only seen as search summaries and are marked). Depth is good on validation practice and
hardware, thin on drone law and Romanian data-protection practice. Round 2 can fill those.

## Answer (scope question)
- **Accuracy to replace the human count:** no Romanian rule gives one (AND 557 describes how to tally, not how accurate; CNAIR 2026
  pages state none). Peer practice (US DOTs, reported through the VDOT 2026 report): total volume **>= 90-95 %**, per class **>= 90 %
  for classes with >= 30 veh/h, ~75 % for rarer ones** (NYSDOT), one failing class fails the test. VDOT's own target is **5 % error**.
  Test on >= 24 h incl. night, against a two-person manual video count. For a drone clip the sample is small, so use an
  absolute floor (a few vehicles) as VDOT does. **Ask the engineer to sign an acceptance table; do not invent one.**
- **How it is measured:** per class, per movement, per time bin, against a manual video count (not live tally); report bias, WAPE
  and Bland-Altman limits; GEH (< 5 for >= 85 % of movements) is a UK/US modelling criterion, usable only on hourly volumes.
- **Hardware:** the dev box (no GPU) can run a small detector offline: estimate **10-25 ms per frame** with OpenVINO INT8/FP32
  (no measurement for this CPU exists; nearest are Core Ultra figures). A 24 h video at 5-10 fps is a **batch job of hours**, fine.
  Field box: Jetson Orin Nano Super does YOLO26n in ~4.6 ms (TensorRT FP16, inference only). Raspberry Pi 5 CPU is too slow
  (~90 ms per frame for YOLO26n). **Ultralytics weights on any box we ship need an Enterprise licence unless we open-source.**
- **GDPR:** counts are anonymous; the footage is not (people, plates). Steps: decide controller and purpose, no plate reading,
  short documented retention of raw video, blur the review video, screen for a DPIA, processor terms for cloud GPUs. Not legal advice.

## 1. Top 5
1. **VDOT 26-R53 "Standardized Acceptance Framework for Traffic Count Devices" (2026)** - BORROW IDEA (use as our validation
   protocol): 5 % target from a user survey, ground truth = timestamped manual video log, 15-min bins, `Emax = max(T x volume, Tmin)`,
   WAPE + Kruskal-Wallis + Bland-Altman, 24 h test, rare classes need longer windows. Measured by authors on a video detector pilot
   (device unnamed). Source: https://vtrc.virginia.gov/media/vtrc/vtrc-pdf/vtrc-pdf/26-R53.pdf
2. **AND 557 (census instructions), Annex 1 and tally rules** - START FROM for class definitions and counting conventions. The
   12 categories in the repo match the 2020-census edition (AND 557-2019). Rules a camera pipeline must copy: tractors with or without
   trailer are one line; microbuses over 8+1 seats go to buses; caravans or trailers towed by coaches are not counted separately;
   cranes and workshops go by axles; animal-drawn is not counted on motorways or European national roads. The 2026 edition
   (AND 557/2025) was **not** read: verify. https://lege5.ro/Gratuit/gm2tkojwgazq/ (AND 557-2019)
3. **EDPB Guidelines 3/2019 (v2.0) + GDPR Art 35 / Recital 26** - START FROM for privacy. https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_201903_video_devices_en_0.pdf
4. **Ultralytics benchmark pages (OpenVINO, Jetson, Raspberry Pi) + licence page** - REUSE for sizing; measured by Ultralytics on
   YOLO26. https://docs.ultralytics.com/integrations/openvino/ , https://docs.ultralytics.com/guides/nvidia-jetson/
5. **Songdo drone paper (TR-C, 2025)** - BORROW IDEA for drone capture: 140-150 m nadir, 4K 29.97 fps, 1920 px input, 13 ground
   control points; authors say motorcycles and bicycles are hard at that height. https://arxiv.org/html/2411.02136v3

## 2. Candidates (compact; fields per brief)
| Item | Type | What / evidence | Stage | Metric and number (mark) | HW / licence / cost | Verdict |
|---|---|---|---|---|---|---|
| VDOT 26-R53 | report 2026 | acceptance protocol, 8 steps | validate | 5 % threshold (survey); FDOT 95 % volume, NYSDOT 95/90/75 %, GDOT 90 % (all **reported** via VDOT review, UNVERIFIED at source) | free PDF | BORROW |
| NYSDOT / FDOT / GDOT rules | agency rules | seen only inside VDOT review | validate | see above; NYSDOT: >=2 non-consecutive hours day, night, adverse; two people check truth | n/a | BORROW, UNVERIFIED |
| AND 557 (2019 text; 2025 not read) | norm | 12 classes, manual tally per hour | classify | no accuracy figure | free | START FROM |
| GEH / DMRB / TxDOT 13.5.2.3 | criterion | GEH<5 for 85 % of hourly volumes (DMRB via Wikipedia, secondary); TxDOT <3 state, <5 for 85 % local | validate | **modelling** criterion; clip totals can't be compared with hourly rules | free | BORROW with care |
| Shoup 2013 (Purdue), manual TMC reliability | paper (abstract only) | humans improve with practice; no device best | validate | numbers not in abstract: **not found** | n/a | BORROW IDEA: measure human baseline |
| Berkeley SF pedestrian counts | paper (abstract) | manual counts under-count vs video, 8-25 % (**measured**, pedestrians) | validate | | | BORROW IDEA |
| Vendor claims: Miovision, GoodVision 95 %+, DataFromSky 98-100 %, RetailNext 95-99 % | vendor | claims without method (**reported**) | benchmark | independent DFS test (arXiv 2404.17212): good in bird-eye view, "significant errors" in other setups (no numbers in abstract) | | do not use as target |
| Ultralytics YOLO26 on OpenVINO | doc | CPU/iGPU/NPU latency | deploy | Core Ultra X7 358H CPU YOLO26n 14.4 ms FP32, 10.0 INT8, iGPU 4.1 ms (**measured**, inference only) | AGPL-3.0 code and weights; Enterprise licence for closed use (price not on page) | REUSE sizing |
| Ultralytics on Jetson Orin Nano Super | doc | TensorRT | deploy | YOLO26n FP16 4.57 ms, INT8 3.80, s FP16 7.17, m 13.59 (**measured**, no pre/post) | board price not checked; same licence | REUSE |
| Ultralytics on Raspberry Pi | doc | CPU only | deploy | YOLO26n OpenVINO 93 ms (**measured**, board not confirmed in extract) | | SKIP for real time |
| Hailo-8 (Pi 5 + Hailo-8 via Seeed wiki) | product + vendor wiki | 26 TOPS | deploy | YOLOv8 720p: 1 stream 39.8 fps Gen2 / 77 fps Gen3; 8 streams ~3.9 / 8.1 fps each (**vendor**, detection only) | Hailo examples repo MIT, 960 stars, last push 2026-01-25; Hailo compiler/model licence not checked | BORROW IDEA, UNVERIFIED |
| Coral Edge TPU | product | benchmarks only MobileNet/SSD | deploy | no YOLO figures | | SKIP |
| ONNX Runtime + OpenVINO EP | doc | built-in EP deprecated, use plugin EP | deploy | | MIT/Apache not checked | REUSE (note deprecation) |
| roboflow/supervision | repo | lines, zones | count | 52,081 stars, push 2026-12-17, MIT | | REUSE |
| Songdo 2411.02136 | paper TR-C | drone, 20 intersections | detect/track | 4 classes only; no count error here | 4K, YOLOv8s at 1920 | BORROW IDEA |
| Politecnico MSc thesis | thesis | altitude 30-80 m | track | IDF1 falls with altitude (0.70 at 50 m to 0.30 at 80 m, ByteTrack, one scene); table inconsistent | | low reliability |
| inD dataset 1911.07602 | dataset | German intersections | train | licence not read here (repo says non-commercial) | | not for us |
| NTU frame-skipping paper (EasyChair LKNQ) | paper | cars fine, motorcycles degrade when frames skipped | track | no number read | | BORROW IDEA: do not drop below ~10 fps untested |
| Raspberry-class geometric counter 2608.07643 | paper 2026 | line counter, no detector | count | field 91 % vs 37.5 % blob; frame-rate floor and resolution floor reported | SBC | BORROW IDEA (fallback, 1 stage only) |
| Snapshot Serengeti 1703.05830 | paper | camera-trap counts | adjacent | >93.8 % species; confident-only subset reaches volunteer level | | adjacent |

## 3. Transfer notes
- **Medical / lab counting:** report **limits of agreement** (bias +/- 1.96 SD of differences) and decide the acceptable range *before*
  testing; correlation alone hides bias. Breaks: traffic counts are Poisson-like, so use relative or WAPE plus an absolute floor.
- **Retail and footfall:** vendors audit manually at install (RetailNext). Only vendor claims were found; no standard. Lesson:
  re-validate after any camera move.
- **Wildlife camera traps:** report recall per rare class and use a confidence threshold to send doubtful cases to a human
  (human-in-the-loop): the same "flag for manual review" path the repo already plans for rare classes.
- **Human baseline:** the only measured manual-count error found is for pedestrians (8-25 % under-count). For vehicles: **not found**.
  Plan our own: two people count the same 1 h clip, report their disagreement.
- **Frame rate and resolution:** no controlled ByteTrack count-vs-fps study found. Evidence is that small, fast classes
  (motorcycles) break first when frames are skipped (NTU paper) and that a resolution and frame-rate floor exists (2608.07643).
  **Estimate:** test 25, 10 and 5 fps on our own clips; do not assume 5 fps.
- **Drone height:** 140-150 m nadir (Songdo) loses bicycles and motorcycles; the Politecnico thesis (weak) shows tracking falling
  from 50 m to 80 m. For a CNAIR class list that includes bicycle+motorcycle and tractors, **lower is better**; the legal cap is
  120 m in the EU open category (seen only in search summaries, UNVERIFIED). No source gave a ground-sampling-distance target.
  Nadir sees no axles and hides plates; oblique shows sides (axle count, trailers) but occludes.
- **What breaks for us:** every US figure assumes lane-based detectors counting at a line; turning movements and the CNAIR axle/mass
  classes have **no** published acceptance standard.

## 4. Looked for and not found
- Any Romanian or CNAIR accuracy requirement for counts; the text of AND 557/2025 (only the 2019 edition read).
- Vehicle manual-count error rates and inter-observer studies (Shoup 2013 numbers are behind the abstract).
- FHWA TMG 2022 text (fhwa.dot.gov timed out), Huynh 2021 survey (ROSAP Access Denied), NCHRP IDEA 177 and the Georgia 2015
  report (not opened). Their numbers appear above only where marked UNVERIFIED.
- Drone law text (EASA, EUR-Lex, AACR all blocked or empty). Romanian DPIA list (ANSPDCP Decision 174/2018) not opened.
- Benchmarks for the actual dev CPU (i5-12450H); counting accuracy versus fps; any dataset with ground-truth turning counts (S4).
- A price for the Ultralytics Enterprise licence (page shows none).

## 5. Open questions and missing tools
1. For the owner: who is the controller and will the output be used commercially (decides AGPL vs Enterprise licence)?
2. The engineer must state his acceptance numbers per class and movement; propose the VDOT/NYSDOT-style table above as the draft.
3. Is the 2026 AND 557/2025 class list identical to the 2019 one? (Annex needs reading from Monitorul Oficial.)
4. Will footage leave the EU (Colab, Kaggle)? If it has people or plates, that needs a processor agreement or blurring first.
5. Need a benchmark run: `yolo export format=openvino int8=True` on the dev box, 1 min of video, report ms/frame (S6 follow-up).
6. A person (DPO or lawyer) must confirm the DPIA and retention decisions; I give directions, not legal advice.
7. EDPB's "72 hours" is a security-camera benchmark, not a rule for traffic studies; we need to document our own retention.

## Round 2
Effort note: Round 2 took about 5 minutes of wall clock (01:50 to 01:53), not 30; the sources opened fast, but I did not stretch the time. 15 more sources opened or tried (log "Round 2").

### R2.1 AND 557-2025 vs the 2019 text: classes did not change
- I read the 2025 text myself (infodosar.ro mirror of Monitorul Oficial 1198, 24 Dec 2025, orders 2.146/2.010). Annex 1 has **the same 12 categories and the same sub-types** as the 2019 text I read earlier (compared item by item: 1 bicycles, motorcycles, mopeds, scooters, e-scooters; 2 cars; 3 microbuses <= 8+1; 4 <= 3.5 t; 5 trucks 2 axles; 6 trucks 3-4 axles; 7 articulated/>4 axles; 8 buses; 9 tractors and construction machines; 10 trucks 2-4 axles with trailer; 11 <= 3.5 t with trailer; 12 animal-drawn). Tally conventions (tractor with or without trailer = one line; microbus > 8+1 = bus) are also unchanged.
- The preamble names one change only: the **2026 calendar**, aligned with AND 602/2012 (traffic investigation methods). So the 2019-text rules I cited stand. Not compared: 2025 articles on hours per day and form layout (not needed for classes).
- Note for the project: **class 9 includes construction machinery and agricultural implements**, class 1 includes e-scooters, and class 10 is only "2-4 axle truck with trailer" (a tractor-trailer in class 7 is the articulated type). These are the rules a detector's labels must be mapped onto; they are about axle counts a nadir drone cannot see.

### R2.2 Measured manual-count error for vehicles: still no solid number
- **Found, measured:** pedestrians only (San Francisco: sheets and clickers under-count 8-25 % against video; already in Round 1).
- **Found, UNVERIFIED (search summaries only):** a video classified-count study reports counting errors usually < 1 % but classification errors 4-5 % on average, blamed on judging length from video (heterogeneous traffic); tablet-counting work uses the average of two manual counts as truth when the two agree within a tolerance; a LiDAR study found the classifier, not the manual reference, wrong in 571 of 677 disagreements (OSU Lee and Coifman 2015). I could not open them.
- **Blocked:** Shoup et al. 2013 (Purdue) numbers; Huynh 2021; FHWA TMG.
- **What the standards do instead:** they do not claim a human error rate. NYSDOT (read at source) requires **two reviewers** and a re-count when the reviewers disagree beyond a threshold (the threshold itself is not in the document); VDOT uses a re-verified manual log as truth. Practical rule for us: **measure our own human baseline** (two people count the same 60-minute clip, report per-class disagreement) and make the machine's acceptance bar "no worse than the second human, within the engineer's table".

### R2.3 UK and European acceptance rules for classified counts
- **UK DfT** (read, official statistics background report): roadside 12-hour (07:00-19:00) counts by trained enumerators or by cameras counted later; ~300 permanent ATCs; validation by comparison with averages and past data. **No numeric accuracy tolerance for counts or classes is given.** National Highways / TRL: no accuracy specification found (search only, not opened).
- **Germany BASt TLS (2012):** device approval tests exist and loop criteria were carried over to radar/infrared (summary); BASt pages did not load. **8+1 classes and tolerances not read.** Open item.
- **Queensland MRTS251 (March 2025), read:** the clearest written acceptance rule found. Volume +/-2 % (A), +/-5 % (B), +/-10 % (C); classification accuracy >95 / >90 / >85 %; a 12-bin permanent classifier must meet Level A, a temporary one Level B. Same metric style as NYSDOT. A companion spec for bike/pedestrian counters adds **missed and false-event rates <= 10 % and micro and macro F1 >= 0.85**, a good template for rare classes (macro F1 exposes them).
- **NYSDOT standards (primary text, confirms VDOT's quote):** per test hour volume >= 95 %, each class bin >= 30 vehicles >= 90 %, smaller bins >= 75 %; day, no adverse weather; two reviewers. NYSDOT also states AADT from short counts should be within +/-10 % at 95 % confidence.
- **EN standards:** no European EN acceptance rule for video classified counts found.
- **Proposed starting table for the engineer to confirm (estimate, adapted from the above, not a rule):** per 24 h clip and per movement: total >= 95 % (|error| <= 5 %); class with >= 30 vehicles in the period >= 90 %; class below that >= 75 % or absolute error <= 5 vehicles; rare classes (9-12) reported with the count and flagged for review, never silently merged; per-hour peak-hour count within the same 5 %. Hourly sums shown with GEH only as an extra check.

### R2.4 EU drone rules for filming traffic (official text, EUR-Lex consolidated 2019/947; note the page opened was the 2022-04-04 consolidation, later amendments not checked)
- **Height:** open category, aircraft kept within **120 m** of the nearest point of the earth's surface (UAS.OPEN.010(2)); obstacle exception only near tall artificial obstacles.
- **Over people:** A1 may overfly uninvolved people (subject to drone class: C0, C1, or privately built < 250 g) but **never assemblies of people**; A2 close to people; A3 needs the pilot to expect no uninvolved person is endangered and **>= 150 m horizontal distance from residential, commercial, industrial or recreational areas**. A road-intersection clip in a town will usually sit in A1 with a C0/C1 drone (such a drone is < 900 g, possibly < 250 g) or needs the **specific category** for heavier ones; EASA also says an uninvolved person can be a driver in a car (FAQ via search summary, UNVERIFIED). Practical consequence: the nadir drone filming vehicles is flying **over** uninvolved people; the engineer should confirm the class of his drone and that the pilot holds the A1/A3 certificate.
- **Registration:** Art 14(5): operators must register if the aircraft is >= 250 g or **has a sensor able to capture personal data** (a camera counts); the A1/A3 exam includes privacy and data protection. Romania: AACR online operator platform (official AACR pages blocked by captcha; fee about 20 EUR from a secondary source, UNVERIFIED).
- **Altitude vs the science:** 120 m is lower than Songdo's 140-150 m and above the 30-80 m range of the Politecnico thesis. Ground sampling distance for the engineer's drone at 120 m was **not computed**; no source gives a GSD target.

### R2.5 Romanian GDPR: is public-road video monitoring on the DPIA list?
- **Yes, in general terms.** ANSPDCP Decision 174/2018 (Monitorul Oficial 919/2018, read) includes **large-scale monitoring of publicly accessible areas, especially with optoelectronic devices** among the operations that require a DPIA. Nothing in the decision or in the ANSPDCP 2019 report names traffic counting or exempts it.
- **Reading for us (estimate, not legal advice):** "large scale" follows the WP29/EDPB criteria (number of people, volume, duration, area). A **24 h fixed-camera count of a single road** that stores raw video for a few days is borderline; a **drone clip of minutes** is not large scale; **recording many sites over weeks** or keeping archives would be. Safest path is a short DPIA-screening note signed by the controller, even if the answer is "not required". Counting without storing identifiable video (process on the fly, keep only the event log and an anonymised review video) removes most of the exposure.
- The only Romanian video-surveillance text I could read, the old ANSPDCP decision, pre-dates GDPR and names the registration number as personal data; Law 190/2018 has an employee-monitoring rule only. A Romanian DPO or lawyer should confirm.

### R2.6 CPU benchmark for a 12th-gen Intel laptop
- **Only one measured source found:** Intel's Edge benchmark page (measured May 2023, OpenVINO 2022.2, DLStreamer): **i7-12700H** runs **yolov5s detection plus efficientnet-b0 classification, INT8, on 4K 15 fps RTSP: 16 streams (CPU+iGPU), 14 streams (iGPU alone)**. That is **throughput of ~210-240 detection fps total** (16 x 15 fps = 240; computed, estimate) for a YOLOv5s-class model, with no tracker and no latency listed. It is a vendor benchmark of a laptop tuned for it.
- **No source** for RT-DETR or RF-DETR on OpenVINO CPU; none for the i5-12450H. The OpenVINO platform list includes the i7-12700H but gives no model numbers.
- **Estimate for our i5-12450H** (4 P + 4 E cores, 12 threads, iGPU with 48 EUs): about half the i7-12700H's CPU throughput (fewer cores), so plan for **~50-100 fps for a nano/small YOLO at 640 on CPU+iGPU in INT8**, i.e. 24 h of video at 10 fps (864,000 frames) in roughly **3-5 h** of inference; the 7 GB RAM and a single heavy job rule hold. This is **an estimate**; the first S6 follow-up (benchmark one minute of video) will replace it. RT-DETR-class models are heavier (transformer) and would be slower: unmeasured.

### R2 changes to the Round 1 verdicts
- AND 557: verdict upgraded to "classes verified against the 2025 text".
- NYSDOT figures: now read at source (VDOT quote confirmed).
- Added candidates: **Queensland MRTS251** (BORROW the Level A/B/C table and F1 idea), **EASA/EUR-Lex 2019/947** (read), **ANSPDCP Decision 174/2018** (read).
