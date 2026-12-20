# RESULT: Sudbury leaf numbers against the Laurentian University campus trails and the BioSki trails · 19 Dec 2026

**Verdict: closed at chance.** 1,316 looks, none under p 0.001 (about one expected by chance). With the LLCA run
(D134) that makes 3,210 looks and one cell at the line, where about three are expected. All controls passed and
no repair was made after scoring. PREREG:
`GCTH_sudbury_leaf_numbers_vs_laurentian_university_and_bioski_trails_PREREG_19Dec2026.md` (committed first).
Label D135 is provisional.

## Material found (frozen in `raw2/`, hashes in `raw2/SHA256SUMS`)
- **Laurentian University's own trails map**, English and French (laurentian.ca, PDF dated 29 Aug 2023, text
  layer read and checked against the picture). It is a numbered, bilingual set of ten:
  1 Golf Course Trail 415 m · 2 Beach Lookout 300 m · 3 Beach Path 145 m · 4 University of Sudbury Trail 150 m ·
  5 Thorneloe University Trail 350 m · 6 Huntington University Trail 235 m · 7 Bennett Lake Trail 1.8 km ·
  8 Trail to Conservation Area 545 m · 9 The Great Trail 685 m · 10 Beppi's Forest Therapy Trail 115 m.
  Ski loops on the same map: Gully 1.5 km, Shed 0.5, Wall 1.5, The Extension 1.5, Sofie's 3.0. Seven hot spots.
- **BioSki ski trail map** (bioski.ca, PDF dated 4 Dec 2023): eight trails (Kurt's 1.8, Two point Five 2.5,
  Three point Five 3.5, Redwing 3.7, Flat Five 5.0, Founder's Five 5.0, Seven point five 7.5, The Manfred 10.0)
  and **24 junction posts with 911 codes: 101 to 123, and 150**.
- **BioSki snowshoe map** (PDF dated 8 Dec 2026): six trails (Mount Ramsey 3.8, Beaver Pond Loop 2.9, Perch
  Lake 1.7, Mt. Ramsey Summit 0.8, Perch Lake Link 1.5, Perch Ridge 2.1) and **14 posts: 019 to 026, 028 to
  031, 059, 068**.
- BioSki's page: "Each junction is marked by a grey post ... Each post has an unique emergency locator number."
- **OpenStreetMap** (the D134 download): 105 paths and ski ways not on the 13 LLCA trails, 46 km, 58 junctions,
  164 legs. The Laurentian Nordic loops are there by name (Gully, Shed, Wall, Sophie's, The Extension, Stadium,
  Sprint, Wax Test Hill).
- Not reachable: Trailforks (blocks this session) and the Nordic Pulse data feed (refused). No per-loop
  lengths for Laurentian Nordic beyond the five on the university map.

## What was run
| Test | Looks | Best p | What the best one is |
|---|---|---|---|
| A value hits (LU numbers and lengths, BioSki lengths and post codes, OSM legs, tag numbers) | 144 | 0.003 | steps of the FR string (1 9 7 10 1) are small numbers; the pool is 1 to 10 |
| B in-order run (LU trails in number order, legends, post codes in order, legs) | 240 | 0.006 | a run of 2 |
| C nine sections (and each string laid on LU trails 1-9 and 2-10) | 48 | 0.11 | 1 position of 9 |
| D distance along each named or ski trail | 348 | 0.015 | 2 of 8 |
| E nine successive legs | 280 | 0.013 | 4 stops of 9 on the Wall Loop, signed string only |
| F coordinates on these trails | 32 | 1.0 | no read lands on any campus or ski trail |
| G names (D1, D2, initials, nth letter) on every list | 224 | 0.004 | a junk read that happens to start "le" |

## The things worth looking at, and why none holds

**1. The ten numbered LU trails, read the record's way (digit = trail number with 0 as 10, digit = letter).**
This is the first numbered bilingual set of exactly ten in the trail material, which is what the digit reads
need. English names: D1 `neetbtabrugnhp`, D2 `peltlgnoeltch_`. French names: D1 `noidcedpteretn`,
D2 `norenrneidenea`. Initials by digit: `hbbhbbbbthtubb`, `spsscscpsslsps`. No word of five letters, no read
starts the / le / la. A planted word (item 7, letters 1-7 = "bennett") was read back.

**2. LU lengths.** The Great Trail, 685 m, is 69 in tens of metres if the half rounds up, and 69 is in the EN
string. Huntington, 235 m, gives 24 the same way, and 24 is in the FR string. Each needs a rounding choice (cut
off instead, they are 68 and 23), each is one value of nine, and neither sits at its own position when the
string is laid on trails 1 to 9. Random strings do as well 30 % of the time.

**3. BioSki post codes.** Each string holds two numbers that are snowshoe post codes: EN 25 and 20; FR 24 and
25; added 29 and 23; subtracted 21 twice. Posts 024 and 025 are neighbours on the map (the Short-cut Loop /
Beaver Pond Loop corner) and 24 25 sit side by side in the FR string: a run of 2, p 0.01. The posts run 19 to
31, so any string with a few numbers in the twenties hits them; 12 of the 18 leaf numbers are 31 or less
(the record's own note). No string value is a ski post code as printed (101-150); 76, 37, 69, 58 match nothing.

**4. Steps between posts.** Straight-line distance from each post to the next number, measured off the map
with its scale bar (good to about 30 m): no string runs along them. Best is 4 small values of 8 in hundreds of
metres, p 0.007, for the steps of the FR string.

**5. Coordinates.** None of the digit or degree-minute-second reads lands within 30 m of a campus or ski trail.
(The D134 read at 46.452, 80.94134 is on the LLCA Loop, not here.)

## Controls
A, B and C: a string planted from LU trails 1-9 scored 9, 9, 9. E: planted legs stopped on junctions.
F: a real point on a campus trail was found. G: "bennett" read back.

## Limits
- Desk only. The posts' codes come from the maps; what is printed on each grey post beyond the code was not read.
- BioSki's "Avenza" map and the post-by-post trail distances are not in hand; distances between posts are
  straight lines off the picture, not trail distances.
- Pairing of junction names to post codes on the ski map was done by eye; six posts have no name on the map.
- Laurentian University land is private: flag only.
- The LU map says it has seven hot spots and gives them no numbers or names.

## Files
`d135.py`, `out2/cells.csv` (all 1,316 looks), `out2/report.txt` (every read, the post lists, the tables).
