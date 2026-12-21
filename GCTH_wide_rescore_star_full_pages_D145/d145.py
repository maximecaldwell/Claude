#!/usr/bin/env python3
"""D145: Sudbury leaf reads on every Sudbury Star page from EVERY starting point, scored for names and codes.
Scoring and key handling are D140's (imported). See the PREREG.
Usage: python3 d145.py LISTS_DIR GCTH_HOME OUT_DIR selftest|prep|run N_NULL N_PROCS|report"""
import os, sys, glob, json, csv
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'GCTH_wide_rescore_harvest_D140'))
import d140 as B
SHARD = int(os.environ.get("D145_SHARD", 400))  # pages per shard
def prep(home, out):
    """one .npz per shard of pages: int8 codes of the three streams, joined, with page offsets"""
    k = 0; buf = []
    def flush():
        nonlocal k, buf
        if not buf: return
        d = {'names': np.array([b[0] for b in buf])}
        for s in 'LAI':
            d[s] = np.concatenate([b[1][s] for b in buf]).astype(np.int8); d['o' + s] = np.cumsum([0] + [len(b[1][s]) for b in buf])
        fn = os.path.join(out, 'shard_%04d.npz' % k); np.savez(fn + '.tmp.npz', **d); os.replace(fn + '.tmp.npz', fn); k += 1; buf = []
    for f in sorted(glob.glob(os.path.join(home, 'Downloads_hunt', 'gcth_star_*.json'))):
        d = json.load(open(f, encoding='utf8'))
        for ch in d['chunks']:
            for pg in ch:
                t = pg.get('text') or ''
                if len(t.split()) < 40: continue
                buf.append(('star %s p%s' % (pg.get('issue'), pg.get('page')), B.stream_codes(t)))
                if len(buf) == SHARD: flush()
        del d
    flush(); open(os.path.join(out, 'PREP_DONE'), 'w').write(str(k)); return k
def run_pages(pages, keys, want_hits=False):
    """pages: list of (name, {'L','A','I': int64 arrays}). Every start whose read fits inside the page; no wrap."""
    C = np.zeros((2, len(B.SCORES)), np.int64); nreads = 0; hits = []
    for name, st in pages:
        for sn in ('L', 'A', 'I'):
            ring = st[sn]; n = len(ring)
            if n < 9: continue
            for tdir in (0, 1):
                R = ring[::-1] if tdir else ring
                for kn, key in keys:
                    kk = [x for x in key if x > 0]; m = len(kk)
                    if m not in (8, 9): continue
                    for kdir in (0, 1):
                        k2 = kk[::-1] if kdir else kk
                        for md in (0, 1):
                            off = (np.cumsum(k2) if md else np.array(k2)) - 1; lim = n - int(off.max())
                            if lim <= 0: continue
                            V = R[np.arange(lim)[:, None] + off[None, :]]
                            S = B.score(V, sn != 'L'); C[m - 8] += S.sum(0); nreads += lim
                            if want_hits:
                                for r in np.nonzero(S[:, :9].any(1) | S[:, 11] | S[:, 14] | S[:, 16] | S[:, 17] | S[:, 19])[0]:
                                    hits.append((name, kn, sn, 'text backwards' if tdir else 'text forwards', 'key backwards' if kdir else 'key forwards', 'running' if md else 'plain', int(r), B.dec(V[r]), ' / '.join(B.SCORES[i] for i in np.nonzero(S[r])[0])))
    return C, nreads, hits
def load_shard(fn):
    z = np.load(fn); out = []
    for i, nm in enumerate(z['names']):
        out.append((str(nm), {s: z[s][z['o' + s][i]:z['o' + s][i + 1]].astype(np.int64) for s in 'LAI'}))
    return out
