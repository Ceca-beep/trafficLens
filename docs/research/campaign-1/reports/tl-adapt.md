# tl-adapt (S7): generalising and cheap adaptation

Written 2026-12-18. Log: `tl-adapt-log.md` (about 75 distinct sources opened, every citation below has a log line).

**Time actually spent: about 7 minutes of wall clock (01:41 to 01:48 EET).** The brief asked for about 60 minutes. The tools returned quickly and I stopped when I had the source count and the main answers, not because the time box was used up. The gaps are listed in section 4; ask for a Round 2 if you want the full time box spent on them.

## Answer to the scope question (short)

1. **Cheapest way to adapt to a new intersection or camera:** do not run a foundation model at count time. Use it once as a **pre-labeller** (text prompt, then a human fixes the boxes), fine-tune a **small closed-set detector** on those frames, and measure the count error against the hand count. The open-vocabulary detectors are weak zero-shot on aerial and driving viewpoints: Grounding DINO 21.5 mAP and OWLv2 19.8 on RF100-VL aerial (measured), and the best aerial OVD scored 27.6 % F1 with 69 % false positives (measured). With 10 labelled examples per class, Grounding DINO reaches 32.4 on aerial and SAM 3 goes from 20.9 to 39.1 AP on aerial-maritime-drone (measured). Auto-labels were close to human labels on VOC and COCO, but worst on driving-viewpoint BDD (measured, section 2).
2. **How many labels:** no source I found measures labelled frames per intersection for vehicle detection. My **estimate**, not a finding: start with 100 to 300 corrected frames per camera setup and fit a learning curve on a held-out site. Indirect evidence: SSOD saturates at about 100 shots per class on a 7-class dataset (measured, Beetle), and a camera-trap classifier needed only about 150 crops per class (measured, abstract). Rare CNAIR classes will never reach that, so they need rules or a manual-review flag.
3. **Where foundation and open-vocabulary models fail at counting:** (a) dense scenes: the counting benchmarks used by SAM 3 and Qwen3-VL hold 2 to 10 objects per image; (b) VLMs on traffic video: best 57 % accuracy and weak at tracking (measured, 2024 study); (c) per-frame instance counts jitter (anecdote: 19 to 28 on one clip); (d) fine-grained classes (axles, trailers) are not in short noun prompts, and axle counting needs a side view that a drone does not give; (e) video cost grows with object count (SAM 3 paper).
4. **Licence traps:** SAM 3 is a custom SAM License with gated weights; DINO-X, T-Rex2 and Grounding DINO 1.5 are cloud APIs (images leave the machine); YOLO-World is GPL-3.0; Ultralytics YOLO is AGPL-3.0; RF-DETR N/S/M/L is Apache-2.0 but its Atto/Femto/Pico/XL/2XL weights are under the PML 1.0 licence.

## 1. Top 5

| # | Pick | Verdict | Why (source) |
|---|---|---|---|
| 1 | **SAM 3 / SAM 3.1** (Meta) as the pre-labeller and for propagating labels along video | REUSE PART (offline labelling only, not in the counting loop) | Text or exemplar prompts give masks plus IDs; zero-shot box cgF1 55.7 vs OWLv2 16.9 and Grounding DINO 6.0 on Meta's own benchmark (measured by authors). Adapts best with few labels (ODinW13 10-shot 71.8 AP). Needs a CUDA GPU (README), so run it on Colab or Kaggle, not the dev box. Custom licence and gated weights: read it before relying on it. [SAM 3 paper, README, LICENSE] |
| 2 | **RF-DETR N/S/M/L** (Apache-2.0) as the fine-tune target | START FROM (for the adapted detector) | Built on a DINOv2 backbone; the paper is written around fine-tuning to new domains where open-vocabulary models fail. On RF100-VL RF-DETR-S 60.2 AP50:95 vs YOLO11-M 56.5 (reported by Roboflow, own benchmark). Avoids AGPL. Overlaps S1 (detectors), so S1's verdict wins if they conflict. [rf-detr README, arXiv 2511.09554] |
| 3 | **Grounding DINO (open weights, Apache-2.0) and OWLv2 (Apache-2.0) via autodistill** as a second labeller | REUSE PART | Open weights on Hugging Face, no cloud. Zero-shot on aerial is weak (above), so they give a first draft only. Autodistill (Apache-2.0) wires a base model to a target model; its own README says base models "are not perfect yet". [HF cards, autodistill README, RF100-VL] |
| 4 | **Few-label recipe: pseudo-label, then correct, then fine-tune; active learning to pick frames; SSOD only if labels stay scarce** | BORROW IDEA | VLM auto-labels at confidence 0.2 gave YOLO11n mAP50 0.715 vs 0.756 human on VOC and 0.460 vs 0.496 on COCO (measured), but BDD only 0.298 and the biggest gap (measured). Do not filter for precision: the highest threshold (0.8) gave the worst models (measured). [arXiv 2506.02359] |
| 5 | **Qwen3-VL (Apache-2.0) as a reviewer of flagged crops, not as a counter** | BORROW IDEA for review; SKIP for counting | Strong grounding and CountBench 84 to 94 (measured, 2 to 10 objects), but no traffic or drone count benchmark exists, and VLMs "cannot reliably count in complex scenes" (measured, Padova 2025). Could help sort rare-class crops into a manual-review queue. [Qwen3-VL report, arXiv 2512.15254] |

