#!/usr/bin/env python3
"""D104: Sudbury leaf numbers vs Laurentian University campus trails and BioSki trails.
Run from this folder: python3 d104.py  -> out2/cells.csv, out2/report.txt"""
import json, math, os, re, csv, unicodedata, collections, itertools
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import shapely
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); RAW2 = os.path.join(HERE, 'raw2'); OUT = os.path.join(HERE, 'out2')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261219)
NNULL = 20000
BOX = (46.425, -80.985, 46.485, -80.895)
T = Transformer.from_crs(4326, 32617, always_xy=True)
rep = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s); rep.append(s)

EN = np.array([6, 2, 76, 37, 3, 25, 69, 4, 20]); FR = np.array([3, 2, 58, 16, 7, 14, 24, 25, 3])
WEN = [1, 1, 2, 2, 1, 2, 2, 1, 2]; WFR = [1, 1, 2, 2, 1, 2, 2, 2, 1]
def rand_shape(widths, n): return np.stack([rng.integers(1, 10, n) if w == 1 else rng.integers(10, 100, n) for w in widths], 1)
ENn = rand_shape(WEN, NNULL); FRn = rand_shape(WFR, NNULL)
def steps(a): return np.abs(np.diff(a, axis=-1))
STR = {'EN': (EN, ENn), 'FR': (FR, FRn), 'SUM': (EN + FR, ENn + FRn), 'DIFF': (np.abs(EN - FR), np.abs(ENn - FRn)),
       'SDIF': (EN - FR, ENn - FRn), 'stepEN': (steps(EN), steps(ENn)), 'stepFR': (steps(FR), steps(FRn))}
MAIN = ['EN', 'FR', 'SUM', 'DIFF']; UNSIGNED = MAIN + ['stepEN', 'stepFR']
cells = []
def run_cell(test, what, fn, names, note=''):
    for nm in names:
        real, null = STR[nm]; s = float(fn(real[None, :])[0]); ns = fn(null)
        cells.append(dict(test=test, what=what, string=nm, score=s, null_mean=round(float(ns.mean()), 3), p=float((ns >= s - 1e-12).mean()), note=note))
def A_fn(pool):
    pool = np.array(sorted(set(int(x) for x in pool))); return lambda X: np.isin(X, pool).sum(1)
def B_fn(P):
    P = np.array([int(x) for x in P])
    def one(X, P):
        N, k = X.shape; best = np.zeros(N, int)
        for off in range(-(k - 1), len(P)):
            idx = np.arange(k) + off; ok = (idx >= 0) & (idx < len(P)); cur = np.zeros(N, int)
            for i in range(k):
                cur = np.where(X[:, i] == P[idx[i]], cur + 1, 0) if ok[i] else np.zeros(N, int); best = np.maximum(best, cur)
        return best
    return lambda X: np.maximum(one(X, P), one(X, P[::-1]))
def C_exact(V):
    V = np.array([int(v) for v in V]); return lambda X: np.maximum((X == V).sum(1), (X == V[::-1]).sum(1))
def D_fn(J, unit, tol):
    J = np.sort(np.array(J, float)); tab = np.zeros(400, bool)
    for v in range(1, 400): tab[v] = len(J) > 0 and np.min(np.abs(v * unit - J)) <= tol
    return lambda X: tab[np.clip(np.abs(X), 0, 399)].sum(1)
def E_fn(Q, Ltot, unit, tol=25.0):
    Q = np.sort(np.array(Q, float))
    def f(X):
        if len(Q) == 0: return np.zeros(len(X))
        cum = np.cumsum(X * unit, 1).astype(float)
        d = np.min(np.abs(cum[:, :, None] - Q[None, None, :]), axis=2)
        return ((d <= tol) & (cum >= -tol) & (cum <= Ltot + tol)).sum(1)
    return f
def half_up(x): return int(math.floor(x + 0.5))
def km_d12(Lm): return int(('%.3f' % (round(Lm) / 1000.0)).split('.')[1][:2])

