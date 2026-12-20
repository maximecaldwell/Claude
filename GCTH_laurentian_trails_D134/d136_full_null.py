#!/usr/bin/env python3
"""D136: Sudbury leaf numbers vs the Rainbow Routes trails
(2025 Trail Guide EN+FR, rainbowroutes.com trail pages, City of Greater Sudbury routes layer).
Run from this folder: python3 d136.py  -> out3/cells.csv, out3/report.txt"""
import json, math, os, re, csv, unicodedata, collections
import numpy as np
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__)); RAW3 = os.path.join(HERE, 'raw3'); OUT = os.path.join(HERE, 'out3_full_null')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261219)
NNULL = 20000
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
    pool = np.array(sorted(set(int(x) for x in pool))); return lambda X: np.isin(np.abs(X), pool).sum(1)
def B_one(X, P):
    N, k = X.shape; best = np.zeros(N, int)
    for off in range(-(k - 1), len(P)):
        idx = np.arange(k) + off; ok = (idx >= 0) & (idx < len(P)); cur = np.zeros(N, int)
        for i in range(k):
            cur = np.where(X[:, i] == P[idx[i]], cur + 1, 0) if ok[i] else np.zeros(N, int); best = np.maximum(best, cur)
    return best
def B_fn(P):
    P = np.array([int(x) for x in P]); return lambda X: np.maximum(B_one(X, P), B_one(X, P[::-1]))
def C_exact(V):
    V = np.array([int(v) for v in V]); return lambda X: np.maximum((X == V).sum(1), (X == V[::-1]).sum(1))
def E_fn(Q, Ltot, unit, tol=25.0):
    Q = np.sort(np.array(Q, float))
    def f(X):
        if len(Q) == 0: return np.zeros(len(X))
        cum = np.cumsum(X * unit, 1).astype(float)
        d = np.min(np.abs(cum[:, :, None] - Q[None, None, :]), axis=2)
        return ((d <= tol) & (cum >= -tol) & (cum <= Ltot + tol)).sum(1)
    return f
def whole_fn(lengths_m, unit):   # value x unit equals a whole length, within 5 % (or half a unit)
    tab = np.zeros(400, bool)
    for v in range(1, 400): tab[v] = any(abs(v * unit - L) <= max(0.05 * L, unit / 2) for L in lengths_m)
    return lambda X: tab[np.clip(np.abs(X), 0, 399)].sum(1)
def half_up(x): return int(math.floor(x + 0.5))
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', (s or '').lower()) if 'a' <= c <= 'z')

# ================================================================== 1. the 2025 Trail Guide (EN and FR PDFs)
def pages(fn): return open(os.path.join(RAW3, fn), encoding='utf-8').read().split('\f')
gEN, gFR = pages('guide_EN.txt'), pages('guide_FR.txt')
def field(t, label):
    m = re.search(r'(?:%s)\s*:\s*(.*?)(?=\n\s*\n)' % label, t, re.S); return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
