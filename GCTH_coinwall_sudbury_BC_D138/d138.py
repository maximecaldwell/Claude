import re, random, unicodedata, sys
import numpy as np
from wordfreq import top_n_list
from wall_text import B_EN, B_FR, C_EN, C_FR
from wall_extras import C_BUB_EN, C_BUB_FR, B_BOX, C_BOX
EN = [6, 2, 76, 37, 3, 25, 69, 4, 20]; FR = [3, 2, 58, 16, 7, 14, 24, 25, 3]
def derive(en, fr): return {"EN": en, "FR": fr, "SUM": [a + b for a, b in zip(en, fr)], "DIFF": [abs(a - b) for a, b in zip(en, fr)]}
def fold(t):
    t = unicodedata.normalize("NFKD", t.lower().replace("œ", "oe").replace("æ", "ae"))
    return "".join(c for c in t if not unicodedata.combining(c))
def letters(s): return [ord(c) - 97 for c in fold(s) if "a" <= c <= "z"]
def words(s): return [t for t in s.split() if re.search(r"[a-z0-9]", fold(t))]
def initial(tok):
    m = re.search(r"[a-z0-9]", fold(tok)); c = m.group(0)
    return ord(c) - 97 if c.isalpha() else 26
P27 = 27 ** np.arange(9, dtype=np.int64)
def enc(w): return int(sum(v * 27 ** i for i, v in enumerate(letters(w))))
DICT = {}
for m in (8, 9):
    ws = set()
    for L in ("en", "fr"):
        ws |= {fold(w) for w in top_n_list(L, 100000) if len(fold(w)) == m and fold(w).isalpha() and fold(w).isascii()}
    DICT[m] = (np.array(sorted(enc(w) for w in ws), dtype=np.int64), {enc(w): w for w in ws})
def dec(code, m):
    return DICT[m][1].get(int(code), "?")
class Text:
    def __init__(self, name, lang, sections, nine):
        self.name, self.lang, self.nine = name, lang, nine
        self.secL = [np.array(letters(s), dtype=np.int64) for s in sections]
        self.secW = [words(s) for s in sections]
        self.secI = [np.array([initial(t) for t in w], dtype=np.int64) for w in self.secW]
        self.ringL = np.concatenate(self.secL); self.ringI = np.concatenate(self.secI)
def texts_from(BEN, BFR, CEN, CFR, CBE, CBF, BBOX, CBOX):
    T = []
    for pn, PE, PF, BOX in (("B", BEN, BFR, BBOX), ("C", CEN, CFR, CBOX)):
        for lang, P, bi in (("EN", PE, 1), ("FR", PF, 2)):
            T.append(Text(f"{pn} {lang} bodies", lang, [b for _, _, b in P], True))
            T.append(Text(f"{pn} {lang} titles+bodies", lang, [t + " " + b for _, t, b in P], True))
            T.append(Text(f"{pn} {lang} bodies+boxes", lang, [b for _, _, b in P] + [x[bi] for x in BOX], False))
    T.append(Text("C EN bubbles", "EN", CBE, True)); T.append(Text("C FR bubbles", "FR", CBF, True))
    return T
def keys_for(lang, ks):
    other = "FR" if lang == "EN" else "EN"
    return [("own", ks[lang]), ("crossed", ks[other]), ("SUM", ks["SUM"]), ("DIFF", ks["DIFF"])]
def run(T, ks, collect=None):
    H = 0; nreads = 0
    for tx in T:
        for kn, key in keys_for(tx.lang, ks):
            live = [(i, k) for i, k in enumerate(key) if k > 0]; m = len(live)
            if m not in DICT: continue
            D = DICT[m][0]
            if tx.nine:
                for unit, secs in (("letters", tx.secL), ("initials", tx.secI)):
                    for end in (0, 1):
                        for wrap in (0, 1):
                            code = 0; ok = True; picks = []
                            for j, (i, k) in enumerate(live):
                                a = secs[i]; n = len(a)
                                if n == 0 or (k > n and not wrap): ok = False; picks.append(None); continue
                                pos = (k - 1) % n; pos = n - 1 - pos if end else pos
                                v = int(a[pos]); picks.append((i, pos))
                                if v == 26: ok = False
                                code += v * 27 ** j
                            nreads += 1
                            hit = ok and np.isin(code, D)
                            if hit: H += 1
                            if collect is not None:
                                s = "".join("·" if p is None else ("#" if secs[p[0]][p[1]] == 26 else chr(97 + int(secs[p[0]][p[1]]))) for p in picks)
                                wl = [("—" if p is None else tx.secW[p[0]][p[1]]) for p in picks] if unit == "initials" else None
                                collect["one"].append((tx.name, kn, unit, "end" if end else "start", "wrap" if wrap else "no wrap", s, wl, bool(hit)))
            for unit, ring in (("letters", tx.ringL), ("initials", tx.ringI)):
                n = len(ring)
                for tdir in (0, 1):
                    R = ring[::-1] if tdir else ring
                    for kdir in (0, 1):
                        kk = [k for _, k in live]; kk = kk[::-1] if kdir else kk
                        for mode in (0, 1):
                            off = (np.cumsum(kk) if mode else np.array(kk)) - 1
                            idx = (np.arange(n)[:, None] + off[None, :]) % n
                            V = R[idx]; codes = V @ P27[:m]; bad = (V == 26).any(axis=1)
                            hits = np.isin(codes, D) & ~bad
                            nreads += n; h = int(hits.sum()); H += h
                            if collect is not None and h:
                                for o in np.nonzero(hits)[0]:
                                    collect["sweep"].append((tx.name, kn, unit, "text backwards" if tdir else "text forwards", "key backwards" if kdir else "key forwards", "running" if mode else "plain", int(o), dec(codes[o], m)))
    return H, nreads