# ------------------------------------------------------------------ material typed from the published maps
LU = [(1, 'Golf Course Trail', 'Sentier du terrain de golf', 415), (2, 'Beach Lookout', 'Point de vue de la plage', 300), (3, 'Beach Path', 'Chemin de la plage', 145),
      (4, 'University of Sudbury Trail', "Sentier de l'Université de Sudbury", 150), (5, 'Thorneloe University Trail', "Sentier de l'Université Thorneloe", 350),
      (6, 'Huntington University Trail', "Sentier de l'Université de Huntington", 235), (7, 'Bennett Lake Trail', 'Sentier du lac Bennett', 1800),
      (8, 'Trail to Conservation Area', 'Sentier vers la zone de conservation', 545), (9, 'The Great Trail', 'Le grand sentier', 685),
      (10, "Beppi's Forest Therapy Trail", 'Sentier de thérapie en forêt Beppi', 115)]
LU_SKI = [('Gully Loop', 'Boucle Gully', 1.5), ('Shed Loop', 'Boucle du cabanon', 0.5), ('Wall Loop', 'Boucle du mur', 1.5), ('The Extension', "L'extension", 1.5), ("Sofie's Loop", 'Boucle de Sofie', 3.0)]
BS_SKI = [("Kurt's Trail", 1.8), ('Two point Five', 2.5), ('Three point Five', 3.5), ('Redwing Trail', 3.7), ('Flat Five', 5.0), ("Founder's Five", 5.0), ('Seven point five', 7.5), ('The Manfred', 10.0)]
BS_SNOW = [('Mount Ramsey Trail', 3.8), ('Beaver Pond Loop', 2.9), ('Perch Lake Trail', 1.7), ('Mt. Ramsey Summit Trail', 0.8), ('Perch Lake Link Trail', 1.5), ('Perch Ridge Trail', 2.1)]
BS_OTHER = [25, 65, 13, 360, 911]   # Moonlight Beach 2.5 km, 6.5 km short-cut, "approximately 13 km", 360 view, 911
# junction posts: code -> (x, y) of the printed code on the map page (points), read from the PDF text layer
def post_codes(fn, lo, hi):
    s = open(os.path.join(RAW2, fn)).read(); out = {}
    for a, b, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>(\d{3})</word>', s):
        if lo <= int(w) <= hi: out[int(w)] = (float(a), float(b))
    return out
SKI_POST = post_codes('bioski_Ski-Trail-Map.bbox.html', 101, 150)
SNOW_POST = post_codes('bioski_Snowshoe-Trail-system-map-2026.bbox.html', 19, 68)
SKI_NAMES = {103: 'Crossroads', 105: '2.5km Junction', 106: 'Gully Junction', 107: 'Turnaround junction', 108: '6.5km short-cut', 109: '7.5km Junction', 111: "Mackasie's Demise",
             112: 'Four Corners', 113: 'Oak Junction', 114: 'Perch Lake Junction', 115: 'Owl Junction', 117: 'Black stump crossover', 118: 'Alder Junction', 119: 'Triangle Junction',
             122: 'Homestretch Junction', 123: 'Clapham Junction'}   # label-to-post pairing read by eye from the map picture
say('BioSki ski posts (%d): %s' % (len(SKI_POST), sorted(SKI_POST)))
say('BioSki snowshoe posts (%d): %s' % (len(SNOW_POST), sorted(SNOW_POST)))
SKI_PT_PER_M = (667 - 188) / 400.0; SNOW_PT_PER_M = (387 - 111) / 400.0   # scale bars: the "100" and "500" labels
def consec_dist(posts, ppm):
    ks = sorted(posts); return [(a, b, math.dist(posts[a], posts[b]) / ppm) for a, b in zip(ks, ks[1:])]
ski_cd = consec_dist(SKI_POST, SKI_PT_PER_M); snow_cd = consec_dist(SNOW_POST, SNOW_PT_PER_M)
say('Straight-line distance between posts of neighbouring number (m, from label positions, crude +-30 m):')
say('   ski: ' + ' '.join('%d-%d:%d' % (a, b, round(d)) for a, b, d in ski_cd))
say('   snowshoe: ' + ' '.join('%03d-%03d:%d' % (a, b, round(d)) for a, b, d in snow_cd))

