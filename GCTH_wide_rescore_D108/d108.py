#!/usr/bin/env python3
"""D108: wide rescoring of Sudbury-number reads. See the PREREG file. Usage: python3 d108.py [n_null] [n_procs]"""
import os, re, sys, json, random, unicodedata, copy
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
from wall_text import A_EN, A_FR, B_EN, B_FR, C_EN, C_FR
from wall_extras import C_BUB_EN, C_BUB_FR, B_BOX, C_BOX
EN = [6, 2, 76, 37, 3, 25, 69, 4, 20]; FR = [3, 2, 58, 16, 7, 14, 24, 25, 3]
def derive(en, fr): return [('EN', en), ('FR', fr), ('SUM', [a + b for a, b in zip(en, fr)]), ('DIFF', [abs(a - b) for a, b in zip(en, fr)])]
def fold(t):
    t = unicodedata.normalize('NFKD', t.lower().replace('œ', 'oe').replace('æ', 'ae'))
    return ''.join(c for c in t if not unicodedata.combining(c))
def code(c): return ord(c) - 97 if 'a' <= c <= 'z' else (26 + ord(c) - 48 if '0' <= c <= '9' else 36)
def alnum(s): return [code(c) for c in fold(s) if ('a' <= c <= 'z') or ('0' <= c <= '9')]
def lets(s): return [code(c) for c in fold(s) if 'a' <= c <= 'z']
def inits(s):
    out = []
    for t in s.split():
        m = re.search(r'[a-z0-9]', fold(t))
        if m: out.append(code(m.group(0)))
    return out
P = 37 ** np.arange(9, dtype=np.int64)
def enc(w): return int(sum(code(c) * 37 ** i for i, c in enumerate(w)))
def dec(row): return ''.join(chr(97 + v) if v < 26 else (chr(48 + v - 26) if v < 36 else '#') for v in row)
CATS = ['place_ontario', 'place_canada_towns', 'indigenous_place', 'surname', 'given', 'project_people', 'indigenous_word', 'mineral', 'formula', 'dict_en', 'dict_fr']
SPECIAL = sum(1 << i for i in range(8)); ANYB = SPECIAL | (1 << 9) | (1 << 10); FORM = 1 << 8
U = {}; WORDS = {}
_tmp = {}
for ci, c in enumerate(CATS):
    for w in open(os.path.join(HERE, 'lists', c + '.txt')).read().split():
        _tmp.setdefault(len(w), {}).setdefault(enc(w), [0, w]); _tmp[len(w)][enc(w)][0] |= 1 << ci
for n, d in _tmp.items():
    ks = np.array(sorted(d), dtype=np.int64); U[n] = (ks, np.array([d[k][0] for k in ks], dtype=np.int64)); WORDS[n] = {k: v[1] for k, v in d.items()}
LABELS = 'alt elev el km mi hwy rte mr lot con mile lat lon deg pg page no lvl level shaft post box sec twp'.split()
LAB = {}
for w in LABELS: LAB.setdefault(len(w), []).append(enc(w))
LAB = {k: np.array(sorted(v), dtype=np.int64) for k, v in LAB.items()}
def lookup(codes, n):
    ks, ms = U[n]; i = np.searchsorted(ks, codes); i[i == len(ks)] = 0
    return np.where(ks[i] == codes, ms[i], 0)
SCORES = ['W ' + c for c in CATS] + ['L ' + c for c in CATS[:8]] + ['T any two lists', 'T both special', 'C formula', 'C label+number']
def score(V, want_detail=False):
    """V: N x m codes. Returns N x len(SCORES) bool (and detail masks)."""
    N, m = V.shape; out = np.zeros((N, len(SCORES)), bool); win = {}
    def W(s, n):
        if (s, n) not in win: win[(s, n)] = lookup(V[:, s:s + n] @ P[:n], n) if n in U else np.zeros(N, np.int64)
        return win[(s, n)]
    whole = W(0, m)
    for ci in range(11): out[:, ci] = (whole >> ci) & 1
    longhit = np.zeros(N, np.int64); long7 = np.zeros(N, np.int64)
    for n in range(6, m):
        for s in range(0, m - n + 1):
            longhit |= W(s, n)
            if n >= 7: long7 |= W(s, n)
    for ci in range(8): out[:, 11 + ci] = (longhit >> ci) & 1
    tany = np.zeros(N, bool); tsp = np.zeros(N, bool)
    for a in range(4, m - 3):
        p, q = W(0, a), W(a, m - a)
        tany |= ((p & ANYB) > 0) & ((q & ANYB) > 0); tsp |= ((p & SPECIAL) > 0) & ((q & SPECIAL) > 0)
    out[:, 19] = tany; out[:, 20] = tsp
    f = (whole & FORM) > 0
    for n in range(4, m):
        for s in range(0, m - n + 1): f |= (W(s, n) & FORM) > 0
    out[:, 21] = f
    dig = (V >= 26) & (V < 36); lab = np.zeros(N, bool)
    if dig.any():
        for k, arr in LAB.items():
            for s in range(0, m - k):
                d = dig[:, s + k]
                if d.any(): lab |= d & np.isin(V[:, s:s + k] @ P[:k], arr)
    out[:, 22] = lab
    return (out, long7, win) if want_detail else out
