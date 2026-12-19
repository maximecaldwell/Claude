# GCTH — Correction and second check: D103, D104, D105, D106 · 19 Dec 2026

**What this is.** An independent checker (a fresh agent with no view of my reasoning, same session) re-ran all four scripts and read the write-ups against the outputs. This is not Max's "second chat"; it is a machine re-check. The rows stay pending until Max accepts it or runs his own.
**Reproduction.** All four scripts reproduce their saved outputs byte for byte. Every plan was committed before its result. Raw-file checksums verify.

## D105 (Rainbow Routes) — one stated claim was wrong
1. **The slip.** The plan said 20,000 random strings. The coordinate test (F) used 3,000 (`d105.py` line 266). The result file did not say so. D103 and D104 have the same shortcut in their coordinate tests; there it changes nothing (best p 0.021 and 1.0).
2. **What changes at full size** (`d105_full_null.py`, output in `out3_full_null/`). Only the F cells move. The read 46°25'03" N, 81°09'04" W (last two FR groups as latitude minutes and seconds, first two SUM groups as longitude, 81 W) goes from p 0.002 to **p 0.0007**.
3. **So these two sentences in the D105 result are wrong:** "874 looks, none under p 0.001" and "it does not clear the bar". Correct: 874 looks, **one** under p 0.001, and that one is a place a person could walk to. By the letter of the per-look bar it clears.
4. **Why I still call it chance.**
   - The score of 2 is one pair of numbers read two ways (seconds, and decimal minutes). The two reads land about 70 m apart on the same trail. It is one coincidence, not two.
   - Family-wide (`d105c_coord_family.py`): **3.7%** of random key sets put two or more such reads on a trail in at least one of the 32 pairings. 29% put at least one.
   - Across the three trail runs there are now 2 looks under 0.001 in 4,084, where about 4 are expected.
   - It mixes two strings (FR for latitude, SUM for longitude) and uses only four of the eighteen groups. Nothing else in the record points at the Vermilion to Hillfield trail.
5. **Status.** D105 stays closed at chance at the family level. The spot is written down as a **noted coincidence**, not a lead: 46.4175 N, 81.1511 W, about 30 m off the Vermilion River to Hillfield trail (Trans Canada Trail, Walden). Max's call whether it is worth a look on the ground.
6. **A planned look that was left out, now run** (`d105b_per_page.py`, `out3/per_page_addendum.txt`). For each of the 49 rainbowroutes.com pages: how many of a string's values are among the numbers on that page. Best page 4 of 9 (EN, on the "vision, mission and history" page, which is not a trail). 69% of random key sets do as well on their best page. With printed km × 10 added: 74%. Nothing.
7. **Under-reported.** The junk reads `lerolyleiallle` and `le__l__k_` both trip the planned "starts with le" score (p 0.019 each). They are still junk.

## D104 (LU campus and BioSki) — holds, with notes
- "Random strings do as well 30% of the time" has no matching cell. The matching cells say 38% (EN) and 38% (FR).
- The control for test E was padded and passed on a loose rule (9 stops reported for 7 legs). It shows the scorer runs, not that it is tight.
- All other numbers match (1,316 looks; 35 / 7 / 0 under 0.05 / 0.01 / 0.001).

## D103 (Lake Laurentian trails) — holds, with notes
- All numbers match (1,894 looks; 27 / 6 / 1).
- The "nth name initial" looks carry no random comparison (p fixed at 1). All scored 0.
- The planted control for test C was built from the same lengths it was scored on, so it could hardly fail.
- The "8%" for the nine-section best is the Loop key-points cell (0.080); the City nine-piece cells are 0.086.

## D106 (Val-d'Or numbers on the coin wall) — holds, with notes
- All numbers match; word counts recomputed independently.
- The text control kept the wall's years and titles and swapped only the bodies.
- The planted control covers only the repeat score in EN. The same-section and names scores have none.
- The pick list in the result leaves out a few picks that are in the output (FR "Sa, qui", "cinq", "l'apparence"). None scores.
- `d106.py` was committed with the result, not with the plan.
- "en 1958" in panel A FR is not my slip: the 13 Oct record notes it as a typo on the panel itself.

## Not checked by anyone
- The wall transcription against the photos (only the character counts).
- The raw downloads against their live sources.
- First-pass scores for D103 and D105 before the parsing repairs (not saved).
- The by-eye map readings in D104.
