#!/usr/bin/env python3
"""D140: Sudbury leaf reads on the wide-sweep harvest texts, scored for names and codes. See the PREREG.
Usage: python3 d140.py LISTS_DIR CORPUS_DIR OUT_DIR selftest
       python3 d140.py LISTS_DIR CORPUS_DIR OUT_DIR run N_NULL N_PROCS      (resumable; one file per key set)
       python3 d140.py LISTS_DIR CORPUS_DIR OUT_DIR report"""
import os, re, sys, json, glob, random, unicodedata
import numpy as np
EN = [6, 2, 76, 37, 3, 25, 69, 4, 20]; FR = [3, 2, 58, 16, 7, 14, 24, 25, 3]
def derive(en, fr): return [('EN', en), ('FR', fr), ('SUM', [a + b for a, b in zip(en, fr)]), ('DIFF', [abs(a - b) for a, b in zip(en, fr)])]
def fold(t):
    t = unicodedata.normalize('NFKD', t.lower().replace('œ', 'oe').replace('æ', 'ae'))
    return ''.join(c for c in t if not unicodedata.combining(c))
def code(c): return ord(c) - 97 if 'a' <= c <= 'z' else (26 + ord(c) - 48 if '0' <= c <= '9' else 36)
P = 37 ** np.arange(9, dtype=np.int64)
def enc(w): return int(sum(code(c) * 37 ** i for i, c in enumerate(w)))
def dec(row): return ''.join(chr(97 + v) if v < 26 else (chr(48 + v - 26) if v < 36 else '#') for v in row)
CATS = ['place_ontario', 'place_canada_towns', 'indigenous_place', 'surname', 'given', 'project_people', 'indigenous_word', 'mineral', 'formula']
LABELS = 'alt elev el km mi hwy rte mr lot con mile lat lon deg pg page no lvl level shaft post box sec twp'.split()
SCORES = ['W ' + c for c in CATS] + ['L8 ' + c for c in CATS[:8]] + ['C formula with digit', 'C label+number', 'C label+2 digits']
U = {}; WORDS = {}; FORMS = {}; LAB = {}
def load_lists(d):
    tmp = {}
    for ci, c in enumerate(CATS):
        for w in open(os.path.join(d, c + '.txt')).read().split():
            e = tmp.setdefault(len(w), {}).setdefault(enc(w), [0, w]); e[0] |= 1 << ci
            if c == 'formula' and re.search(r'\d', w): FORMS.setdefault(len(w), set()).add(enc(w))
    for n, dd in tmp.items():
        ks = np.array(sorted(dd), dtype=np.int64); U[n] = (ks, np.array([dd[k][0] for k in ks], dtype=np.int64)); WORDS[n] = {k: v[1] for k, v in dd.items()}
    for n in FORMS: FORMS[n] = np.array(sorted(FORMS[n]), dtype=np.int64)
    for w in LABELS: LAB.setdefault(len(w), []).append(enc(w))
    for n in LAB: LAB[n] = np.array(sorted(LAB[n]), dtype=np.int64)
def lookup(codes, n):
    ks, ms = U[n]; i = np.searchsorted(ks, codes); i[i == len(ks)] = 0
    return np.where(ks[i] == codes, ms[i], 0)
def score(V, digits_possible):
    N, m = V.shape; out = np.zeros((N, len(SCORES)), bool)
    whole = lookup(V @ P[:m], m) if m in U else np.zeros(N, np.int64)
    for ci in range(9): out[:, ci] = (whole >> ci) & 1
    if m == 9:
        l8 = lookup(V[:, 0:8] @ P[:8], 8) | lookup(V[:, 1:9] @ P[:8], 8)
        for ci in range(8): out[:, 9 + ci] = (l8 >> ci) & 1
    if digits_possible:
        dig = (V >= 26) & (V < 36); rows = np.nonzero(dig.any(1))[0]
        if len(rows):
            Vd = V[rows]; dg = dig[rows]; f = np.zeros(len(rows), bool); lab = np.zeros(len(rows), bool); lab2 = np.zeros(len(rows), bool)
            for n, arr in FORMS.items():
                for s in range(0, m - n + 1): f |= np.isin(Vd[:, s:s + n] @ P[:n], arr)
            for k, arr in LAB.items():
                for s in range(0, m - k):
                    d1 = dg[:, s + k]
                    if d1.any():
                        hit = d1 & np.isin(Vd[:, s:s + k] @ P[:k], arr); lab |= hit
                        if s + k + 1 < m: lab2 |= hit & dg[:, s + k + 1]
            out[rows, 17] = f; out[rows, 18] = lab; out[rows, 19] = lab2
    return out
