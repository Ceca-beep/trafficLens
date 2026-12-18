# tl-data (S4): datasets, benchmarks, labelling. Report, 2026-12-18

Evidence rules: every cited source is in `tl-data-log.md`. "measured" = authors' own number on their data. Anything
resting on one source is UNVERIFIED. I did not open the paper PDFs (no PDF tool); numbers come from abstracts, dataset
pages and Zenodo/figshare/Hugging Face metadata.

## Answer to the scope question

1. **Legally usable for commercial work today, verified at source (CC BY 4.0 on Zenodo):** Roundabout Aerial Images
   (Spain, drone, car/truck/cycle/bus, 15 k frames, 246 k boxes), Aerial Multi-Vehicle Detection (Cyprus, drone
   top-down, car/bus/truck, 9 k images, 258 k boxes), EPFL Swiss roundabouts (drone, trajectories only, car/bus/truck),
   Truck Image Dataset (Brazil, axles, 1 053 trucks). Plus Open Images and COCO-style generic sets (licence caveats below).
2. **Not usable commercially (or licence unclear):** inD/highD/rounD (non-commercial, form), MIO-TCD (CC BY-NC-SA 4.0),
   AI City (request form + agreement, terms not read), VisDrone / DroneVehicle / UA-DETRAC / UAVDT (no licence statement
   found; treat as research-only until the authors say otherwise). Training on them for a paid product is a legal risk we
   cannot clear from public pages. Also note the YOLO weights themselves are AGPL (S1/S5 scope), a separate issue.
3. **Class mapping:** no public set has more than 5 vehicle classes, and none has axle counts, trailers, tractors or
   animal-drawn carts as labels. At best they cover CNAIR 1 (bike/moto), 2 (car), 8 (bus) and one lump "truck" that
   spans CNAIR 4-7, 10. The rare classes and the axle split must come from our own labelling. Not found: any public tractor,
   horse-cart or trailer-labelled road set.
4. **Ground-truth turning movement counts:** the only public set I found with per-movement vehicle counts as ground truth is
   AI City Challenge 2020/21 Track 1 (31 clips, ~9 h, 20 fixed-camera views, 2 classes: four-wheel vehicles vs freight
   trucks). Not drone, not Romanian, not 12 classes, and it needs a request form. No drone set with published TMC ground truth found.
   Several drone sets (inD, Swiss roundabouts, FLUID) have full trajectories, from which movement counts can be derived by
   us, but that is derived ground truth, not an official count.

## 1. Top 5 (ranked for "train and evaluate before we have our own video")

| # | Candidate | Verdict | Why | Source in log |
|---|---|---|---|---|
| 1 | **Roundabout Aerial Images** (Zenodo 6407460, Data 2022) | START FROM (pretraining/detector warm-up) | CC BY 4.0, 15 474 frames 1920x1080 drone, 8 Spanish roundabouts (European vehicle mix), 245 763 boxes; VOC XML; only car/truck/cycle/bus | zenodo 6407460, HF mirror card |
| 2 | **Aerial Multi-Vehicle Detection** (Zenodo 7053442, KIOS Cyprus) | START FROM (nadir drone detector data) | CC BY 4.0, 9 048 top-down images, 258 159 boxes, car/bus/truck, has train/val/test split; caveat: some images from Harpy Data, provenance stated by record | zenodo 7053442, HF card |
| 3 | **EPFL Swiss roundabouts trajectories** (Zenodo 15077435, 2025) | REUSE PART (evaluation of counting logic) | CC BY 4.0, ~11 h of 4K drone video at 120 m turned into georeferenced trajectories (car/bus/truck, WGS84, timestamps), small (448 MB). No video in the record, so it tests the counting/zone logic, not the detector | zenodo 15077435 |
| 4 | **AI City Challenge 2020/21 Track 1 counting data** | BORROW IDEA (evaluation protocol); REUSE PART if licence allows | Only found set with movement-specific counts as ground truth, plus a hidden-set protocol; 2 classes only; access by request form and agreement whose terms I did not read | arXiv 2104.12233 (ar5iv), aicitychallenge 2024 data page |
| 5 | **Truck Image Dataset** (Zenodo 17128113) + paper arXiv 2204.01868 | REUSE PART (axle-class sub-classifier idea) | CC BY 4.0; 1 053 truck crops with Truck/Axle/Tandem/Tridem labels (3 927 axles). Side view from a roadside camera, mixed with Euro Truck Simulator 2 images; small, Brazilian trucks. Shows the axle task is separate from the detector | zenodo 17128113 |

