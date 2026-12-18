# Worker brief, campaign 1 (TrafficLens)

You are a research worker. Read this file, then your section of `scopes.md`. Research only.

## The project in 12 lines (full version: PROJECT-UNDERSTANDING.md)
- TrafficLens replaces a Romanian traffic engineer's manual counts with automatic counts from video.
- Step 1: 24 h count from one fixed camera seeing both directions of a road; count each vehicle once at a virtual
  line; per hour, per category, per direction; find the peak hour.
- Step 2: turning movements at a T-intersection (legs Timișoara W, Cenad E, Arad S; 6 movements), per category,
  from two short **drone** videos (one nadir/top-down, one oblique). Later: fixed CCTV and other intersection types.
- Categories: the 12 Romanian CNAIR census classes: bicycles+motorcycles, cars, minibuses ≤8+1 seats, light
  trucks/special ≤3.5 t, trucks 2 axles, trucks 3-4 axles, articulated / >4 axles, buses/coaches, tractors, trucks
  >3.5 t with trailers, cars/≤3.5 t with trailer, animal-drawn. Several depend on axles, mass, seats. Cars ~81 %;
  tractors, trailers, animal-drawn are very rare.
- Planned (already decided, so research ALTERNATIVES and RISKS, not "whether"): detector → tracker → counting rule
  (line for step 1, entry/exit zones for step 2) → event log (id, time, class, from, to) → counts → Excel.
  Starting stack: Ultralytics YOLO26/YOLO11 (AGPL-3.0!) + BoT-SORT/ByteTrack + Roboflow Supervision.
- Accuracy is judged against a hand count, per movement and category.
- We have no labelled data yet. Dev machine: WSL2, 7 GB RAM, no GPU; training may use Colab/Kaggle/rented GPU.

## Tools
- `gh`: `gh search repos "<q>" --sort updated`, `gh api repos/O/R --jq '{stars:.stargazers_count,pushed:.pushed_at,license:.license.spdx_id}'`,
  `gh api repos/O/R/readme --jq .content | base64 -d`.
- arXiv: abstract pages `https://arxiv.org/abs/<id>`; export API
  `http://export.arxiv.org/api/query?search_query=all:%22phrase%22&sortBy=submittedDate&max_results=20`. Max one
  request per 3 s.
- Web search and fetch; Hugging Face model and dataset cards; Papers with Code successor pages; Semantic Scholar API
  (`https://api.semanticscholar.org/graph/v1/paper/arXiv:<id>/citations?fields=title,year`) for forward walks.
- Playwright browser (MCP `playwright`): use it whenever a fetch fails (403, JavaScript-only page). Public pages
  only: no logins, captchas, paywalls, sign-ups. At a wall, write "blocked" and move on.

## Hard rules
- Read-only. Write ONLY `docs/research/campaign-1/reports/<your-name>.md` and `reports/<your-name>-log.md`.
  No other files, no code in the repo, no big downloads (no weights, no datasets), no paid APIs, no sign-ups,
  nothing uploaded, no contacting people. Never commit, never post anywhere, never message other agents.
- **Open it before you cite it.** Leads in scopes.md are written from memory and may be wrong: confirm or drop.
  Nothing from memory.
- **Reading log** `reports/<name>-log.md`, one line per source opened:
  `date | URL | V (read it) / A (read via fetch summary) / L (licence or pricing page) | fact taken`.
  No log line, no citation.
- Mark every number: **measured** (by the source's authors on their data), **reported** (claim without method,
  e.g. vendor marketing), **estimate** (yours, with reasoning). Single source = UNVERIFIED.
- Never invent numbers, quotes, companies or results. Say "not found" instead.
- Newest first (2025-2026 on purpose), then older classics. Spend about a third of the time on adjacent fields.
- Cover three angles: (a) the field itself, newest first; (b) adjacent fields that transfer, and what breaks for
  us; (c) practical fit: licence, hardware, effort, data needed.
- Paywalled papers: abstract only, and say so.

## Per candidate, record
Name and link; what it is (2 lines); type (repo / paper / dataset / product / article / post); for repos: stars,
last push, licence of code AND of weights; for papers: venue and year; for datasets: licence and size; for products:
price; stage it serves (detect, classify, track, turn-count, generalise, deploy); the metric, benchmark and number;
hardware and speed (fps, GPU memory, which GPU/CPU); data needed to adapt; verdict: START FROM / REUSE PART /
BORROW IDEA / SKIP, with one reason. Flag AGPL/GPL and non-commercial clearly.

## Report format: `reports/<name>.md`
1. Top 5, ranked, with verdicts and sources.
2. Full table of candidates (fields above).
3. Transfer notes from adjacent fields (what carries over, what breaks).
4. Looked for and did not find.
5. Open questions and missing tools.
And the answer to your scope's one question, in 3-5 lines, at the top.

Time box: about 60 minutes of research, then write. Write the report incrementally so nothing is lost. Later rounds
come as short orders; append them as `## Round N`. Your last message: the report path and your top 3 in three lines.