# ------------------------------------------------------------------ OSM campus / ski network (not the 13 LLCA trails)
def proj_line(coords): return LineString([T.transform(x, y) for x, y in coords])
m1 = json.load(open(os.path.join(RAW, 'm1_trails.geojson')))['features']
llca = unary_union([proj_line(p) for f in m1 for p in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiLineString' else [f['geometry']['coordinates']])])
osm_w = json.load(open(os.path.join(RAW, 'm3_osm_way.json')))['elements']; osm_r = json.load(open(os.path.join(RAW, 'm3_osm_rel.json')))['elements']
def is_trail(e):
    t = e.get('tags', {}); return t.get('highway') in ('path', 'footway', 'track', 'steps', 'cycleway', 'bridleway') or 'piste:type' in t
cand = [e for e in osm_w if is_trail(e)]
lu_poly = None
for e in osm_r:
    if e.get('tags', {}).get('name') == 'Laurentian University':
        rings = [proj_line([(g['lon'], g['lat']) for g in m['geometry']]) for m in e['members'] if m.get('role') == 'outer' and 'geometry' in m]
        lu_poly = unary_union(rings).convex_hull
ways = []
for e in cand:
    ln = proj_line([(g['lon'], g['lat']) for g in e['geometry']])
    frac_llca = ln.intersection(llca.buffer(60)).length / max(ln.length, 1e-9)
    if frac_llca > 0.5: continue
    grp = 'piste' if 'piste:type' in e['tags'] else ('campus' if lu_poly is not None and ln.distance(lu_poly) <= 150 else 'other')
    ways.append((e, ln, grp))
say('OSM trail-type or piste ways in the box not on the 13 LLCA trails: %d  (%s);  total %.1f km' % (len(ways), dict(collections.Counter(g for _, _, g in ways)), sum(l.length for _, l, _ in ways) / 1000))
say('   names: %s' % dict(collections.Counter(e['tags'].get('name') for e, _, _ in ways if e['tags'].get('name'))))
say('   piste tags: %s' % [(e['tags'].get('name'), e['tags'].get('piste:type'), e['tags'].get('piste:difficulty'), round(l.length)) for e, l, g in ways if g == 'piste'])
tagnums = [int(x) for e, _, _ in ways for k, v in e['tags'].items() if k != 'source' for x in re.findall(r'\d+', v)]
say('   numbers in their tags: %s' % sorted(tagnums))
# topology straight from OSM node ids
use = collections.Counter(n for e, _, _ in ways for n in set(e['nodes']))
endc = collections.Counter(n for e, _, _ in ways for n in (e['nodes'][0], e['nodes'][-1]))
def is_key(n, e):   # junction (shared by 2+ ways and not a plain 2-way join) or an end
    return use[n] >= 3 or (use[n] == 2 and endc[n] < 2) or (n in (e['nodes'][0], e['nodes'][-1]) and use[n] == 1)
alllegs = []; perway = []
for e, ln, grp in ways:
    cs = list(ln.coords); cum = [0.0]
    for k in range(1, len(cs)): cum.append(cum[-1] + math.dist(cs[k - 1], cs[k]))
    pos = sorted(set([0.0, cum[-1]] + [cum[i] for i, n in enumerate(e['nodes']) if is_key(n, e)]))
    legs = [b - a for a, b in zip(pos, pos[1:]) if b - a > 1]; alllegs += legs
    perway.append((e, ln, grp, pos, cum[-1], legs))
njun = sum(1 for n in use if use[n] >= 3 or (use[n] == 2 and endc[n] < 2))
say('   network from OSM node ids: %d junction nodes, %d legs, median leg %.0f m' % (njun, len(alllegs), float(np.median(alllegs))))

# ------------------------------------------------------------------ A pools
lu_m = [x[3] for x in LU]
POOLS_A = {
    'LU ten numbered trails: number itself (1-10)': list(range(1, 11)),
    'LU ten trails: length in m': lu_m, 'LU ten trails: 10 m, half rounds up': [half_up(x / 10) for x in lu_m], 'LU ten trails: 10 m, cut off': [x // 10 for x in lu_m],
    'LU ten trails: 100 m, half rounds up': [half_up(x / 100) for x in lu_m], 'LU ten trails: first two digits of the printed figure': [int(str(x)[:2]) for x in lu_m],
    'LU ten trails: last two digits of the printed figure': [int(str(x if x != 1800 else 18)[-2:]) for x in lu_m],
    'LU five ski loops: km x 10': [round(k * 10) for _, _, k in LU_SKI],
    'LU everything printed (numbers, lengths /10 and /100, loops x10)': list(range(1, 11)) + lu_m + [half_up(x / 10) for x in lu_m] + [half_up(x / 100) for x in lu_m] + [15, 5, 30],
    'BioSki ski trails: km x 10': [round(k * 10) for _, k in BS_SKI], 'BioSki snowshoe trails: km x 10': [round(k * 10) for _, k in BS_SNOW],
    'BioSki all printed lengths x 10 and whole km, plus 6.5, 13, 360': [round(k * 10) for _, k in BS_SKI + BS_SNOW] + [int(k) for _, k in BS_SKI + BS_SNOW] + BS_OTHER,
    'BioSki ski post codes as printed (101-123, 150)': sorted(SKI_POST), 'BioSki ski post codes, last two digits (1-23, 50)': [c % 100 for c in SKI_POST],
    'BioSki snowshoe post codes (19-26, 28-31, 59, 68)': sorted(SNOW_POST),
    'BioSki all post codes, both maps, last two digits': [c % 100 for c in SKI_POST] + sorted(SNOW_POST),
    'BioSki ski: distance between neighbouring-number posts, 100 m (crude)': [half_up(d / 100) for _, _, d in ski_cd],
    'BioSki snowshoe: distance between neighbouring-number posts, 100 m (crude)': [half_up(d / 100) for _, _, d in snow_cd],
    'OSM campus/ski legs, 10 m': [half_up(x / 10) for x in alllegs], 'OSM campus/ski legs, 100 m': [half_up(x / 100) for x in alllegs],
    'OSM campus/ski legs, km decimals 1-2': [km_d12(x) for x in alllegs], 'OSM campus/ski way lengths, 10 m': [half_up(l.length / 10) for _, l, _ in ways],
    'OSM campus/ski tag numbers': tagnums,
    'City layer: university routes (Loach connector 1.291; Link to University 0.716, 0.528), 10 m and 100 m': [129, 13, 72, 7, 53, 5],
}
for lb, pool in POOLS_A.items():
    cov = len(set(p for p in pool if 1 <= p <= 99)) / 99.0
    run_cell('A value hits', lb, A_fn(pool), UNSIGNED, note='pool %d numbers, covers %.0f%% of 1-99' % (len(set(pool)), 100 * cov))
# B ordered
POOLS_B = {'LU ten trails in number order: 10 m half up': [half_up(x / 10) for x in lu_m], 'LU ten trails in number order: 10 m cut off': [x // 10 for x in lu_m],
           'LU ten trails in number order: 100 m': [half_up(x / 100) for x in lu_m], 'LU ten trails in number order: first two digits': [int(str(x)[:2]) for x in lu_m],
           'BioSki ski trails legend order: km x 10': [round(k * 10) for _, k in BS_SKI], 'BioSki snowshoe trails legend order: km x 10': [round(k * 10) for _, k in BS_SNOW],
           'BioSki snowshoe post codes in number order': sorted(SNOW_POST), 'BioSki ski post codes in number order, last two digits': sorted(c % 100 for c in SKI_POST),
           'BioSki ski: distances between neighbouring-number posts, 100 m (crude)': [half_up(d / 100) for _, _, d in ski_cd],
           'BioSki snowshoe: distances between neighbouring-number posts, 100 m (crude)': [half_up(d / 100) for _, _, d in snow_cd]}
for e, ln, grp, pos, L, legs in perway:
    if len(legs) >= 3:
        nm = 'OSM way %d %s (%s)' % (e['id'], e['tags'].get('name', ''), grp)
        POOLS_B['legs along %s, 10 m' % nm] = [half_up(x / 10) for x in legs]; POOLS_B['legs along %s, 100 m' % nm] = [half_up(x / 100) for x in legs]
for lb, P in POOLS_B.items(): run_cell('B in-order run', lb, B_fn(P), UNSIGNED, note='%d items' % len(P))

# C nine-part objects
NINE = []
for e, ln, grp, pos, L, legs in perway:
    if len(legs) == 9: NINE.append(('nine legs of OSM way %d %s' % (e['id'], e['tags'].get('name', '')), [half_up(x / 10) for x in legs], '10 m'))
    if len(e['geometry']) == 9:
        for j, pl in enumerate(('1-2', '3-4', '4-5')):
            for ax in ('lat', 'lon'):
                NINE.append(('OSM way %d %s (%s), nine nodes, %s digit pair %s' % (e['id'], e['tags'].get('name', ''), grp, ax, pl),
                             [int(('%.5f' % abs(g[ax])).split('.')[1][[0, 2, 3][j]:[2, 4, 5][j]]) for g in e['geometry']], ''))
say('Nine-part objects: none in the LU map (ten numbered trails, five loops, seven hot spots) or the BioSki maps (eight ski trails, six snowshoe trails, 24 and 14 posts). In OSM: %d nine-part lists.' % len(NINE))
for lb, V, u in NINE: run_cell('C nine sections', lb, C_exact(V), MAIN)
# ten-part reading: the string laid on LU trails 1-9 and 2-10
for lb, V in (('LU trails 1-9, 10 m half up', [half_up(x / 10) for x in lu_m[:9]]), ('LU trails 2-10, 10 m half up', [half_up(x / 10) for x in lu_m[1:]]),
              ('LU trails 1-9, 100 m', [half_up(x / 100) for x in lu_m[:9]]), ('LU trails 2-10, 100 m', [half_up(x / 100) for x in lu_m[1:]]),
              ('LU trails 1-9, first two digits', [int(str(x)[:2]) for x in lu_m[:9]]), ('LU trails 2-10, first two digits', [int(str(x)[:2]) for x in lu_m[1:]])):
    run_cell('C nine sections', 'string laid on ' + lb, C_exact(V), MAIN)

# D and E along named or piste OSM ways
for e, ln, grp, pos, L, legs in perway:
    if not (e['tags'].get('name') or grp == 'piste') or L < 150: continue
    nm = 'OSM way %d %s (%s, %.0f m)' % (e['id'], e['tags'].get('name', ''), grp, L)
    for dname, P in (('from start', pos[1:]), ('from end', [L - q for q in pos[:-1]])):
        for u in (100, 10):
            run_cell('D distance along trail', '%s %s, value x %d m' % (nm, dname, u), D_fn(P, u, 25), UNSIGNED)
            run_cell('E nine successive legs', '%s %s, leg = value x %d m' % (nm, dname, u), E_fn(P, L, u), MAIN + ['SDIF'])
# the LU trails as lengths to be covered: a value x 10 m or x 100 m equal to a whole trail length (5 %)
for u in (10, 100):
    tab = np.zeros(400, bool)
    for v in range(1, 400): tab[v] = any(abs(v * u - L) <= max(0.05 * L, u / 2) for L in lu_m)
    run_cell('D distance along trail', 'value x %d m equals the full length of one of the ten LU trails (5%%)' % u, lambda X, tab=tab: tab[np.clip(np.abs(X), 0, 399)].sum(1), UNSIGNED)

# F coordinates on these trails only
la0, lo0, la1, lo1 = BOX; DLA, DLO = 0.00005, 0.00007
nla = int(round((la1 - la0) / DLA)) + 1; nlo = int(round((lo1 - lo0) / DLO)) + 1
mapped = unary_union([l for _, l, _ in ways]).buffer(30)
LA, LO = np.meshgrid(la0 + DLA * np.arange(nla), lo0 + DLO * np.arange(nlo), indexing='ij')
XX, YY = T.transform(LO.ravel(), LA.ravel()); MASK = shapely.contains_xy(mapped, np.array(XX), np.array(YY)).reshape(nla, nlo)
say('F: campus and ski trails in OSM, buffered 30 m, cover %.1f%% of the box' % (100 * MASK.mean()))
def on_trail(lat, lon):
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    i = np.rint((lat - la0) / DLA).astype(int); j = np.rint((lon - lo0) / DLO).astype(int)
    ok = (i >= 0) & (i < nla) & (j >= 0) & (j < nlo); r = np.zeros(lat.shape, bool); r[ok] = MASK[i[ok], j[ok]]; return r, ok
def digits_of(arr): return [int(c) for v in arr for c in str(abs(int(v)))]
def windows(digs): return np.array([int(''.join(map(str, digs[s:s + w]))) / 10 ** w for w in (3, 4, 5) for s in range(len(digs) - w + 1)])
def F1_count(a, b):
    LAT, LON = np.meshgrid(46 + windows(digits_of(a)), -(80 + windows(digits_of(b))), indexing='ij'); r, ok = on_trail(LAT, LON); return int(r.sum()), int(ok.sum())
def F1_dms(a, b):
    a = np.abs(a); b = np.abs(b); lat = []; lon = []
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            if a[i + 1] < 60 and b[j + 1] < 60: lat.append(46 + a[i] / 60 + a[i + 1] / 3600); lon.append(-(80 + b[j] / 60 + b[j + 1] / 3600))
            lat.append(46 + (a[i] + a[i + 1] / 100) / 60); lon.append(-(80 + (b[j] + b[j + 1] / 100) / 60))
    r, ok = on_trail(lat, lon); return int(r.sum()), int(ok.sum())
NF = 3000; anyhit = np.zeros(NF, bool)
for sa in MAIN:
    for sb in MAIN:
        for tn, fn in (('digit windows 46.x N / 80.x W', F1_count), ('groups as deg-min-sec or deg-decimal-min', F1_dms)):
            real = fn(STR[sa][0], STR[sb][0]); nulls = np.array([fn(STR[sa][1][k], STR[sb][1][k])[0] for k in range(NF)]); anyhit |= nulls > 0
            cells.append(dict(test='F coordinates', what='%s: lat from %s, lon from %s (reads in box %d)' % (tn, sa, sb, real[1]), string=sa + '/' + sb, score=real[0],
                              null_mean=round(float(nulls.mean()), 3), p=float((nulls >= real[0]).mean()), note='reads within 30 m of a campus or ski trail'))
            if real[0]: say('   F on-trail reads: %s lat %s / lon %s: %d' % (tn, sa, sb, real[0]))
say('   random keys with at least one on-trail read in any pairing: %.0f%%' % (100 * anyhit.mean()))
for sa in MAIN:
    for sb in MAIN:
        da, db = digits_of(STR[sa][0]), digits_of(STR[sb][0])
        for wa in (3, 4, 5):
            for i in range(len(da) - wa + 1):
                for wb in (3, 4, 5):
                    for j in range(len(db) - wb + 1):
                        lat = 46 + int(''.join(map(str, da[i:i + wa]))) / 10 ** wa; lon = -(80 + int(''.join(map(str, db[j:j + wb]))) / 10 ** wb)
                        if on_trail([lat], [lon])[0][0]:
                            x, y = T.transform(lon, lat); d, e = min((l.distance(Point(x, y)), e) for e, l, _ in ways)
                            say('      %s[%d:%d]/%s[%d:%d] -> %.5f, %.5f  %.0f m from OSM way %d %s' % (sa, i, i + wa, sb, j, j + wb, lat, lon, d, e['id'], e['tags'].get('name', e['tags'].get('highway', 'piste'))))

# G names
from wordfreq import top_n_list
LEX = set(w for w in top_n_list('en', 40000) + top_n_list('fr', 40000) if len(w) >= 5 and w.isalpha())
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if 'a' <= c <= 'z')
def lexscore(read):
    best = 0
    for i in range(len(read)):
        for j in range(i + 5, len(read) + 1):
            if '_' not in read[i:j] and read[i:j] in LEX: best = max(best, j - i)
    return best
def the_score(read): return int(read.startswith('the') or read.startswith('le') or read.startswith('la'))
def d_read(items, a_digs, b_digs):
    out = ''
    for x, y in zip(a_digs, b_digs):
        x = 10 if x == 0 else x; y = 10 if y == 0 else y
        out += items[x - 1][y - 1] if x <= len(items) and items[x - 1] and y <= len(items[x - 1]) else '_'
    return out
ski_items = [norm(SKI_NAMES.get(100 + i, '')) for i in range(1, 24)]
LISTS = {'LU ten numbered trails, EN names': [norm(x[1]) for x in LU], 'LU ten numbered trails, FR names': [norm(x[2]) for x in LU],
         'LU ten trails, EN name + printed length': [norm(x[1]) + str(x[3]) for x in LU],
         'BioSki ski trails, legend order': [norm(n) for n, _ in BS_SKI], 'BioSki snowshoe trails, legend order': [norm(n) for n, _ in BS_SNOW],
         'LU five ski loops EN': [norm(x[0]) for x in LU_SKI], 'LU five ski loops FR': [norm(x[1]) for x in LU_SKI],
         'BioSki ski posts 101-123 by last two digits (named posts only)': ski_items}
NG = 5000
say('G name reads (real strings):')
def addG(what, tag, real, nullreads):
    sc = lexscore(real); ns = np.array([lexscore(r) for r in nullreads]); th = the_score(real); nt = np.array([the_score(r) for r in nullreads])
    say('   %-62s | %-34s -> %s   (longest word %d; starts the/le/la: %s)' % (what[:62], tag, real, sc, 'yes' if th else 'no'))
    cells.append(dict(test='G name reads', what=what + ' | ' + tag + ' | word of 5+', string=tag, score=sc, null_mean=round(float(ns.mean()), 3), p=float((ns >= sc).mean()) if sc else 1.0, note='read ' + real))
    cells.append(dict(test='G name reads', what=what + ' | ' + tag + ' | starts the/le/la', string=tag, score=th, null_mean=round(float(nt.mean()), 3), p=float((nt >= th).mean()) if th else 1.0, note='read ' + real))
for lb, items in LISTS.items():
    for rn, (A, B) in (('D1 EN digit=item, FR digit=letter', ('EN', 'FR')), ('D2 FR digit=item, EN digit=letter', ('FR', 'EN'))):
        addG(lb, rn, d_read(items, digits_of(STR[A][0]), digits_of(STR[B][0])), [d_read(items, digits_of(STR[A][1][k]), digits_of(STR[B][1][k])) for k in range(NG)])
    stream = ''.join(items)
    for nm in MAIN:
        f1 = lambda v: ''.join(items[(10 if d == 0 else d) - 1][0] if (10 if d == 0 else d) <= len(items) and items[(10 if d == 0 else d) - 1] else '_' for d in digits_of(v))
        addG(lb, '%s digit = item, take initial' % nm, f1(STR[nm][0]), [f1(STR[nm][1][k]) for k in range(NG)])
        f2 = lambda v: ''.join(stream[x - 1] if 1 <= x <= len(stream) else '_' for x in np.abs(v))
        addG(lb, '%s value = nth letter of the list' % nm, f2(STR[nm][0]), [f2(STR[nm][1][k]) for k in range(NG)])
        f3 = lambda v: ''.join(items[x - 1][0] if 1 <= x <= len(items) and items[x - 1] else '_' for x in np.abs(v))
        addG(lb, '%s value = nth item, take initial' % nm, f3(STR[nm][0]), [f3(STR[nm][1][k]) for k in range(NG)])

# ------------------------------------------------------------------ controls
say('Controls:'); ok_all = True
P = POOLS_B['LU ten trails in number order: 10 m half up']; plant = np.array(P[:9])[None, :]
a, b, c = A_fn(P)(plant)[0], B_fn(P)(plant)[0], C_exact(P[:9])(plant)[0]; say('  A/B/C planted from LU trails 1-9: %d %d %d (need 9 9 9)' % (a, b, c)); ok_all &= (a == 9 and b == 9 and c == 9)
e, ln, grp, pos, L, legs = max(perway, key=lambda t: len(t[5])); k = min(9, len(legs)); plant = np.array([half_up(x / 10) for x in legs[:k]] + [1] * (9 - k))[None, :]
sc = E_fn(pos[1:], L, 10)(plant)[0]; say('  E planted from the first %d legs of OSM way %d: %d stops on junctions (need at least %d)' % (k, e['id'], sc, k)); ok_all &= sc >= k
g = ways[0][0]['geometry'][0]; r = on_trail([g['lat']], [g['lon']])[0][0]; say('  F planted position on a campus trail: %s' % bool(r)); ok_all &= bool(r)
items = LISTS['LU ten numbered trails, EN names']; word = 'bennett'; ad = [7] * 7; bd = [1, 2, 3, 4, 5, 6, 7]
rd = d_read(items, ad, bd); say('  G planted: item 7 letters 1-7 reads "%s", longest word %d (need bennett, 7)' % (rd, lexscore(rd))); ok_all &= (rd == 'bennett' and lexscore(rd) == 7)
say('  ALL CONTROLS PASSED' if ok_all else '  A CONTROL FAILED')

# ------------------------------------------------------------------ details
say('\nDETAILS')
say('1. Which string values are BioSki post codes:')
for nm in UNSIGNED:
    v = STR[nm][0]
    say('   %-7s snowshoe posts: %s | ski posts by last two digits: %s | ski posts as printed: %s' % (nm, [int(x) for x in v if x in SNOW_POST], [int(x) for x in v if (100 + x) in SKI_POST or x == 50], [int(x) for x in v if x in SKI_POST]))
say('2. The ten LU trails against the strings (the string laid on trails 1-9):')
say('   no  length  10m(up) 10m(cut) 100m |  EN  FR SUM DIFF')
for i, (n, en, fr, L) in enumerate(LU):
    s = ('%3d %3d %3d %3d' % (EN[i], FR[i], EN[i] + FR[i], abs(EN[i] - FR[i]))) if i < 9 else '  -   -   -   -'
    say('   %2d  %5d   %4d    %4d   %3d  | %s   %s' % (n, L, half_up(L / 10), L // 10, half_up(L / 100), s, en))
for nm in UNSIGNED:
    v = STR[nm][0]
    say('   %-7s values equal to an LU length: in 10 m (half up) %s; in 10 m (cut) %s; in 100 m %s' % (nm, [int(x) for x in v if x in [half_up(L / 10) for L in lu_m]],
        [int(x) for x in v if x in [L // 10 for L in lu_m]], [int(x) for x in v if x in [half_up(L / 100) for L in lu_m]]))

cells_sorted = sorted(cells, key=lambda c: (c['p'], -c['score']))
with open(os.path.join(OUT, 'cells.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['test', 'what', 'string', 'score', 'null_mean', 'p', 'note']); w.writeheader(); w.writerows(cells_sorted)
say('\nCELLS: %d looks.' % len(cells))
for thr in (0.05, 0.01, 0.001):
    say('  p < %.3f: %d cells (about %.1f by chance if independent)' % (thr, sum(c['p'] < thr for c in cells), thr * len(cells)))
say('  by test: %s' % {t: (n, min(c['p'] for c in cells if c['test'] == t)) for t, n in collections.Counter(c['test'] for c in cells).items()})
say('\nTop 25 cells by p:')
for c in cells_sorted[:25]:
    say('  p=%.4f  score %.2f (chance mean %.2f)  [%s] %s | %s | %s' % (c['p'], c['score'], c['null_mean'], c['string'], c['test'], c['what'][:150], c['note'][:90]))
open(os.path.join(OUT, 'report.txt'), 'w').write('\n'.join(rep) + '\n')