## 2. Full table of candidates

Fields: type; code / weights licence; stars and last push; stage; metric; hardware; data to adapt; verdict. "m" = measured by the source's authors, "r" = reported without method, "e" = my estimate. GitHub stars and push dates from `gh api` on 2026-12-18.

| Candidate | Type / licence / activity | Stage | Metric and number | Hardware and speed | Data to adapt | Verdict |
|---|---|---|---|---|---|---|
| SAM 3 / 3.1 [facebookresearch/sam3, arXiv 2511.16719] | repo + paper (2025-11); custom SAM License, weights gated on HF; 12571 stars, push 2026-12-15 | label, track | LVIS zero-shot mask AP 48.8 vs 38.5 (m); CountBench acc 93.8 / PixMo-Count 86.2 (m, 2-10 objects); aerial-maritime-drone AP 20.9 zero-shot, 39.1 10-shot (m) | H200: 30 ms/image with 100+ objects (m); video latency grows with objects, 2 H200 for 10 objects at 30 fps (m); SAM 3.1 "Object Multiplex" faster (r); needs CUDA GPU | 0 to 10 examples | REUSE PART, offline labelling |
| SAM 3.1 on Apple Silicon [bluequbits blog] | blog, one author | label | per-frame count 19-28 on 53 s highway clip, no ground truth; ~0.5 fps (every frame) to ~7.8 fps (every 15th), 53 s clip ~6 min | M-series Mac, 720p | none | UNVERIFIED anecdote, BORROW "detect every N frames" idea |
| SAM 2 [facebookresearch/sam2] | repo, Apache-2.0; 20373 stars, push 2026-05-30 | track, propagate labels | not measured by me | GPU | click prompts | REUSE PART for label propagation (S2 covers tracking) |
| Grounding DINO [IDEA-Research/GroundingDINO, HF] | repo + weights Apache-2.0; 10807 stars, push 2024-08-12 (stale) | label | RF100-VL zero-shot 15.7 all / 21.5 aerial; 10-shot 33.6 all / 32.4 aerial (m, RF100-VL authors) | GPU preferable | 0 to 10 shots | REUSE PART |
| Grounding DINO 1.5, DINO-X, T-Rex2 [IDEA-Research API repos] | cloud API only; wrapper repos Apache-2.0, T-Rex repo licence NOASSERTION; push 2025 | label | DINO-X 22.5 cgF1 on SA-Co/Gold box (m by SAM 3 authors); no price found in README | images are uploaded to the vendor | text or visual prompt | SKIP (cloud, privacy, no weights) |
| OWLv2 [HF google/owlv2-*, arXiv 2306.09683] | weights Apache-2.0 | label | RF100-VL zero-shot 13.6 all / 19.8 aerial (m); best aerial OVD on LAE-80C 27.6 % F1, 69 % FP (m) | GPU preferable | prompts only | REUSE PART as draft labeller |
| YOLO-World [AILab-CVC/YOLO-World] | repo GPL-3.0 ("supported for commercial usage", commercial licence by contacting Tencent); 6634 stars, push 2025-02-26 (stale) | label | zero-shot weak on VisDrone (search summary only, no number taken) | real-time | prompts | SKIP (GPL, stale) |
| UAV-OVD / CAGE [arXiv 2509.06011] | paper 2025-09 | label | +5.3 mAP zero-shot on VisDrone over YOLO-World-v2 (r, abstract) | light | needs UAVDE-2M | BORROW IDEA; licence not checked |
| Florence-2 [HF microsoft/Florence-2-large] | MIT weights, ungated | label, caption | no traffic number read | GPU | prompts | SKIP (no evidence it beats the above here) |
| autodistill [autodistill/autodistill] | repo Apache-2.0; 2816 stars, push 2026-09-29; plugins separate | label to train | wiring, no metric | per plugin | prompts to class map | REUSE PART |
| Auto-labeling paper [arXiv 2506.02359] | paper 2025-06 | label to train | see section 1 row 4 (m) | auto-label BDD in 0.31 h, $0.29 on an L40S (m); human est. 2502 h, $46k at $0.036/box (m, their assumptions) | none | BORROW IDEA |
| RF-DETR [roboflow/rf-detr, arXiv 2511.09554] | repo Apache-2.0 (N/S/M/L), PML 1.0 for other sizes; 10368 stars, push 2026-12-17 | detect | see section 1 row 2 | S 3.5 ms, M 4.4 ms (r, Roboflow GPU) | fine-tune | START FROM |
| RT-DETR / D-FINE | repos Apache-2.0; 5732 / 3445 stars, push 2026-12 | detect | D-FINE-M RF100VL AP50:95 60.6 (r, via RF-DETR README) | | fine-tune | REUSE PART (S1 owns) |
| Ultralytics YOLO11/YOLO26 | AGPL-3.0; 64340 stars | detect | RF100VL YOLO26-M 58.7 (r); YOLO11 ~ YOLOv8 on RF100-VL, size adds <= 1.9 mAP (m) | | docs advise >= 1500 images and >= 10000 instances per class (r, YOLOv5-era) | already planned; licence risk stays |
| RF100-VL [roboflow/rf100-vl, arXiv 2505.20612] | benchmark, Apache-2.0 repo; needs free Roboflow key (not downloaded) | evaluate | see section 1; fully supervised YOLOv8n 54.9 (m) | | | BORROW IDEA (few-shot protocol) |
| SSOD: MixPL, Semi-DETR, Consistent-Teacher [arXiv 2601.13380] | paper 2026-01 | adapt | COCO 41.6 mAP at 150 shots/class; Beetle 71.1 mAP at 100 shots then plateau (m) | | k shots per class | BORROW IDEA |
| Active learning [arXiv 2508.19906, 2504.16136] | papers 2025 | choose frames | one detector run up to 282 GPU h on driving data; method rankings vary by validation set (m) | | | BORROW IDEA (pick frames from the new site, cover day and night) |
| Weak-supervision test-time adaptation [arXiv 2407.05607] | paper 2024 | adapt | abstract only | | operator gives weak labels | BORROW IDEA (the engineer reviews flagged clips) |
| Unsupervised aerial vehicle domain adaptation [arXiv 2507.20976] | paper ICCV 2025 | adapt | AP50 +4-23 % over source-only (r, abstract) | diffusion training | target images | BORROW IDEA, heavy |
| DeSimPL / SFOD with foundation models [arXiv 2507.00608, 2511.07301] | papers 2025 | adapt | abstracts only | | unlabeled target video | BORROW IDEA |
| Qwen3-VL [QwenLM/Qwen3-VL, arXiv 2511.21631] | Apache-2.0; 20348 stars, push 2026-01-30 | review, ground | 235B: 48.6 mAP ODinW-13; CountBench 84-94 (m) | 8B / 2B fit one GPU (e) | prompts | BORROW IDEA for review |
| InternVL3.5 [OpenGVLab] | Apache-2.0 weights; code MIT, push 2025-09-22 | review | none read | | | SKIP (no extra evidence) |
| Gemini API image understanding | product; per-token; top model $4 in / $20 out per 1M tokens, paid tier not used for training (read 2026-12-18) | label, review | returns boxes and masks; no counting accuracy | cloud | prompts | SKIP for production (video leaves Romania, cost); fine for a one-off check |
| VLM counting studies [arXiv 2512.15254, 2510.04401, 2511.17722, 2509.13939] | papers 2025 | evaluate | "none can reliably count in complex scenes"; compositional counting fails (m, abstracts) | | | evidence only |
| VideoQA on traffic [arXiv 2412.01132] | paper 2024 | evaluate | best 57 % (m, GPT-4o-judged) | | | evidence only |
| CountVid [arXiv 2506.15368] | paper AAAI 2026 | count | CountGD-Box + SAM 2.1; crowded scenes and double counting named as the hard part; numbers not read | | | BORROW IDEA (counting unique IDs), not drone data |
| Class-agnostic geometric counting [arXiv 2608.07643] | paper 2026-08 | count | 83.3-100 % on 4 videos; resolution floor below which accuracy collapses (m) | Raspberry Pi class | none | BORROW IDEA as a sanity cross-check |
| Drone intersection datasets / systems [arXiv 2411.02349, 2509.04624] | papers | detect, track | 100 h drone video, 8 intersections (r); 91.8 % precision at ~200 m, five types (m, one case) | | | check S3/S4 |
| Truck axle detection [arXiv 2204.01868, 2506.11574] | papers | classify | >96 % mAP (m, side view); lifted-axle precision 87 %, recall 91.7 % (m) | 1.4 ms | side-view images | shows axles need a side view, not nadir |
| Roadside LiDAR VLM classification [arXiv 2602.09425] | paper 2026-02 | classify | competitive with 16-30 examples/class (r); LiDAR, not RGB | | | BORROW IDEA (few-shot per rare class) |
| DINOv2 / DINOv3 | DINOv2 Apache-2.0 ungated; DINOv3 licence "other", gated | backbone | | | | DINOv2 is the safe backbone (RF-DETR uses it) |
| Camera-trap adaptation [arXiv 2610.32573, 2409.07796] | papers 2026, 2024 | adjacent | fine-tune with ~150 crops/class matched full data (m); unseen-site accuracy drops 12-60 % (r, search snippet) | 22 min, < 4 GB GPU for a DINOv2 run (m) | | BORROW IDEA |
| Agriculture [arXiv 2504.07252, 2411.16196] | papers | adjacent | few-shot Grounding DINO up to ~24 % higher mAP than fully fine-tuned YOLO (m, abstract); SAM2 + OpenCLIP distilled with no labels "nearly matches" (r) | | 2 labelled images in best case | BORROW IDEA |
| SAMannot, CVAT SAM2 tracker | tool / paper | label | no time-saving figure found; CVAT's tracker is paid On-Prem (via search result) | local GPU | | check before choosing a labelling tool |

