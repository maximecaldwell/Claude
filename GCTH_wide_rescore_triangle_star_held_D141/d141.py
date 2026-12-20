#!/usr/bin/env python3
"""D141: Sudbury leaf reads on the Inco Triangle, Sudbury Star pages and the other held texts, scored for names and codes.
Scoring and key handling are D140's (imported). See the PREREG.
Usage: python3 d141.py LISTS_DIR GCTH_HOME OUT_DIR selftest|run N_NULL N_PROCS|report"""
import os, sys, glob, json, csv
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'GCTH_wide_rescore_harvest_D140'))
import d140 as B
SETS = ['Inco Triangle (every start)', 'held texts (every start)', 'Sudbury Star pages (first and last 50 starts)']
EDGE = 50; KEEP = 600
def load_corpus(home):
    out = []
    for f in sorted(glob.glob(os.path.join(home, 'TreasureHunt', 'inco', 'issues', '*.txt'))):
        out.append((0, 'ring', os.path.basename(f), B.stream_codes(open(f, encoding='utf8', errors='replace').read())))
    held = []
    gc = os.path.join(home, 'gcth_combined')
    for f in sorted(glob.glob(os.path.join(gc, '*.txt')) + glob.glob(os.path.join(gc, '*.csv')) + glob.glob(os.path.join(gc, '*.tsv'))):
        if os.path.basename(f) in ('valdor_en.txt', 'article_en.txt', 'article_fr.txt', 'all_list.txt', 'missing.txt'): continue
        held.append(('combined/' + os.path.basename(f), open(f, encoding='utf8', errors='replace').read()))
    pj = os.path.join(gc, 'panels.json')
    if os.path.exists(pj):
        for i, p in enumerate(json.load(open(pj, encoding='utf8'))):
            if isinstance(p, list) and len(p) >= 5:
                held.append(('panels.json:%d EN %s' % (i, p[1]), ' '.join(str(x) for x in (p[1], p[3])))); held.append(('panels.json:%d FR %s' % (i, p[2]), ' '.join(str(x) for x in (p[2], p[4]))))
    for f in sorted(glob.glob(os.path.join(home, 'clues', '*', '*article*.txt')) + glob.glob(os.path.join(home, 'clues', '*', 'article_*.md'))):
        if '/12_sudbury/' in f and 'subscriber_text' in f: continue  # read in D139
        held.append(('clues/' + '/'.join(f.split(os.sep)[-2:]), open(f, encoding='utf8', errors='replace').read()))
    for f in ('en.txt', 'fr.txt'):
        p = os.path.join(home, 'TreasureHunt', '_rra_guide_2025', f)
        if os.path.exists(p): held.append(('rra_guide_2025/' + f, open(p, encoding='utf8', errors='replace').read()))
    seen = set()
    for name, text in held:
        if len(text) < 200 or hash(text) in seen: continue
        seen.add(hash(text)); out.append((1, 'ring', name, B.stream_codes(text)))
    for f in sorted(glob.glob(os.path.join(home, 'Downloads_hunt', 'gcth_star_*.json'))):
        d = json.load(open(f, encoding='utf8'))
        for ch in d['chunks']:
            for pg in ch:
                t = pg.get('text') or ''
                if len(t.split()) < 40: continue
                st = B.stream_codes(t); nm = 'star %s p%s' % (pg.get('issue'), pg.get('page'))
                out.append((2, 'head', nm, {k: v[:KEEP].copy() for k, v in st.items()})); out.append((2, 'tail', nm, {k: v[-KEEP:].copy() for k, v in st.items()}))
        del d
    return out
def run_keys(corpus, keys, want_hits=False):
    C = np.zeros((3, 2, len(B.SCORES)), np.int64); nreads = [0, 0, 0]; hits = []
    for si, mode, name, st in corpus:
        for sn in ('L', 'A', 'I'):
            ring = st[sn]; n = len(ring)
            if n < 9 or (mode != 'ring' and n < KEEP): continue
            for tdir in ((0, 1) if mode == 'ring' else ((0,) if mode == 'head' else (1,))):
                R = ring[::-1] if tdir else ring
                for kn, key in keys:
                    kk = [k for k in key if k > 0]; m = len(kk)
                    if m not in (8, 9): continue
                    for kdir in (0, 1):
                        k2 = kk[::-1] if kdir else kk
                        for md in (0, 1):
                            off = (np.cumsum(k2) if md else np.array(k2)) - 1
                            if mode != 'ring' and off.max() + EDGE > n: continue
                            lim = n if mode == 'ring' else EDGE
                            for a in range(0, lim, B.CH):
                                V = R[(np.arange(a, min(lim, a + B.CH))[:, None] + off[None, :]) % n]
                                S = B.score(V, sn != 'L'); C[si, m - 8] += S.sum(0); nreads[si] += len(V)
                                if want_hits:
                                    for r in np.nonzero(S[:, :17].any(1) | S[:, 17])[0]:
                                        hits.append((SETS[si], name, kn, sn, 'text backwards' if tdir else 'text forwards', 'key backwards' if kdir else 'key forwards', 'running' if md else 'plain', a + int(r), B.dec(V[r]), ' / '.join(B.SCORES[i] for i in np.nonzero(S[r])[0])))
    return C, nreads, hits
