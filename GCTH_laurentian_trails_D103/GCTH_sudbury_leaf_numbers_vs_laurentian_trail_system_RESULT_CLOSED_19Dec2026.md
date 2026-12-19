# RESULT: Sudbury leaf numbers (EN, FR, added, subtracted) against the Laurentian trail system · 19 Dec 2026

**Verdict: closed at chance.** 1,894 looks. Nothing clicks the strings to the trails. One cell touches the
p < 0.001 line (about two are expected by chance in a family this size) and it does not name a place.
All four controls passed. PREREG: `GCTH_sudbury_leaf_numbers_vs_laurentian_trail_system_PREREG_19Dec2026.md`
(committed before any trail value was pulled). Label D103 is provisional.

## Strings
- EN 6 2 76 37 3 25 69 4 20 · FR 3 2 58 16 7 14 24 25 3
- SUM 9 4 134 53 10 39 93 29 23 · DIFF 3 0 18 21 4 11 45 21 17 · signed DIFF 3 0 18 21 -4 11 45 -21 17
- Added after the PREREG and before any scoring: the steps between neighbouring values inside each string
  (EN 4 74 39 34 22 44 65 16; FR 1 56 42 9 7 10 1 22), as a second reading of "the steps between".

## Material (frozen in `raw/`, hashes in `raw/SHA256SUMS`, pulled 19 Dec 2026)
- Conservation Sudbury `Trails_All_Apr2023`: the 13 LLCA trails, full geometry. Ground lengths agree with the
  7 Oct file to 0.01 km on every trail (Loop 10.02, Point 3.14, Link 2.73, Thibault 1.33 ...).
- City of Greater Sudbury recreation layer: 51 routes in the box, 34 of them trail segments on the LLCA trails.
- OpenStreetMap: every way, relation and tagged node in the box 46.425-46.485 N, 80.895-80.985 W.
- The printed guide lengths, from the 7 Oct addendum.
- Network: 31 junctions, 8 dead ends, one connected piece (7 Oct: 33 and 11). Main-lot check: a junction at
  3.03 km (7 Oct: 2.99 km).

## What was run
| Test | Looks | Best p | What the best one is |
|---|---|---|---|
| A value hits (lengths in m, 10 m, 100 m; km decimals; tag numbers; guide numbers; coordinate digit pairs) | 172 | 0.0009 | SUM on the City's segment lengths in 10 m units, 6 of 9 |
| B in-order run (trails in layer order, guide order, legs along each trail) | 168 | 0.004 | DIFF, a run of 2 on Beaver Pond legs |
| C nine sections (lengths and decimals, forwards and backwards) | 168 | 0.08 | 1 position of 9 |
| D distance from the six access points (value x 100 m, x 10 m, x 1 m) | 108 | 0.10 | nothing |
| D distance along each trail from each end | 576 | 0.002 | DIFF on Beaver Pond; the repeated 21 is counted twice |
| E nine successive legs walked along each trail | 640 | 0.02 | 2 stops of 9 |
| F coordinates (digit windows as 46.x N / 80.x W; groups as degrees-minutes-seconds) | 32 | 0.02 | one point, see below |
| G names (zipped reads D1 and D2; value = nth letter; value = nth trail) | 30 | 1.0 | no word of 5+ letters in any read |

Cells under p 0.05: 27. Under 0.01: 6. Under 0.001: 1. Chance alone would give more than that if the looks
were independent (95, 19, 2); the scores are small whole numbers, so the p values run high.

## The four things worth looking at, and why none holds

**1. SUM against the City's trail segment lengths (p 0.0009, the only cell at the line).**
Six of the nine added values equal a segment length in tens of metres: 9 = Red Winged Blackbird #395 (0.086 km),
4 = Red Winged Blackbird #396 (0.040), 134 = Thibault #299 (1.338), 53 = Link to University #381 (0.528),
10 = Perch Lake #393 and #394 (0.105), 39 = Link to Ida Street #292 (0.393). Not matched: 93, 29, 23.
Why it does not count: the six matches are six different pieces on five trails, in no order, and each rests on
rounding. It names no place a person can walk to, which the bar requires. It is one cell of 1,894, where about
two this strong are expected. The same string in 100 m units scores 5 of 9 on five other segments.