# ---------------------------------------------------------------- texts
class Text:
    def __init__(self, name, group, sections, nine):
        self.name, self.group, self.nine = name, group, nine
        self.sec = {'L': [np.array(lets(s), np.int64) for s in sections], 'A': [np.array(alnum(s), np.int64) for s in sections], 'I': [np.array(inits(s), np.int64) for s in sections]}
        self.ring = {k: (np.concatenate(v) if len(v) else np.zeros(0, np.int64)) for k, v in self.sec.items()}
        self.items = None
def wall_texts(Aen, Afr, Ben, Bfr, Cen, Cfr, cbe, cbf, bbox, cbox, gE, gF):
    T = []
    for pn, PE, PF in (('A', Aen, Afr), ('B', Ben, Bfr), ('C', Cen, Cfr)):
        for lang, Pn in (('EN', PE), ('FR', PF)):
            T.append(Text(f'wall {pn} {lang} bodies', 0, [b for _, _, b in Pn], True))
            T.append(Text(f'wall {pn} {lang} titles+bodies', 0, [t + ' ' + b for _, t, b in Pn], True))
    for pn, PE, PF, BOX in (('B', Ben, Bfr, bbox), ('C', Cen, Cfr, cbox)):
        T.append(Text(f'wall {pn} EN bodies+boxes', 0, [b for _, _, b in PE] + [x[1] for x in BOX], False))
        T.append(Text(f'wall {pn} FR bodies+boxes', 0, [b for _, _, b in PF] + [x[2] for x in BOX], False))
    T.append(Text('wall C EN bubbles', 0, cbe, True)); T.append(Text('wall C FR bubbles', 0, cbf, True))
    for lang, G in (('EN', gE), ('FR', gF)):
        T.append(Text(f'ground {lang} bodies', 1, [G[0][0]] + [c[2] for c in G[1:]], True))
        T.append(Text(f'ground {lang} full cards', 1, [G[0][0]] + [' '.join(c) for c in G[1:]], True))
    return T
def read_ground():
    blocks = open(os.path.join(HERE, 'texts', 'from_the_ground_case.txt'), encoding='utf8').read().strip().split('\n\n')
    out = []
    for b in blocks:
        ls = [l for l in b.split('\n') if l.strip()]
        out.append([[ls[0]]] + [[x.strip() for x in l.split(' | ')] for l in ls[1:]])
    return out
gE, gF = read_ground()
assert len(gE) == 9 and len(gF) == 9 and all(len(c) == 3 for c in gE[1:] + gF[1:])
TEXTS = wall_texts(A_EN, A_FR, B_EN, B_FR, C_EN, C_FR, C_BUB_EN, C_BUB_FR, B_BOX, C_BOX, gE, gF)
for lang in ('EN', 'FR'):
    t = open(os.path.join(HERE, 'texts', f'article_{lang}.txt'), encoding='utf8').read()
    TEXTS.append(Text(f'article {lang}', 2, [t], False))
NL = json.load(open(os.path.join(HERE, 'name_lists.json')))
for k, v in NL.items():
    tx = Text('names ' + k, 3, [x for x in v], False)
    tx.ring['I'] = np.array([code(x[0]) for x in v if x], np.int64); tx.items = [np.array(alnum(x), np.int64) for x in v]
    TEXTS.append(tx)
