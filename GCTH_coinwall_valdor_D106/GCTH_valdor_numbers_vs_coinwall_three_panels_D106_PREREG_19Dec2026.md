# GCTH — Val-d'Or numbers on the Dynamic Earth coin wall (three panels × nine sections) · D106 · PREREG · 19 Dec 2026

**Asked (Max):** whether the Val-d'Or numbers can help with "those nine sections that are separated into three".
**Status of this idea:** post-hoc. Nothing in the hunt points one chapter's numbers at another chapter's object. Labels provisional. Needs a second-chat check.

## What is being tested
- **Keys.** Val-d'Or PDF trailers: EN `810-419-227`, FR `1045-420-275`.
- **Object.** The coin wall text in `wall_text.py`: panels A, B, C, nine sections each, EN and FR.
  - Panel A is from the 13 Oct record file. Panels B and C were read today from the phone originals IMG_7987 and IMG_7984 (11 Sep).
  - Section bodies match the character counts the record took on 12 Sep in 26 of 36 cases exactly; the rest differ by 1 to 11 characters.
- **Disclosure.** I had read the wall text before writing this. I had not computed any pick. One thing I already knew: panel C EN has more than 227 words, panel C FR has fewer than 275.

## Readings (fixed now)
Unit = word. A word is a whitespace token (the R-0078 rule); a second pass splits on hyphens too.
1. **Group → panel.** Group 1 picks its word in panel A, group 2 in panel B, group 3 in panel C.
2. **Whole wall, each group from the start.**
3. **Whole wall, running total** (810, then 810+419, then +227).
Each of these is run on bodies only, titles + bodies, and years + titles + bodies; counting from the start and from the end; EN key on EN text and FR key on FR text. Crossed (EN key on FR text, FR on EN) is run as a side look only. A group larger than the text gives no pick (no wrap).
4. **Digit → section.** The three digits of group i name sections of panel i (EN: A 8,1,0; B 4,1,9; C 2,2,7). Reported as a list only. The FR key has four digits in group 1 and zeros have no section, so this reading cannot pass the bilingual gate and gets no score.
5. **Letters.** Same as 1–3 with letters instead of words. Three letters cannot name anything, so listed only.

## Scores (readings 1–3, per language)
- **S1 repeat.** Two or more of the three picks are the same content word (the Lamaque pattern).
- **S2 same place.** EN pick and FR pick for the same group fall in the same section (0–3 groups agree), for the matching reading.
- **S3 names.** Number of picks that are a year/number or one of: sudbury, ontario, ontarien, ottawa, london, londres, england, angleterre, india, inde, canada, dynamic, earth, terre, dynamique. The wall's own subject words (nickel, coin, cent, pièce, mint, queen, king …) do not count.

## Null and controls
- **Null.** The picks are no better than those of random keys of the same shape. 20,000 random keys (three groups, each 100–999; FR group 1 1000–1999), seed 20261219, same readings, same scores. p = share of random keys scoring at least as high, best reading taken on both sides.
- **Text control.** Same keys on a length-matched cut of unrelated bilingual text (the Rainbow Routes guide, `raw3/guide_EN.txt` and `guide_FR.txt` from D105).
- **Planted control.** Put "lamaque" at the three picked positions of reading 1 and check S1 fires.
- **Bar.** p < 0.001 in EN and FR both, and the picks name something a person could walk to. Anything less is closed at chance.
