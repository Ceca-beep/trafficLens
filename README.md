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

Start with [docs/](docs/) and [CONTRIBUTING.md](CONTRIBUTING.md). Videos never go into git: see [docs/data.md](docs/data.md).
