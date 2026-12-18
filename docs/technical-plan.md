# Traffic Counting Project — Technical Plan

Dec 7, 2026 · ceca

> Repo note: Markdown copy of the exported PDF. Notes marked "Repo note" are not part of the original.

## Project in brief

We are building a system for a traffic engineer that counts vehicles from video by category and direction, replacing his manual counts. It covers the two steps of his intersection studies.

- **Step 1, peak hour:** count every vehicle passing a fixed point over 24 hours, per hour, per category and per direction. Then find the busiest hour. The output is his Excel template `Raport_zilnic.xlsx`: one sheet per direction, 24 hourly rows (06–07 to 05–06) and 12 vehicle categories.
- **Step 2, turning movements:** at a T-intersection with legs toward Timișoara (west), Cenad (east) and Arad (south), count vehicles per category for the six movements: Cenad → Timișoara, Cenad → Arad, Timișoara → Cenad, Timișoara → Arad, Arad → Timișoara and Arad → Cenad.

**What we have:** two short drone videos of the T-intersection, one top-down and one oblique, plus the Excel template with sample numbers. **What we don't have:** the videos behind the sample numbers, which no longer exist, and any 24-hour footage. Processing hourly recordings from a traffic camera, locally or in the cloud, comes later, once the prototype is shown to work.

## Ground truth: one manual count for both steps

We hand-count one video once, and that single count is the reference for both steps. For every vehicle, write one row:

| Time in video | Category (12 from the template) | From | To |
| --- | --- | --- | --- |
| 00:42 | Autoturisme | Arad | Cenad |

- **Step 2 reference:** group the rows by From → To and category. This gives the six movement totals directly.
- **Step 1 reference:** place a counting line across one leg, for example the Cenad leg just east of the intersection. Eastbound (toward Cenad) = Timișoara → Cenad + Arad → Cenad. Westbound (from Cenad) = Cenad → Timișoara + Cenad → Arad. Group the rows into 1- or 5-minute intervals (the clips are shorter than an hour). This gives a small version of the Excel sheet.
- **If both videos were filmed at the same time,** counting one of them is enough, and both camera angles get compared on exactly the same vehicles. Otherwise, count each video.

The sample numbers in the template can't be used as ground truth, because the recordings behind them no longer exist. They are still useful as the output format, the list of categories and a rough check of class mix (cars are about 81% of traffic).

## Architecture

Both steps use the same pipeline. Only the counting rule changes: a line across the road for step 1, and an entry zone and exit zone per leg for step 2.

```mermaid
flowchart LR
    V["Video file<br/>drone or traffic camera"] --> D["Detector<br/>YOLO: box + class per frame"]
    D --> T["Tracker<br/>BoT-SORT: one ID per vehicle"]
    T --> S1["Step 1: counting line<br/>direction + time"]
    T --> S2["Step 2: entry/exit zones<br/>movement from → to"]
    C["Site config (YAML)<br/>lines, zones, leg names"] --> S1
    S1 --> E["Event log<br/>id, time, class, from, to"]
    S2 --> E
    E --> A["Aggregation<br/>counts per interval"]
    A --> X["Excel report<br/>Raport_zilnic + peak hour"]
    E --> R["Review video<br/>overlays to spot errors"]
```

> Repo note (Dec 18, 2026): the exact formats are now in [event-log.md](event-log.md) and [site-config.md](site-config.md). The event log has a direction column for step 1, there is one site config per camera view, and unclear vehicles are kept and flagged for review.

Two design rules:

- **Site settings live in a config file, not in code.** This covers line and zone coordinates, leg names and the class mapping. A new intersection needs a new config, not new code.
- **Save the event log, not only the totals.** From the log, any report can be regenerated and checked against the hand count one vehicle at a time. Processing hourly traffic-camera files later is the same pipeline run once per file by a worker.

## Technologies

The stack is Python end to end, built around Ultralytics YOLO. It needs no custom training to start.

| Part | Choice | Why |
| --- | --- | --- |
| Detector | Ultralytics YOLO26 (YOLO11 as fallback) | Ultralytics recommends YOLO26, its latest release, for new projects. COCO-pretrained weights already detect car, truck, bus, motorcycle and bicycle. |
| Tracker | BoT-SORT or ByteTrack (built into Ultralytics) | No separate setup |
| Lines, zones, overlays | Roboflow Supervision | Ready-made line and polygon-zone counters and annotators |
| Labelling (only when fine-tuning) | CVAT (free, self-hosted) or Roboflow | The pretrained model draws first-guess boxes; we correct them |
| Data and Excel | pandas + openpyxl | openpyxl fills a copy of the template and keeps its pictograms |
| Compute | Laptop for small tests; Colab or Kaggle GPU for full videos | Free |
| Later: hourly files | FastAPI + job queue + Docker, run locally or in the cloud | Decided once accuracy is proven |

