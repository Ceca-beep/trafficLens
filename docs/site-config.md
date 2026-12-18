# Site config

One YAML file in [`configs/`](../configs/) per **camera view**. Two videos of the same intersection from different angles need two files, with the same `site_id` and a different `view_id`.

Example: [`configs/t-intersection.example.yaml`](../configs/t-intersection.example.yaml). Its coordinates are placeholders, not measured from a video.

Points are `[x, y]` fractions of the frame, from 0 to 1. `[0, 0]` is the top-left corner and y grows downwards. Unknown fields are rejected, so a typo doesn't go unnoticed.

| Field | Value |
| --- | --- |
| `schema_version` | `1` |
| `site_id`, `view_id` | Lowercase ASCII ids. Each run records both |
| `placeholder_coordinates` | `true` if the coordinates are not measured. Default `false` |
| `legs` | Leg id → `name` (shown to users) and `side` (`north`, `east`, `south` or `west`) |
| `zones` | `leg`, `kind` (`entry` or `exit`) and `polygon` (3 or more points). The baseline for step 2 |
| `lines` | `id`, `start`, `end`, `north_up` and `directions`. For step 1 |
| `movements` | Optional: `id`, `from`, `to` and an optional `path` (2 or more points in driving order), for whole-track matching. Two entries may have the same `from` and `to` |
| `class_map` | Detector class → [category or group id](event-log.md#categories) |

## Line directions

`directions` says which way direction 1 (Sensul 1) and direction 2 go: `northbound`, `eastbound`, `southbound` or `westbound`.

```yaml
north_up: true
directions: {1: westbound, 2: eastbound}
```

- The code works out which side of the line each direction leads to, so it doesn't matter which end is `start`. `Line.direction_towards(point)` gives the direction of a vehicle that crosses to the side `point` is on.
- The two directions must cross the line in opposite ways. A north–south line can't have `northbound` and `southbound`, because they run along it.
- `north_up` is required. `true` means **the top of the frame points north**, so west is left and east is right. Check this for every camera view.
- `north_up: false` is rejected, because a rotated view isn't supported yet.

**Future item:** rotated camera views. They need the frame's rotation in the config, so compass directions can be turned into image directions.

## Class map

The example maps the five COCO vehicle classes. COCO `truck` maps to the group `truck`, because COCO doesn't separate trucks by axles or trailers. The final mapping is issue #19.
