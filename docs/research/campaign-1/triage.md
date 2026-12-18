# Triage, campaign 1 (orchestrator, 2026-12-18)

Every candidate from the seven reports, scored on five questions:
**Ev** evidence (M = measured on traffic/drone data, m = measured elsewhere, R = vendor/reported, – = none);
**Lic** allowed (OK = permissive code and weights; AGPL/GPL; NC = non-commercial; ? = unclear);
**Fit** fits local hardware (7 GB, no GPU) and our data (drone nadir/oblique, 12 CNAIR classes);
**Moves** which stage it moves; **Cost** people-hours / GPU-hours (estimate).
Marks on claims: **checked** = orchestrator reopened (see `verification.md`); **worker** = worker read it; **estimate**.

## Start now
| Candidate | Ev | Lic | Fit | Moves | Cost | Note |
|---|---|---|---|---|---|---|
| Hand count of one drone clip + scoring script (per movement × class) | – | OK | yes | validate | 1-2 person-days | Nothing else can be judged without it. Repo M3; every report converges on it. |
| roboflow/supervision (MIT) LineZone/PolygonZone | R | OK (checked) | CPU | count | hours | Plumbing only; no movement or fragment logic (tl-turns, tl-oss: worker). |
| roboflow/trackers (Apache-2.0): ByteTrack, BoT-SORT, OC-SORT | m | OK (checked) | CPU | track | hours | Clean-room trackers, removes AGPL on tracker side. BoT-SORT best on UA-DETRAC with the same detector (Sensors 2026, worker). |
| RF-DETR N/S/M/L (Apache-2.0) | M (COCO, VisDrone community card) | OK (checked; avoid `rfdetr[plus]` sizes) | CPU inference slow; train on Colab | detect | 1 day to baseline | COCO AP 48.4-56.5 (checked). VisDrone RF-DETR-M mAP50 39.6 (worker, single uploader). |
| Ultralytics YOLO26/YOLO11 + built-in trackers (already in plan) | M | **AGPL** (checked) | CPU OK (OpenVINO) | detect, track | hours | Fine for the research prototype; run beside RF-DETR so the licence decision rests on numbers. |
| Video stabilisation before fixed zones (rfonod/stabilo, MIT) | M | OK (checked) | CPU | count | hours | PolyU drone TMC: worst clip from drone shake moving zones (tl-turns, worker). |
| Track-fragment merging + reject/"unassigned" bin | M | idea | CPU | count | 1-2 days | +6.87 effectiveness points from merging broken tracks (Wang 2020, **checked**); Zero-VIRUS discards low-score tracks (worker). |
| Track-level class voting (frames with large, unoccluded boxes) + "needs review" flag | M (AI City practice) | idea | CPU | classify | hours | LBT-Count, Zero-VIRUS rules (tl-turns, worker). |
| CVAT (MIT) self-hosted for labelling | – | OK (worker) | CPU (no SAM) | data | hours | Footage stays local. |
| VDOT 26-R53 / NYSDOT / Queensland MRTS251 acceptance style | M (VDOT pilot) | public | n/a | validate | hours | 5 % target, class bins 90 %/75 %, ±2/5/10 % levels (**checked**). |
| AND 557-2025 class rules | official | public | n/a | classify | hours | 12 classes unchanged vs 2019; doubt 4-vs-5 → 5 (**checked**). |