def stream_codes(text):
    f = fold(text); A = [code(c) for c in f if c.isascii() and c.isalnum()]; L = [x for x in A if x < 26]; I = []
    for t in f.split():
        mm = re.search(r'[a-z0-9]', t)
        if mm: I.append(code(mm.group(0)))
    return {'L': np.array(L, np.int64), 'A': np.array(A, np.int64), 'I': np.array(I, np.int64)}
def walk(o, out, tag):
    if isinstance(o, dict):
        if isinstance(o.get('pages'), list) and all(isinstance(p, str) for p in o['pages']):
            out.append((tag + ':' + str(o.get('id', o.get('title', '')))[:60], str(o.get('lang', '')), '\n'.join(o['pages'])))
        elif isinstance(o.get('text'), str):
            out.append((tag + ':' + str(o.get('url', o.get('title', o.get('id', ''))))[:90], str(o.get('lang', '')), o['text']))
        else:
            for k, v in o.items(): walk(v, out, tag)
    elif isinstance(o, list):
        for v in o: walk(v, out, tag)
def load_corpus(d):
    items = []
    for f in sorted(glob.glob(os.path.join(d, 'gcth_wide_*.json'))):
        walk(json.load(open(f, encoding='utf8')), items, os.path.basename(f)[10:-5])
    seen = set(); out = []
    for name, lang, text in items:
        h = hash(text)
        if len(text) < 200 or h in seen: continue
        seen.add(h); out.append((name, lang, stream_codes(text)))
    return out
CH = 400000
def run_keys(corpus, keys, want_hits=False):
    C = np.zeros((2, len(SCORES)), np.int64); nreads = 0; hits = []
    for ti, (name, lang, st) in enumerate(corpus):
        for sn in ('L', 'A', 'I'):
            ring = st[sn]; n = len(ring)
            if n < 9: continue
            for tdir in (0, 1):
                R = ring[::-1] if tdir else ring
                for kn, key in keys:
                    kk = [k for k in key if k > 0]; m = len(kk)
                    if m not in (8, 9): continue
                    for kdir in (0, 1):
                        k2 = kk[::-1] if kdir else kk
                        for mode in (0, 1):
                            off = (np.cumsum(k2) if mode else np.array(k2)) - 1
                            for a in range(0, n, CH):
                                V = R[(np.arange(a, min(n, a + CH))[:, None] + off[None, :]) % n]
                                S = score(V, sn != 'L'); C[m - 8] += S.sum(0); nreads += len(V)
                                if want_hits:
                                    keep = S[:, :17].any(1) | S[:, 17]
                                    for r in np.nonzero(keep)[0]:
                                        rd = dec(V[r]); tags = [SCORES[i] for i in np.nonzero(S[r])[0]]
                                        hits.append((name, lang, kn, sn, 'text backwards' if tdir else 'text forwards', 'key backwards' if kdir else 'key forwards', 'running' if mode else 'plain', a + int(r), rd, ' / '.join(tags)))
    return C, nreads, hits
def null_keys(n, seed=20261221):
    rng = random.Random(seed); pool = EN + FR; out = []
    while len(out) < n:
        a = [rng.choice(pool) for _ in range(9)]; b = [rng.choice(pool) for _ in range(9)]
        if sum(x == y for x, y in zip(a, b)) == 1: out.append((a, b))
    return out
