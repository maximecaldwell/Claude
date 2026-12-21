# D140 result: Sudbury leaf numbers on the September wide-sweep texts, scored for names and codes

Date: 21 Dec 2026. Reports against the D140 plan filed before the run. Label provisional; not yet checked by a second chat.
Run on Max's Mac, 20 to 21 Dec, in `_gcth_temp/wide_rescore_D139_D140_20Dec2026/` (reads only `gcth_combined`).

## Result in one line

At chance. Across 1,728,320,192 reads of 1,979 texts, no whole read is a Sudbury-area or Indigenous place name, a project person or a formula, and every name count sits inside what 100 random key sets give. Closed for these texts.

## Counts (real keys against 100 random key sets)

9-long reads (EN, FR, added keys):

| what | real | random average | random most | share of random sets doing as well |
|---|---|---|---|---|
| whole read = Ontario place | 30 | 25.0 | 54 | 26% |
| whole read = Canadian town | 27 | 24.0 | 221 | 17% |
| whole read = Sudbury-area or Indigenous place | 0 | 0.13 | 4 | 100% |
| whole read = surname / given name | 19 / 17 | 13.5 / 8.3 | 42 / 72 | 21% / 9% |
| whole read = project person | 0 | 0.03 | 1 | 100% |
| whole read = Indigenous word | 4 | 3.0 | 13 | 31% |
| whole read = mineral / formula | 0 / 0 | 0.07 / 0 | 1 / 0 | 100% |
| holds an 8-letter Sudbury-area or Indigenous place | 3 | 3.8 | 33 | 48% |
| holds an 8-letter project person | 0 | 0.9 | 6 | 100% |
| holds an 8-letter mineral | 7 | 3.3 | 13 | 8% |
| label + two digits | 516,285 | 472,042 | 570,182 | 17% |

8-long reads (subtracted key): every row between 32% and 100%.

## The one thing that looked high, and why it is not a signal

Two code counts in the 9-long reads sit at the top of the random range: "formula with a digit" (11,534 against an average of 9,531, most 11,877) and "label + one digit" (2,671,214 against 2,318,567, most 2,685,237); 1% of random sets do as well on each. The same two counts are high again in D141. The cause is in my random keys, not in the texts: random keys were drawn with repeats, and a key that repeats a value picks the same character twice, which cannot spell "el 4" or "SiO2". Random sets average six repeated values; the real keys have one. Inside the random sets the count falls steadily as repeats rise (2 to 3 repeats: 2.49 million; 4 to 5: 2.38 million; 6 or more: 2.26 million; correlation -0.59), and the real figure sits on that line. "Label + two digits", which a repeat can help as easily as hurt, is at 17%.

## Read by eye

- Whole-read names are far-off places and common surnames: `streeter` (22), `guenther` (8), `greenlee`, `torrance`, `conestogo`, `laperouse`, `angliers`. None is in the Sudbury area.
- Local names inside a read (8 of 9 letters), single chance-type reads: `oconiston` (Canadian Encyclopedia page, EN key), `nlacsimon` (2001 urban report, FR key), `hematite` (three texts), `gselenium`.
- Indigenous words as whole 8-letter reads, all from the subtracted key and all runs of common letters: `gaandaan`, `teriteri`, `indaanis`, `ohnenhsa`, `ioianere`.
- `cufes2` appears once, inside a read of the Wikipedia page for Maria McRae (EN key). At this size one is expected by chance; `sio2` appears 6,500 times, `mos2` 3,226, `fes2` 2,677.

## Checks

Planted before the run and found: `wanapitei`, `nipissing`, `creighton`, CuFeS2, `alt42`, an 8-letter town inside a read; a near miss did not fire.
One fault fixed during the run: the first launch on the Mac lost its texts when it split into workers (a macOS difference); restarted with the fix. No effect on results; the real-key pass had already finished and was kept.

## Not covered

Dictionary words and two-word splits (September scored words; splits are too common at this size); names of 6 or 7 letters inside a read; formulas with no digit; any further cipher step.

## Files

`d140.py`, the PREREG; on the Mac: `out140/real_hits.csv` (18,155 rows), `real_counts.npy`, `null_0000` to `null_0099.npy`, `report140.txt`.
