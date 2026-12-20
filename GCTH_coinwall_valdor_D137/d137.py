import re, random, unicodedata, json
from wall_text import WALL
KEYS = {"EN": [810, 419, 227], "FR": [1045, 420, 275]}
NAMES = set("sudbury ontario ontarien ottawa london londres england angleterre india inde canada dynamic earth terre dynamique".split())
STOP = set("the a an of to in is was were and for on as by it its this that with from be had been are at or le la les de du des un une et en au aux est a à par pour qui que dans sur ce cette son sa ses il elle ont été se ne l d qu".split())
def norm(t):
    t = unicodedata.normalize("NFKD", t.lower()); t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", t)
def toks(s, hy): 
    if hy: s = s.replace("-", " ")
    return [t for t in s.split() if norm(t)]
_BC = {}
def build(panels, scope, hy):
    k = (id(panels), scope, hy)
    if k in _BC: return _BC[k]
    out = []  # per panel: list of (token, section)
    for P in panels:
        L = []
        for i, (y, t, b) in enumerate(P, 1):
            s = b if scope == 0 else (t + " " + b if scope == 1 else y + " " + t + " " + b)
            L += [(w, i) for w in toks(s, hy)]
        out.append([(w, i, norm(w)) for w, i in L])
    _BC[k] = out
    return out
_AL = {}
def picks(tp, key, mapping, end):
    res = []
    if mapping == 0: seqs = [(tp[i], key[i]) for i in range(3)]
    else:
        allp = _AL.get(id(tp)) or _AL.setdefault(id(tp), [(w, (pi + 1, s), n) for pi, L in enumerate(tp) for w, s, n in L])
        ks = key if mapping == 1 else [key[0], key[0] + key[1], sum(key)]
        seqs = [(allp, k) for k in ks]
    for i, (L, k) in enumerate(seqs):
        if k < 1 or k > len(L): res.append(None); continue
        w, s, n = L[-k] if end else L[k - 1]
        res.append((w, s if mapping else (i + 1, s), n))
    return res
def s1(p):
    c = [x[2] for x in p if x]; c = [x for x in c if x not in STOP]
    return int(any(c.count(x) >= 2 for x in c))
def s3(p):
    return sum(1 for x in p if x and (x[2] in NAMES or x[2].isdigit()))
READS = [(sc, hy, mp, en) for sc in range(3) for hy in (0, 1) for mp in range(3) for en in (0, 1)]
def score(texts, keys):
    b1 = {"EN": 0, "FR": 0}; b3 = {"EN": 0, "FR": 0}; b2 = 0; rows = []
    for r in READS:
        sc, hy, mp, en = r; pk = {}
        for L in ("EN", "FR"):
            pk[L] = picks(build(texts[L], sc, hy), keys[L], mp, en)
            b1[L] = max(b1[L], s1(pk[L])); b3[L] = max(b3[L], s3(pk[L]))
        agree = sum(1 for a, b in zip(pk["EN"], pk["FR"]) if a and b and a[1] == b[1]); b2 = max(b2, agree)
        rows.append((r, pk, agree))
    return b1, b2, b3, rows
def rk(rng): return {"EN": [rng.randint(100, 999) for _ in range(3)], "FR": [rng.randint(1000, 1999), rng.randint(100, 999), rng.randint(100, 999)]}
def run(texts, label, out):
    b1, b2, b3, rows = score(texts, KEYS)
    rng = random.Random(20261219); N = 20000; ge = {k: 0 for k in ("s1EN", "s1FR", "s2", "s3EN", "s3FR")}
    for _ in range(N):
        n1, n2, n3, _r = score(texts, rk(rng))
        ge["s1EN"] += n1["EN"] >= b1["EN"]; ge["s1FR"] += n1["FR"] >= b1["FR"]; ge["s2"] += n2 >= b2
        ge["s3EN"] += n3["EN"] >= b3["EN"]; ge["s3FR"] += n3["FR"] >= b3["FR"]
    out.append(f"== {label} ==\nobserved: S1 EN {b1['EN']} FR {b1['FR']} | S2 {b2} | S3 EN {b3['EN']} FR {b3['FR']}")
    out.append("p (random keys at least as high): " + ", ".join(f"{k} {v / N:.4f}" for k, v in ge.items()))
    return rows
