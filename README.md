# TrafficLens

TrafficLens counts vehicles from video by category and direction, replacing a traffic engineer's manual counts.

- **Step 1, peak hour:** a 24-hour count at a fixed point, per hour, category and direction, written to the engineer's Excel report.
- **Step 2, turning movements:** counts per category for the six movements through a T-intersection.

| Folder | Contents | Owner |
| --- | --- | --- |
| [platform/](platform/) | Web platform | Ceca-beep |
| [pipeline/](pipeline/) | Detection, tracking, counting and reports | shared |
| [research/](research/) | Research and agent orchestration | madabotos |
| [configs/](configs/) | One config per site | shared |
| [docs/](docs/) | Requirements, plan, roadmap and data rules | shared |

## Run the platform

With Python 3.12 and pip 25.1 or newer, from the repo root:

```bash
pip install --group platform
uvicorn trafficlens_web.app:create_app --factory --app-dir platform
```

Open <http://127.0.0.1:8000>. It doesn't analyse videos yet: **all counts are made-up sample data.** Settings, including the Excel template, are in [platform/README.md](platform/README.md).

## Contribute

Start with [docs/](docs/) and [CONTRIBUTING.md](CONTRIBUTING.md). Videos never go into git: see [docs/data.md](docs/data.md).
