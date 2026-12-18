# Research campaign 1: automatic traffic and turning-movement counts from video

Orchestrator: Claude (Opus) for madabotos, 2026-12-18. Method: Tudor's research campaign
(`~/.claude/skills/research-campaign/`). Read [PROJECT-UNDERSTANDING.md](PROJECT-UNDERSTANDING.md) first.

## The owner's words (Madalina, 2026-12-18)
> Today a person watches security-camera video of a road intersection and counts traffic by hand. We want a LOCAL
> model (runs on our own hardware, no cloud API per frame) that does it, built in stages:
> 1. Detect and count every object passing through the intersection.
> 2. Classify each one: car, van, truck, bus, motorcycle, bicycle, pedestrian (the exact class list is open; find
>    what counting standards and datasets use).
> 3. Count movements per object: which approach it came from and whether it turned left, went straight or turned
>    right (a "turning movement count", TMC), possibly U-turns.
> 4. Make it work across many intersection types (4-way, T, roundabout, multi-lane), camera angles, weather,
>    night, occlusion.
> Final output: a table per time interval of counts by class x approach x movement, like the manual count sheets.
> We expect training and adapting to take a while [...]. The goal of THIS task is research only.

## One question, one output
**Question:** for each stage (detect, classify, track, turn-count, generalise, deploy/validate), what do we build
or reuse first, what is the fallback, and which experiment settles it, so that our count matches a human count
within the accepted error?
**Output:** `CONCLUSIONS.md` (ranked shortlist per stage, sources for every claim) and `triage.md`.

## Constraints (record, don't filter)
- Local inference; dev machine WSL2, 7 GB RAM, no GPU; training may happen elsewhere.
- Licences of code, weights and data; flag AGPL/GPL and non-commercial.
- Accuracy comparable to a human count, per class and per movement.

## Workers
| Worker | Scope |
| --- | --- |
| tl-detect | S1 detection and fine-grained classification |
| tl-track | S2 multi-object tracking for counting |
| tl-turns | S3 turning-movement counts from tracks |
| tl-data | S4 datasets, benchmarks, labelling |
| tl-oss | S5 open-source projects and commercial products |
| tl-practice | S6 deployment, hardware, validation standards, GDPR |
| tl-adapt | S7 generalisation and cheap adaptation |

Files: [worker-brief.md](worker-brief.md), [scopes.md](scopes.md), `reports/<worker>.md` and
`reports/<worker>-log.md`, then [triage.md](triage.md) and [CONCLUSIONS.md](CONCLUSIONS.md).