> Repo note (Dec 12, 2026): the "Data and Excel" row is wrong about pictograms. Loading and saving the template with openpyxl 3.1.5 removed all 22 embedded images. The export needs another way to write into the copy. Solved on Dec 18, 2026: it edits only the cell values in the sheet XML, with lxml.

**Licensing:** Ultralytics is licensed under AGPL-3.0 or a paid Enterprise license. That's fine for a student prototype. If the engineer's company will use the system commercially, we need to settle this early, or switch to a detector with a permissive license (for example RT-DETR from its original repository).

## Public datasets

There are good public datasets, but none of them uses the Romanian 12-category scheme. They help the model handle drone or traffic-camera views. We still tune and test on the engineer's own footage.

| Dataset | View | Contents | Use for us | License |
| --- | --- | --- | --- | --- |
| [VisDrone](https://docs.ultralytics.com/datasets/detect/visdrone) | Drone | 8,629 aerial images, 10 classes incl. car, van, truck, bus, motor, bicycle; ready Ultralytics config | Step 2: fine-tune for small top-down vehicles | Research |
| [inD](https://www.connectedautomateddriving.eu/blog/drone-dataset-of-naturalistic-road-user-trajectories-from-intersections/) | Drone, intersections | 10 h from 4 German intersections: 8,400+ vehicles, 2,400 bicycles, 3,300 pedestrians; 4K at 25 Hz; vehicle types only car and truck_bus | Step 2: close to our setting; test movement logic | Free, non-commercial, by application |
| [DroneVehicle](https://arxiv.org/pdf/2003.02437v1.pdf) | Drone, RGB + infrared | Vehicle detection and counting benchmark | Night or low light, if ever needed | Research |
| [MIO-TCD](https://tcd.miovision.com/challenge/dataset.html) | Fixed traffic cameras | 786,702 images from thousands of cameras; 11 classes incl. articulated truck, single-unit truck, pickup, work van, bus | Step 1 with a fixed camera; maps well to the truck and van categories | Research (cite the paper) |

The rare categories (tractors, animal-drawn vehicles, vehicles with trailers) are missing from every dataset and appear only a few times a day. For these, plan on simple rules or a "flag for manual review" step instead of training.

## Plan

First, prove the pipeline on the two intersection videos. Deployment on hourly camera files comes after that.

- [ ] Get the two videos in full, and note each one's resolution, frame rate and length.
- [ ] Hand-count one video (or both, if they were filmed at different times) into the ground-truth sheet.
- [ ] Baseline: pretrained YOLO26 + tracker + entry/exit zones on both videos. Compare with the hand count per movement and category.
- [ ] Compare top-down vs oblique using real error numbers. This answers the engineer's camera-angle question.
- [ ] Step 1 demo: counting line on the Cenad leg, 1–5-minute intervals, written into a copy of `Raport_zilnic.xlsx`, with the peak interval reported.
- [ ] Where small top-down vehicles are missed, fine-tune on VisDrone.
- [ ] For categories the pretrained model can't split (vans vs minibuses, trucks by axles), label a few hundred frames from the engineer's footage and fine-tune.
- [ ] After that: hourly processing of traffic-camera files, locally or in the cloud.

**To ask the engineer for:**

- [ ] Were the two videos filmed at the same time?
- [ ] A few hours of footage from the camera that will actually be used for step 1, covering day, evening and at least one night hour.
- [ ] Hand counts for one or two of those hours, if he can do them.

## Sources

- [Ultralytics YOLO models](https://docs.ultralytics.com/yolo/): YOLO26 as the recommended starting point, YOLO11 as the alternative
- [Ultralytics docs and licensing](https://docs.ultralytics.com/)
- [VisDrone dataset (Ultralytics)](https://docs.ultralytics.com/datasets/detect/visdrone)
- [inD dataset overview](https://www.connectedautomateddriving.eu/blog/drone-dataset-of-naturalistic-road-user-trajectories-from-intersections/) and [inD license notes](https://tactics2d.readthedocs.io/en/latest/dataset_support/ind/)
- [DroneVehicle paper](https://arxiv.org/pdf/2003.02437v1.pdf)
- [MIO-TCD dataset details](https://tcd.miovision.com/challenge/dataset.html)
