# D140 plan, written before any real read: Sudbury leaf numbers on the September wide-sweep harvest texts, scored for names and codes

Date: 20 Dec 2026 (written before the run). Max's ask, 20 Dec: "I'm not looking for only dictionary words. This could even be a code... Check town names, people names, indigenous names, indigenous words, anything else you can think of. Retest everything from the project that had not been tested that way."

## Why this one

The record itself names the gap (GCTH_sudbury_bilingual_placename_rescreen_RESULT_CLOSED_10Oct2026.md, section 4): the 25 Sep wide sweeps' web, book and city-site texts "kept only dictionary-ranked top lists" and were never screened for names. Re-screening was left as Max's call. She has now made it.

## What is read

- Texts: every item in `~/GCTH/gcth_combined/gcth_wide_*.json` (web pages, plaques, museum pages, city pages EN and FR, Wikipedia, Internet Archive items, books joined page to page). Items under 200 characters and exact duplicates are dropped. Each item is its own ring.
- Keys: EN, FR, added, subtracted (the subtracted string has one zero group, so its reads are 8 long).
- Reads: from every starting point in every item; the nine groups as plain steps from the start and as a running total; key forwards and backwards; text forwards and backwards; three streams (letters only, letters and digits, first character of each word). Wrap at the end of the item.

## What counts (fixed now)

- W: the whole read is a town or place, a surname, a given name, a project person, an Indigenous place name, an Ojibwe / Mohawk / Potawatomi word, a mineral, or a chemical formula. Lists are the D139 lists, unchanged.
- L8: a 9-long read holds one of those names 8 characters long.
- C: the read holds a chemical formula that has a digit in it (CuFeS2, Fe7S8...), or a label followed by a number (alt, elev, el, km, mi, hwy, rte, mr, lot, con, mile, lat, lon, deg, pg, page, no, lvl, level, shaft, post, box, sec, twp); counted for one digit and for two digits.
- Not scored here: dictionary words and two-word splits (the September sweeps scored dictionary words; splits are too common at this size to mean anything), names of 6 or 7 characters inside a read (the 10 Oct test showed those happen by chance constantly), and formulas with no digit.

## Null and bar

- Null: 100 random key sets of the same shape (EN and FR groups drawn from the 18 real values, exactly one position where EN equals FR so the subtracted key is also 8 long), seed 20261221. Same reads, same scores.
- With 100 sets a count can only show p down to about 0.01. So the counts answer one question: are the totals at chance? A single read counts as a lead only if it is a whole-read name or code that names something walkable or decodable, and it is then checked on its own against the null for that list (how many random key sets produce any whole read from that list in a text of that kind).
- Reported in full: every whole-read hit and every formula hit under the real keys. Label+number hits are counted, and those with two digits are listed.
- Planted checks before the run: wanapitei, nipissing, creighton, CuFeS2, alt42, an 8-letter town inside a read; and a near miss that must not fire.

## Not covered

- The Inco Triangle issues and the Sudbury Star sweep (not in this folder; the Triangle was name-screened on 25 Sep with 42 names).
- The 175 held EN/FR pairs (name-screened on 10 Oct with 116 place names; people names, Indigenous words and codes not yet).
- Any further cipher step with no recognisable form.