G = {}
def worker(job):
    ki, si = job; fn = os.path.join(G['out'], 'c_%02d_%04d.npy' % (ki, si))
    if not os.path.exists(fn):
        pages = load_shard(os.path.join(G['out'], 'shard_%04d.npz' % si))
        C, nr, hits = run_pages(pages, G['keys'][ki], ki == 0)
        if ki == 0:
            with open(os.path.join(G['out'], 'hits_%04d.csv' % si), 'w', newline='', encoding='utf8') as fh: csv.writer(fh).writerows(hits)
            open(os.path.join(G['out'], 'n_%04d.txt' % si), 'w').write('%d %d' % (nr, len(pages)))
        np.save(fn + '.tmp.npy', C); os.replace(fn + '.tmp.npy', fn)
    return job
if __name__ == '__main__':
    lists, home, out, cmd = sys.argv[1:5]; os.makedirs(out, exist_ok=True); B.load_lists(lists)
    if cmd == 'selftest':
        # a 12,000-letter page; EN plain read from start 5000 spells wanapitei; backwards-text read from start 4000 spells qalt42xyz
        n = 12000; h = np.full(n, 23, np.int64)
        for j, x in enumerate(B.EN): h[5000 + x - 1] = B.code('wanapitei'[j]); h[n - 1 - (4000 + x - 1)] = B.code('qalt42xyz'[j])
        C, nr, hits = run_pages([('plant', {'L': h, 'A': h, 'I': h})], B.derive(B.EN, B.FR), True)
        got = {x[7] for x in hits}; ok = 'wanapitei' in got and 'qalt42xyz' in got and C[1, B.SCORES.index('C label+2 digits')] > 0
        print('reads', nr, '| planted mid-page reads found:', sorted(g for g in got if g in ('wanapitei', 'qalt42xyz'))); print('SELFTEST', 'PASSED' if ok else 'FAILED')
    elif cmd == 'prep': print('shards', prep(home, out))
    elif cmd == 'run':
        import multiprocessing as mp
        NN, NP = int(sys.argv[5]), int(sys.argv[6]); ns = int(open(os.path.join(out, 'PREP_DONE')).read())
        G['out'] = out; G['keys'] = [B.derive(B.EN, B.FR)] + [B.derive(*ks) for ks in B.null_keys(NN, seed=20261223)]
        jobs = [(ki, si) for ki in range(NN + 1) for si in range(ns)]
        with mp.get_context('fork').Pool(NP) as p:
            for j in p.imap_unordered(worker, jobs): print('done', j, flush=True)
        print('ALL DONE', flush=True)
    elif cmd == 'report':
        ns = int(open(os.path.join(out, 'PREP_DONE')).read()); tot = {}
        for f in sorted(glob.glob(os.path.join(out, 'c_[0-9]*_[0-9]*.npy'))):
            if f.endswith('.tmp.npy'): continue
            ki = int(os.path.basename(f)[2:4]); t = tot.setdefault(ki, [np.zeros((2, len(B.SCORES)), np.int64), 0]); t[0] += np.load(f); t[1] += 1
        nr = sum(int(open(f).read().split()[0]) for f in glob.glob(os.path.join(out, 'n_*.txt'))); npg = sum(int(open(f).read().split()[1]) for f in glob.glob(os.path.join(out, 'n_*.txt')))
        print('shards %d | real-key reads %d on %d pages | shards finished per key set: %s' % (ns, nr, npg, {k: v[1] for k, v in sorted(tot.items())}))
        full = [k for k, v in sorted(tot.items()) if v[1] == ns and k > 0]
        for mi, lab in ((1, '9-long reads'), (0, '8-long reads')):
            print('\n%s\n%-28s %9s  %s' % (lab, 'score', 'real', 'full random sets: ' + ' '.join('#%d' % k for k in full)))
            for k, sn in enumerate(B.SCORES): print('%-28s %9d  %s' % (sn, tot[0][0][mi, k] if 0 in tot else -1, ' '.join('%9d' % tot[q][0][mi, k] for q in full)))
