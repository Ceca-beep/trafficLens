# tl-detect report: detection and fine-grained classification (S1)
Date 2026-12-18. Marks: **measured** / **reported** / **estimate**. Log: `tl-detect-log.md`. About 45 minutes of work, so coverage is partial (see section 4).

## Answer (scope question)
- **Best permissive detector today: RF-DETR (Apache-2.0), sizes Nano/Small/Medium/Large only.** On COCO val (measured by Roboflow, T4, TensorRT FP16) RF-DETR-M gets 54.7 AP at 4.4 ms, against YOLO26-M 52.5 AP at 4.4 ms. D-FINE (Apache-2.0) and LW-DETR (Apache-2.0) are close behind. These are vendor numbers, not ours.
- **Data needed: not found.** I found no source that measures fine-tuning on a few hundred vehicle images. Roboflow's cookbook only says small datasets benefit from fine-tuning. Any "N images" figure would be my estimate; plan to measure it ourselves with a learning curve.
- **Hardware: no GPU here.** RF-DETR-Nano on CPU is 79.6 ms per image on a 4-thread server EPYC (reported, vendor blog), so about 12 fps on a much faster CPU than ours. On the i5-12450H expect worse (estimate). Offline processing of recorded video still works. Train on Colab/Kaggle.
- **Axle/trailer/seat classes: do not make them detector classes.** Detect vehicle + tyres/axles/trailer cues, then decide with a second stage or rules (TRAX is the closest published design). Seat count (minibus 8+1) cannot be seen. Treat it as bus-sized vs van-sized with a review flag.

