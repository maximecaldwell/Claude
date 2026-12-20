# RESULT: Sudbury leaf numbers against the Rainbow Routes trails · 19 Dec 2026

> **CORRECTED 19 Dec 2026 — read `GCTH_correction_19Dec2026_second_check_of_D134_D135_D136_D137.md` first.** The coordinate test below used 3,000 random strings, not the planned 20,000. At full size the Vermilion to Hillfield read is p 0.0007, so "none under p 0.001" and "it does not clear the bar" are wrong as written. Family-wide, 3.7% of random key sets do as well. Verdict unchanged: closed at chance, with that spot noted.


**Verdict: closed at chance.** 874 looks, none under p 0.001 (about one expected by chance). With the LLCA run
(D134) and the university and BioSki run (D135) that makes 4,084 looks and one cell at the line, where about
four are expected. All controls passed. Two reading slips were repaired after the first scoring pass (below);
neither changed a top cell. PREREG: `GCTH_sudbury_leaf_numbers_vs_rainbow_routes_trails_PREREG_19Dec2026.md`
(committed before the data pull). Label D136 is provisional.

## Material found (frozen in `raw3/`, hashes in `raw3/SHA256SUMS`)
- **Rainbow Routes 2025 Trail Guide**, English and French PDFs (rainbowroutes.com, 56 pages each, created
  5 Feb 2026, print run 5,000). It is a numbered, bilingual set: **entries 001 to 043** (000 is the city map),
  one per page on pages 10 to 52, each with location, trail access, length, difficulty, surface, parking.
  English and French lengths agree on every page.
- **The guide sorts its trails into nine areas**: Sudbury (001-025), Capreol (026), Valley East (027-029),
  Chelmsford (030-031), Onaping (032), Garson (033), Coniston/Wahnapitae (034-036), Copper Cliff (037),
  Walden (038-041). Entries 042 (Junction Creek Waterway Park) and 043 (Trans Canada Trail) sit apart under
  "Greater Sudbury Area". This is the nine-part object in this material.
- **rainbowroutes.com trail pages**: 40 pages with a printed length. A few differ from the guide (Robinson
  Lake 1.0 on the site, 0.8 in the guide; Howard's 2.5 / 2.8; A.Y. Jackson 0.5 / 0.15; Gerry Montpellier
  2.0 / 1.0). Both were used.
- **City of Greater Sudbury routes layer** (the map Rainbow Routes trails are drawn on): 293 routes with
  English and French names and lengths, OBJECTID 158 to 583; 167 are category Trail, 128 km. Only one named
  trail is drawn in exactly nine segments: the Lake Laurentian Loop (already scored in D134).
- Not in hand: the older "Trail Tours" booklet (10 tours, 84 items; tours 1, 5 and 8 have nine items). The
  site does not serve it. Trailforks still blocks this session.

