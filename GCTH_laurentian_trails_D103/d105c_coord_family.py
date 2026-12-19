"""D105 addendum: family-wide rate for the coordinate cell found at p 0.0007.
Question: how often does a random key set (random EN and FR, with their SUM and DIFF) put 2 or more
deg-min-sec / deg-decimal-min reads on a trail in AT LEAST ONE of the 32 pairings (16 string pairs x 80/81 W)?"""
import os
import numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'd105.py')).read().split('\n')
exec('\n'.join(src[:265]).replace("__file__", "'" + os.path.abspath(__file__) + "'"))
best = np.zeros(NNULL, int)
for deg in (80, 81):
    for sa in MAIN:
        for sb in MAIN:
            best = np.maximum(best, np.array([F1_dms(STR[sa][1][k], STR[sb][1][k], deg) for k in range(NNULL)]))
realbest = max(F1_dms(STR[sa][0], STR[sb][0], deg) for deg in (80, 81) for sa in MAIN for sb in MAIN)
txt = 'real best over the 32 pairings: %d reads on a trail\nrandom key sets (n=%d) whose best pairing has at least that many: %.4f\nrandom key sets with at least 1 read on a trail in some pairing: %.4f\n' % (realbest, NNULL, (best >= realbest).mean(), (best >= 1).mean())
open(os.path.join(HERE, 'out3', 'coord_family_addendum.txt'), 'w').write(txt); print(txt)
