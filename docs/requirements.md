# Intersection Traffic Counting — Requirements from Engineer

Dec 6, 2026 · ceca

> Repo note: Markdown copy of the exported PDF. The engineer's aerial image is left out, because this repo is public and takes no unblurred frames (see [data.md](data.md)).

## Goal

The goal is to automate both steps of the engineer's intersection studies. The system counts vehicles from video by category and direction, replacing manual counting, and produces the results in the engineer's Excel report format.

The engineer's intersection studies have two steps:

1. **Find the peak hour.** Count traffic for 24 hours, find the hour with the highest volume, and design the intersection for that volume. An intersection that handles the peak handles every quieter hour.
2. **Count turning movements at existing intersections.** Count vehicles by the direction they take through the intersection.

The project covers both steps. Step 1 produces the hourly report in `Raport_zilnic.xlsx` and finds the peak hour. Step 2 produces the turning-movement counts at the T-intersection in the drone videos.

## Step 1: peak hour from a 24-hour count

In step 1, the system counts every vehicle that passes a fixed camera over 24 hours and fills in `Raport_zilnic.xlsx`. The peak hour is the hourly row with the highest total.

1. Record 24 hours from one fixed point that sees both directions of travel.
2. Detect, track and classify each vehicle into the 12 categories in the template.
3. Count each vehicle once, when it crosses a virtual line drawn across the road. The direction it crosses in decides the sheet (Sensul 1 or Sensul 2).
4. Assign each crossing to its clock hour using the recording's timestamp. This gives the 24 rows, 06–07 to 05–06.
5. Fill in a copy of the template. Its SUM formulas give the hourly and daily totals.
6. Report the peak hour: the row with the highest total for both directions combined, with its count per category.

**Check against the sample sheet:** applied to the engineer's numbers, step 6 gives **13–14 with 823 vehicles** (472 in direction 1 and 351 in direction 2). Taken separately, direction 1 also peaks at 13–14 (472), but direction 2 peaks at 11–12 (381).

## Step 2: turning-movement counts at the T-intersection

The system counts how many vehicles of each category make each of the six possible movements through a T-intersection. Counts are totals for the whole clip, not per hour.

- **Footage:** two drone videos of the same intersection. One is shot straight down (nadir) and one at a slight angle (oblique).
- **Legs:** Timișoara (west, left in the image), Cenad (east, right) and Arad (south, bottom). The Timișoara–Cenad road is the main road.
- **Example output:** "In this video, 2 cars went toward Timișoara, and 2 bicycles went from Arad toward Cenad."
- **Categories:** the default is the 12 categories in the Excel template (see Output format). The engineer still needs to confirm this.

> Repo note (Dec 18, 2026, from Ceca): the engineer agreed that tests can use fewer categories. We propose test groups C, D, E+F, G+H+I+L and J, with the rare K, M and N kept separate and always flagged for review. He hasn't approved the groups yet, and how a group is written into Raport_zilnic.xlsx is still open.

| From | To | Movement | Lane marking in the image |
| --- | --- | --- | --- |
| Cenad | Timișoara | Straight | Through lane, westbound |
| Cenad | Arad | Left turn | Dedicated left-turn lane with left arrows |
| Timișoara | Cenad | Straight | Through lane, eastbound |
| Timișoara | Arad | Right turn | Right-turn lane past the channelizing island |
| Arad | Timișoara | Left turn | Single approach lane, left/right arrow |
| Arad | Cenad | Right turn | Single approach lane, left/right arrow |

## Output format: Raport_zilnic.xlsx

`Raport_zilnic.xlsx` ("daily traffic report") is the target format. It has two identical sheets, **Sensul 1 de circulatie** and **Sensul 2 de circulatie** (direction 1 and direction 2). They come from an hourly count on a road. How this layout carries over to six movements at the intersection is an open question.

**Sheet layout (A1:O30):**

- Row 1: title "RAPORT TRAFIC ZILNIC", merged A1:O1.
- Row 3: category names. A3:B3 is "Interval orar" (time interval).
- Rows 4–5: "de la" / "la" (from / to) in A and B. In C–O, each category has a pictogram embedded as an in-cell picture. Python libraries like openpyxl read these as `#VALUE!`. The export must keep them by writing into a copy of the template, never by rebuilding the sheet.
- Rows 6–29: 24 hourly rows, from 06–07 to 05–06. Hours are stored as text ("06", "07", …), and midnight is written as "24".
- Column O: `=SUM(C:N)` per row. Row 30: TOTAL, `=SUM` per column.

**Vehicle categories (columns C–N):**

| Col | Romanian (as in the file) | English | Sample total, dir 1 | Sample total, dir 2 |
| --- | --- | --- | --- | --- |
| C | Biciclete şi motociclete | Bicycles and motorcycles | 42 | 32 |
| D | Autoturisme | Passenger cars | 4,318 | 3,859 |
| E | Microbuze cu max. 8+1 locuri | Minibuses, max. 8+1 seats (vans) | 380 | 366 |
| F | Autocamionete şi autospeciale cu MTMA ≤ 3,5t | Light trucks and special vehicles, max. authorized mass ≤ 3.5 t | 397 | 354 |
| G | Autocamioane şi derivate cu 2 axe | Trucks with 2 axles | 2 | 0 |
| H | Autocamioane şi derivate cu 3 sau 4 axe | Trucks with 3 or 4 axles | 92 | 126 |
| I | Autovehicule articulate (tip TIR) şi autovehicule cu peste 4 axe | Articulated trucks (semi-trailers) and vehicles with more than 4 axles | 30 | 33 |
| J | Autobuze, autocare, microbuze cu peste 8+1 locuri | Buses, coaches, minibuses with more than 8+1 seats | 37 | 37 |
| K | Tractoare cu/fara remorci | Tractors with or without trailers | 4 | 2 |
| L | Autocamioane şi derivate cu MTMA > 3,5t cu remorci | Trucks > 3.5 t with trailers | 2 | 0 |
| M | Autoturisme, autovehicule cu MTMA ≤ 3,5t cu remorcă | Cars and vehicles ≤ 3.5 t with a trailer | 1 | 0 |
| N | Vehicule cu tractiune animala | Horse-drawn (animal-drawn) vehicles | 1 | 0 |
| O | Total vehicule | Total | 5,306 | 4,809 |

In the sample, passenger cars are 81% of all vehicles. Columns G and K–N have almost no examples, so they will have very few training samples.

This is the standard 12-class scheme Romanian traffic counts use (the CNAIR census). Several boundaries depend on things a camera can't see directly, such as axle count, authorized mass (MTMA) and seat count. These need a careful mapping from what a detector can see.
