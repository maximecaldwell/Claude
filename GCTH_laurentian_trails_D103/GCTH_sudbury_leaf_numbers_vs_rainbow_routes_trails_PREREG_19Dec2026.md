# PREREG: Sudbury leaf numbers against the Rainbow Routes trails · 19 Dec 2026

Max's ask (19 Dec): "now run it against the Rainbow Routes trails". Label D105 (provisional). Written before any
Rainbow Routes trail length, page text or city-wide geometry was read in this session.

## Already seen (disclosure)
- The record: D99 and D100 closed the zipped letter reads on the "Trail Tours" booklet (10 tours, 84 items;
  tours 1, 5 and 8 have nine items). The booklet's NUMBERS were not tested there. The Big Nickel Trail signs and
  the Mile 0 file exist in the record; not re-read here.
- This session: the City layer rows inside the Laurentian box (51 routes, D103), Golf Course Trail "0.5 km"
  from a search summary, and the Rainbow Routes sitemap (page addresses only: about 45 trail pages).
- Counts only: the City route layer holds 293 routes; none has the RR_Link field filled.

## Strings and null
As D103 and D104.

## Material (to be frozen in raw3/)
- RR1 Every trail page on rainbowroutes.com named in the sitemap (not events, not admin pages): its text.
  From each: the trail's name, its stated length, and every other number on the page.
- RR2 The /trails index page: the order in which the site lists the trails.
- RR3 The City of Greater Sudbury route layer, all 293 routes, with geometry (Rainbow Routes builds and
  promotes these; the City draws them).
- RR4 The "Trail Tours" booklet and the digital trail guide, if the site serves them: numbers only (the letters
  were done in D99 and D100).

## Tests
- A value hits: trail lengths as printed (km x 10, km x 100, whole km, metres where printed), all numbers on
  each page, City lengths (10 m, 100 m, km decimals), City OBJECTIDs.
- B in-order runs: lengths in site order, in alphabetical order, in City OBJECTID order; segments of one trail
  in OBJECTID order.
- C nine-part objects: any trail the City draws in exactly nine segments, any page or tour that lists exactly
  nine numbered things, with lengths and decimals as in D103.
- D whole lengths: a value x 10 m or x 100 m equal to the full length of a trail (5 %), per source.
- E steps: the nine values as successive legs against the segment sequence of each multi-segment trail
  (cumulative stops within 25 m of a segment boundary).
- F coordinates: the D103 digit and degree-minute-second reads, with 80.x and 81.x W both read, scored as
  within 30 m of any City route of category Trail anywhere in Greater Sudbury.
- G names: the site's trail list and the City's route list as numbered sets. D1 and D2 on the first ten of each
  list; Z1 and Z2 (group = item, group = letter) wherever the list reaches item 76, which the City list does
  (by OBJECTID and by row order) and the site list may not; value = nth trail's initial; value = nth letter.
  Score: a word of 5+ letters; a start of the / le / la.
- Per trail: for every trail page, how many of each string's values are among that page's numbers. This is the
  "which trail fits best" look. With about 45 pages and 6 strings it is about 270 looks of its own; the best
  page is expected to look good by chance, so it is reported with its family-wide p (the share of random
  strings whose BEST page scores as high).

## Controls and bar
Planted controls for A/B/C, E, F and G as before. Bar: p < 0.001 AND it names something a person can walk to.
D103, D104 and this run are judged as one fishing pass.

## Limits stated now
Desk only. No city-wide junction network is built (D103 built one for LLCA); steps use the City's own segment
breaks. Signs, markers and posts on the ground are not read.
