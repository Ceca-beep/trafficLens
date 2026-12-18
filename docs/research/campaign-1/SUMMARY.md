# Summary for the owner (campaign 1, 2026-12-18)

The short conclusion given in chat at the end of the campaign. Details: [CONCLUSIONS.md](CONCLUSIONS.md).

- **Starting pipeline:** stabilise drone frames → RF-DETR (Apache-2.0; YOLO26 as AGPL baseline beside it) →
  roboflow/trackers BoT-SORT → join broken tracks → class vote per track with a review flag → movement by prototype-track
  matching (zones as baseline) → event log → Excel.
- **Key finding:** the counting rule matters more than the model. With the same tracker, entry/exit zones gave 16 % TMC
  error against 5 % for whole-track matching (arXiv 2511.12342, checked). Merging broken tracks gave the biggest
  measured gain: +6.87 effectiveness points (Wang 2020, checked).
- **Top 3 sources:**
  1. supervision (MIT) + roboflow/trackers + RF-DETR N/S/M/L (Apache-2.0): the only fully permissive chain.
  2. arXiv 2511.12342: the counting method.
  3. NYSDOT / VDOT 26-R53 / Queensland MRTS251 acceptance rules: 95 % total, 90 % busy classes, 75 % rare classes.
     No Romanian accuracy rule exists.
- **Main risk:** CNAIR classes 3-7 depend on axles, mass and seats, which a nadir drone can't see. Each new camera loses a
  lot of accuracy without its own labels: 0.34 against 0.84 mAP in BMD-45. Nothing has been measured on our footage yet.
- **Questions only the owner or engineer can answer:** drone or fixed CCTV? The 12 CNAIR classes or the owner's list with
  pedestrians? Commercial sale (decides AGPL)? Will the engineer sign an accuracy target? The two clips' specs, and were
  they filmed at the same time? May footage go to Colab or a vendor?
- **Noted:** local `dev` is stale. TrafficLens docs and `AGENTS.md` are on `main` (PR #33), and `main`'s README
  places research in `research/`, not `docs/research/`. Workers finished Round 1 in 4-13 minutes instead of 60; two
  first claimed about 45 minutes and corrected it in Round 2. AND 557-2025: when unsure between category 4 and 5,
  record 5.