## 3. Transfer notes from adjacent fields

- **Wildlife camera traps** (closest analogue: fixed cameras, site shift, rare classes). A class-agnostic detector first, then a small classifier on crops, fine-tuned per region from about 150 crops per class, 22 minutes on under 4 GB GPU (measured). Carries over: detector-then-classifier, so the 12 CNAIR classes become a crop classifier on top of a vehicle detector. Breaks: accuracy fell 12 to 60 % at unseen sites (WildFit, search snippet), so a new camera needs its own check.
- **Agriculture** (dense small objects, few labels). Few-shot adaptation of Grounding DINO and SAM2 + CLIP distillation both work with very few or no labels. Breaks: fruit has no occlusion by moving traffic, no IDs over time, and the best result needs the authors' own method, not a package.
- **Retail and general counting.** Not researched in depth (see section 4). General counting studies agree VLMs degrade as count and clutter rise.
- **Autonomous driving data.** Auto-labels were worst on BDD driving views, which differ from the training data of the labeller. A nadir drone view is further from web images than BDD, so expect the same or worse (my **estimate**).
- **What breaks for us.** Benchmarks use 2 to 10 objects; an intersection clip has dozens of vehicles, close together, in two views. Counting here means counting unique IDs over time, which none of these benchmarks test.

## 4. Looked for and did not find

