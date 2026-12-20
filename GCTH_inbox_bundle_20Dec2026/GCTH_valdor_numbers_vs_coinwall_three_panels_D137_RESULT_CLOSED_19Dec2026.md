# GCTH — Val-d'Or numbers on the Dynamic Earth coin wall (three panels × nine sections) · D137 · RESULT · CLOSED at chance · 19 Dec 2026

**Asked (Max):** can the Val-d'Or numbers help with the nine sections that come in three?
**Answer:** no. The numbers are too big for the wall, and where they do land they land on nothing. Labels provisional; needs a second-chat check.
Plan written first: `GCTH_valdor_numbers_vs_coinwall_three_panels_D137_PREREG_19Dec2026.md` (commit d6908d8). Run: `d137.py`. Full output: `out_report.txt`.

## New in the record: the whole wall as text
- Panels B and C are now held in full, EN and FR, in `wall_text.py`. Panel A was already held (13 Oct).
- Source: the four phone originals from 11 Sep, 2:07 pm, found on Booty Bay in `GCTH Hunt Photos from phone`: IMG_7984 (panel C), IMG_7985 and IMG_7986 (panel A), IMG_7987 (panel B).
- Read by machine in zoomed tiles, then put in order by hand.
- Check against the 12 Sep counts: 26 of 36 section bodies match the old character count exactly. The other ten differ by 1 to 11 characters (largest: B section 1 EN, 132 against 143; C section 4 EN, 121 against 129).
- Words rebuilt at the cut right edge of panel B section 9: EN "designs", "the", "rock"; FR "l'honneur", "a créé", "valeurs", "biset", "roux".
- Panel C section 9 title reads "Mint / La Monnaie"; it may be longer in EN.
- Also read, not part of the nine sections: the metal boxes (1946–1951, 1952–1954, 1955–1981, 1982–1998, 1999–2014) and the "Look for" bubbles.
- Panel B also shows a tenth coin strip at top right, "1979–1989 • A Shr… / … rétrécit". Its body text is outside the frame. Still not held.

## Result
| Score | What it asks | Wall | Random keys at least as high | Text control |
|---|---|---|---|---|
| S1 repeat | two picks the same word | 0 (EN), 0 (FR) | all | 0, 0 |
| S2 same place | EN and FR picks in the same section | 1 of 3 at best | 21% | 1 of 3 |
| S3 names | picks that are a year or a listed place | 1 (EN), 1 (FR) | 89% (EN), 75% (FR) | 1, 1 |

- **Size.** One panel holds 232 to 272 EN words and 255 to 322 FR words (bodies; a bare dash or quote mark is not a word). So group → panel gives a pick only for the last group in EN (227 → "pieces", panel C section 9) and for no group in FR. 810, 419, 1045, 420 and 275 are all larger than their panel. With titles counted, FR 275 just fits panel C (282 words) and picks "ont".
- **Whole wall.** The EN bodies total 769 words, so 810 falls off the end; it fits only when titles are counted (852). The FR wall is 898 words in bodies and 995 with titles, so FR 1045 never lands anywhere, in any reading.
- **Picks, in order of the readings:** pieces; how; wreathed, coins; 1751, how; number; copper; appear, it; refinery, copper; of, the, same; than, is, third; known, sculptor, in; Canada, New, Elizabeth; by, sculptor, 1937; from, of, Canadian; reverse, Swedish, was; in, her, portrayed. FR: scientifique, à; effigie, valeurs; Cronstedt, Destiné; fait, les; reprend, élevée; avait, toujours; motif, cuivre; éliminée, canadiennes; 2014; nouveau; dessus.
- **Digit → section** (list only, cannot pass the bilingual gate): EN A 1943 and 1858–1869; B 1951–1952, 1946–1947, 1967; C 1990–2003 twice, 2003–2006. FR differs in every panel.
- **Letters:** EN e r d / e i e; FR s v e / s l e. Nothing.
- **Controls.** Planted control 1 could not fire, because 810 and 419 do not fit one panel. I added planted control 2 on the whole-wall reading after the first run. Its first version missed (it counted bare punctuation as words, the reader does not); once it used the reader's rule it fired (Lamaque ×3, S1 = 1). The text control scores the same as the wall.

## Not covered
- Panel B's 1979–1989 section body.
- The "Look for" bubbles and metal boxes as key targets.

**Do not re-run:** Val-d'Or trailers as word or letter index on the coin wall, per panel or whole wall.