Honourable: **FLUID** (drone, 3 signalised intersections, ~5 h, >20 000 road users, 8 categories, figshare; licence field empty, so ask), **inD**
(best intersection-drone structure, but non-commercial). VisDrone is the most-used drone detection set and fine for
benchmarking offline, not for a shipped model until licence clarified.

## 2. Full table

Columns: name | type | what | licence | size | classes / mapping to CNAIR (C1 bike+moto, C2 car, C3 minibus, C4 light truck, C5-C7 trucks by axles/articulated, C8 bus, C9 tractor, C10 truck+trailer, C11 car/light+trailer, C12 animal-drawn) | verdict.

| Dataset | What | Licence | Size / metric | Classes and CNAIR fit | Verdict |
|---|---|---|---|---|---|
| Roundabout Aerial Images (Puertas et al., Data 2022) | Drone video frames, Spanish roundabouts, VOC boxes | **CC BY 4.0** (Zenodo record) | 15 474 frames, 245 763 boxes (HF mirror card; record files ~12 GB each tar) | car, truck, cycle, bus. C2, C8, C1 (cycle, unclear if moto), truck lumped | START FROM |
| Aerial Multi-Vehicle Detection (Makrigiorgis et al., KIOS) | Top-down drone images, Cyprus | **CC BY 4.0** | 9 048 images, 258 159 boxes (HF card); ~15 GB | car, bus, truck. C2, C8, truck lumped | START FROM |
| EPFL Swiss roundabouts (2025) | Drone trajectories CSV (WGS84) | **CC BY 4.0** | ~11 h 4K video behind it; 448 MB CSVs | Car, Bus, Truck | REUSE PART |
| Truck Image Dataset (Marcomini and Cunha) | Truck crops with axle boxes | **CC BY 4.0** | 1 053 trucks, 3 927 axles, 1 172 tandem, 188 tridem; 979 MB | Truck/Axle/Tandem/Tridem: supports axle-based C5-C7 only; side view | REUSE PART |
| FLUID (Chen et al., 2025/26) | Drone, 3 signalised intersections, trajectories + video | figshare licence field **empty**: ask authors | ~5 h, >20 000 TPs, 8 categories; video ~17 GB | 8 categories (list not read) | BORROW IDEA, ask licence |
| DeepUrban (DeepScenario, ITSC 2024) | Drone ~100 m, dense urban intersections, 3D objects | not checked | not read | not read | BORROW IDEA |
| inD (RWTH ika) | Drone, 4 German intersections, trajectories | **non-commercial only**; request form; commercial rights sold by levelXdata | ~8 200 vehicles + 5 300 VRUs | car, truck/bus, pedestrian, bicyclist. Truck and bus merged | BORROW IDEA (train nothing for product) |
| highD / rounD / exiD | Drone, German highways / roundabouts / ramps | same site and same non-commercial form (highD terms not separately read: UNVERIFIED) | highD 110 500 vehicles | vehicle type, size | SKIP for training; maybe offline eval |
| VisDrone2019 (Tianjin Univ.) | Drone video/images, 14 Chinese cities | **no licence stated** in repo/README (repo licence null); HF mirrors carry contradictory tags (CC-BY-SA, CC-BY-NC-SA, MIT): untrustworthy | 261 908 frames in 288 clips + 10 209 images; >2.6 M boxes; 2 685 GitHub stars | pedestrian, people, bicycle, car, van, truck, tricycle, awning-tricycle, bus, motor. Van and tricycle do not match CNAIR | REUSE PART offline only |
| DroneVehicle (VisDrone) | RGB+IR drone, oriented boxes | no licence stated (repo null) | 56 878 images; car 389 779 RGB boxes | car, truck, bus, van, freight car | SKIP (oriented-box, IR focus) |
| UAVDT | Drone, vehicles | not found | ~80 000 frames from 10 h | vehicle category attribute | SKIP: unclear licence |
| UA-DETRAC | Fixed-camera traffic, China | not found on page | 10 h, 24 locations, 25 fps, 960x540, >140 k frames | classes not read | BORROW IDEA (used by the 2026 TMC paper) |
| MIO-TCD | Fixed traffic cameras, Canada/USA | **CC BY-NC-SA 4.0** (page) | >500 000 images, 8 000 cameras | class list not confirmed | SKIP for product; class taxonomy not confirmed (not read) |
| AI City 2020/21 Track 1 counting | 31 clips, 20 views, movement-specific counts | request form + data licence agreement (terms not read) | ~9 h | four-wheel vehicles, freight trucks | BORROW IDEA / REUSE if licence OK |
| BDD100K | Dashcam | repo code BSD-3-Clause; **data licence not found** | n/a | n/a | SKIP: wrong viewpoint |
| COCO | General | terms page unreachable by fetch: NOT verified | n/a | car, bus, truck, motorcycle, bicycle | SKIP (no tractor/trailer; wrong viewpoint) |
| Open Images V7 | General | annotations CC BY 4.0, images "listed as" CC BY 2.0 with no warranty | ~16 M boxes total | vehicle classes incl. truck; not checked for tractor | BORROW IDEA for rare-class mining |
| FGVD | Car-mounted cam, India | CC BY 4.0 | 5 502 images, 210 labels | two-wheelers, auto-rickshaws, trucks | SKIP (viewpoint, region) |
| HAGDAVS | Drone ortho-mosaic RGB+DSM | CC BY 4.0 | 1.4 GB | car, motorcycle, ghost | SKIP |
| Intersection Monitoring (Zenodo 7727882) | Infra camera + GNSS GT of one test car | CC BY 4.0 | ~11 GB | single instrumented vehicle | SKIP |
| SB-SIF synthetic intersections | BeamNG crash footage | CC BY 4.0 | ~47 GB | accidents, not counting | SKIP |
| CARLA | Simulator | code MIT, assets CC-BY (README); 14 845 stars, push 2026-12-17 | n/a | needs own scenes; no Romanian trucks/trailers/carts | BORROW IDEA (rare classes), effort high |