- Any measured accuracy of SAM 3, Qwen3-VL, Gemini or Grounding DINO on **drone or fixed-camera traffic video** against a hand count. Not found.
- Labelled frames needed to adapt a vehicle detector to a **new intersection**: not found. Learning curves must be run on our own footage.
- Test-time adaptation papers for **video detection** at 2025 level: only a 2024 abstract and a general survey title (arXiv 2411.03687, not opened).
- arXiv export API was rate-limited (HTTP 429), so I used web search and `arxiv.org/abs` pages. Search summaries (marked A in the log) gave no numbers here, except where noted as "search snippet".
- Not opened: Papers with Code successors, Semantic Scholar forward walks, retail shelf detection with few labels, Roboflow SAM 3 blog, the Hohhot dataset licence, the Grounding DINO 1.5 / DINO-X pricing page, T-Rex2 paper.
- Time box not used up (see top).

## 5. Open questions and missing tools

1. Which camera is the target: drone (nadir plus oblique) or fixed CCTV? The adaptation cost differs (oblique drone views are closer to web images than nadir).
2. Can footage go to a cloud API? If not, DINO-X, T-Rex2, Grounding DINO 1.5 and Gemini are out.
3. Does the SAM License fit the engineer's company use? Needs a human to read it (custom, gated, termination clause, no ITAR use).
4. Does AGPL (Ultralytics, and tools that pull it in) matter? RF-DETR N/S/M/L and D-FINE avoid it, but S1 owns the detector choice.
5. Missing: a GPU (Colab/Kaggle) to run SAM 3 and a **200-frame hand-labelled pilot** from the two drone videos. With that, a one-day experiment would answer the main open question: zero-shot SAM 3 and Grounding DINO labels vs corrected labels vs 100 / 200 / 400 labelled frames, scored as count error per movement and category on a held-out clip.

## Round 2

