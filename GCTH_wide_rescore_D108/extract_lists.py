"""Pull the trail-name lists that the D103/D104/D105 name tests used, by running each script up to the end of its LISTS statement."""
import os, json, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'GCTH_laurentian_trails_D103')
out = {}
for fn in ('d103.py', 'd104.py', 'd105.py'):
    p = os.path.abspath(os.path.join(SRC, fn)); L = open(p).read().split('\n')
    i = next(k for k, l in enumerate(L) if l.startswith('LISTS = '))
    j = i; depth = 0
    while True:
        depth += L[j].count('{') - L[j].count('}')
        if depth <= 0: break
        j += 1
    g = {'__file__': p, '__name__': 'x'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile('\n'.join(L[:j + 1]), p, 'exec'), g)
    for k, v in g['LISTS'].items(): out[fn[:4] + ' | ' + k] = [str(x) for x in v]
json.dump(out, open(os.path.join(HERE, 'name_lists.json'), 'w'), ensure_ascii=False, indent=0)
for k, v in out.items(): print(len(v), k, v[:3])
