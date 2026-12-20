# GCTH — Sudbury numbers, wide rescoring: places, people, Indigenous names and words, minerals, codes, two-word splits · D139 · PREREG · 20 Dec 2026

**Asked (Max):** the earlier reads were only scored against dictionary words. The answer could be a town, a person, an Indigenous name or word, a code such as the chalcopyrite formula or "alt. 42", or something to decode further. Retest everything not tested that way.
**What this does.** Re-makes the reads on every text held in this repo and scores them against wider lists. Labels provisional. Needs a second check.

## Keys
EN 6 2 76 37 3 25 69 4 20 · FR 3 2 58 16 7 14 24 25 3 · SUM · DIFF (zero group gives no pick, so DIFF reads are 8 long).

## Texts (all in this folder)
1. Coin wall panels A, B, C: bodies; titles + bodies; EN and FR (`wall_text.py`).
2. Panel C bubbles; panels B and C bodies + metal boxes as running text (`wall_extras.py`).
3. "From the Ground" case: title + 8 cards (9 elements), bodies and full cards, EN and FR (`texts/from_the_ground_case.txt`, from the 13 Oct record).
4. The Sudbury article, EN and FR subscriber text, as running text (`texts/article_*.txt`, from Drive).
5. The 22 trail-name lists used by D134, D135, D136 (`name_lists.json`).
Disclosure: I have seen all these texts. I have not scored any read against any list below.

## Reads
- **One per section** (texts with nine parts): group i picks in part i, by word-initial and by letter, from either end, with and without wrap.
- **Sweeps** (every text): text as a ring, every start point, plain and running-total, key and text forwards and backwards, letters and word-initials.
- **Name lists also:** string A picks the item, string B picks the letter in it (all 16 pairings, with wrap).
- **Pairings:** EN key on EN text, FR on FR, SUM, DIFF, and crossed. Name lists get all four strings.
- **Two character streams:** letters only (as before), and letters + digits (so a read can carry a number).

## Lists (`lists/`, built by `build_lists.py`; sizes for 4 to 9 characters)
Ontario place names 23,423 · Canadian towns 8,892 · Indigenous places and First Nation names 174 · surnames 22,131 · first names 7,352 · people named in the project texts 82 · Indigenous words (Ojibwe, Mohawk, Potawatomi) 1,779 · minerals and metals 55 · mineral formulas 28 · EN dictionary 71,289 · FR dictionary 66,058.

## Scores (each counted separately, per list)
- **W whole:** the read is one entry of a list.
- **L inside:** the read contains an entry of 6+ characters from a special list (places, people, Indigenous, minerals). Dictionary words are not counted here.
- **T two parts:** the read splits into two entries of 4+ characters each, from any list. Counted two ways: any lists; both parts from special lists.
- **C code:** the letters + digits read contains a mineral formula from the list, or a short label followed by a number (alt, elev, el, km, mi, hwy, rte, mr, lot, con, mile, lat, lon, deg, pg, page, no, lvl, level, shaft, post, box, sec, twp + 1 to 4 digits).

## Null, controls, bar
- **Null.** 1,000 random key sets (EN and FR groups drawn with replacement from the 18 real values; SUM and DIFF derived), seed 20261220, same reads, same scores. For every score: the share of random sets that do at least as well.
- **Text control.** Same keys on length-matched cuts of the Rainbow Routes guide, for the wall and case texts.
- **Planted controls.** Plant "espanola" (place), "cronstedt" (person), "miigwech" + filler (Indigenous word inside), "cufes2" (code) and "lakeramsey"-style two-part read through the one-per-section read; each must fire its score.
- **What I expect by chance.** The wider the list, the more random reads match. W and C should be rare; L and T will fire hundreds to thousands of times for real and random keys alike. Counts only mean something against the random sets.
- **Bar.** A score with p < 0.001, in EN and FR both or on a language-neutral list, and a read that names something a person could walk to or decode. All W and C hits, and L hits of 7+ characters, are listed in full for Max to read by eye, whatever the p.
- **Cannot be tested this way:** a read that is itself a further cipher with no recognisable form. Only reads that land in one of the lists above can be caught.

## Not covered (texts not in this repo; the Mac record is unreachable until 11 Jan)
Any read made in earlier sessions on other objects (plaques, signs, the video, other chapters). Listed in the result.
