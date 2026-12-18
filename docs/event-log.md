# Event log

The event log is the contract between the pipeline, the platform and the reports. Every count is calculated from it. The code is in [`platform/trafficlens_contracts/`](../platform/trafficlens_contracts/).

One run counts one video with one rule: a line (step 1) or movements (step 2). Its folder holds two files:

- `events.csv`: one row per counted vehicle
- `run.json`: facts about the whole run

## events.csv

UTF-8, comma-separated, with a header row. An empty cell means "no value".

| Column | Value | Step 1 (`line`) | Step 2 (`movement`) |
| --- | --- | --- | --- |
| `id` | Letters, digits, `-` and `_`. Unique in the run | required | required |
| `video_time_s` | Seconds from the first frame, 0 or more | when the vehicle crosses the line | equal to `t_in` |
| `category` | A category or group id, see below | required | required |
| `from`, `to` | Leg ids from the site config | empty | empty only if unknown |
| `direction` | `1` or `2`, for Sensul 1 or Sensul 2 | required | empty |
| `t_in` | Seconds from the first frame: when the vehicle enters the intersection, or when it is first seen if the entry was missed | empty | required |
| `t_out` | Seconds from the first frame: when it leaves | empty | optional |
| `class_confidence` | 0 to 1 | optional | optional |
| `needs_review` | `true` or `false`. Empty means `false` | see below | see below |

- `t_out`, `class_confidence` and `needs_review` can be left out of the file. All the others must be in the header.
- Readers ignore any other column, so the pipeline can add its own.
- Step 1 uses `direction` because a line can't tell which leg a vehicle came from. On the Cenad leg, an eastbound vehicle may come from Timișoara or Arad.
- The hand count uses the same format, so the scoring script reads only one. It has one time per vehicle: write it in both `video_time_s` and `t_in`, and leave out `t_out`.

### Never drop a vehicle

Unclear vehicles stay in the log with `needs_review` set to `true`:

| Case | What to write | Checked by the code |
| --- | --- | --- |
| Unclear category | The best-guess category or group | no, it can't tell |
| Rare category (K, M or N) | The category | yes |
| U-turn | The same leg in `from` and `to` | yes |
| Incomplete track | `from`, `to` or both empty | yes |

"Checked" means the row is refused if `needs_review` isn't `true`.

The step 2 results show U-turns and incomplete tracks in two separate rows, "U-turns" and "incomplete", outside the six movements. `Event.track_kind` in the code tells them apart.

Step 2 example (made-up rows):

```csv
id,video_time_s,category,from,to,direction,t_in,t_out,class_confidence,needs_review
v1,42.0,car,arad,cenad,,42.0,50.5,0.93,false
v2,61.2,truck,cenad,timisoara,,61.2,70.0,0.41,true
v3,75.0,car,arad,arad,,75.0,91.3,0.90,true
v4,80.4,car,timisoara,,,80.4,,0.88,true
```

Step 1 example (made-up rows):

```csv
id,video_time_s,category,from,to,direction,t_in,t_out,class_confidence,needs_review
v1,12.4,car,,,1,,,0.95,false
v2,3605.0,light_vehicle,,,2,,,0.88,false
```

## run.json

| Field | Value |
| --- | --- |
| `schema_version` | `1` |
| `site_id`, `view_id` | The [site config](site-config.md) used for the run |
| `count_type` | `line` or `movement` |
| `line_id` | The counting line. Required for `line`, not allowed for `movement` |
| `recording_start` | Local clock time of the first frame, without a time zone, e.g. `2026-12-01T06:00:00`. Required for `line`, optional for `movement` |
| `is_sample` | `true` for mock data |

**Clock time** is `recording_start` + `video_time_s`. It isn't stored, so the two can't disagree.

**Sample data:** when `is_sample` is `true`, every id starts with `MOCK-`. Real ids never do. A copied CSV is then still recognisable as mock data.

## Categories

The names are exactly as in the template, including `ş` with a cedilla.

| Id | Column | Name in the template |
| --- | --- | --- |
| `bicycle_motorcycle` | C | Biciclete şi motociclete |
| `car` | D | Autoturisme |
| `minibus` | E | Microbuze cu max. 8+1 locuri |
| `light_truck` | F | Autocamionete şi autospeciale cu MTMA ≤ 3,5t |
| `truck_2_axles` | G | Autocamioane şi derivate cu 2 axe |
| `truck_3_4_axles` | H | Autocamioane şi derivate cu 3 sau 4 axe |
| `articulated_truck` | I | Autovehicule articulate (tip TIR) şi autovehicule cu peste 4 axe |
| `bus` | J | Autobuze, autocare, microbuze cu peste 8+1 locuri |
| `tractor` | K | Tractoare cu/fara remorci |
| `truck_with_trailer` | L | Autocamioane şi derivate cu MTMA > 3,5t cu remorci |
| `light_vehicle_with_trailer` | M | Autoturisme, autovehicule cu MTMA ≤ 3,5t cu remorcă |
| `animal_drawn` | N | Vehicule cu tractiune animala |

### Groups

The engineer agreed that tests can use fewer categories. These groups are **our proposal, and he hasn't approved them yet**. `category` accepts the group ids too:

| Id | Columns |
| --- | --- |
| `light_vehicle` | E + F |
| `truck` | G + H + I + L |

The other test classes are single columns and use the category id: `bicycle_motorcycle` (C), `car` (D) and `bus` (J). The rare `tractor` (K), `light_vehicle_with_trailer` (M) and `animal_drawn` (N) stay separate and always need a review.

**Open with the engineer:** how a group count is written into the template, which has no column for it. The contract only says which columns a group covers. The Excel export must take the rule as a setting.

## Open questions

- **One 24-hour recording in several files.** `recording_start` gives the clock time of one video's first frame. How several files from one recording join into one 24-hour report isn't decided: one log or one per file, gaps and overlaps between files, and a vehicle that crosses at the cut.
