"""D136 addendum: the pre-registered per-trail-page look that d136.py left out.
For every rainbowroutes.com trail page: how many of each string's values are among that page's numbers.
Reported with a family-wide p: the share of random strings whose BEST page scores at least as high."""
import os, re, json
import numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'd136.py')).read().split('\n')
exec('\n'.join(src[:109]).replace("__file__", "'" + os.path.abspath(__file__) + "'"))
out = []
def nums(txt, with_km):
    s = set(int(x) for x in re.findall(r'(?<![\d.,])\d{1,4}(?![\d.,]\d)', txt))
    if with_km: s |= set(half_up(k * 10) for k in kms(txt))
    return np.array(sorted(s))
for with_km in (False, True):
    P = {slug: nums(site[slug] if isinstance(site[slug], str) else json.dumps(site[slug]), with_km) for slug in sorted(site)}
    out.append('== page numbers: whole numbers printed on the page%s; %d pages ==' % (' plus printed km x 10' if with_km else '', len(P)))
    allbest_real = 0; allbest_null = np.zeros(NNULL, int)
    for nm in UNSIGNED:
        real, null = STR[nm]
        rs = {s: int(np.isin(np.abs(real), p).sum()) for s, p in P.items()}
        nb = np.max(np.stack([np.isin(np.abs(null), p).sum(1) for p in P.values()]), 0)
        b = max(rs.values()); who = [s for s, v in rs.items() if v == b]
        out.append('%-7s best page score %d of %d values (%s); random strings whose best page does as well: %.3f' % (nm, b, len(real), ', '.join(who[:4]), (nb >= b).mean()))
        allbest_real = max(allbest_real, b); allbest_null = np.maximum(allbest_null, nb)
    out.append('best over all six strings: %d; random key sets doing as well: %.3f' % (allbest_real, (allbest_null >= allbest_real).mean()))
open(os.path.join(HERE, 'out3', 'per_page_addendum.txt'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