out = []
rows = run(WALL, "COIN WALL", out)
SC = ["bodies", "titles+bodies", "years+titles+bodies"]; MP = ["group->panel", "whole wall, each from start", "whole wall, running total"]
out.append("\nall picks (EN key on EN text | FR key on FR text); (panel, section) after each word")
for (sc, hy, mp, en), pk, ag in rows:
    f = lambda p: " / ".join("—" if x is None else f"{x[0]} {x[1]}" for x in p)
    out.append(f"{SC[sc]}; {'hyphen split' if hy else 'whitespace'}; {MP[mp]}; {'from end' if en else 'from start'}: EN {f(pk['EN'])} | FR {f(pk['FR'])} | same section {ag}")
# crossed side look
out.append("\ncrossed (side look, bodies, whitespace, from start)")
for mp in range(3):
    a = picks(build(WALL["FR"], 0, 0), KEYS["EN"], mp, 0); b = picks(build(WALL["EN"], 0, 0), KEYS["FR"], mp, 0)
    out.append(f"{MP[mp]}: EN key on FR text {[x and x[0] for x in a]} | FR key on EN text {[x and x[0] for x in b]}")
# digit -> section
out.append("\ndigit -> section (list only)")
for L in ("EN", "FR"):
    for i, g in enumerate(KEYS[L]):
        for d in str(g):
            d = int(d); P = WALL[L][i]
            out.append(f"{L} panel {'ABC'[i]} digit {d}: " + ("no section" if d == 0 else f"{P[d-1][0]} {P[d-1][1]}"))
# letters
out.append("\nletters (list only; bodies; group->panel and whole wall)")
for L in ("EN", "FR"):
    lp = ["".join(norm(b) for _, _, b in P) for P in WALL[L]]; al = "".join(lp)
    out.append(f"{L} group->panel: " + " ".join(lp[i][k-1] if k <= len(lp[i]) else "—" for i, k in enumerate(KEYS[L])) + f" | whole wall: " + " ".join(al[k-1] for k in KEYS[L]) + " | running: " + " ".join(al[k-1] for k in (KEYS[L][0], KEYS[L][0]+KEYS[L][1], sum(KEYS[L]))) + f" | from end, panel: " + " ".join(lp[i][-k] if k <= len(lp[i]) else "—" for i, k in enumerate(KEYS[L])))
# text control
D = "../GCTH_laurentian_trails_D134/raw3/"
ctl = {}
for L in ("EN", "FR"):
    g = open(D + f"guide_{L}.txt", encoding="utf8").read().split()[400:]
    pos = 0; ctl[L] = []
    for P in WALL[L]:
        Q = []
        for y, t, b in P:
            n = len(b.split()); Q.append((y, t, " ".join(g[pos:pos + n]))); pos += n
        ctl[L].append(Q)
run(ctl, "TEXT CONTROL (Rainbow Routes guide, same section lengths)", out)
# planted control
import copy
pl = copy.deepcopy(WALL)
for i, k in enumerate(KEYS["EN"]):
    P = pl["EN"][i]; n = 0
    for j, (y, t, b) in enumerate(P):
        w = b.split()
        if n < k <= n + len(w): w[k - n - 1] = "Lamaque"; P[j] = (y, t, " ".join(w))
        n += len(w)
p = picks(build(pl["EN"], 0, 0), KEYS["EN"], 0, 0)
out.append(f"\nPLANTED CONTROL: picks {[x and x[0] for x in p]} S1 = {s1(p)} (planted where the group fits; group 1 = 810 does not fit panel A)")
open("out_report.txt", "w", encoding="utf8").write("\n".join(out)); print("\n".join(out))
# planted control 2 (added after the first run: control 1 could not fire because 810 and 419 do not fit one panel)
pl2 = copy.deepcopy(WALL); flat = [(pi, j) for pi, P in enumerate(pl2["EN"]) for j in range(9)]
n = 0; tgt = sorted(KEYS["EN"])
for pi, j in flat:
    y, t, b = pl2["EN"][pi][j]; w = (t + " " + b).split()
    real = [i for i, x in enumerate(w) if norm(x)]  # same token rule as the reader (bare punctuation is not a word)
    for k in tgt:
        if n < k <= n + len(real): w[real[k - n - 1]] = "Lamaque"
    nt = len(t.split()); pl2["EN"][pi][j] = (y, " ".join(w[:nt]), " ".join(w[nt:])); n += len(real)
p = picks(build(pl2["EN"], 1, 0), KEYS["EN"], 1, 0)
line = f"PLANTED CONTROL 2 (whole wall, titles+bodies): picks {[x and x[0] for x in p]} S1 = {s1(p)}"
open("out_report.txt", "a", encoding="utf8").write("\n" + line); print(line)