REAL = derive(EN, FR)
T = texts_from(B_EN, B_FR, C_EN, C_FR, C_BUB_EN, C_BUB_FR, B_BOX, C_BOX)
col = {"one": [], "sweep": []}
H, N = run(T, REAL, col)
out = [f"WALL: reads {N}, dictionary hits H = {H}"]
out.append("sweep hits: " + ("none" if not col["sweep"] else "")); out += ["  " + " | ".join(map(str, r)) for r in col["sweep"]]
out.append("one-per-section hits: " + str([r[:6] for r in col["one"] if r[7]]))
rng = random.Random(20261219); pool = EN + FR; null = []
NN = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
for _ in range(NN):
    ks = derive([rng.choice(pool) for _ in range(9)], [rng.choice(pool) for _ in range(9)])
    null.append(run(T, ks)[0])
null = np.array(null)
out.append(f"NULL ({NN} random key sets): mean H {null.mean():.2f}, median {np.median(null):.0f}, max {null.max()}, share with H >= observed: {(null >= H).mean():.4f}")
# text control
g = {L: open(f"../GCTH_laurentian_trails_D134/raw3/guide_{L}.txt", encoding="utf8").read().split()[400:] for L in ("EN", "FR")}
pos = {"EN": 0, "FR": 0}
def cut(s, L):
    n = len(s.split()); r = " ".join(g[L][pos[L]:pos[L] + n]); pos[L] += n; return r
def cutP(P, L): return [(y, cut(t, L), cut(b, L)) for y, t, b in P]
cB_EN, cB_FR, cC_EN, cC_FR = cutP(B_EN, "EN"), cutP(B_FR, "FR"), cutP(C_EN, "EN"), cutP(C_FR, "FR")
Tc = texts_from(cB_EN, cB_FR, cC_EN, cC_FR, [cut(s, "EN") for s in C_BUB_EN], [cut(s, "FR") for s in C_BUB_FR],
                [(y, cut(e, "EN"), cut(f, "FR")) for y, e, f in B_BOX], [(y, cut(e, "EN"), cut(f, "FR")) for y, e, f in C_BOX])
colc = {"one": [], "sweep": []}; Hc, Nc = run(Tc, REAL, colc)
out.append(f"TEXT CONTROL (guide, same lengths): reads {Nc}, H = {Hc}; hits: {[r[7] for r in colc['sweep']]}")
# planted controls
def plant(P, key, word):
    Q = []
    for i, (y, t, b) in enumerate(P):
        w = b.split(); real = [j for j, x in enumerate(w) if re.search(r"[a-z0-9]", fold(x))]
        w[real[(key[i] - 1) % len(real)]] = word[i] + "xx"; Q.append((y, t, " ".join(w)))
    return Q
Tp = texts_from(plant(B_EN, EN, "mountains"), plant(B_FR, FR, "tellement"), C_EN, C_FR, C_BUB_EN, C_BUB_FR, B_BOX, C_BOX)
colp = {"one": [], "sweep": []}; run(Tp, REAL, colp)
got = [(r[0], r[5], r[7]) for r in colp["one"] if r[0] in ("B EN bodies", "B FR bodies") and r[1] == "own" and r[2] == "initials" and r[3] == "start" and r[4] == "wrap"]
out.append(f"PLANTED CONTROLS: {got}")
out.append("\nONE-PER-SECTION READS (real keys). letters string; for word reads, the nine words. · = no pick, # = a number")
for r in col["one"]:
    out.append(" | ".join(r[:6]) + ((" | " + " / ".join(r[6])) if r[6] else "") + (" | HIT" if r[7] else ""))
open("out_report.txt", "w", encoding="utf8").write("\n".join(out)); print("\n".join(out[:8]))