## What was run
| Test | Looks | Best p | What the best one is |
|---|---|---|---|
| A value hits (guide numbers, pages, lengths, street numbers, map numbers, website lengths, City lengths and IDs) | 126 | 0.004 | 7 of the 9 added values equal some City route length in hundreds of metres; 293 routes, nearly every small number is there |
| B in-order run (guide order, alphabetical, website, City order, inside one trail's segments) | 99 | 0.007 | a run of 3 |
| C nine sections (the nine areas, eight ways; the Loop again; windows of nine) | 117 | 0.047 | 4 values of 9, any order, among the area trail counts (which are 1, 2, 3, 4, 25) |
| D whole length (value x 10 m, 100 m, 1 km = a full trail) | 54 | 0.006 | steps of the EN string |
| E nine successive legs along segmented trails and the guide's running total | 58 | 0.06 | 4 stops of 9 |
| F coordinates, city-wide, 80 and 81 W | 64 | 0.002 | one degree-minute read on the Vermilion to Hillfield trail (item 3 below) |
| G names (D1, D2, Z1, Z2, initials, nth letter, best single trail) on eleven lists | 356 | 0.005 | "italia" inside a junk read of one French trail name, best of 86 names |

## The things worth looking at, and why none holds

**1. The guide as a numbered bilingual set, read the record's way.** First ten guide trails, digit = trail
(0 as 10), digit = letter: English D1 `ueisbdlbeohipl`, D2 `lerolyleiallle`; French D1 `nrecscrpteteen`,
D2 `errenrseinumel`. With whole groups (which needs item 76 and item 69; the guide stops at 43): `ue_ll___m`,
`le__l__k_`. Initials of the trails the groups name: EN `cb_cbs_br`, FR `bb_mdlrsb`. No word of five letters
anywhere. The City list does reach item 76 (Robinson Lake by OBJECTID order) and reads junk as well.

**2. The strings as guide numbers.** EN names Countryside, Bell Park, (76 none), Copper Cliff, Bethel Lake,
Selkirk, (69 none), Big Nickel, Ramsey Lake Cycle Tour. FR names Bethel Lake, Bell Park, (58 none),
Martindale to Tom Davies, Delki Dozzi, Lily Creek, Rotary Park, Selkirk, Bethel Lake. They draw no line, share
no area, and their lengths match nothing. 76, 69 and 58 are past the end of the guide whichever way it is
counted (numbers stop at 43, pages at 56).

**3. Coordinates.** The last two French groups and the first two added groups, read as minutes and seconds,
give 46°25'03" N, 81°09'04" W, which is about 30 m off the Vermilion to Hillfield trail (Trans Canada Trail,
Walden). The same four numbers read as decimal minutes land 18 m off the same trail. p 0.002 for that pairing,
one of 64 coordinate looks, and 96% of random keys put some read on some trail city-wide. It is a place a
person could walk to, so it is written down here, but it does not clear the bar and nothing else points at it.
The D134 read at 46.452 N, 80.94134 W (on the Lake Laurentian Loop) shows up again, unchanged. Other reads
fall on the Hillfield trail at 46.425 N; all are single cells between p 0.015 and 0.03.

**4. Nine areas against nine groups.** Laid position on position against trail counts, first and last numbers,
first pages, summed lengths (whole and decimal), first-trail lengths and name lengths, forwards and
backwards: best is 1 or 2 of 9. In any order, four values of EN (2, 3, 25, 4) are area trail counts, p 0.05,
because the counts are small numbers.

**5. Printed lengths.** Five of the nine EN values equal a guide length in tenths of a kilometre (2, 37, 25,
4, 20 for 0.15-0.2, 3.7, 2.5, 0.35-0.4, 2.0 km), p 0.09. Guide lengths are mostly round halves, so small
numbers and multiples of five hit. No value equals a length in hundredths.

**6. Map numbers.** 69 in the EN string is Highway 69, printed on the guide's city map (with 17, 80, 84, 85,
144, 532). One hit, p 0.2.

## Repairs after the first scoring pass (disclosed)
1. Page 51 of the guide (entry 042) carries a left-over "Walden Area" header; the contents page puts 042 and
   043 under "Greater Sudbury Area". Walden was corrected from five trails to four.
2. The "numbers on the map spread" pool had swept up the trail markers 0-41 and some layout junk. It now holds
   only the highway numbers.
Looks under p 0.05 went from 20 to 21; the top six cells did not change.

## Controls
A and B: a string planted from guide trails 003-011 scored 9 and 9. C: the nine area pages, forwards and
backwards, 9 and 9. D: eight planted lengths and one dud, 8. E: nine planted Junction Creek segments, 9 stops.
F: the middle of Bell Grove trail found, a point in the lake beside it not found. G: "copper" read back.

## Limits
- Desk only. Signs, posts and kiosks on the trails were not read.
- The Trail Tours booklet (the only Rainbow Routes item with nine-item lists) is not in hand and was not run.
- City segment order is the City's drawing order (OBJECTID), not a walking order.
- The guide's own maps are pictures; nothing was measured off them.
- Trails cross private and conservation land: flag only.

## Files
`d136.py`, `out3/cells.csv` (all 874 looks), `out3/report.txt` (every read, the guide table, the area table).