Written 2026-12-18, 01:50 to 01:56 EET by the system clock: **about 6 minutes of wall clock, not the 30 minutes ordered.** Same reason as Round 1: the tools were fast and I stopped when each order was answered or shown to be unanswerable from public pages. Log lines for this round are under "Round 2 reading log" in `tl-adapt-log.md`. Marks: m = measured by the source's authors, r = reported without method, e = my estimate, UNVERIFIED = single source or unreviewed card.

### What changes in the Round 1 conclusions

1. SAM 3 as pre-labeller: **keep, but the aerial evidence is worse than Round 1 suggested for small vehicles** (order 2). Plan on a box exemplar plus human correction, not text only.
2. Grounding DINO: **demote**. On vehicle classes it was close to useless zero-shot in two independent measurements (remote sensing 0.5-5.5 AP50, fixed CCTV 0.13 mAP50:95). OWLv2 is the better free draft labeller.
3. Detector family: BMD-45 (one source, UNVERIFIED by a second) shows YOLOv12 far behind RT-DETRv2 / D-FINE / RF-DETR when trained on the same fixed-camera data. This supports the DETR-family start in Round 1; S1 owns the final choice.
4. Label budget: Round 1 estimate of 100-300 corrected frames per setup **stands as an estimate**, now with two measured curves that say "a handful to a few hundred images" for new-site adaptation (satellite video, camera traps) and one that says cross-camera transfer alone is not enough (BMD-45).

### Order 1. Licence texts: what they allow for commercial, self-hosted use

This is my reading of the texts, not legal advice; a person with authority at the engineer's company should read them.

**SAM 3 / SAM 3.1: SAM License, 19 Nov 2025 (full 61-line text read from the repo).**
- Grants a non-exclusive, worldwide, **non-transferable**, royalty-free, **limited** licence to use, reproduce, distribute, copy, make derivative works of and modify the SAM Materials (code, weights, training and fine-tuning code, docs). The word "commercial" does not appear in the text and there is no field-of-use limit except the trade-control list below. So self-hosted internal use, including inside a paid service, is not forbidden by the text. A person should still confirm that this reading is right.
- Conditions that matter for us:
  - Anything you **distribute** (the model or a derivative, for example a fine-tuned copy shipped to the customer) must carry this same licence and a copy of it.
  - Published research results must acknowledge use of SAM Materials.
  - You must comply with trade controls: no ITAR, military, nuclear, espionage or weapons uses. No reverse-engineering of the materials (1.b.iv).
  - You **indemnify Meta** for third-party claims arising from your use or distribution (5.b). You lose the licence if you sue Meta over the materials or their outputs.
  - Meta may terminate if you breach any term; you must then delete and stop using the materials.
  - Meta **may change the terms** ("similar in spirit"), effective immediately, and continued use counts as acceptance (8). Pinning a copy of the licence text with the weights is sensible.
  - Everything is provided as is, including outputs; no support. Governed by California law, California courts.
- Derivative works you make are yours as between you and Meta (5.a).
- Access: the Hugging Face repo is gated with manual approval and asks for name, date of birth, country, affiliation, job title and IP location, plus acceptance of the Meta Privacy Policy. The weights could not be read without login (not attempted). Someone on the team has to make that request in their own name; I did not.
- Hardware: README says Python >= 3.12, PyTorch >= 2.7 and a CUDA GPU (CUDA 12.6+). There is no CPU route in the README, so not the 7 GB dev box.
- Verdict for us: fine for an offline pre-labelling step on Colab/Kaggle; the labels it produces are our data. Putting SAM 3 inside the shipped product adds the redistribution, indemnity and termination terms above.

**Grounding DINO (IDEA-Research, open weights).**
- Repo LICENSE is Apache-2.0 (text read). The README does not state a separate licence for the checkpoints (Swin-T and Swin-B `.pth` files from GitHub releases and a Hugging Face mirror). The Hugging Face port `IDEA-Research/grounding-dino-base` declares `license: apache-2.0` in its card. So code and weights are published under Apache-2.0 as far as the pages say.
- **Not checked:** the licences of the training datasets (the paper lists Objects365, GoldG, Cap4M, and others), and whether any of them restrict weights derived from them. I did not open the paper's data section or any legal opinion. Treat "weights Apache-2.0" as "as declared by the publisher".
- Grounding DINO 1.5, DINO-X and T-Rex2 are different: cloud API, no weights, images leave the machine (Round 1).

**Florence-2 (Microsoft).**
- MIT licence file in the model repo (permission to use, copy, modify, merge, publish, distribute, sublicense and sell, with the notice kept). Hugging Face card says `license: mit`.
- Practical catch: the card loads it with `trust_remote_code=True`, i.e. it runs Python from the model repo at load time. Pin a revision and review that code, or use a transformers release that includes the model natively (not checked).
- Not checked: FLD-5B training-data terms.