## Try next
| Candidate | Ev | Lic | Fit | Moves | Cost | Note |
|---|---|---|---|---|---|---|
| Whole-track matching to movement prototypes (direction / max-likelihood) | M | idea (no code) | CPU | turn-count | 2-3 days | Mean abs TMC error 5.1 % vs 16.0 % for entry/exit zones, CityFlow (**checked**, 2511.12342). |
| Ground-plane projection (homography) for oblique view | M | idea | CPU | turn-count | 1 day | 1-6 points gain (**checked**). Nadir view ≈ ground plane already (estimate). |
| D-FINE (Apache-2.0) COCO-only checkpoints | M | OK; Objects365 checkpoints not cleared (**checked**) | GPU train | detect | 1 day | D-FINE-M COCO 52.3 AP (**checked**). |
| RT-DETRv4 (Apache-2.0) | M (community VisDrone card) | OK code; DINOv3 teacher licence question | GPU train | detect | 1 day | Best per-class VisDrone card among permissive (worker, single uploader). |
| SAHI slicing (MIT) for small nadir vehicles | m | OK (checked) | CPU slow (multi-pass) | detect | hours | Offline only. |
| CC BY 4.0 drone sets: Roundabout Aerial Images, Aerial Multi-Vehicle Detection | M | OK (**checked**) | download 12-15 GB elsewhere | detect | 1 day | 4 / 3 classes only. |
| Swiss roundabouts trajectories (CC BY 4.0) | M | OK (**checked**) | small | turn-count test | hours | Tests counting logic without video. |
| SAM 3 / Grounding DINO / OWLv2 as pre-labellers on Colab | m | SAM License (custom), GDINO/OWLv2 Apache (worker) | GPU only | data | 1 day | Zero-shot weak on aerial (GDINO 21.5, OWLv2 19.8 on RF100-VL aerial, worker); SAM 3 10-shot 39.1 aerial-maritime-drone (**checked**). |
| Unsupervised entry/exit region discovery (2607.10949) | M | idea | CPU | turn-count | 2 days | 3.4 % median error, GEH 2.43 (**checked**); needs ≥60 min clips → step 1 CCTV later, not short drone clips. |
| geo-trax (MIT code, CC-BY weights trained via Ultralytics) | M | code OK; weights derived from AGPL tool (?) | GPU | detect/track | 1 day | Drone BEV recipe at 140-150 m (worker). |
| OpenVINO INT8 export and CPU benchmark on dev box | m (vendor) | n/a | yes | deploy | hours | Replaces all CPU-speed estimates. |
| Human baseline: two people count the same clip | – | n/a | yes | validate | 1 person-day | No measured vehicle inter-observer error found (tl-practice). |
| DataFromSky TrafficSurvey as external cross-check | R | commercial, cloud upload | n/a | validate | EUR 2.9-14.5 / h (worker) | Only with blurred/approved footage (GDPR). |

## Idea only
| Candidate | Why idea only |
|---|---|
| OpenTrafficCam OTVision/OTAnalytics | GPL-3.0 + pinned Ultralytics (**checked**); copy the data model (sections, flows, class groups), not the code. |
| TRAX, WSDOT 13-bin classifier, truck-axle papers | Side-view axle methods; don't transfer to nadir drone. Useful for a future fixed side camera. |
| FastTracker, SAM2MOT, McByte | Gains measured mostly on people; slow (SAM-based). |
| Qwen3-VL as reviewer of flagged crops | No traffic counting benchmark; VLMs can't count dense scenes (worker). |
| AI City 2020/21 Track 1 protocol | Data closed / non-commercial incl. trained models (worker); last counting track 2021. |
| FLUID, TRANSSET (trailer class) | Licence fields empty; ask authors. |
| Camera-trap detector→crop-classifier pattern | Supports detector + second-stage classifier for CNAIR classes. |
| Miovision human-in-the-loop setup | Vendors reach "95 %+" with a technician per video (reported). |

## Drop
| Candidate | Reason |
|---|---|
| BoxMOT | AGPL (checked); `trackers` covers the same algorithms. |
| YOLOv9/v6/mmyolo, StrongSORT | GPL (worker). |
| YOLOv10 | AGPL (worker). |
| YOLO-World | GPL-3.0, stale (worker). |
| DEIMv2, H2-DETR, YOLO-NAS weights | Non-commercial / no production use (worker). |
| RF-DETR `rfdetr[plus]` sizes | PML 1.0, paid self-hosting (checked). |
| DINO-X, T-Rex2, Grounding DINO 1.5, Gemini | Cloud only: footage leaves the machine. |
| DOTA, xView | Satellite GSD, academic-only (DOTA, worker). |
| MIO-TCD, inD/highD/rounD | Non-commercial; fixed-camera or trajectory-only. Keep only for offline research if ever. |
| VisDrone, UA-DETRAC, UAVDT for shipped weights | No authors' licence text; mirrors contradict (checked: repo licence null). Research benchmarking only. |
| OpenDataCam, DeepStream, Frigate | Dated / NVIDIA-only / not a counter. |

## Disagreements settled
- **2511.12342 venue:** ITSC 2024 per arXiv journal-ref, posted Nov 2025: both workers right (**checked**).
- **VisDrone licence:** tl-detect "CC BY-NC-SA 3.0" (third-party table) vs tl-data "none stated": repo licence null and README silent (**checked**) → unresolved, treat as research-only.
- **D-FINE-M AP:** 55.1 is the Objects365 checkpoint; commercially safer COCO-only is 52.3 (**checked**).
- **CPU speed:** tl-detect 7-20 fps (RF-DETR-N, estimate) vs tl-practice 50-100 fps (YOLO nano INT8 CPU+iGPU, estimate from i7 vendor data). Both estimates; different models and precision. Settle by the dev-box benchmark.

## Process notes
- Workers finished Round 1 in 4-13 minutes instead of 60 and first two claimed "~45 min"; corrected in Round 2. One follow-up round each.
- arXiv API rate-limited (429) for several workers; a PDF-to-text helper was added in Round 2.
- Blocked: LTRC FR_724 (Louisiana drone vs camera TMC), rosap.ntl.bts.gov reports: a person must download them.