GROUPS = ['coin wall', 'From the Ground case', 'article', 'trail-name lists']
# ---------------------------------------------------------------- reads
def reads(T, keys, meta=None):
    """Yield per m (8 or 9): list of V blocks, group ids. meta (list) collects descriptors for the real run."""
    blocks = {8: [], 9: []}; groups = {8: [], 9: []}
    def add(V, g, desc):
        m = V.shape[1]
        if m not in blocks or V.shape[0] == 0: return
        blocks[m].append(V); groups[m].append(np.full(V.shape[0], g, np.int8))
        if meta is not None: meta[m].append((desc, V.shape[0]))
    for tx in T:
        for kn, key in keys:
            live = [(i, k) for i, k in enumerate(key) if k > 0]; kk = [k for _, k in live]; m = len(kk)
            if tx.nine:
                for st in ('L', 'A', 'I'):
                    secs = tx.sec[st]
                    for end in (0, 1):
                        for wrap in (0, 1):
                            row = []
                            for i, k in live:
                                a = secs[i]; n = len(a)
                                if n == 0 or (k > n and not wrap): row = None; break
                                pos = (k - 1) % n; row.append(int(a[n - 1 - pos] if end else a[pos]))
                            if row: add(np.array([row], np.int64), tx.group, (tx.name, kn, 'one per section', st, 'from end' if end else 'from start', 'wrap' if wrap else 'no wrap'))
            for st in ('L', 'A', 'I'):
                ring = tx.ring[st]; n = len(ring)
                if n < 9: continue
                for tdir in (0, 1):
                    R = ring[::-1] if tdir else ring; parts = []
                    for kdir in (0, 1):
                        k2 = kk[::-1] if kdir else kk
                        for mode in (0, 1):
                            off = (np.cumsum(k2) if mode else np.array(k2)) - 1
                            parts.append(R[(np.arange(n)[:, None] + off[None, :]) % n])
                    add(np.concatenate(parts), tx.group, (tx.name, kn, 'sweep', st, 'text backwards' if tdir else 'text forwards', n))
        if tx.items is not None:
            its = tx.items; ni = len(its)
            for an, ak in keys:
                for bn, bk in keys:
                    row = []
                    for a, b in zip(ak, bk):
                        if a == 0 or b == 0: continue
                        it = its[(a - 1) % ni]
                        if len(it) == 0: row = None; break
                        row.append(int(it[(b - 1) % len(it)]))
                    if row and len(row) in (8, 9): add(np.array([row], np.int64), tx.group, (tx.name, an + ' picks item, ' + bn + ' picks letter', 'pair', 'A', '', ''))
    return blocks, groups
def counts_for(T, keys):
    """Counts split by read length: index 0 = 8-long reads (a key with one zero group), 1 = 9-long."""
    blocks, groups = reads(T, keys); C = np.zeros((2, 4, len(SCORES)), np.int64); n = 0
    for mi, m in enumerate((8, 9)):
        if not blocks[m]: continue
        V = np.concatenate(blocks[m]); g = np.concatenate(groups[m]); S = score(V); n += len(V)
        for gi in range(4): C[mi, gi] += S[g == gi].sum(0)
    return C, n
