# PREREG: Sudbury leaf numbers (EN, FR, added, subtracted) against the Laurentian trail system · 19 Dec 2026

Written before any trail value was pulled in this session. Max's ask (19 Dec): run the full Sudbury numbers,
"including them subtracted together and added together", against the Laurentian trail system "in every single way":
distances, tags, coordinates, the steps between; where anything has nine sections, look at the decimals too.
Exploratory fishing pass by request. No clue text names Lake Laurentian (7 Oct file). Label used here: D134
(provisional; the ledger is not readable from this session, relabel at filing if taken).

## What was already seen (disclosure)
- The 7 Oct 2026 file (3 km spur, CLOSED at chance): 13 trail names, their published and GIS lengths, six access
  points, junction distances near 3 km, the printed guide lengths. Those values were known before this PREREG.
- In this session before this PREREG: only the list of layer names on the ArcGIS host and a 3-way OSM probe
  (tags of 3 ways). No lengths, coordinates or tag values were read.

## Strings (nine-group parse, R-1329)
- EN   6 2 76 37 3 25 69 4 20      digits 62763732569420
- FR   3 2 58 16 7 14 24 25 3      digits 32581671424253
- SUM  9 4 134 53 10 39 93 29 23   (R-2043)
- DIFF 3 0 18 21 4 11 45 21 17     (absolute, R-1054)
- SDIF 3 0 18 21 -4 11 45 -21 17   (EN minus FR, signed; used only where a sign can mean a direction)

## Material (to be downloaded and frozen in raw/, sha256 recorded)
- M1 Conservation Sudbury `Trails_All_Apr2023` (the 13 LLCA trails), full geometry, all attributes.
- M2 City of Greater Sudbury recreation layer, trails inside the box.
- M3 OpenStreetMap, everything tagged inside the box 46.425..46.485 N, 80.985..80.895 W (LLCA, BioSki,
  Laurentian University campus trails): ways, nodes, relations, with all tags.
- M4 The printed LLCA trail guide lengths, as typed in the 7 Oct addendum.
- M5 Any other Conservation Sudbury layer on the host that covers LLCA (boundary, points of interest, signs).
- Access points: the six of the 7 Oct file.

## Tests
- **A value hits.** How many of a string's 9 values are among a pool's integers. Pools: trail lengths in m, in
  10 m, in 100 m (0.1 km); the two decimals of each length in km; attribute and tag numbers; OSM ids are NOT a
  pool (too many digits, arbitrary).
- **B in-order run.** Longest run of neighbouring string values found as neighbouring numbers in a pool that has
  an order (trails in layer order, in guide order, legs along a trail).
- **C nine sections.** Every object that has exactly nine parts (a trail with nine legs between junctions, nine
  junctions, nine members, nine vertices, nine trails in a group). For each, the string is laid on the nine
  parts in order, forwards and backwards, and compared with: leg length in m, 10 m, 100 m; the first two
  decimals of the leg length in km; the decimals of each part's latitude and longitude (digit pairs 1-2, 3-4,
  4-5 after the point). Score = number of the nine positions that agree (exactly for integers and decimals;
  within 5 % or 1 unit for lengths). Also the rank correlation between string and leg lengths.
- **D distance along the network.** Each value read as v x 100 m, v x 10 m, and v m, from each of the six
  access points by shortest path, and along each named trail from each of its ends. Score = how many of the 9
  land within 25 m of a junction or trail end (10 m for the v m unit).
- **E steps between.** The string as nine successive legs (units 10 m and 100 m) walked from each access point
  along each named trail in each direction: how many of the nine cumulative stops land within 25 m of a
  junction. And the reverse view: the real leg lengths between successive junctions along each trail, rounded
  to 10 m and 100 m, scanned for the string as a run (test B on legs).
- **F coordinates.** (1) String digits read as a position: every window of 3, 4 and 5 neighbouring digits of one
  string as the decimals of 46.x N, with every such window of the same or the other string as the decimals of
  80.x W (and 81.x is out of the box, not read); groups as degrees-minutes-seconds (46 g g, 80 g g). Score =
  reads that fall within 30 m of a mapped trail in the box. (2) The decimals of real points (junctions, access
  points, trail ends, tagged OSM nodes): value hits and in-order runs of string values among their digit pairs.
- **G tags and names.** Numbers in tags (ref, ele, distance, names with numbers): value hits. The record's
  zipped reads on the ordered name lists (13 trails, layer order and guide order, EN and FR names): D1 and D2
  (digit = item, digit = letter, 0 -> 10), Z1 and Z2 where in range. Score S1 = a dictionary word of 5+ letters
  in the read (lists this short cannot carry 7); THE = read starts the / le / la / les.

## Chance
For every cell, 20,000 random nine-number strings with the same number of digits in each slot as the real
string (SUM and DIFF nulls are built by adding and subtracting two random strings shaped like EN and FR).
p = share of random strings scoring at least as high. For D and E the junction-coverage null of the 7 Oct file
is reported as well.

## Controls
A string planted from nine neighbouring pool numbers must score 9 on A and 9 on B; a string planted from nine
real legs must score 9 on C and E; a planted position on a trail must be found by F. A failed control = that
test reports "instrument failed".

## Bar
This is several hundred looks. A cell counts only at p < 0.001 AND only if it reads as something a person can
name and walk to (one trail, one junction, one post). The best few cells are listed whatever their p, marked as
the expected top of a large family. Otherwise: closed at chance.

## Limits stated now
Desk only. Physical signs, posts and markers are not read. OSM and the 2023 layer are other people's drawings
of the trails; a leg length depends on where the drawer put the junction. Laurentian University land is private.