### Labelling tools (verified via GitHub API)
| Tool | Licence | Stars, last push | Note |
|---|---|---|---|
| CVAT | MIT | 17.3 k, 2026-12-17 | video interpolation of boxes, tracks; self-host, so videos never leave us |
| Label Studio | Apache-2.0 | 28.9 k, 2026-12-17 | general; heavier for video tracking |
| Grounding DINO | Apache-2.0 | 10.8 k, push **2024-08-12** (stale) | open-vocabulary auto-labelling; code only was checked, weights licence not read |
| autodistill (Roboflow) | Apache-2.0 | 2.8 k, 2026-09-29 | auto-label with a big model, train a small one |
| SAM 3 | custom "SAM License" (2025-11-19), SPDX NOASSERTION | 12.6 k, 2026-12-15 | read terms before use; not read |
| RF-DETR (detector option) | Apache-2.0 | 10.4 k, 2026-12-17 | non-AGPL alternative detector; not benchmarked here |
| Ultralytics | **AGPL-3.0** | 64 k | for context; Ultralytics' own VisDrone config is also AGPL |

## 3. Transfer notes
- **Autonomous-driving sets (BDD100K, COCO) transfer poorly:** dashcam/street views, wrong scale and angle, no axles. Use only for generic pretraining, not evaluation.
- **Aerial sets (DOTA, xView) were on my list but I did not open them.** Not covered.
- **Trajectory-only sets** (inD, Swiss, FLUID) cannot train a detector, but they can test the counting rule and zone logic: replay trajectories through our entry/exit zones and compare to counts derived from the trajectories' own labels. Breaks: classes are coarse and the movements are in roundabouts, not a Romanian T-junction.
- **TMC method link:** arXiv 2607.10949 (Jul 2026) discovers entry/exit zones from tracks; 3.4% median classification error and median per-movement GEH 2.43 on 25 Bengaluru cameras, **measured** by the authors on their own data (heterogeneous traffic). Useful as an evaluation recipe (GEH per movement), and it used 10 UA-DETRAC sequences. Only abstract read.
- **Domain gap warning:** Chinese (VisDrone/UA-DETRAC) and North American (MIO-TCD) vehicle mixes differ from Romanian traffic (tractors, carts, old trucks). Expect weaker rare-class performance; this is an estimate, not a measured result.

## 4. Looked for and did not find
- Any public set with **tractors, tractors with trailers, car + trailer, or animal-drawn carts** labelled on roads (Zenodo and Hugging Face searches; GitHub search returned almost nothing, arXiv rate-limited). Hugging Face "tractor" hits were construction/agricultural pictures and unrelated records (licence "other" on one; not opened).
- Any **Romanian** traffic video or vehicle set.
- Any public **drone** set with published per-movement TMC counts.
- Any road set labelled in **CNAIR-style** classes (axle-based).
- Licence texts for UA-DETRAC, UAVDT, VisDrone, DroneVehicle, COCO, BDD100K data, and the AI City agreement: not found/not readable.
- A **fixed-CCTV 24 h count** set with ground truth.