def null_worker(ks): return counts_for(TEXTS, derive(*ks))[0]
if __name__ == '__main__':
    NN = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; NP = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    out = []; say = out.append
    # real run with detail
    meta = {8: [], 9: []}; blocks, groups = reads(TEXTS, derive(EN, FR), meta)
    REAL = np.zeros((2, 4, len(SCORES)), np.int64); nreads = 0; hits = []
    for mi, m in enumerate((8, 9)):
        V = np.concatenate(blocks[m]); g = np.concatenate(groups[m]); S, long7, win = score(V, True); nreads += len(V)
        for gi in range(4): REAL[mi, gi] += S[g == gi].sum(0)
        starts = np.cumsum([0] + [c for _, c in meta[m]])
        interesting = S[:, :9].any(1) | S[:, 9] | S[:, 10] | S[:, 21] | S[:, 22] | ((long7 & SPECIAL) > 0)
        for r in np.nonzero(interesting)[0]:
            b = int(np.searchsorted(starts, r, side='right') - 1); desc, cnt = meta[m][b]; loc = r - starts[b]
            where = ''
            if desc[2] == 'sweep':
                n = desc[5]; combo = loc // n; where = '%s, %s, start %d' % ('key backwards' if combo >= 2 else 'key forwards', 'running' if combo % 2 else 'plain', loc % n)
            tags = [SCORES[i] for i in np.nonzero(S[r])[0] if not SCORES[i].startswith('T')]
            found = set()
            for (s0, n0), msk in win.items():
                if msk[r] and (n0 >= 7 or n0 == m or (msk[r] & FORM)): found.add(WORDS[n0][int(V[r, s0:s0 + n0] @ P[:n0])])
            hits.append((GROUPS[g[r]], desc[0], desc[1], desc[2], desc[3], str(desc[4]), where, dec(V[r]), ' / '.join(tags), ' '.join(sorted(found))))
    say('REAL KEYS: %d reads over %d texts' % (nreads, len(TEXTS)))
    # null
    rng = random.Random(20261220); pool = EN + FR
    KS = [([rng.choice(pool) for _ in range(9)], [rng.choice(pool) for _ in range(9)]) for _ in range(NN)]
    with Pool(NP) as p: NULL = np.array(p.map(null_worker, KS, chunksize=5))
    one0 = np.array([sum(x == y for x, y in zip(*ks)) == 1 for ks in KS])
    say('NULL: %d random key sets, seed 20261220. 9-long reads are compared with all of them; 8-long reads (the DIFF key, which has one zero group) only with the %d sets that also have exactly one zero group.' % (NN, one0.sum()))
    for mi, lab, sel in ((1, '9-LONG READS', np.ones(NN, bool)), (0, '8-LONG READS', one0)):
        say('\n%s\n%-28s %-22s %8s %10s %8s %8s' % (lab, 'score', 'texts', 'real', 'null mean', 'null max', 'p'))
        for si, sn in enumerate(SCORES):
            for gi, gn in list(enumerate(GROUPS)) + [(-1, 'ALL')]:
                r = REAL[mi, :, si].sum() if gi < 0 else REAL[mi, gi, si]; nl = (NULL[sel][:, mi, :, si].sum(1) if gi < 0 else NULL[sel][:, mi, gi, si])
                say('%-28s %-22s %8d %10.2f %8d %8.4f' % (sn, gn, r, nl.mean(), nl.max(), (nl >= r).mean()))
    # text control (wall + case on guide text)
    g = {L: open(os.path.join(HERE, '..', 'GCTH_laurentian_trails_D103', 'raw3', f'guide_{L}.txt'), encoding='utf8').read().split()[400:] for L in ('EN', 'FR')}
    pos = {'EN': 0, 'FR': 0}
    def cut(s, L):
        n = len(s.split()); r = ' '.join(g[L][pos[L]:pos[L] + n]); pos[L] += n; return r
    def cutP(Pn, L): return [(y, cut(t, L), cut(b, L)) for y, t, b in Pn]
    cg = lambda G, L: [[cut(G[0][0], L)]] + [[cut(x, L) for x in c] for c in G[1:]]
    CT = wall_texts(cutP(A_EN, 'EN'), cutP(A_FR, 'FR'), cutP(B_EN, 'EN'), cutP(B_FR, 'FR'), cutP(C_EN, 'EN'), cutP(C_FR, 'FR'), [cut(s, 'EN') for s in C_BUB_EN], [cut(s, 'FR') for s in C_BUB_FR],
                    [(y, cut(e, 'EN'), cut(f, 'FR')) for y, e, f in B_BOX], [(y, cut(e, 'EN'), cut(f, 'FR')) for y, e, f in C_BOX], cg(gE, 'EN'), cg(gF, 'FR'))
    CC, cn = counts_for(CT, derive(EN, FR))
    say('\nTEXT CONTROL (trail guide cut to the same lengths; wall + case only): %d reads' % cn)
    say('%-28s %10s %10s' % ('score', 'real wall+case', 'control'))
    for si, sn in enumerate(SCORES): say('%-28s %10d %10d' % (sn, REAL[:, :2, si].sum(), CC[:, :2, si].sum()))
    # planted controls: one-per-section word-initial read, EN key, panel B EN bodies
    say('\nPLANTED CONTROLS (initials of the picked words in panel B EN bodies spell the target)')
    for target, want in (('nipissing', 'W place_ontario'), ('cronstedt', 'W project_people'), ('xmiigwech', 'L indigenous_place'), ('cufes2xyz', 'C formula'), ('lakekelly', 'T any two lists'), ('xalt42xyz', 'C label+number')):
        row = [code(c) for c in target]; S = score(np.array([row], np.int64))[0]
        # and through the text: plant words, re-read
        Pn = []
        for i, (y, t, b) in enumerate(B_EN):
            w = b.split(); real = [j for j, x in enumerate(w) if re.search(r'[a-z0-9]', fold(x))]
            w[real[(EN[i] - 1) % len(real)]] = target[i] + 'zz'; Pn.append((y, t, ' '.join(w)))
        tx = Text('planted', 0, [b for _, _, b in Pn], True)
        got = ''.join(dec([tx.sec['I'][i][(EN[i] - 1) % len(tx.sec['I'][i])]]) for i in range(9))
        say('  %-10s read back as %-10s  %-22s fired: %s' % (target, got, want, bool(S[SCORES.index(want)]) and got == target))
    say('\nHITS, real keys: every whole-read match, every code match, every special-list name of 7+ characters inside a read (%d rows)' % len(hits))
    open(os.path.join(HERE, 'out_report.txt'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
    import csv
    with open(os.path.join(HERE, 'out_hits.csv'), 'w', newline='', encoding='utf8') as fh:
        w = csv.writer(fh); w.writerow(['texts', 'text', 'key', 'read type', 'stream', 'direction', 'where', 'read', 'scores', 'matched']); w.writerows(sorted(hits))
    np.save(os.path.join(HERE, 'out_null_counts.npy'), NULL)
    print('\n'.join(out))