### Order 2. Measured open-vocabulary and SAM results on aerial or traffic data

Short answer: **there is no published per-class car / van / truck / bus result for an open-vocabulary detector or SAM on VisDrone, UAVDT or UA-DETRAC that I could find.** What exists:

**A. Zero-shot vehicle classes, overhead views (m).** SAM 3 paper-style evaluation by independent authors (arXiv 2607.09583, July 2026): same class names, same images, native inference. Satellite imagery, 800 x 800 patches, **not drone**, so only the direction carries over.

| Class / metric | SAM 3 text-only | OWLv2 | OWLv2 ensemble | Grounding DINO-B | YOLO-World-L | YOLOE-L |
|---|---|---|---|---|---|---|
| DIOR "Vehicle", box AP50 | 32.00 | 16.50 | 31.27 | 5.54 | 3.27 | 2.23 |
| iSAID Large vehicle, mask AP50 | 47.13 | - | 24.66 | 0.73 | 0.84 | 0.04 |
| iSAID Small vehicle, mask AP50 | 18.33 | - | 9.07 | 0.98 | 1.85 | 1.95 |

- SAM 3 small-vehicle mask AP50:95 is 6.76 text-only and 9.04 with the best multimodal setting. The authors say the model "constantly conflates small and large vehicles regardless of the prompt" and tie it to size: small vehicles are 9.9 px median at the encoder input, 62.8% smaller than one 14 px patch (their hypothesis; not confirmed inside the model).
- One box exemplar changes a lot: DIOR Vehicle AP50:95 17.55 text-only to 33.91 with a box; overall DIOR 11.67 to 35.58 (exemplar removed from scoring) or 67.35 (exemplar counted). Adding text to the box prompt made Vehicle worse (-5.45).
- Upscaling 2x raised small-vehicle mask AP50 from 16.59 to 19.30 and large from 43.27 to 49.00 on 500 patches. Our nadir drone footage will be at higher ground resolution than these satellite images, so this probably helps us (e), but nobody measured it.
- There are no van or truck classes here; "vehicle" is one class (DIOR) or two size classes (iSAID).

**B. VisDrone, open-vocabulary (m), aggregate only** (arXiv 2510.03858, UCF): zero-shot mAP on VisDrone images: their method 44.97 vs YOLOv11 trained on the dataset 40.81 vs OWLv2 fine-tuned 25.70. On the base/novel split, YOLO-World gets 8.5 mAP and Grounding DINO 3.3 on novel classes (32.9 / 33.0 overall). Classes behind "novel" are not listed in the text I read. No per-class table for VisDrone. The paper's method is a research model; I did not check for code or weights.

**C. Fixed CCTV traffic (m).** BMD-45 (arXiv 2604.24419): Grounding DINO zero-shot scores **0.13 mAP50:95**, "close to the weakest supervised baselines" (14 vehicle classes, Indian CCTV). Driving view, per class zero-shot Grounding DINO Swin-B on Cityscapes-to-Foggy: Truck 32.8, Car 49.7, Bus 46.5 AP (arXiv 2511.07301; no van class, ground-level view).

**D. Per-class numbers for closed-set detectors on VisDrone (UNVERIFIED community model cards, test split, 960 px; different settings, so compare patterns not absolute values).** This is the only per-class car/van/truck/bus data I found, and it shows the confusion problem the 12-class scheme will meet:

| Model (card licence) | car AP50 / AP50:95 | van | truck | bus | all 10 classes |
|---|---|---|---|---|---|
| RT-DETRv4-L (Apache-2.0) | 83.54 / 54.13 | 51.39 / 35.89 | 58.11 / 39.75 | 71.92 / 52.02 | 48.32 / 28.89 |
| YOLO11s (AGPL-3.0) | 81.9 / 53.36 | 47.21 / 32.93 | 50.98 / 34.13 | 63.18 / 46.21 | 43.64 / 25.88 |
| YOLO11n (AGPL-3.0) | 79.34 / 51.07 | 44.47 / 30.47 | 45.78 / 30.03 | 61.26 / 43.75 | 39.52 / 23.0 |

Pattern (three cards agree): car is far ahead, bus next, van and truck at the bottom, even after fine-tuning on VisDrone. So the car / minibus / light-truck boundary will cost accuracy no matter which detector we start from (e). These are detection APs, not count errors, and carry no confusion matrix.