def kms(s): return [float(x.replace(',', '.')) for x in re.findall(r'(\d+(?:[.,]\d+)?)\s*km', s)]
def title(t, stop):
    ls = [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')]
    k = [j for j, x in enumerate(ls) if re.match(stop, x)]; k = k[0] if k else None
    if k is None:   # pages 51-52 have no field block: the title is the line holding the number
        return next(x for x in ls if re.match(r'^\d{3}\s*:', x))
    return ' '.join(x for x in ls[2:k] if x and x not in ('Completed', 'Achevé'))
GUIDE = []
for i in range(9, 52):
    te, tf = gEN[i], gFR[i]
    ten, tfr = title(te, r'^Location\s*:'), title(tf, r'^Lieu\s*:')
    num = int(re.search(r'(\d{3})\s*:', ten).group(1)); assert num == int(re.search(r'(\d{3})\s*:', tfr).group(1)) == i - 8
    name_en = re.sub(r'\s+', ' ', re.sub(r'\d{3}\s*:', '', ten)).strip(); name_fr = re.sub(r'\s+', ' ', re.sub(r'\d{3}\s*:', '', tfr)).strip()
    area = re.sub(r'\s+', ' ', te.strip().split('\n')[0]).strip()
    if area.startswith('Garson'): area = 'Garson Area'
    if num >= 42: area = 'Greater Sudbury Area'   # page 51 (042) carries a left-over "Walden Area" header; the contents page lists 042-043 apart from Walden
    le, lf = kms(field(te, 'Length')), kms(field(tf, 'Longueur')); assert le == lf, (num, le, lf)
    acc = field(te, 'Trail Access'); accn = [int(x) for x in re.findall(r'(?<![\d.])\d+(?![\d.]|\s*km|th)', acc)]
    GUIDE.append(dict(num=num, page=i + 1, en=name_en, fr=name_fr, area=area, km=le, access=acc, accn=accn,
                      allnum=sorted(set(int(x) for x in re.findall(r'(?<![\d.,])\d+(?![\d.,])', te + tf)))))
say('2025 Trail Guide: %d numbered entries (001-043), pages %d-%d; EN and FR lengths agree on every page.' % (len(GUIDE), GUIDE[0]['page'], GUIDE[-1]['page']))
for g in GUIDE: say('   %03d p.%d  %-22s %-58s | %-60s | km %s | access numbers %s' % (g['num'], g['page'], g['area'][:22], g['en'][:58], g['fr'][:60], g['km'], g['accn']))
AREAS = []
for g in GUIDE:
    if not AREAS or AREAS[-1][0] != g['area']: AREAS.append([g['area'], []])
    AREAS[-1][1].append(g)
say('Guide areas in order (%d): %s' % (len(AREAS), [(a, len(v)) for a, v in AREAS]))
NINE_AREAS = AREAS[:9]; assert len(AREAS) == 10 and AREAS[9][0].startswith('Greater')
mapnums = sorted(set(int(x) for x in re.findall(r'(?<![\d.])\d+(?![\d.])', gEN[7] + gEN[8])) - set(range(0, 42)))   # 0-41 there are the trail markers themselves
mapnums = [x for x in mapnums if x < 1000]
say('Numbers printed on the Greater Sudbury Trails map spread (guide pp. 8-9): %s' % mapnums)

# ================================================================== 2. rainbowroutes.com trail pages
site = json.load(open(os.path.join(RAW3, 'rr1_page_texts.json')))
SITE = []
for slug in sorted(site):
    txt = site[slug] if isinstance(site[slug], str) else json.dumps(site[slug])
    m = re.search(r'Length\s*:?\s*(.{0,160})', txt)
    if m:
        k = kms(m.group(1))
        if k: SITE.append((slug, k))
say('rainbowroutes.com: %d trail pages with a printed "Length" line.' % len(SITE))
say('   ' + '; '.join('%s %s' % (s.replace('.html', ''), k) for s, k in SITE))

# ================================================================== 3. City of Greater Sudbury routes layer (293 routes)
city = json.load(open(os.path.join(RAW3, 'rr3_city_routes_all.geojson')))['features']
def lines_of(f):
    g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    return [LineString([T.transform(x, y) for x, y in p]) for p in parts if len(p) >= 2]
CITY = []
for f in city:
    p = f['properties']; ls = lines_of(f); L = sum(l.length for l in ls)
    CITY.append(dict(oid=p['OBJECTID'], en=p['Name_EN'] or '', fr=p['Name_FR'] or '', route=p['ROUTENAME'] or '', cat=p['Category_EN'] or '', des=p['Designation'] or '',
                     km=p['Length_km'] or L / 1000, L=L, lines=ls))
CITY_ROW = list(CITY); CITY = sorted(CITY, key=lambda c: c['oid'])
TRAILCAT = [c for c in CITY if c['cat'] == 'Trail']
say('City routes layer: %d routes, OBJECTID %d-%d; category Trail: %d routes, %.1f km' % (len(CITY), CITY[0]['oid'], CITY[-1]['oid'], len(TRAILCAT), sum(c['L'] for c in TRAILCAT) / 1000))
byname = collections.defaultdict(list)
for c in CITY:
    if c['en'] and c['en'] != 'Connector': byname[c['en']].append(c)
multi = {k: v for k, v in byname.items() if len(v) >= 3}
say('   named routes drawn in 3+ segments: %s' % {k: len(v) for k, v in sorted(multi.items(), key=lambda kv: -len(kv[1]))})
say('   drawn in exactly nine segments: %s' % [k for k, v in byname.items() if len(v) == 9])

# ================================================================== A value hits
first_km = [g['km'][0] for g in GUIDE if g['km']]; all_km = sorted(set(k for g in GUIDE for k in g['km'])); site_km = sorted(set(k for _, ks in SITE for k in ks))
def d12(km): return int(('%.3f' % km).split('.')[1][:2])
POOLS_A = {
    'guide numbers 001-043': range(1, 44), 'guide page numbers of the trail pages (10-52)': range(10, 53),
    'guide lengths, km x 10 (all printed lengths)': [half_up(k * 10) for k in all_km], 'guide lengths, km x 100': [half_up(k * 100) for k in all_km],
    'guide lengths, whole km': [int(k) for k in all_km if k >= 1], 'guide trail-access street numbers': [n for g in GUIDE for n in g['accn']],
    'guide trail-access street numbers, last two digits': [n % 100 for g in GUIDE for n in g['accn'] if n >= 100],
    'numbers on the guide map spread (highways, regions)': mapnums,
    'every whole number printed on any guide trail page (EN+FR)': [n for g in GUIDE for n in g['allnum']],
    'website lengths, km x 10': [half_up(k * 10) for k in site_km], 'website lengths, km x 100': [half_up(k * 100) for k in site_km],
    'City all 293 routes: length in 10 m units': [half_up(c['L'] / 10) for c in CITY], 'City all routes: length in 100 m units': [half_up(c['L'] / 100) for c in CITY],
    'City all routes: first two decimals of km': [d12(c['km']) for c in CITY],
    'City Trail-category routes: length in 10 m units': [half_up(c['L'] / 10) for c in TRAILCAT], 'City Trail-category routes: length in 100 m units': [half_up(c['L'] / 100) for c in TRAILCAT],
    'City Trail-category routes: first two decimals of km': [d12(c['km']) for c in TRAILCAT],
    'City OBJECTIDs as they stand': [c['oid'] for c in CITY], 'City OBJECTIDs, last two digits': [c['oid'] % 100 for c in CITY],
    'City named-trail totals (segments summed): 100 m units': [half_up(sum(c['L'] for c in v) / 100) for v in byname.values()],
    'City named-trail totals: 10 m units': [half_up(sum(c['L'] for c in v) / 10) for v in byname.values()],
}
for lb, pool in POOLS_A.items(): run_cell('A value hits', lb, A_fn(pool), UNSIGNED)

# ================================================================== B in-order runs
gsorted = sorted(GUIDE, key=lambda g: norm(g['en']))
POOLS_B = {
    'guide order: first length km x 10': [half_up(g['km'][0] * 10) if g['km'] else -1 for g in GUIDE],
    'guide order: first length km x 100': [half_up(g['km'][0] * 100) if g['km'] else -1 for g in GUIDE],
    'guide order: every printed length km x 10': [half_up(k * 10) for g in GUIDE for k in g['km']],
    'guide alphabetical by EN name: first length km x 10': [half_up(g['km'][0] * 10) if g['km'] else -1 for g in gsorted],
    'guide alphabetical by EN name: guide number': [g['num'] for g in gsorted],
    'guide alphabetical by FR name: guide number': [g['num'] for g in sorted(GUIDE, key=lambda g: norm(g['fr']))],
    'guide order: first trail-access street number': [g['accn'][0] if g['accn'] else -1 for g in GUIDE],
    'website alphabetical: first length km x 10': [half_up(ks[0] * 10) for _, ks in SITE],
    'City OBJECTID order: length 10 m units': [half_up(c['L'] / 10) for c in CITY], 'City OBJECTID order: length 100 m units': [half_up(c['L'] / 100) for c in CITY],
    'City OBJECTID order: first two decimals of km': [d12(c['km']) for c in CITY],
    'City layer row order: length 10 m units': [half_up(c['L'] / 10) for c in CITY_ROW], 'City layer row order: length 100 m units': [half_up(c['L'] / 100) for c in CITY_ROW],
}
for lb, P in POOLS_B.items(): run_cell('B in-order run', lb, B_fn(P), MAIN + ['SDIF', 'stepEN', 'stepFR'])
for u, ul in ((10, '10 m'), (100, '100 m')):   # one look per string: best run inside any single multi-segment trail
    seqs = [np.array([half_up(c['L'] / u) for c in v]) for v in multi.values()]
    run_cell('B in-order run', 'best run inside the segments of any one City trail drawn in 3+ segments (%s units, %d trails)' % (ul, len(seqs)),
             lambda X, seqs=seqs: np.max([np.maximum(B_one(X, s), B_one(X, s[::-1])) for s in seqs], axis=0), MAIN)

# ================================================================== C nine-part objects
say('\nNINE-PART OBJECT: the guide sorts its trails into nine areas (then a tenth "Greater Sudbury Area" heading for the two umbrella entries 042, 043).')
area_tot = [sum(g['km'][0] for g in v if g['km']) for a, v in NINE_AREAS]
NINE = {
    'guide nine areas: number of trails in each': [len(v) for a, v in NINE_AREAS],
    'guide nine areas: first guide number in each': [v[0]['num'] for a, v in NINE_AREAS], 'guide nine areas: last guide number in each': [v[-1]['num'] for a, v in NINE_AREAS],
    'guide nine areas: first page of each': [v[0]['page'] for a, v in NINE_AREAS],
    'guide nine areas: summed first lengths, km x 10': [half_up(t * 10) for t in area_tot], 'guide nine areas: summed first lengths, whole km': [half_up(t) for t in area_tot],
    'guide nine areas: first decimal of summed km': [int(('%.1f' % t).split('.')[1]) for t in area_tot],
    'guide nine areas: length of the first trail, km x 10': [half_up(v[0]['km'][0] * 10) for a, v in NINE_AREAS],
    'guide nine areas: letters in the area name': [len(norm(a.replace(' Area', ''))) for a, v in NINE_AREAS],
}
for lb, V in NINE.items(): say('   %-58s %s' % (lb, V))
say('   %-58s %s' % ('nine areas', [a for a, v in NINE_AREAS]))
for lb, V in NINE.items():
    run_cell('C nine sections', lb + ' (laid position on position)', C_exact(V), MAIN + ['SDIF'])
    run_cell('C nine sections', lb + ' (any order)', A_fn(V), MAIN)
# group i picks a trail inside area i (value = position in the area, or the guide number must fall in area i)
def in_area(X):
    lo = np.array([v[0]['num'] for a, v in NINE_AREAS]); hi = np.array([v[-1]['num'] for a, v in NINE_AREAS])
    return np.maximum(((X >= lo) & (X <= hi)).sum(1), ((X[:, ::-1] >= lo) & (X[:, ::-1] <= hi)).sum(1))
def pos_area(X):
    n = np.array([len(v) for a, v in NINE_AREAS]); return np.maximum(((X >= 1) & (X <= n)).sum(1), ((X[:, ::-1] >= 1) & (X[:, ::-1] <= n)).sum(1))
run_cell('C nine sections', 'group i is a guide number that falls inside area i', in_area, MAIN)
run_cell('C nine sections', 'group i is a valid position (1..n) inside area i', pos_area, MAIN)
# the City's one nine-segment trail (already scored in D134) laid again for the record, plus windows of nine on longer lists
ll = [c for c in CITY if c['en'] == 'Lake Laurentian Loop']
for lb, V in (('City Lake Laurentian Loop, nine segments: 10 m units', [half_up(c['L'] / 10) for c in ll]), ('City Lake Laurentian Loop, nine segments: 100 m units', [half_up(c['L'] / 100) for c in ll]),
              ('City Lake Laurentian Loop, nine segments: first two decimals of km', [d12(c['km']) for c in ll]),
              ('City Lake Laurentian Loop, nine segments: decimals 2-3 of km', [int(('%.3f' % c['km']).split('.')[1][1:3]) for c in ll]),
              ('City Lake Laurentian Loop, nine segments: third decimal of km', [int(('%.3f' % c['km']).split('.')[1][2]) for c in ll])):
    run_cell('C nine sections', lb + ' (repeat of D134)', C_exact(V), MAIN)
for lb, seq in (('guide numbers 001-043, first length km x 10', POOLS_B['guide order: first length km x 10']), ('guide alphabetical, guide number', POOLS_B['guide alphabetical by EN name: guide number'])):
    seq = np.array(seq)
    run_cell('C nine sections', 'best window of nine consecutive entries: ' + lb, lambda X, seq=seq: np.max([np.maximum((X == seq[s:s + 9]).sum(1), (X == seq[s:s + 9][::-1]).sum(1)) for s in range(len(seq) - 8)], axis=0), MAIN)

# ================================================================== D whole lengths, E legs
glen = sorted(set(k * 1000 for k in all_km)); slen = sorted(set(k * 1000 for k in site_km))
for u in (10, 100, 1000):
    run_cell('D whole length', 'value x %d m equals a full printed guide length (5%%)' % u, whole_fn(glen, u), UNSIGNED)
    run_cell('D whole length', 'value x %d m equals a full printed website length (5%%)' % u, whole_fn(slen, u), UNSIGNED)
    run_cell('D whole length', 'value x %d m equals the mapped total of a City named trail (5%%)' % u, whole_fn([sum(c['L'] for c in v) for v in byname.values()], u), UNSIGNED)
# guide-order relation: the string value at position i against guide trail i..i+8 lengths is covered by C windows above.
for u in (10, 100):
    Qs = []
    for k, v in multi.items():
        cum = np.cumsum([c['L'] for c in v]); Qs.append((cum, cum[-1])); Qs.append((np.cumsum([c['L'] for c in v][::-1]), cum[-1]))
    run_cell('E nine successive legs', 'best of any City trail drawn in 3+ segments: legs of value x %d m stop on segment breaks (25 m)' % u,
             lambda X, Qs=Qs, u=u: np.max([E_fn(q[:-1], L, u)(X) for q, L in Qs], axis=0), MAIN + ['SDIF'])
for k in ('Junction Creek Waterway Park', 'Bell Park Interior Trails', 'The Great Trail', 'The Great Trail/Junction Creek Waterway Park', 'Gerry Montpellier Trail'):
    v = multi[k]; cum = np.cumsum([c['L'] for c in v])
    for u in (10, 100):
        run_cell('E nine successive legs', 'City %s (%d segments, %.1f km): legs of value x %d m stop on segment breaks' % (k, len(v), cum[-1] / 1000, u), E_fn(cum[:-1], cum[-1], u), MAIN)
# guide lengths as successive legs: string values as running total against running total of guide lengths in guide order
gcum = np.cumsum([g['km'][0] * 1000 for g in GUIDE if g['km']])
for u in (100, 1000):
    run_cell('E nine successive legs', 'running total of value x %d m lands on the running total of guide lengths in guide order (25 m)' % u, E_fn(gcum, gcum[-1], u), MAIN)

# ================================================================== F coordinates, city-wide
LA0, LA1, LO0, LO1 = 46.15, 46.95, -81.75, -80.35; DLA, DLO = 0.0001, 0.0001
nla = int(round((LA1 - LA0) / DLA)) + 1; nlo = int(round((LO1 - LO0) / DLO)) + 1
MASK = np.zeros((nla, nlo), bool); Tinv = Transformer.from_crs(32617, 4326, always_xy=True)
mla = 30.0 / 111200.0; mlo = 30.0 / (111320.0 * math.cos(math.radians(46.5)))
ks_la = int(math.ceil(mla / DLA)); ks_lo = int(math.ceil(mlo / DLO))
stamp = [(a, b) for a in range(-ks_la, ks_la + 1) for b in range(-ks_lo, ks_lo + 1) if (a * DLA / mla) ** 2 + (b * DLO / mlo) ** 2 <= 1.0 + 1e-9]
for c in TRAILCAT:
    for l in c['lines']:
        ds = np.arange(0, l.length + 4, 4.0); pts = [l.interpolate(float(d)) for d in ds]
        lon, lat = Tinv.transform([p.x for p in pts], [p.y for p in pts])
        i = np.rint((np.array(lat) - LA0) / DLA).astype(int); j = np.rint((np.array(lon) - LO0) / DLO).astype(int)
        for a, b in stamp:
            ii, jj = i + a, j + b; ok = (ii >= 0) & (ii < nla) & (jj >= 0) & (jj < nlo); MASK[ii[ok], jj[ok]] = True
say('\nF: City Trail-category routes (%d), 30 m either side, cover %.2f%% of the city-wide box %.2f-%.2f N, %.2f-%.2f W' % (len(TRAILCAT), 100 * MASK.mean(), LA0, LA1, -LO1, -LO0))
tlines = [l for c in TRAILCAT for l in c['lines']]; towner = [c for c in TRAILCAT for l in c['lines']]; tree = STRtree(tlines)
def nearest(lat, lon):
    x, y = T.transform(lon, lat); k = tree.nearest(Point(x, y)); return tlines[k].distance(Point(x, y)), towner[k]
def on_trail(lat, lon):
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    i = np.rint((lat - LA0) / DLA).astype(int); j = np.rint((lon - LO0) / DLO).astype(int)
    ok = (i >= 0) & (i < nla) & (j >= 0) & (j < nlo); r = np.zeros(lat.shape, bool); r[ok] = MASK[i[ok], j[ok]]; return r
def digits_of(arr): return [int(c) for v in arr for c in str(abs(int(v)))]
def windows(digs): return np.array([int(''.join(map(str, digs[s:s + w]))) / 10 ** w for w in (3, 4, 5) for s in range(len(digs) - w + 1)])
def F1_count(a, b, deg):
    LAT, LON = np.meshgrid(46 + windows(digits_of(a)), -(deg + windows(digits_of(b))), indexing='ij'); return int(on_trail(LAT, LON).sum())
def dms_lists(a, b, deg):
    a = np.abs(a); b = np.abs(b); lat = []; lon = []
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            if a[i] < 60 and b[j] < 60:
                if a[i + 1] < 60 and b[j + 1] < 60: lat.append(46 + a[i] / 60 + a[i + 1] / 3600); lon.append(-(deg + b[j] / 60 + b[j + 1] / 3600))
                lat.append(46 + (a[i] + a[i + 1] / 100) / 60); lon.append(-(deg + (b[j] + b[j + 1] / 100) / 60))
    return lat, lon
def F1_dms(a, b, deg):
    lat, lon = dms_lists(a, b, deg); return int(on_trail(lat, lon).sum()) if lat else 0
NF = NNULL; anyhit = np.zeros(NF, bool); realhits = 0
for deg in (80, 81):
    for sa in MAIN:
        for sb in MAIN:
            for tn, fn in (('digit windows 46.x N / %d.x W' % deg, F1_count), ('groups as deg-min-sec or deg-decimal-min, %d W' % deg, F1_dms)):
                real = fn(STR[sa][0], STR[sb][0], deg); nulls = np.array([fn(STR[sa][1][k], STR[sb][1][k], deg) for k in range(NF)]); anyhit |= nulls > 0; realhits += real
                cells.append(dict(test='F coordinates', what='%s: lat from %s, lon from %s' % (tn, sa, sb), string=sa + '/' + sb, score=real,
                                  null_mean=round(float(nulls.mean()), 3), p=float((nulls >= real).mean()), note='reads within 30 m of a City Trail-category route'))
say('   real strings: %d on-trail reads over all pairings; random keys with at least one on-trail read in some pairing: %.0f%%' % (realhits, 100 * anyhit.mean()))
for deg in (80, 81):
    for sa in MAIN:
        for sb in MAIN:
            da, db = digits_of(STR[sa][0]), digits_of(STR[sb][0])
            for wa in (3, 4, 5):
                for i in range(len(da) - wa + 1):
                    for wb in (3, 4, 5):
                        for j in range(len(db) - wb + 1):
                            lat = 46 + int(''.join(map(str, da[i:i + wa]))) / 10 ** wa; lon = -(deg + int(''.join(map(str, db[j:j + wb]))) / 10 ** wb)
                            if on_trail([lat], [lon])[0]:
                                d, c = nearest(lat, lon); say('      digits %s[%d:%d] / %s[%d:%d] -> %.5f, %.5f  %.0f m from City #%d %s (%s)' % (sa, i, i + wa, sb, j, j + wb, lat, lon, d, c['oid'], c['en'], c['des']))
            lat, lon = dms_lists(STR[sa][0], STR[sb][0], deg)
            for la, lo in zip(lat, lon):
                if on_trail([la], [lo])[0]:
                    d, c = nearest(la, lo); say('      groups %s / %s (%d W) -> %.5f, %.5f  %.0f m from City #%d %s (%s)' % (sa, sb, deg, la, lo, d, c['oid'], c['en'], c['des']))

# ================================================================== G names
from wordfreq import top_n_list
LEX = set(w for w in top_n_list('en', 40000) + top_n_list('fr', 40000) if len(w) >= 5 and w.isalpha())
def lexscore(read):
    best = 0
    for i in range(len(read)):
        for j in range(i + 5, len(read) + 1):
            if '_' not in read[i:j] and read[i:j] in LEX: best = max(best, j - i)
    return best
def the_score(read): return int(read.startswith('the') or read.startswith('le') or read.startswith('la'))
def pair_read(items, A, B, zero10):   # A picks the item, B picks the letter
    out = ''
    for x, y in zip(A, B):
        x, y = abs(int(x)), abs(int(y))
        if zero10: x = 10 if x == 0 else x; y = 10 if y == 0 else y
        out += items[x - 1][y - 1] if 1 <= x <= len(items) and items[x - 1] and 1 <= y <= len(items[x - 1]) else '_'
    return out
def strip_fr(s): return re.sub(r"^(sentier menant (du|de la|de l’|de)|sentier (historique )?(du|de la|de l’|de|des)?|promenade (du)?|piste cyclable|passerelle (du)?|tour (du)?|boucle (du)?|parc riverain (du)?)\s*", '', s.lower()).strip()
def strip_en(s): return re.sub(r'\s*(trail|walkway|path|boardwalk|cycling path)$', '', s.lower()).strip()
LISTS = {
    'guide 001-043, EN names': [norm(g['en']) for g in GUIDE], 'guide 001-043, FR names': [norm(g['fr']) for g in GUIDE],
    'guide 001-043, FR names without the leading "Sentier du/de..."': [norm(strip_fr(g['fr'])) for g in GUIDE],
    'guide alphabetical, EN names': [norm(g['en']) for g in gsorted],
    'guide nine areas, EN': [norm(a.replace(' Area', '')) for a, v in NINE_AREAS],
    'website trail pages, alphabetical': [norm(s.replace('.html', '').replace('-', ' ')) for s, _ in SITE],
    'City routes by OBJECTID, EN name': [norm(c['en']) for c in CITY], 'City routes by OBJECTID, FR name': [norm(c['fr']) for c in CITY],
    'City routes in layer row order, EN name': [norm(c['en']) for c in CITY_ROW],
    'City Trail-category routes by OBJECTID, EN name': [norm(c['en']) for c in TRAILCAT],
    'City distinct trail names, alphabetical': sorted(set(norm(c['en']) for c in CITY if c['en'] and c['en'] != 'Connector')),
}
NG = 4000
say('\nG name reads (real strings; "_" = nothing there to read):')
def addG(what, tag, real, nullreads):
    sc = lexscore(real); ns = np.array([lexscore(r) for r in nullreads]); th = the_score(real); nt = np.array([the_score(r) for r in nullreads])
    say('   %-56s | %-40s -> %-18s (longest word %d; starts the/le/la: %s)' % (what[:56], tag, real, sc, 'yes' if th else 'no'))
    cells.append(dict(test='G name reads', what=what + ' | ' + tag + ' | word of 5+', string=tag, score=sc, null_mean=round(float(ns.mean()), 3), p=float((ns >= sc).mean()) if sc else 1.0, note='read ' + real))
    cells.append(dict(test='G name reads', what=what + ' | ' + tag + ' | starts the/le/la', string=tag, score=th, null_mean=round(float(nt.mean()), 3), p=float((nt >= th).mean()) if th else 1.0, note='read ' + real))
READS = {}
for lb, items in LISTS.items():
    stream = ''.join(items)
    for rn, A, B, dig in (('D1 EN digit=item, FR digit=letter', 'EN', 'FR', True), ('D2 FR digit=item, EN digit=letter', 'FR', 'EN', True),
                          ('Z1 EN group=item, FR group=letter', 'EN', 'FR', False), ('Z2 FR group=item, EN group=letter', 'FR', 'EN', False)):
        f = (lambda a, b: pair_read(items, digits_of(a), digits_of(b), True)) if dig else (lambda a, b: pair_read(items, a, b, False))
        r = f(STR[A][0], STR[B][0]); READS[(lb, rn)] = r
        addG(lb, rn, r, [f(STR[A][1][k], STR[B][1][k]) for k in range(NG)])
    for nm in MAIN:
        f3 = lambda v: ''.join(items[x - 1][0] if 1 <= x <= len(items) and items[x - 1] else '_' for x in np.abs(v))
        addG(lb, '%s value = nth item, take initial' % nm, f3(STR[nm][0]), [f3(STR[nm][1][k]) for k in range(NG)])
        f2 = lambda v: ''.join(stream[x - 1] if 1 <= x <= len(stream) else '_' for x in np.abs(v))
        addG(lb, '%s value = nth letter of the list' % nm, f2(STR[nm][0]), [f2(STR[nm][1][k]) for k in range(NG)])
        f1 = lambda v: ''.join(items[(10 if d == 0 else d) - 1][0] if (10 if d == 0 else d) <= len(items) and items[(10 if d == 0 else d) - 1] else '_' for d in digits_of(v))
        addG(lb, '%s digit = item, take initial' % nm, f1(STR[nm][0]), [f1(STR[nm][1][k]) for k in range(NG)])
# which single guide trail fits a string best: group i = i-th letter position in that trail's name; family-wide over 43 EN + 43 FR names
def best_name(v, names):
    return max((lexscore(''.join(n[x - 1] if 1 <= x <= len(n) else '_' for x in np.abs(v))), n) for n in names)
allnames = LISTS['guide 001-043, EN names'] + LISTS['guide 001-043, FR names']
for nm in MAIN:
    real = best_name(STR[nm][0], allnames); ns = np.array([best_name(STR[nm][1][k], allnames)[0] for k in range(1500)])
    say('   best single guide trail name for %s: "%s" in %s' % (nm, ''.join(real[1][x - 1] if 1 <= x <= len(real[1]) else '_' for x in np.abs(STR[nm][0])), real[1]))
    cells.append(dict(test='G name reads', what='best single guide trail name (86 names): value = letter position in the name, word of 5+', string=nm, score=real[0], null_mean=round(float(ns.mean()), 3),
                      p=float((ns >= real[0]).mean()) if real[0] else 1.0, note='family-wide over all names'))

# ================================================================== controls
say('\nControls:'); ok_all = True
P = [x for x in POOLS_B['guide order: first length km x 10'][2:11]]; plant = np.array(P)[None, :]
a, b = A_fn(POOLS_A['guide lengths, km x 10 (all printed lengths)'])(plant)[0], B_fn(POOLS_B['guide order: first length km x 10'])(plant)[0]
say('  A/B planted from guide trails 003-011 (km x 10 = %s): %d %d (need 9 9)' % (P, a, b)); ok_all &= (a == 9 and b == 9)
V = NINE['guide nine areas: first page of each']; c = C_exact(V)(np.array(V)[None, :])[0]; c2 = C_exact(V)(np.array(V[::-1])[None, :])[0]
say('  C planted from the nine area first pages, forwards and backwards: %d %d (need 9 9)' % (c, c2)); ok_all &= (c == 9 and c2 == 9)
v = multi['Junction Creek Waterway Park']; cum = np.cumsum([x['L'] for x in v]); plant = np.array([half_up(x['L'] / 10) for x in v[:9]])[None, :]
sc = E_fn(cum[:-1], cum[-1], 10)(plant)[0]; say('  E planted from the first nine JCWP segments: %d stops on segment breaks (need 9)' % sc); ok_all &= sc >= 9
sc = whole_fn(glen, 100)(np.array([[37, 35, 23, 28, 18, 8, 7, 5, 99]]))[0]; say('  D planted (3.7 3.5 2.3 2.8 1.8 0.8 0.7 0.5 km and a dud): %d (need 8)' % sc); ok_all &= sc == 8
l = next(c for c in TRAILCAT if c['en'] == 'Bell Grove')['lines'][0]; p = l.interpolate(l.length / 2); lon, lat = Tinv.transform(p.x, p.y)
r = bool(on_trail([lat], [lon])[0]); r2 = bool(on_trail([lat + 0.002], [lon])[0])
say('  F planted: midpoint of Bell Grove on trail: %s; a point 220 m north of it (in the lake): %s (need True False)' % (r, r2)); ok_all &= (r and not r2)
items = LISTS['guide 001-043, EN names']; rd = pair_read(items, [37] * 6, [1, 2, 3, 4, 5, 6], False); say('  G planted: item 37 letters 1-6 reads "%s", longest word %d (need copper, 6)' % (rd, lexscore(rd))); ok_all &= (rd == 'copper' and lexscore(rd) == 6)
say('  ALL CONTROLS PASSED' if ok_all else '  A CONTROL FAILED')

# ================================================================== details
say('\nDETAILS')
say('1. Each string value read as a guide number (001-043):')
gby = {g['num']: g for g in GUIDE}
for nm in MAIN:
    say('   %-5s %s' % (nm, ' | '.join('%d %s' % (x, (gby[x]['en'] + ' ' + str(gby[x]['km'])) if x in gby else '-') for x in np.abs(STR[nm][0]))))
say('2. Each string value read as a guide page number:')
pby = {g['page']: g for g in GUIDE}
for nm in MAIN:
    say('   %-5s %s' % (nm, ' | '.join('%d %s' % (x, pby[x]['en'] if x in pby else '-') for x in np.abs(STR[nm][0]))))
say('3. Values equal to a printed guide length:')
for nm in UNSIGNED:
    v = np.abs(STR[nm][0])
    say('   %-7s km x 10: %s | km x 100: %s | whole km: %s' % (nm, [int(x) for x in v if x in POOLS_A['guide lengths, km x 10 (all printed lengths)']],
        [int(x) for x in v if x in POOLS_A['guide lengths, km x 100']], [int(x) for x in v if x in POOLS_A['guide lengths, whole km']]))
say('4. Values that appear on the guide map spread: ' + '; '.join('%s %s' % (nm, [int(x) for x in np.abs(STR[nm][0]) if x in mapnums]) for nm in UNSIGNED))
say('5. Values equal to a trail-access street number: ' + '; '.join('%s %s' % (nm, [(int(x), [g['num'] for g in GUIDE if x in g['accn']]) for x in np.abs(STR[nm][0]) if any(x in g['accn'] for g in GUIDE)]) for nm in MAIN))
say('6. The nine areas against the strings, position on position:')
say('   area                       trails first last page  km  |  EN  FR SUM DIFF')
for i, (a, v) in enumerate(NINE_AREAS):
    say('   %-26s %4d  %4d %4d %4d %5.1f | %3d %3d %3d %3d' % (a, len(v), v[0]['num'], v[-1]['num'], v[0]['page'], area_tot[i], EN[i], FR[i], EN[i] + FR[i], abs(EN[i] - FR[i])))
say('7. SUM/DIFF values against City segment lengths (10 m units), which segments:')
for nm in MAIN:
    v = np.abs(STR[nm][0]); hit = [(int(x), ['#%d %s' % (c['oid'], c['en']) for c in CITY if half_up(c['L'] / 10) == x][:3]) for x in v]
    say('   %-5s %s' % (nm, [(x, h) for x, h in hit if h]))

cells_sorted = sorted(cells, key=lambda c: (c['p'], -c['score']))
with open(os.path.join(OUT, 'cells.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['test', 'what', 'string', 'score', 'null_mean', 'p', 'note']); w.writeheader(); w.writerows(cells_sorted)
say('\nCELLS: %d looks.' % len(cells))
for thr in (0.05, 0.01, 0.001):
    say('  p < %.3f: %d cells (about %.1f by chance if independent)' % (thr, sum(c['p'] < thr for c in cells), thr * len(cells)))
say('  by test: %s' % {t: (n, min(c['p'] for c in cells if c['test'] == t)) for t, n in collections.Counter(c['test'] for c in cells).items()})
say('\nTop 30 cells by p:')
for c in cells_sorted[:30]:
    say('  p=%.4f  score %.2f (chance mean %.2f)  [%s] %s | %s | %s' % (c['p'], c['score'], c['null_mean'], c['string'], c['test'], c['what'][:150], c['note'][:90]))
open(os.path.join(OUT, 'report.txt'), 'w').write('\n'.join(rep) + '\n')