G = {}
def worker(job):
    i, ks = job; fn = os.path.join(G['out'], 'null_%04d.npy' % i)
    if not os.path.exists(fn):
        C, _, _ = run_keys(G['corpus'], B.derive(*ks)); np.save(fn + '.tmp.npy', C); os.replace(fn + '.tmp.npy', fn)
    return i
if __name__ == '__main__':
    lists, home, out, cmd = sys.argv[1:5]; os.makedirs(out, exist_ok=True); B.load_lists(lists)
    if cmd == 'selftest':
        import time; t = time.time(); corpus = load_corpus(home)
        for si, s in enumerate(SETS): print('%-48s %6d texts, %11d letters+digits' % (s, sum(1 for c in corpus if c[0] == si), sum(len(c[3]['A']) for c in corpus if c[0] == si)))
        # plant: a Star-style head whose EN plain read from start 3 spells wanapitei; a tail whose backwards read from 5 spells qalt42xyz
        h = np.full(KEEP, 23, np.int64); tl = np.full(KEEP, 23, np.int64)
        for j, k in enumerate(B.EN): h[3 + k - 1] = B.code('wanapitei'[j]); tl[KEEP - 1 - (5 + k - 1)] = B.code('qalt42xyz'[j])
        C, nr, hits = run_keys([(2, 'head', 'plant head', {'L': h, 'A': h, 'I': h}), (2, 'tail', 'plant tail', {'L': tl, 'A': tl, 'I': tl})], B.derive(B.EN, B.FR), True)
        got = {x[8] for x in hits}; ok = 'wanapitei' in got and C[2, 1, B.SCORES.index('C label+2 digits')] > 0
        print('planted head/tail reads found:', sorted(got)[:5], '| alt42 counted:', int(C[2, 1, B.SCORES.index('C label+2 digits')]), '| load %.0fs' % (time.time() - t)); print('SELFTEST', 'PASSED' if ok else 'FAILED')
    elif cmd == 'run':
        import multiprocessing as mp
        NN, NP = int(sys.argv[5]), int(sys.argv[6]); G['corpus'] = load_corpus(home); G['out'] = out
        if not os.path.exists(os.path.join(out, 'real_counts.npy')):
            C, nr, hits = run_keys(G['corpus'], B.derive(B.EN, B.FR), True)
            with open(os.path.join(out, 'real_hits.csv'), 'w', newline='', encoding='utf8') as fh:
                w = csv.writer(fh); w.writerow(['set', 'text', 'key', 'stream', 'text direction', 'key direction', 'mode', 'origin', 'read', 'scores']); w.writerows(hits)
            open(os.path.join(out, 'real_nreads.txt'), 'w').write('reads per set: %s; texts: %d\n' % (nr, len(G['corpus']))); np.save(os.path.join(out, 'real_counts.npy'), C)
        with mp.get_context('fork').Pool(NP) as p:
            for i in p.imap_unordered(worker, list(enumerate(B.null_keys(NN, seed=20261222)))): print('null', i, 'done', flush=True)
        print('ALL DONE', flush=True)
    elif cmd == 'report':
        R = np.load(os.path.join(out, 'real_counts.npy')); fs = [f for f in sorted(glob.glob(os.path.join(out, 'null_[0-9]*.npy'))) if not f.endswith('.tmp.npy')]
        N = np.array([np.load(f) for f in fs]); print(open(os.path.join(out, 'real_nreads.txt')).read().strip(), '| null key sets finished:', len(fs))
        for si, s in enumerate(SETS):
            for mi, lab in ((1, '9-long reads'), (0, '8-long reads')):
                print('\n%s, %s\n%-28s %9s %11s %9s %7s' % (s, lab, 'score', 'real', 'null mean', 'null max', 'p'))
                for k, sn in enumerate(B.SCORES):
                    nl = N[:, si, mi, k]; print('%-28s %9d %11.2f %9d %7.3f' % (sn, R[si, mi, k], nl.mean(), nl.max(), (nl >= R[si, mi, k]).mean()))