## 5. Open questions and missing tools
- arXiv export API returned HTTP 429 after four queries, so the 2025-2026 sweep (axles, trailers, UAV benchmarks, synthetic) is **thin**. Another worker or a later round should redo: "vehicle counting benchmark 2025", "drone intersection dataset 2026", "agricultural vehicle road dataset".
- No PDF reader here: AIC reports and the axle paper (2204.01868) were not read.
- Ask the VisDrone and UA-DETRAC authors for explicit licence statements, or avoid them for shipped weights.
- Decision for the team: **budget our own labelling.** Estimate: public data can warm up cars/buses/trucks/bikes, but the 12-class split needs our own labelled video of Timisoara/Cenad/Arad legs; the rare classes need targeted collection. Recommended workflow (estimate, not tested): self-hosted CVAT, auto-label with a pretrained detector, correct by hand, mine rare frames.
- Does a CC BY 4.0 train set make the YOLO weights commercial-safe? No: the AGPL code/weights issue is independent of data licences.

## Round 1 top 3
1. Roundabout Aerial Images (CC BY 4.0)
2. Aerial Multi-Vehicle Detection (CC BY 4.0)
3. EPFL Swiss roundabouts trajectories (CC BY 4.0) for counting-logic evaluation

## Round 2 (2026-12-18)
Sources are in the log under "# Round 2". PDF tool used for the VisDrone, UA-DETRAC, UAVDT, xView, DOTA papers.

### R2 answers in 5 lines
1. **Licences of VisDrone, UA-DETRAC, UAVDT: still no authoritative text.** Official sites and papers contain none. Hugging Face and Roboflow mirrors contradict (CC BY-SA 3.0, CC BY-NC-SA 3.0, CC BY 4.0). Decision rule for us: treat all three as research-only for shipped models; ask the authors if we want them.
2. **AI City Track 1 data is closed to us.** The 2021 agreement limits data and *models trained on it* to non-commercial academic use after the challenge, and the request form is deprecated with old datasets "no longer accessible". Borrow the protocol only.
3. **FLUID has a trailer class** (8 categories: car, tricycle, van, truck, bus, trailer + pedestrian, moped), but no licence text anywhere; ask the authors. Code is Apache-2.0.
4. **DOTA is academic-only (verified). xView licence not found** (secondary source says CC BY-NC-SA); both are 0.3 m satellite imagery, wrong resolution for drone video.
5. **The CNAIR class definitions are public** (AND 557-2025, 12 categories, Annex 1) and contain rules that change our class design (below).

### R2.1 Licence findings (orders 1 and 3)
| Dataset | What I opened | Result | Status |
|---|---|---|---|
| VisDrone | repo README, paper (arXiv 2001.06303), aiskyeye.com home and download pages, HF card | no licence text from authors; Voxel51 card says cc-by-sa-3.0 and "copyright reserved by AISKYEYE"; other mirrors differ | UNVERIFIED, treat as research-only |
| UA-DETRAC | dataset site, paper (arXiv 1511.04136) | classes **car, bus, van, others**; 8 250 vehicles, 1.21 M boxes; no licence text | not found |
| UAVDT | project page, paper (arXiv 1804.00518) | classes **car, truck, bus**, truck+bus <10 % of data; no licence text | not found |
| AI City 2021 Track 1 | deprecated request form (browser) + 2021 data licence PDF | non-commercial academic use only, applies to trained models; no redistribution; form says old datasets no longer accessible; Track 1 forbids labelling for counting | **closed to us** |
| DOTA | dataset page | academic only, commercial prohibited; Google Earth terms also apply | **verified NC** |
| xView | paper + site | licence not found | not found |

### R2.2 FLUID (order 2)
Paper's "Data Availability" is one line: full dataset on figshare (10.6084/m9.figshare.29974954), code on GitHub (Apache-2.0). Comparison table lists motor classes **car, tricycle, van, truck, bus, trailer** and VRUs **pedestrian, moped**. No licence or terms statement in the paper; the figshare licence field is empty. Raw videos are on figshare (3 files, 3.6-7.3 GB). Verdict upgrade: REUSE PART if authors confirm licence (trailer class is rare in public sets).