**E. Cross-domain UAV (m, authors; tables are images so per-class values not readable).** WMFA-AT (Remote Sensing, 2025-11): day-to-night mAP50 33.4 (VisDrone) and 64.6 (UAVDT), i.e. +10.4 and +21.9 over source-only, so source-only was about 23.0 and 42.7 (derived). VisDrone to UAVDT, best adapted mAP50 27.5. The text says bus and truck are the hard-to-transfer classes at night.

**Not found:** SAM 2 or SAM 3 on UAVDT or UA-DETRAC; any open-vocabulary model on UA-DETRAC; any per-class car/van/truck/bus result for a text-prompted detector on drone data.

### Order 3. Learning curves and cross-camera shift

No study measures detection AP or count error against number of frames for a **new traffic camera or drone site**. Closest measured evidence:

| Source | Setting | Curve or shift (m unless noted) |
|---|---|---|
| Satellite video, arXiv 2204.06828 | moving vehicles, detector pretrained on one set, fine-tuned on a new video | **5 annotated images give F1 0.81 ± 0.02; adding 7,959 more images adds only 3.7%.** From-scratch training much worse at few samples. Different sensor type (space video). |
| SAM 3 paper, ODinW13 "Vehicles" | open-vocabulary model fine-tuned on k examples | AP 65.0 (0-shot), 67.0 (1), 68.0 (3), 67.3 (5), 68.0 (10), 72.1 (all). Dataset viewpoint not described. |
| SAM 3 paper, Aerial-maritime-drone | same | AP 20.9 (0), 31.5 (1), 35.9 (3), 37.7 (5), 39.1 (10), 40.1 (all) |
| RF100-VL (Round 1) | few-shot, 10 shots | Aerial: Grounding DINO 32.4; YOLOv8n 12.8 (10 shots) vs full-data YOLOv8n 54.9 (all 100 datasets) |
| Multi-camera traffic paper, arXiv 2204.07442 (low-res 352x240 operational cameras) | target validation set | COCO-pretrained Faster R-CNN-101 **64.8 mAP**; after fine-tuning on UA-DETRAC it **drops to 37.86**; CycleGAN-translated UA-DETRAC 61.49; labelled target-like CityCam 73.92; adapted UA-DETRAC + CityCam 77.83. RetinaNet-101: 62.24 / 36.21 / 60.62 / 69.95 / 75.84. |
| BMD-45, arXiv 2604.24419 (fixed CCTV, 3.6K cameras) | train elsewhere, test on new cameras, mAP50:95 | UA-DETRAC-trained RT-DETRv2-X **0.336** vs 0.838 trained in-domain; RF-DETR 0.232 vs 0.795; TrafficCAM (4.3K CCTV frames) 0.474 vs 0.798; dashcam-trained IDD best 0.46. UA-DETRAC is 1.21M boxes but only about 8.2K unique vehicles, 24 locations, 4 classes (car/bus/van/others). |
| Chelyabinsk crossroad, J Big Data 2019 | one camera, 982 annotated frames (>60,000 instances) | hourly count error under 10% MAPE vs human counts, weekday rush hours; "still behind the human level". No curve over frame count. |
| UAV repo, UNVERIFIED single author, 0 stars | YOLOv8n fine-tuned on VisDrone-DET (not a new site), tracks on 17 held-out drone videos | **count error 183% (COCO model + IoU tracker) to 85%; counting only tracks of 30+ frames 56% to 24%.** Detector alone: AP50 0.719 after epoch 1 to 0.852 after epoch 30 (merged vehicle class). Count error depends heavily on tracker and counting rule, not only the detector. |
| WMFA-AT, Remote Sensing 2025 | cross-camera, cross-time UAV, unsupervised adaptation | see Order 2 E |

Reading across these (e): cross-camera transfer without target labels loses a large share of AP (0.34 vs 0.84 in the best-documented case; fine-tuning on a mismatched dataset can be worse than no fine-tuning at all, 37.86 vs 64.8). A handful to a few hundred labelled frames from the target site recovers most of the loss in the two cases where a curve exists, but neither is a drone traffic video and neither measures counts. **The first thing the team should measure is its own curve:** train on 0, 25, 50, 100, 200 corrected frames from site A, test count error per movement and category on a held-out clip from site A and on site B.

### Order 4. CVAT auto-annotation options that run locally