G = {}
def worker(job):
    i, ks = job; fn = os.path.join(G['out'], 'null_%04d.npy' % i)
    if not os.path.exists(fn):
        C, _, _ = run_keys(G['corpus'], derive(*ks)); np.save(fn + '.tmp.npy', C); os.replace(fn + '.tmp.npy', fn)
    return i
if __name__ == '__main__':
    lists, corp, out, cmd = sys.argv[1:5]; os.makedirs(out, exist_ok=True); load_lists(lists)
    if cmd == 'selftest':
        ok = True
        for target, want in (('wanapitei', 'W indigenous_place'), ('nipissing', 'W place_ontario'), ('xcufes2yz', 'C formula with digit'), ('qalt42xyz', 'C label+2 digits'), ('xcreighto', None), ('creighton', 'W project_people'), ('zespanola', 'L8 place_ontario')):
            n = 400; ring = np.full(n, 23, np.int64)  # x filler
            for j, k in enumerate(EN): ring[(17 + k - 1) % n] = code(target[j])
            S = score(ring[(np.array([17])[:, None] + (np.array(EN) - 1)[None, :]) % n], True)[0]
            got = [SCORES[i] for i in np.nonzero(S)[0]]; good = (want in got) if want else (not got); ok &= good
            print('%-10s -> %-60s %s' % (target, ' / '.join(got), 'ok' if good else 'FAIL'))
        import time; t = time.time(); corpus = load_corpus(corp)
        print('corpus: %d texts, letters %d, letters+digits %d, word initials %d (load %.0fs)' % (len(corpus), sum(len(c[2]['L']) for c in corpus), sum(len(c[2]['A']) for c in corpus), sum(len(c[2]['I']) for c in corpus), time.time() - t))
        t = time.time(); small = corpus[:: max(1, len(corpus) // 40)][:40]; C, nr, _ = run_keys(small, derive(EN, FR))
        print('timing: %d reads in %.1fs on one core -> %.2f million reads per second' % (nr, time.time() - t, nr / (time.time() - t) / 1e6)); print('SELFTEST', 'PASSED' if ok else 'FAILED')
    elif cmd == 'run':
        import multiprocessing as mp; Pool = mp.get_context('fork').Pool  # macOS default is spawn, which loses the loaded corpus
        NN, NP = int(sys.argv[5]), int(sys.argv[6]); G['corpus'] = load_corpus(corp); G['out'] = out
        if not os.path.exists(os.path.join(out, 'real_counts.npy')):
            C, nr, hits = run_keys(G['corpus'], derive(EN, FR), True)
            import csv
            with open(os.path.join(out, 'real_hits.csv'), 'w', newline='', encoding='utf8') as fh:
                w = csv.writer(fh); w.writerow(['text', 'lang', 'key', 'stream', 'text direction', 'key direction', 'mode', 'origin', 'read', 'scores']); w.writerows(hits)
            open(os.path.join(out, 'real_nreads.txt'), 'w').write('%d reads, %d texts\n' % (nr, len(G['corpus']))); np.save(os.path.join(out, 'real_counts.npy'), C)
        with Pool(NP) as p:
            for i in p.imap_unordered(worker, list(enumerate(null_keys(NN)))): print('null', i, 'done', flush=True)
        print('ALL DONE', flush=True)
    elif cmd == 'report':
        R = np.load(os.path.join(out, 'real_counts.npy')); fs = sorted(glob.glob(os.path.join(out, 'null_[0-9]*.npy'))); fs = [f for f in fs if not f.endswith('.tmp.npy')]
        N = np.array([np.load(f) for f in fs]); print(open(os.path.join(out, 'real_nreads.txt')).read().strip(), '| null key sets finished:', len(fs))
        for mi, lab in ((1, '9-LONG READS (EN, FR, SUM keys)'), (0, '8-LONG READS (DIFF key)')):
            print('\n%s\n%-28s %9s %11s %9s %7s' % (lab, 'score', 'real', 'null mean', 'null max', 'p'))
            for si, sn in enumerate(SCORES):
                nl = N[:, mi, si]; print('%-28s %9d %11.2f %9d %7.3f' % (sn, R[mi, si], nl.mean(), nl.max(), (nl >= R[mi, si]).mean()))