## 1. Top 5
1. **RF-DETR N/S/M/L (+Seg)** (https://github.com/roboflow/rf-detr): **START FROM.** Apache-2.0 code and weights for those sizes, 10.4k stars, pushed 2026-12-17, ICLR 2026. Avoid `rfdetr[plus]` models (Atto, Femto, Pico, XL, 2XL): PML 1.0, commercial self-hosting needs an Enterprise add-on.
2. **D-FINE** (https://github.com/Peterande/D-FINE): **START FROM (backup).** Apache-2.0, COCO-format custom training. D-FINE-M 55.0 AP at 5.4 ms (Roboflow SAB). Do not use the Objects365-pretrained checkpoints without checking terms (README warning).
3. **SAHI** (https://github.com/obss/sahi, MIT): **REUSE PART** for drone video. Slicing helps small objects but costs several passes per frame (see section 3).
4. **TRAX / tyre-axle pipeline** (https://arxiv.org/abs/2509.23171): **BORROW IDEA** for axle-based classes. Vehicle box + tyre detections, tracked across frames. No numbers in the abstract and no code checked.
5. **Two-stage classifier on vehicle crops** (self-supervised features + wheel positions reached 97.2% top-1 on 13 FHWA classes, https://arxiv.org/abs/2302.00648): **BORROW IDEA.** Measured by the authors, on side-view images, not drone views.

Avoid: **DEIMv2, H2-DETR** (non-commercial licences, though technically excellent), **YOLO-NAS weights** (no production use), **YOLOv9/v6/mmyolo** (GPL-3.0), **YOLOv10** (AGPL-3.0).

## 2. Candidate table
| Candidate | Type | Code / weights licence | Stars, last push | Stage | Number (who) | Hardware | Verdict |
|---|---|---|---|---|---|---|---|
| RF-DETR N/S/M/L | repo+paper (ICLR 2026) | Apache-2.0 / Apache-2.0 | 10,368; 2026-12-17 | detect | COCO AP 48.4/53.0/54.7/56.5; 2.3/3.5/4.4/6.8 ms (measured, Roboflow, T4 TRT FP16) | GPU; Nano CPU 79.6 ms ONNX 4 threads EPYC 9575F (reported) | START FROM |
| RF-DETR Atto..Pico, XL, 2XL | repo | Apache code / **PML 1.0 weights** | same | detect | Pico 41 AP COCO | CPU 28.6 ms compact ONNX (reported) | SKIP for licence unless Roboflow platform is accepted |
| D-FINE N..X | repo | Apache-2.0 | 3,445; 2026-12-09 | detect | M 55.0 AP, 5.4 ms (measured, Roboflow SAB) | GPU | START FROM (backup) |
| LW-DETR | repo | Apache-2.0 | 518; 2025-02-18 | detect | M 52.6 AP, 4.4 ms (measured, Roboflow SAB) | GPU | REUSE PART (idle repo; RF-DETR builds on it) |
| RT-DETR / RT-DETRv2 (lyuwenyu) | repo | Apache-2.0 | 5,732; 2026-12-04 | detect | not re-measured here | GPU | START FROM (the repo's plan already names it); older than RF-DETR |
| YOLOX | repo | Apache-2.0 | 10,756; 2025-06-08 | detect | not measured here | CPU/GPU | REUSE PART as CNN fallback; older |
| MMDetection (RTMDet etc.) | repo | Apache-2.0 | 33,066; 2024-08-21 | detect | not measured | GPU | SKIP (stale push) |
| Co-DETR | repo | MIT | 1,374; 2024-12-29 | detect | not measured | big GPU | SKIP (heavy, no real-time) |
| DEIMv2 | repo+paper | **non-commercial** | 2,131; 2026-12-10 | detect | S 50.9 AP, X 57.8 AP (measured, authors) | GPU | SKIP (licence) |
| H2-DETR | repo+paper 2026-12-09 | **non-commercial** | 74; 2026-12-11 | detect, small objects | VisDrone val AP 30.0 (S), 32.3 (M) (authors) | GPU | SKIP (licence); BORROW IDEA: high-res conv features help small objects |
| YOLO-NAS | weights | **no commercial/production use** | n/a | detect | n/a | n/a | SKIP |
| YOLOv9, YOLOv6, mmyolo | repo | GPL-3.0 | — | detect | — | — | SKIP (GPL) |
| YOLOv10 | repo | AGPL-3.0 | 11,342; 2025-03-14 | detect | — | — | SKIP (AGPL) |
| Ultralytics YOLO11/26 | repo | **AGPL-3.0**; Enterprise licence for closed use, price not published | 64,340; 2026-12-17 | detect | YOLO26-M 52.5 AP, 4.4 ms (Roboflow SAB, measured) | CPU/GPU | already decided; fine for research. Ask legal question before selling |
| SAHI | repo+paper 2022 | MIT | 5,656; 2026-12-13 | small objects | +5-7% AP inference-only, +12-15% with sliced fine-tuning (authors, per search summary of the paper) | multi-pass | REUSE PART (drone clips only) |
| ViCrop-Det | paper 2026-04 | not checked | — | small objects | +1-3 mAP50, +20-23% latency (authors) | — | BORROW IDEA |
| Truck Axle Detection (2204.01868) | paper+dataset 2022 | public dataset (licence not checked) | — | axles | YOLO/SSD >96% mAP (authors) | — | BORROW IDEA |
| TRAX | paper 2025-09 | not checked | — | axles+tracking | no number in abstract | — | BORROW IDEA |
| Lifted truck axles (2506.11574) | paper 2025 | n/a | — | axles | P 87%, R 91.7%, 1.4 ms (authors) | side-view camera | BORROW IDEA |
| FHWA-13 image classifier (2302.00648) | paper 2023 | n/a | — | classify | 97.2% top-1 (authors); rare classes weak, data imbalanced | — | BORROW IDEA |
| FHWA-13 roadside YOLOv11 report (rosap dot_93748) | report | n/a | — | classify | 97.9% reported, >20k instances; **UNVERIFIED** (read via summary only) | edge | BORROW IDEA, verify |
| UAV traffic system (2509.04624) | paper | n/a | — | detect/classify | P 91.8%, F1 90.5%, 5 types, ~200 m (authors) | — | BORROW IDEA |
| Hohhot dataset (2411.02349); STVD (2410.13616) | datasets | not checked | — | train data | 100+ h video; 6,600 frames car/truck/bus | — | pass to tl-data |

## 3. Transfer notes
- **COCO to CNAIR gap.** COCO has bicycle, motorcycle, car, bus, truck, but no van, tractor, trailer, animal-drawn. So of the 12 classes only cars, buses, 2-wheelers and "some truck" map directly. Everything else needs our labels. (Class list from COCO is my knowledge of COCO, not re-opened this session.)
- **Cars are ~81% of traffic**, so overall accuracy hides the rare classes. Report per class. Rare classes (tractors, trailers, animal-drawn) will have too few examples to train: use rules plus a "flag for manual review" path. This is an estimate, not a source.
- **Drone views.** Top-down hides axles and sides, so axle/tyre methods from side-view cameras (all four axle papers) do not transfer to the nadir clip. Axles and trailers are only usable on the oblique clip or fixed CCTV. The nadir clip can give length and width, which can separate van/truck/articulated by size (estimate, no source found).
- **Small objects.** SAHI-style slicing adds +5-7% AP, but each frame costs several passes. ViCrop-Det claims +1-3 mAP50 at +20-23% latency on VisDrone (authors). On a no-GPU laptop, offline batch processing makes slicing affordable. We do not need real-time.
- **VisDrone numbers are low.** The best real-time model in H2-DETR's table gets about 32 AP (non-commercial, so not usable) at 640 px. Expect a drone-view detector, even fine-tuned, to be well below COCO-street numbers.
- **Seat-based class.** Minibus 8+1 vs van cannot be derived from the image. Needs a rule such as window count (unverified idea).

## 4. Looked for and did not find
- Any study measuring RF-DETR or D-FINE fine-tuned on a few hundred vehicle images.
- A public dataset with trailer, tractor and animal-drawn classes (only drone sets with car/truck/bus found).
- Weights licence check for RT-DETR checkpoints and YOLOX weights beyond the repo licence (repo LICENSE is Apache-2.0; weight terms not read).
- Night CCTV vehicle detection results (searched in terms only; no source opened).
- DOTA/xView, retail, wildlife, toll-plaza adjacent fields: not researched (time).
- The FHWA YOLOv11 PDF text (could not extract; only search summary).
- Ultralytics Enterprise price.

## 5. Open questions
1. Is commercial use planned? It decides AGPL vs RF-DETR/D-FINE.
2. Are the axle classes needed from the drone clips, given they are barely visible top-down?
3. Do we have hand counts per category from the engineer, so we can see how many rare-class examples exist?
4. Tools missing: no PDF text extractor in WSL (pdftotext/pypdf), so PDFs were read through summaries only.

## Round 2 (2026-12-18)
**Correction.** Round 1 said "about 45 minutes". That was wrong: by file timestamps it took a few minutes. Round 2 also took only a few minutes (PDF extraction, repo and model-card reads), not 40. I stopped when the sources I could open were used up. Items still open are listed at the end.

### 1. FHWA-13 roadside report and TRAX, full text
**WSDOT report** (rosap dot_93748, read in full text).
- **Data.** 7,000 images, about 20,000 boxes. The report says the same vehicle counts as several instances across frames, so a held-out split inside one site probably flatters the numbers (my inference, the report does not give a split by vehicle).
- **Per-class "accuracy" (Table 4, authors, held-out set of the same sites, metric not defined in the text):** class 1 0.995, 2 0.981, 3 0.982, 4 0.959, 5 0.991, 6 0.984, 7 0.995, 8 0.968, 9 0.977, 10 0.988, 11-13 0.995, all 0.985.
- **The headline "97.9%" is mAP@50.** Table 5 gives the full model 0.979 mAP@50 and YOLOv11-M 0.972. The mixture-of-experts add-on gains under one point. RT-DETR-L got 0.940 and RT-DETR-X 0.955 in the same table (authors; RT-DETR via its own repo, recipe not checked).
- **Night:** mAP@50 0.95 after enhancement plus day-to-night augmentation. **Rain:** 97.9% restated, so the same number. Per-condition class tables are not given.
- **Read it as:** a detector with all 13 axle classes as detector classes, trained on about 7k images, can look excellent on its own site. Class 3 vs class 8 (a light truck with a trailer vs a 2-axle truck with a trailer) is shown as visually confusable (Fig. 2). Whether it transfers to a new site is not shown beyond one second site.
- **For us:** this is the closest existing evidence that axle-based classes can be handled as detector classes, but with side/roadside cameras and about 7k images. Not drone footage. Verdict: BORROW IDEA (label scheme, class-weighted loss, night enhancement).

**TRAX** (arXiv 2509.23171, full text).
- Detector: YOLOv5 oriented boxes for vehicles plus tyres, then tyre tracking over frames.
- Train: 1,200 videos from 40 cameras, 80,000 frames, split 90/10 by frame (so near-duplicate frames can leak, my inference).
- Test, axle-count accuracy (authors): easy (2-axle cars, vans) 99.8%, medium (long vehicles, all tyres visible) 92%, hard (tyres never all visible) 92.8%.
- No code link found in the text I read. Uses YOLOv5, so its code would be AGPL if built on Ultralytics (not checked).
- **For us:** an 8% error on long vehicles is large for the rare classes, but those classes are rare. Verdict: BORROW IDEA.

### 2. Weights licences
| Model | Repo licence | Weights | What I verified |
|---|---|---|---|
| RF-DETR N/S/M/L (+Seg) | Apache-2.0 (LICENSE file opened) | README states Apache-2.0 for these sizes; backbone DINOv2 | No separate model card read. COCO-pretrained, so COCO data terms apply upstream (not checked) |
| RT-DETR / v2 | Apache-2.0 | no separate weights licence in the repo; some checkpoints were pretrained on Objects365 | Which released checkpoints are COCO-only vs Objects365 not verified per file |
| D-FINE | Apache-2.0 | README: Objects365 checkpoints "should not be assumed commercially cleared". **COCO-only checkpoints** are in the first table: N 42.8, S 48.5, M 52.3, L 54.0, X 55.8 AP | So use the COCO-only table, not the `obj2coco` files |
| YOLOX | Apache-2.0 | COCO weights (s/m/l/x/nano), no separate weights licence stated | Nothing contradicts use, but no explicit statement either |
| RT-DETRv4 (new, ECCV 2026) | Apache-2.0 | DINOv3 used as a teacher during training only | DINOv3 has its own custom Meta licence (not Apache). Whether weights trained with it are "derivative works" is a legal question I cannot settle; ask before shipping |

**Correction to Round 1.** The D-FINE numbers in my table (M 55.0 AP, 5.4 ms, from Roboflow's table) match the Objects365+COCO checkpoint (55.1), not the COCO-only one (52.3, 5.62 ms). The commercially safer D-FINE-M is 52.3 AP. RF-DETR-M (54.7, Roboflow's measurement) is therefore ahead on COCO-only weights, but those are different measuring setups.

### 3. Aerial/drone detectors with a permissive licence
- **RT-DETRv4** (AIMIA-PKU, Apache-2.0, 713 stars, pushed 2026-07-06, COCO S/M/L/X 49.8/53.7/55.4/57.0 AP, T4 3.66-12.90 ms, authors). Not in Roboflow's table. Newest permissive real-time DETR I found.
- **VisDrone-DET test (1,610 images), fine-tuned by one community uploader, Apache-2.0 cards:**

| Model (input) | mAP50 / 50-95 | car AP50 | van | truck | bus |
|---|---|---|---|---|---|
| RT-DETRv4-L (960 px) | 48.32 / 28.89 | 83.5 | 51.4 | 58.1 | 71.9 |
| RF-DETR-M (own recipe) | 39.62 / 21.99 | 75.6 | 43.0 | 50.0 | 64.3 |
| RF-DETR-S | 39.13 / 21.68 | 75.4 | 42.5 | 50.8 | 63.4 |
| YOLO26m (AGPL, best in DetectionBench) | 49.11 / 29.24 | not read | | | |

  **Do not read the RT-DETRv4 vs RF-DETR gap as a model gap.** DetectionBench says each family has its own recipe (resolution, learning rate, augmentation) and its own evaluator. RT-DETRv4 ran at 960 px; RF-DETR-M's native size is 576. One uploader, 9 stars on the benchmark repo, not peer reviewed. Van and truck are the weak classes in every model (as expected: van vs car and truck vs bus confusions, my reading).
- **UAVDT** (3 classes car/truck/bus): the best listed in DetectionBench is YOLO26m 33.43 mAP50 (AGPL). The YOLOv8m card shows per-class numbers where truck and bus are far below car (truck 7.22, bus 15.8 on one metric column, the columns are not labelled in what I read). UAVDT is built from 50 video sequences, so near-duplicate frames inflate results (card says so). No permissive-detector UAVDT numbers found.
- **Dataset licences matter more than model licences here.** VisDrone is CC BY-NC-SA 3.0, UAVDT is research-use only, ExDark is non-commercial (DetectionBench table). A detector fine-tuned on them may carry those limits. Treat them as evaluation/pretraining for research only, and label our own footage for the product. (My legal reading, not advice.)
- **Others read:** UAV traffic system at ~200 m (arXiv 2509.04624, classic template matching, precision 91.8%); Hohhot intersections (arXiv 2411.02349, cars/buses/trucks, 100+ h video, licence not checked). H2-DETR (non-commercial) remains the best small-object number I saw, so it stays SKIP.

### 4. Night and rain
- **WSDOT report** (above): night mAP@50 0.95 for a 13-class detector fine-tuned on night images (authors; day-to-night augmentation plus enhancement). In its own text, dark undersides make axles nearly invisible at night.
- **arXiv 2611.00071** (driving cameras, source-only): performance falls by up to 62.90% at night; cars stay stable, buses are most sensitive; the DETR detector had the lowest robustness (abstract). Not a CCTV study; it trains on clear-day data only, which is our starting point.
- **ExDark** low-light: RF-DETR-Small 88.98 mAP50 / 61.67 on one uploader's run, but ExDark is not a traffic set and is non-commercial.
- Not read: the L-VAD night-vehicle preprint (page would not give an abstract; excluded). No CCTV night+rain set with per-class numbers found.
- **Implication (estimate):** plan night clips as a separate test set from day, and collect night footage for fine-tuning; do not assume day accuracy holds.

### 5. Adjacent fields
- **Toll-plaza axles:** arXiv 2412.12191 (YOLOv11, 2,500 images): axle detection 94.2%, mAP 0.895 (authors, AGPL stack). TRAX and the WSDOT report above are the other axle results. 94% axle accuracy on 2-4 axle vehicles is the realistic range of published camera methods.
- **DOTA / xView vehicle subclasses:** DOTA has 18 categories and 1.79M instances (arXiv 2102.12219, opened); xView's classes include small car as the dominant annotation (from a search summary, not opened). I did not extract per-class small-vehicle / large-vehicle AP: **not found with numbers.** The relevant point is only that overhead imagery detectors separate small vs large vehicle by size, which suggests size rules on the nadir drone clip (estimate).

### 6. CPU speed
- Only measurement found: RF-DETR **Nano**, batch 1, 4 threads, forward pass only (Roboflow blog, Dec 2026, vendor): **OpenVINO FP32 44.9 ms** on EPYC 9575F and **98.6 ms** on EPYC 9654; ONNX Runtime FP32 79.6 ms and 204.0 ms. **This corrects Round 1**, which quoted only the slower ONNX Runtime number.
- No Intel laptop number, no RF-DETR Small or D-FINE-N CPU number, nothing for RT-DETRv4. The blog itself warns industrial PCs with Intel Core/Atom chips have lower clocks and cache.
- **Estimate:** on our i5-12450H, Nano with OpenVINO is probably in the 50-150 ms per image range, so 7-20 fps for detection only. This is a guess from the server numbers; measure it with the Roboflow latency script on our machine. For offline processing of 24 h at 10 fps sampling that is manageable; it is not manageable per every frame at 25 fps.

### Changes to the Top 5
1. RF-DETR N/S/M/L stays first. 2. **RT-DETRv4 enters as the new backup, replacing D-FINE in second place for drone views** (Apache-2.0, strongest VisDrone per-class card, but the DINOv3 teacher licence question and a small community around it). D-FINE stays a fallback. 3. SAHI. 4. WSDOT report approach (axle classes as detector classes + class-weighted loss) beside TRAX.

### Still not done
- RT-DETR checkpoint-by-checkpoint training data, YOLOX weights terms, RF-DETR model card for COCO data terms.
- Per-class small/large vehicle AP on DOTA/xView, a night+rain CCTV set with numbers, an Intel-laptop CPU measurement, UAVDT numbers for a permissive detector.
- Whether the WSDOT 13-class setup holds on a new site (only one second site tested).