Read from the CVAT repo, docs and pricing page on 2026-12-18.
- **CVAT Community** (self-hosted): MIT core, 17,317 stars, pushed 2026-12-17. README: "some serverless assets and dependencies may have separate licenses". Auto-annotation works through **Nuclio** (Apache-2.0, 5,780 stars) serverless functions started with a docker compose overlay and `nuctl`. Pre-built models in the README table: SAM (first generation, interactor), IOG, RetinaNet R101 (Detectron2), HRNet pose, TransT tracker, YOLO v7 (ONNX), Mask R-CNN (OpenVINO), Faster R-CNN (TF). The Community tree has no SAM 2, SAM 3, RT-DETR or Ultralytics function folder. You write your own Nuclio function to add one (effort not measured; e: about a day).
- **SAM 2 / SAM 3 built-in auto-labelling is paid.** The README says it is in CVAT Online paid plans and Enterprise, not Community. The docs say the Nuclio **SAM 2 Tracker is Enterprise only** (on-prem, "talk to sales"); an **AI Agent SAM 2 tracker** runs on your own hardware but works with CVAT Online or Enterprise, not Community.
- **CVAT Online (SaaS) prices, 2026-12-18:** Free $0 (SAM 2/3 image segmentation 100 calls/month, 1 Hugging Face or Roboflow model, 1 custom AI Agent, 100 external API calls/month). Solo $33/month ($23 billed yearly) adds batch auto-annotation and SAM 2/3 image segmentation 10,000/month. Team $33 per user per month ($23 yearly), minimum 2 seats. Our video would sit on CVAT's servers on Online plans, which brings the GDPR question back (S6 owns).
- **Bring-your-own model:** the SDK's auto-annotation layer lets you run your own Python function on a machine you control, either "immediate" (CLI `task auto-annotate` or the Python driver on a task) or "agent mode" (register a native function, run agent processes). The page does not say which editions allow agent mode; **not verified for Community**. Immediate mode through the SDK is the most likely local, free route (e), to be tested.
- Free local alternative found: SAMannot (arXiv 2601.11301, 2026-01), a local open-source SAM 2 human-in-the-loop video instance tool that exports YOLO format; no labelling-time figure, tested on animal tracking and LVOS/DAVIS, repo and licence not opened.
- For our needs (boxes, not masks; vehicles, not arbitrary objects) the cheapest route is probably **not** a tracker inside CVAT at all: run OWLv2 or SAM 3 offline on Colab, import the boxes into CVAT Community as pre-annotations in YOLO or COCO format (CVAT lists 20+ import formats), and have a person fix them.

### Order 5. One adjacent field with per-site adaptation numbers: camera traps

Source: arXiv 2610.32573 (Oct 2026), regional fine-tuning of a camera-trap species classifier (DeepFaune, DINOv2 backbone) with MegaDetector v6 used unmodified, 3 seeds, one RTX A6000, measured out-of-distribution on 20,212 hand-verified images from other contributors' sites.

| Training crops (fraction of 42,719) | OOD like-for-like macro-F1 | Training time | Peak GPU memory | GPU energy |
|---|---|---|---|---|
| 4,270 (10%, about 150 per class) | 0.838 ± 0.007 | 21.8 min | 3.8 GB | 0.064 kWh |
| 10,681 (25%) | 0.843 ± 0.006 | 20.6 min | 3.8 GB | 0.071 kWh |
| 21,360 (50%) | 0.838 ± 0.009 | 30.8 min | 3.8 GB | 0.122 kWh |
| 42,719 (100%) | 0.839 ± 0.009 | 44.3 min | 3.8 GB | 0.192 kWh |

- No detectable gain from more data over this range; the authors also report that swapping to a newer backbone (DINOv3) helped by 1.5 to 2.4 accuracy points, "more than a tenfold change in training data".
- The pipeline is the shape we need: a class-agnostic detector first, a small classifier on crops second, fine-tuned per region. For us that points at "vehicle detector + crop classifier for the 12 categories" (e), with the classifier retrained cheaply per site.
- Limits: it is classification of crops, not detection or counting; labelling hours are not reported; the same paper cites a separate study where active learning matched SOTA accuracy on a 3.2M-image set with 14,100 manual labels (not opened). Wildlife has few animals per image, traffic scenes do not. A second adjacent source (WildFit, arXiv 2409.07796) reports 20-35% gains over domain-adaptation baselines from background-aware synthesis (authors, abstract only).
- Retail was not researched.

### New open questions after Round 2

1. Does the licence reading of the SAM License ("commercial" not mentioned, non-transferable limited grant, indemnity, unilateral changes) satisfy the engineer's company? A person must decide; someone must also request the gated weights in their own name.
2. Is `trust_remote_code` acceptable for Florence-2 (it adds nothing we need, so skipping it is simplest)?
3. Can the team accept CVAT Community with self-written functions, or is a paid Online plan with uploaded video acceptable? Depends on S6 (GDPR).
4. The per-class confusion between car, minibus and light truck is the real accuracy limit (Order 2 D); who confirms with the engineer how much error is tolerable in classes 3 and 4?
5. Still missing: our own two drone videos and a few corrected frames to run the learning-curve experiment listed under Order 3.