**2. Nine sections: the City draws the Lake Laurentian Loop in exactly nine pieces.**
This is the one true nine-part object found. Lengths in layer order: 5.215, 0.735, 0.518, 0.255, 0.131, 0.247,
0.049, 2.323, 0.543 km. Laid against each string, forwards and backwards, in layer order and in ground order,
as metres, tens, hundreds, and as the decimals (first two, last two, all three, each single one): the best is 1
position of 9, which random strings do 8 % of the time. Rank agreement between string and lengths: none.
Also tried on nine points along the Conservation Sudbury Loop (its eight legs have nine ends) and on the two
OSM paths with nine nodes, using the coordinate decimals: best 1 of 9.
The Conservation Sudbury drawing of the Loop has eight legs, not nine: 4,636, 721, 160, 546, 189, 1,913,
1,281, 574 m.

**3. One coordinate read lands on the Loop.**
Latitude digits 452 from the subtracted string (the "45 2" of 45, 21) and longitude digits 94134 from the head
of the added string (9, 4, 134) give 46.452 N, 80.94134 W. That is 1 m from the Lake Laurentian Loop line on
the east shore, 517 m from the main lot, 51 m from the nearest junction.
Why it does not count: 66 % of random string pairs put at least one read on a mapped trail somewhere in the 16
pairings; for this one pairing, 9 %. Three latitude digits fix the point only to a band 111 m wide. The read
takes digits from the middle of one string and the start of another and stops there, with no rule that says
where to cut. The other 15 pairings give nothing.

**4. Distances from the main lot.** Each value as hundreds of metres and as tens of metres, against the 38
junctions and ends reachable from the lot. Between 19 % and 31 % of the distance axis lies within 25 m of some
junction, depending on the start. No string does better than random strings from any of the six access points
(best p 0.10).

## Tags
OSM carries almost no numbers on these trails: "10km" in the Loop's name, "360 degree view" on a viewpoint,
layer 1 on three bridges, 2 seats on a bench. No trail has a ref, no post or marker is mapped. Nothing to match.

## Names
The 13 trail names in layer order (EN and FR) and in guide order, read with the record's digit pairs (D1, D2),
with each value as the nth letter, and with each value as the nth trail: no read holds a word of five letters.
Examples: `ialapianwokhti`, `neissersteteir`, `ropaulrna`. Z1 and Z2 need an item 76 and cannot run on 13 names.

## Controls
- A and B: a string planted from nine neighbouring pool numbers scored 9 and 9.
- C: a string planted from the nine City Loop pieces scored 9 on lengths and 9 on decimals.
- E: a string planted from the Loop's eight real legs stopped on a junction all eight times.
- F: a real junction's position was found on a trail.

## Changes made after the first pass (instrument repairs, made before reading any score as a result)
1. The City's Moonlight link is drawn on top of the Moonlight Beach trail and made 20 false junctions. Only its
   stretch not already in the LLCA layer is kept (0.95 km).
2. Trail ends are drawn up to 33 m short of each other at road crossings; the east half was cut off from the
   west. End-snap raised from 15 m to 35 m. NASA Trail and one Link Trail end (50 m gaps) join at that distance.
3. Each trail's parts are chained in walking order, so legs run along the whole trail.
The first-pass scores were seen before these repairs (top cell then was the same SUM cell, p 0.0009).

## Limits
- Desk only. No sign, post, marker or physical tag was read. If the trails carry numbered tags on the ground,
  this test did not see them, and they would be the one thing here still open.
- Laurentian University's own campus trails and the BioSki ski trails are in none of the three sources as named
  trails. Only their OSM paths entered, and only in the coordinate test.
- Access point A3 (Avery centre) sits 461 m off the network and A5 (Camp Sudaca) 216 m; their distances are low
  by about that much.
- A leg length depends on where the map-maker put the junction. Two sources (Conservation Sudbury, City) were
  used so that no result rests on one drawing.
- Consistent with the 7 Oct file: no clue text names Lake Laurentian.

## Files
`d103.py` (the whole run, seed fixed), `out/cells.csv` (all 1,894 looks), `out/report.txt` (full log with the
nine-section tables and every on-trail coordinate read), `out/network.json` (junctions, legs, distances).
