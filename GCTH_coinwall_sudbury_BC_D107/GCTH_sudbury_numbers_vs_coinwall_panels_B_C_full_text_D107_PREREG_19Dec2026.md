# GCTH — Sudbury numbers on coin wall panels B and C, full text · D107 · PREREG · 19 Dec 2026

**Asked (Max):** "Do everything you mentioned above. Yes." (run the Sudbury numbers on panels B and C now the text is held; include the bubbles and metal boxes).
**Why this is not a re-run.** The 12 Sep closures on B and C used section character counts only. The 13 Oct word-and-letter battery ran on panel A only. Panel A is not re-run here.
Labels provisional. Needs a second-chat check.

## Keys
Nine groups each: EN 6 2 76 37 3 25 69 4 20 · FR 3 2 58 16 7 14 24 25 3 · SUM 9 4 134 53 10 39 93 29 23 · DIFF 3 0 18 21 4 11 45 21 17.
A zero group gives no pick; DIFF reads are 8 long.

## Texts (`wall_text.py`, `wall_extras.py`)
For each of panel B and panel C, EN and FR:
1. nine section bodies
2. nine titles + bodies
3. panel C only: the nine "Look for / Cherchez" bubbles (panel B's bubble 8 is cut by the photo edge, so panel B bubbles are not tested)
4. metal boxes joined with the bodies, as running text only (they are 3 and 2 per panel, not 9, so no one-per-section read)

## Readings (the 13 Oct battery)
- **One per section:** group i picks in section i, the k-th word (its first letter) and the k-th letter; from the start and from the end; no wrap, and again with wrap.
- **Sweeps:** the text of the panel as one ring; every starting point; plain picks (each group counted from the start point) and running-total picks; letters and word-initials; key forwards and backwards; text forwards and backwards. Start point zero is the plain whole-text read.
- **Pairings:** EN key on EN text, FR key on FR text, SUM and DIFF on both, and crossed (EN on FR, FR on EN).

## Score
A read scores if its 9 letters (8 for DIFF) are a word in the wordfreq top-100,000 list of the text's language, or of the other language. H = number of scoring reads over everything. A one-per-section read with a missing pick does not score.
Listed for the eye, not scored: the nine picked words of each one-per-section read.

## Null and controls
- **Null.** Random keys do as well. 1,000 random key sets (EN and FR each nine groups, drawn with replacement from the 18 real EN and FR group values; SUM and DIFF derived the same way), seed 20261219. p = share of random sets with H at least as high.
- **Text control (method fix 1).** Same keys on a length-matched cut of the Rainbow Routes guide (same section word counts).
- **Planted controls.** "mountains" (EN) and "tellement" (FR) planted through the one-per-section word read; must be recovered.
- **Bar.** p < 0.001 and the read names something a person could walk to. A lone dictionary word is noise (the 13 Oct runs saw a handful per million reads).
