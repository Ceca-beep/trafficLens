# Scopes, campaign 1

Leads are written from memory by the orchestrator: **confirm before citing, drop if wrong.** Every scope also
searches papers. Every worker covers angles (a) field, (b) adjacent fields, (c) practical fit.

## S1 tl-detect: detection and fine-grained classification
- **Already decided:** Ultralytics YOLO26/YOLO11 COCO-pretrained (AGPL-3.0). Research permissive alternatives and
  how far COCO classes are from the 12 CNAIR categories.
- **Leads:** RF-DETR (Roboflow, Apache-2.0?), D-FINE, DEIM / DEIMv2, RT-DETR / RT-DETRv2 (lyuwenyu repo), YOLOX
  (Apache-2.0), RTMDet (MMDetection, Apache-2.0), YOLOv9/YOLOv10 licences, YOLO-NAS (weights licence?), LW-DETR,
  Co-DETR; fine-grained vehicle classification (axle counting from images, trailer detection, tractor detection);
  aerial small-object detection on VisDrone (SAHI slicing).
- **Search terms (2025-2026):** "real-time object detection 2025 COCO Apache", "vehicle detection drone VisDrone
  2025", "fine-grained vehicle type classification traffic camera", "truck axle counting computer vision",
  "vehicle classification FHWA 13 classes camera", "small object detection UAV real-time", "night vehicle
  detection CCTV".
- **Adjacent fields:** aerial/satellite vehicle detection (DOTA, xView), retail and warehouse object counting,
  wildlife counting from drones, toll-plaza vehicle classification by axles.
- **Question:** which permissively licensed detector, fine-tuned on how much data, gives the best per-class accuracy
  on traffic CCTV and drone video, at what fps on which hardware, and how do we reach axle/trailer/seat-based
  categories (detector classes, a second-stage classifier, or rules)?

## S2 tl-track: multi-object tracking for counting
- **Already decided:** BoT-SORT or ByteTrack inside Ultralytics. Research alternatives, failure modes, count error.
- **Leads:** ByteTrack, BoT-SORT, OC-SORT, Deep OC-SORT, StrongSORT, Hybrid-SORT, SparseTrack, MOTIP, MOTRv2,
  SAMBA/SAM2-based trackers, BoxMOT library (licence AGPL?), Roboflow `trackers` package, norfair (BSD?); UA-DETRAC
  and VisDrone-MOT results; UAVMOT.
- **Search terms:** "multi-object tracking 2025 vehicle", "tracking UAV video vehicles 2025", "ID switch occlusion
  intersection counting", "HOTA IDF1 counting error correlation", "line crossing counting tracking error",
  "tracking low frame rate traffic".
- **Adjacent fields:** people counting at doors and in retail, cell tracking in microscopy, sports player tracking,
  fish counting.
- **Question:** which tracker plus counting rule gives the lowest count error in dense, occluded intersections
  (drone and fixed camera), what frame rate does it need, and how do HOTA/IDF1 relate to count error?

