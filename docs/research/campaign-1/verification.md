# Orchestrator verification log (re-opened sources)

`date | source | how | result`

2026-12-18 | gh api repos/roboflow/rf-detr | gh | 10,368 stars, pushed 2026-12-17, Apache-2.0. README: N/S/M/L + all Seg sizes Apache-2.0; Atto/Femto/Pico/XL/2XL detection under PML 1.0 (`rfdetr[plus]`), commercial self-hosting needs Enterprise add-on. COCO AP50:95 N 48.4 / S 53.0 / M 54.7 / L 56.5 at 2.3/3.5/4.4/6.8 ms. **Checked**, matches tl-detect.
2026-12-18 | gh api repos/Peterande/D-FINE | gh | 3,445 stars, 2026-12-09, Apache-2.0. **Checked.**
2026-12-18 | gh api repos/roboflow/trackers | gh | 4,040 stars, 2026-12-15, Apache-2.0. **Checked.**
2026-12-18 | gh api repos/roboflow/supervision | gh | 52,081 stars, 2026-12-17, MIT. **Checked.**
2026-12-18 | gh api repos/lyuwenyu/RT-DETR | gh | 5,732 stars, 2026-12-04, Apache-2.0 (repo). **Checked.**
2026-12-18 | gh api repos/ultralytics/ultralytics | gh | 64,340 stars, AGPL-3.0. **Checked.**
2026-12-18 | gh api repos/mikel-brostrom/boxmot + LICENSE | gh | SPDX NOASSERTION, LICENSE text is GNU AGPL v3. **Checked**: AGPL.
2026-12-18 | gh api repos/obss/sahi | gh | 5,656 stars, MIT. **Checked.**
2026-12-18 | gh api repos/Intellindust-AI-Lab/DEIMv2 | gh | SPDX NOASSERTION (worker says non-commercial; licence text not reopened).
2026-12-18 | arxiv.org/abs/2511.12342 + PDF | V | "Ground Plane Projection for Improved Traffic Analytics at Intersections", submitted 2025-11-15. Table II mean abs TMC error over movement classes: CityFlow EE 16.0→14.0 %, DIR 6.6→5.4, VOTE 7.8→7.9, ML 5.1→4.0 (camera→ground); TransPlan EE 17.7→14.3, ML 11.0→9.9; York ML 19.5→13.8. CityFlow numbers are on the **training** partition. **Checked**; tl-turns right, tl-track's "ITSC 2024" is not supported by the arXiv page.
2026-12-18 | arxiv.org/abs/2607.10949 | V | submitted 2026-07-12; median classification error 3.4 % over 25 Bengaluru cameras incl. 16 held out; median per-movement GEH 2.43; ≥60 min calibration clips help. **Checked.**
2026-12-18 | arxiv.org/abs/2612.14102 | V | "Ultralytics Tracker: Online Multi-Object Tracking with Detector-Native Appearance and Motion Uncertainty", 2026-12-08. **Checked** (title/date).
2026-12-18 | arxiv.org/abs/2508.14370 | V | FastTracker, 2025-08-20. **Checked** (title/date).
2026-12-18 | arxiv.org/abs/2509.23171 | V | TRAX: TRacking Axles for Accurate Axle Count Estimation, 2025-09-27. **Checked** (title/date).
2026-12-18 | arxiv.org/abs/2302.00648 | V | Image-based vehicle classification, supervised + self-supervised, 2023-02-01. **Checked** (title/date; 97.2 % not reopened).
2026-12-18 | arxiv.org/abs/2504.04519 | V | SAM2MOT, 2025-04-06. **Checked** (title/date).
2026-12-18 | zenodo.org/api/records/6407460, 7053442, 15077435, 17128113 | API | Roundabout Aerial Images (2022-03-16), Aerial Multi-Vehicle Detection (2022-09-07), Swiss roundabout trajectories (2025-03-25), Truck Image Dataset (2025-09-15): all **cc-by-4.0**. **Checked**, matches tl-data.
2026-12-18 | gh search RT-DETRv4 | gh | AIMIA-PKU/RT-DETRv4: Apache-2.0, 713 stars, pushed 2026-07-06. **Checked.**
2026-12-18 | gh api repos/Peterande/D-FINE/readme | gh | D-FINE-M COCO-only 52.3 AP, 5.62 ms; Objects365+COCO 55.1; licence note: Objects365 checkpoints "should not be assumed to be commercially cleared". **Checked**, tl-detect Round 2 correction holds.
2026-12-18 | gh api repos/VisDrone/VisDrone-Dataset (+README) | gh | repo licence null; README has no licence text. **Disagreement:** tl-detect cites VisDrone as CC BY-NC-SA 3.0 (from a third-party DetectionBench table); tl-data found no statement. Neither is the authors' terms → treat VisDrone as research-only, unresolved (tl-data Round 2 asked to find terms).
2026-12-18 | tl-detect accepted after Round 2 (Round 1 time claim corrected by worker).
2026-12-18 | arxiv.org/abs/2511.12342 journal ref | V | Journal ref: ITSC 2024, Edmonton, pp. 741-748; posted to arXiv 2025-11-15. **Checked**: tl-track Round 2 resolves the disagreement; both were right.
2026-12-18 | tl-track accepted after Round 2. Not reopened: Sensors 2026 26(21) 6815 UA-DETRAC tracker table (worker); AI City 2020 winner tables (worker).
2026-12-18 | Wang et al. CVPRW 2020 PDF (openaccess.thecvf.com) | V | Ablation row "Effectiveness 82.03 88.87 90.39 91.30 91.40"; text: post-processing of broken tracks "increase the effectiveness score by 6.87%". **Checked**, matches tl-turns Round 2.
2026-12-18 | tl-turns accepted after Round 2. LTRC FR_724 blocked (Cloudflare 403): needs a human download. PolyU UAV per-movement table (JICV 2023) not reopened (worker).
2026-12-18 | infodosar.ro mirror of Instrucțiuni AND 557-2025 (Monitorul Oficial) | V | Text: "În situația în care există îndoieli privind înregistrarea unui vehicul în categoria 4 (MTMA ≤ 3,5 t) sau în categoria 5 (autocamioane și derivate cu 2 axe), acestea vor fi înregistrate în categoria 5." Animal-drawn not counted on motorways, expressways, European national roads. **Checked**, matches tl-data. (The 45 % automatic-counter figure was not found by my text search; stays worker.)
2026-12-18 | tl-data accepted after Round 2. AI City 2021 data licence (non-commercial, covers trained models) and DOTA academic-only: worker, not reopened.
2026-12-18 | arxiv 2506.02359 PDF | V | "Auto-Labeling Data for Object Detection": YOLO11n VOC mAP50 Human 0.756 vs YOLOW-labelled 0.715; COCO YOLOW 0.460; BDD auto-label 0.31 h / $0.29 vs human 2,502 h / $46,327. **Checked** (note: the labeller in that row is YOLO-World).
2026-12-18 | arxiv 2511.16719 (SAM 3) PDF + gh api facebookresearch/sam3 | V | aerial-maritime-drone 10-shot 39.1 ± 0.8 **checked**; repo 12,571 stars, licence NOASSERTION (custom SAM License), pushed 2026-12-15 **checked**.
2026-12-18 | vtrc.virginia.gov 26-R53 PDF | V | VDOT survey "established a 5% error threshold as the primary accuracy target"; NYSDOT (cited as unpublished data, 2024): ≥2 non-consecutive hours day and night, ≥95 % total volume, 90 % for class bins ≥30 veh/h, 75 % for bins <30 veh/h; FDOT 95 % volume. **Checked**; note NYSDOT is second-hand via VDOT (NYSDOT text itself unpublished).
2026-12-18 | tmr.qld.gov.au MRTS251 PDF | V | Volume ±2 / ±5 / ±10 % (Level A/B/C); classifier >95 / >90 / >85 %; 12-bin classifier Level A (permanent), Level B (temporary). **Checked.**
2026-12-18 | tl-practice accepted after Round 2. ANSPDCP 174/2018 DPIA list item and EU 2019/947 120 m rule: worker (read at source by worker), not reopened. i7-12700H Intel edge benchmark: worker, vendor number.
2026-12-18 | gh api OpenTrafficCam/OTVision, OTAnalytics, rfonod/geo-trax, rfonod/stabilo (+OTVision pyproject) | gh | OTVision 38 stars GPL-3.0, pins ultralytics==8.4.218; OTAnalytics 26 stars GPL-3.0; geo-trax 61 MIT; stabilo 43 MIT. **Checked**, matches tl-oss.
2026-12-18 | datafromsky.com/trafficsurvey | curl | page text is JS-rendered; price (EUR 2.9 / 14.5 per h) and '95%' not visible to curl → stays **worker** (read via browser by tl-oss).
2026-12-18 | arxiv 2604.24419 (BMD-45, 2026-04-27) PDF | V | RT-DETRv2-X trained on UA-DETRAC 0.336 mAP50:95 on BMD-45 vs 0.838 in-domain; Grounding DINO zero-shot 0.13. **Checked.**
2026-12-18 | arxiv 2204.07442 (2022-04-15) PDF | V | Faster R-CNN-101: COCO 64.8, CityCam 73.92, UA-DETRAC fine-tuned 37.86, translated 61.49, adapted 77.83. **Checked.**
2026-12-18 | arxiv 2607.09583 (2026-07-10) | V | title "Promptable Concept Segmentation from Above: ... SAM 3 in Remote Sensing" **checked**; per-class numbers worker.
2026-12-18 | tl-adapt accepted after Round 2.
2026-12-18 | tl-oss accepted after Round 2. LTRC FR_724 (rosap 92000) obtained by tl-oss via browser: micro-F1 97.35-100 % over 9 scenes, no per-class numbers (worker). NDSU per-movement parse is the worker's own estimate. OTAnalytics flow-assignment file paths: worker.
2026-12-18 | gh api roboflow/supervision examples/traffic_analysis/rfdetr_example.py | gh | COCO ids [3,4,6,8], ByteTrackTracker, origin = first in-zone via setdefault. **Checked**, matches tl-oss.