### R2.3 The 2025-2026 sweep (order 4), new candidates
| Candidate | What (opened) | Licence | Verdict |
|---|---|---|---|
| **TRANSSET** (Data in Brief 2026, PMC13527470) | 4 704 drone frames (1024x1024 from 4K), two NC highways, oblique 140-200 ft; 8 classes incl. **trailer**, pickup truck, van; VOC/COCO/YOLO | article CC BY-NC; figshare data licence field empty; raw video withheld by NCDOT | BORROW IDEA (US highway, oblique, trailer class); clear licence first |
| **UTUAV** (Drones 2026, MDPI) | drone at 100 m and 200 m, intersection + roundabout; YOLOv11/12, RT-DETR baselines | data licence not read | BORROW IDEA: its key result is that random frame splits leak and overstate accuracy. Same as our rule: split by whole video |
| FLUID | see above | none stated | REUSE PART pending licence |
| CVUTD (arXiv 2606.07708) | ego-bicycle + drone cross-view identity matching, 8 Regensburg intersections | not checked | SKIP (not counting) |
| Leads only, not opened: arXiv 2411.02349 (drone, Hohhot intersections), arXiv 2608.07571 (review of UAV vehicle detection), TrafficNight (ECCV 2024) | | | check next round |
- **Agricultural/horse-cart:** only leads found via search (HETRA, Indian traffic with a horse-cart class; a Bangladeshi Roboflow set with Tractor and Horse-Cart classes); neither opened, no licence read, no Eastern European set. A Hugging Face "ROdataset" turned out to be Russian winter dashcam images, not Romanian (opened, discarded).
- **Trailers:** now two public sets with a trailer label (FLUID drone-urban, TRANSSET drone-highway), both licence-unclear.
- arXiv API was still 429; I used web search plus direct page reads. The sweep remains partial.

### R2.4 DOTA and xView (order 5)
- **DOTA** (v2.0: 18 categories, 1 793 658 instances, per the paper): vehicle classes are **small vehicle** and **large vehicle** only; images from Google Earth/satellites/aerial; **academic only**. SKIP: coarse classes, wrong GSD, NC.
- **xView**: WorldView-3 at 0.3 m GSD, >1 M objects, 60 classes with 8 truck child classes (pickup, utility, cargo truck, truck tractor, trailer etc. per Ultralytics class list via search). Vehicles are ~tens of pixels, so classification detail does not transfer to drone video at 60-120 m. Licence not found. SKIP for training; maybe useful only as a class-hierarchy idea.

### R2.5 Romanian class definitions and rules (order 6): official text opened
Source: Instrucțiuni AND 557-2025 for the 2026 census (Monitorul Oficial, read through the infodosar.ro mirror; exact publication date of the final version unverified, search snippets disagree). Annex 1, categories:
1 bicycles and motorcycles (incl. mopeds, scooters, e-scooters) | 2 cars incl. off-road | 3 minibuses ≤8+1 seats | 4 vans and special vehicles ≤3.5 t | 5 trucks and derivatives, 2 axles (>3.5 t) | 6 trucks 3 or 4 axles | 7 articulated (tractor + semi-trailer), >4 axles, tractor units with trailer | 8 buses/coaches (incl. minibuses >8+1) | 9 tractors with or without trailer, agricultural, construction machines | 10 trucks >3.5 t with trailer | 11 cars, vans ≤3.5 t with trailer | 12 animal-drawn.
Rules that matter for our design (all from the same text):
- Tractors **with or without trailer are recorded as one line**: no need to classify the trailer for category 9.
- Doubt between cat. 4 (≤3.5 t) and cat. 5 (2-axle truck): **record cat. 5**. Gives a default for the hard van/light-truck split.
- Minibuses >8+1 seats go to buses; trailers/caravans towed by coaches are **not** counted separately; technical vehicles (cranes etc.) are counted with the matching truck/axle class.
- Animal-drawn vehicles are **not counted on motorways, expressways, European national roads** (so only on lower roads). Road works vehicles, convoys and race vehicles are not recorded.
- Manual counts in hourly blocks; 8 h (8-12, 14-18) national roads or 14 h (6-20) county/communal roads, and **one 24 h day (20 May 2026, 06:00-06:00)**. Permanent automatic counters (totaliser/classifier) cover about 45 % of the national network.
Implication: the CNAIR classes are partly **defined by weight and seats, which video cannot see**. Expect a confusion cluster (3 vs 8, 4 vs 5, 6 vs 7). Plan to report these merged groups as well as the 12 classes, and agree the doubt-rule with the engineer.

### R2 verdict changes
- AI City Track 1: BORROW IDEA only (data closed, non-commercial).
- VisDrone, UA-DETRAC, UAVDT: research-only, unchanged.
- FLUID: raised to REUSE PART pending licence; TRANSSET: new BORROW IDEA; UTUAV: new BORROW IDEA (leakage warning).
- DOTA: SKIP (verified NC). xView: SKIP.

### R2 still not found / needs a person
- Any licence statement from the VisDrone / UA-DETRAC / UAVDT authors: needs an email from the team (I contacted nobody).
- Licence for FLUID and TRANSSET data (figshare fields empty).
- Any tractor / horse-cart / trailer-labelled road set for Eastern Europe.
- The 2411.02349, 2608.07571 and HETRA leads are unopened.