## S3 tl-turns: turning-movement counts from tracks
- **Already decided:** entry/exit zones per leg from the site config. Research better and more robust rules.
- **Leads:** AI City Challenge 2020/2021 Track 1 "vehicle counts by class at multiple intersections" (metric
  combining effectiveness and efficiency, winners' methods), trajectory clustering (DBSCAN, DTW, Hausdorff),
  movement-of-interest (MOI) matching with typical trajectories, partial track completion, roundabout OD from
  drone (rounD dataset), U-turn detection, Supervision PolygonZone/LineZone.
- **Search terms:** "turning movement count video", "vehicle counting by movement AI City Challenge", "origin
  destination intersection video trajectory", "trajectory clustering intersection movements", "roundabout
  trajectory drone OD matrix", "TMC computer vision accuracy".
- **Adjacent fields:** pedestrian flow and crowd OD, sports player trajectories, ship AIS trajectory clustering,
  airport taxiway movement classification.
- **Question:** what is the best published way to turn (possibly broken) tracks into movement counts, and how
  accurate is it against ground truth, per movement?

## S4 tl-data: datasets, benchmarks, labelling
- **Already listed in the repo:** VisDrone, inD, DroneVehicle, MIO-TCD. Verify their licences and find more.
- **Leads:** UA-DETRAC, AI City Challenge datasets (CityFlow, Track 1 counting data), MIO-TCD classification set,
  UAVDT, highD/inD/rounD/exiD (levelXdata), CARLA and other synthetic sets, BDD100K, COCO vehicle subsets, Open
  Images, Kaggle vehicle sets, any European/Romanian sets, FHWA-class datasets, datasets with trailers/tractors/
  horse carts. Labelling: CVAT, Label Studio, Roboflow, auto-labelling with pretrained detectors or Grounding DINO.
- **Search terms:** "vehicle dataset drone intersection 2025", "traffic camera dataset vehicle classes license",
  "turning movement count dataset ground truth", "synthetic traffic dataset CARLA detection", "agricultural
  tractor road dataset", "truck axle dataset".
- **Adjacent fields:** aerial datasets (DOTA, xView), autonomous driving datasets, synthetic data in retail.
- **Question:** what can we train and evaluate on, legally (commercial or not), before we have our own labelled
  video, and how do each set's classes map to the 12 CNAIR categories? Is there any public set with ground-truth
  turning movement counts?

## S5 tl-oss: open-source projects and commercial products
- **Leads:** Roboflow Supervision examples (traffic analysis, speed estimation), OpenDataCam, NVIDIA DeepStream /
  Metropolis samples, Frigate, GitHub repos for "turning movement count" and "vehicle counting" (sort by activity
  2024-2026), TrafficCAM, Smart traffic projects; products: Miovision (Scout, TrafficLink), GoodVision Video
  Insights, Viscando, Iteris, DataFromSky (FlowAnalytics), Vivacity Labs, Count Cam / Spack Solutions, Numina,
  Rekor, Kapsch. Their claimed accuracy, validation method, price.
- **Search terms:** "turning movement count github", "vehicle counting yolo tracking github 2025", "drone traffic
  analysis software accuracy", "video traffic count accuracy validation", "GoodVision accuracy", "DataFromSky
  accuracy", "Miovision TMC accuracy".
- **Adjacent fields:** retail footfall products, people-counting sensors and their accuracy claims.
- **Question:** which open project is the best starting point to fork or study (licence!), and what do commercial
  tools claim as accuracy, and how do they validate it?

## S6 tl-practice: deployment, validation standards, privacy
- **Leads:** FHWA Traffic Monitoring Guide; TRB/NCHRP reports on video count accuracy; UK DfT / Highways England
  counting accuracy requirements; Romanian CNAIR census methodology (recensământ circulație) and class definitions;
  German BASt; edge hardware (Jetson Orin Nano/NX, Hailo-8, Coral, Intel NPU/OpenVINO, CPU with ONNX Runtime);
  minimum fps and resolution for counting; drone filming guidance (altitude, nadir vs oblique); EU GDPR and EDPB
  guidelines 3/2019 on video devices; anonymisation (plate/face blurring).
- **Search terms:** "automatic traffic count validation accuracy manual count", "turning movement count accuracy
  requirement", "video detection accuracy traffic counts evaluation report DOT", "CNAIR recensământ metodologie",
  "YOLO CPU fps OpenVINO 2025", "Jetson Orin vehicle counting fps", "drone traffic video altitude resolution",
  "EDPB video devices traffic".
- **Adjacent fields:** retail people counting validation, wildlife census accuracy, medical cell counting agreement.
- **Question:** what accuracy must we reach to replace the human count (per class and per movement, and how is it
  measured), and on what hardware can it run locally (including the 7 GB, no-GPU dev box)? What GDPR steps apply?

## S7 tl-adapt: generalising and cheap adaptation
- **Leads:** Grounding DINO / Grounding DINO 1.5, OWL-ViT / OWLv2, YOLO-World (licence?), SAM 2 / SAM 3,
  Florence-2, T-Rex2 / DINO-X, autodistill (Roboflow), active learning for detection, semi-supervised detection
  (Unbiased Teacher, Consistent Teacher), domain adaptation for traffic cameras, test-time adaptation, few-shot
  detection; VLMs for counting (Qwen2.5-VL / Qwen3-VL, InternVL, Gemini) and their counting accuracy.
- **Search terms:** "open vocabulary detection vehicles drone 2025", "auto-labeling traffic video foundation
  model", "active learning object detection few labels 2025", "domain adaptation vehicle detection camera",
  "VLM counting accuracy benchmark", "SAM 3 tracking video counting".
- **Adjacent fields:** agriculture (plant/fruit counting), wildlife camera traps, retail shelf detection with few
  labels.
- **Question:** what is the cheapest way (labels, GPU hours) to adapt to a new intersection or camera, and where do
  foundation and open-vocabulary models fail at counting?
