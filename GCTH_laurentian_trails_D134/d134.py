#!/usr/bin/env python3
"""D134: Sudbury leaf numbers (EN, FR, SUM, DIFF, signed DIFF, steps) vs the Laurentian trail system.
Run from this folder: python3 d134.py   -> writes out/cells.csv, out/report.txt, out/network.json"""
import json, math, os, re, csv, sys, unicodedata, collections, itertools
import numpy as np
from shapely.geometry import LineString, Point, shape, MultiLineString
from shapely.ops import unary_union, linemerge, transform as shp_transform
import shapely
from pyproj import Transformer
import networkx as nx
from scipy.stats import rankdata

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261219)
NNULL = 20000
BOX = (46.425, -80.985, 46.485, -80.895)
T = Transformer.from_crs(4326, 32617, always_xy=True)
Tinv = Transformer.from_crs(32617, 4326, always_xy=True)
rep = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s); rep.append(s)

# ------------------------------------------------------------------ strings and nulls
EN = np.array([6, 2, 76, 37, 3, 25, 69, 4, 20]); FR = np.array([3, 2, 58, 16, 7, 14, 24, 25, 3])
WEN = [1, 1, 2, 2, 1, 2, 2, 1, 2]; WFR = [1, 1, 2, 2, 1, 2, 2, 2, 1]
def rand_shape(widths, n):
    cols = [rng.integers(1, 10, n) if w == 1 else rng.integers(10, 100, n) for w in widths]
    return np.stack(cols, 1)
ENn = rand_shape(WEN, NNULL); FRn = rand_shape(WFR, NNULL)
def steps(a): return np.abs(np.diff(a, axis=-1))
STR = {  # name: (real, null)
    'EN': (EN, ENn), 'FR': (FR, FRn), 'SUM': (EN + FR, ENn + FRn), 'DIFF': (np.abs(EN - FR), np.abs(ENn - FRn)),
    'SDIF': (EN - FR, ENn - FRn), 'stepEN': (steps(EN), steps(ENn)), 'stepFR': (steps(FR), steps(FRn)),
}
MAIN = ['EN', 'FR', 'SUM', 'DIFF']; UNSIGNED = ['EN', 'FR', 'SUM', 'DIFF', 'stepEN', 'stepFR']
assert list(STR['SUM'][0]) == [9, 4, 134, 53, 10, 39, 93, 29, 23] and list(STR['DIFF'][0]) == [3, 0, 18, 21, 4, 11, 45, 21, 17]

cells = []
def run_cell(test, what, fn, names, note=''):
    """fn maps an (N,k) int array to an (N,) score array (higher = more match)."""
    for nm in names:
        real, null = STR[nm]
        s = float(fn(real[None, :])[0]); ns = fn(null)
        p = float((ns >= s - 1e-12).mean())
        cells.append(dict(test=test, what=what, string=nm, score=s, null_mean=round(float(ns.mean()), 3), p=p, note=note))

# ------------------------------------------------------------------ scoring primitives
def A_fn(pool):
    pool = np.array(sorted(set(int(x) for x in pool)))
    return lambda X: np.isin(X, pool).sum(1)
def B_fn(P):
    P = np.array([int(x) for x in P])
    def one(X, P):
        N, k = X.shape; best = np.zeros(N, int)
        for off in range(-(k - 1), len(P)):
            idx = np.arange(k) + off; ok = (idx >= 0) & (idx < len(P))
            cur = np.zeros(N, int)
            for i in range(k):
                if ok[i]: cur = np.where(X[:, i] == P[idx[i]], cur + 1, 0)
                else: cur = np.zeros(N, int)
                best = np.maximum(best, cur)
        return best
    return lambda X: np.maximum(one(X, P), one(X, P[::-1]))
def C_exact(V):
    V = np.array([int(v) for v in V])
    return lambda X: np.maximum((X == V).sum(1), (X == V[::-1]).sum(1))
def C_len(L, unit):
    L = np.array(L, float)
    def f(X):
        def m(Lv): return (np.abs(X * unit - Lv) <= np.maximum(unit, 0.05 * Lv)).sum(1)
        return np.maximum(m(L), m(L[::-1]))
    return f
def C_rank(L):
    L = np.array(L, float); rl = rankdata(L); rl = (rl - rl.mean()) / rl.std()
    def f(X):
        r = rankdata(X, axis=1).astype(float); sd = r.std(1, keepdims=True); sd[sd == 0] = 1
        r = (r - r.mean(1, keepdims=True)) / sd
        return np.abs((r * rl).mean(1))
    return f
def D_fn(J, unit, tol):
    J = np.sort(np.array(J, float)); tab = np.zeros(400, bool)
    for v in range(400):
        tab[v] = len(J) > 0 and np.min(np.abs(v * unit - J)) <= tol and v > 0
    return lambda X: tab[np.clip(np.abs(X), 0, 399)].sum(1)
def E_fn(Q, Ltot, unit, tol=25.0):
    Q = np.sort(np.array(Q, float))
    def f(X):
        cum = np.cumsum(X * unit, 1).astype(float)
        i = np.clip(np.searchsorted(Q, cum), 1, len(Q) - 1) if len(Q) > 1 else np.zeros_like(cum, int)
        if len(Q) == 0: return np.zeros(len(X))
        if len(Q) == 1: d = np.abs(cum - Q[0])
        else: d = np.minimum(np.abs(cum - Q[i - 1]), np.abs(cum - Q[i]))
        return ((d <= tol) & (cum >= -tol) & (cum <= Ltot + tol)).sum(1)
    return f

# ------------------------------------------------------------------ load material, build network
def proj_line(coords): return LineString([T.transform(x, y) for x, y in coords])
m1 = json.load(open(os.path.join(RAW, 'm1_trails.geojson')))['features']
city = json.load(open(os.path.join(RAW, 'm2_city_layer5.geojson')))['features']
trails = {}   # name -> list of projected parts
attr = {}
for f in m1:
    g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    trails[f['properties']['Name_En']] = [proj_line(p) for p in parts]; attr[f['properties']['Name_En']] = f['properties']
cityparts = {}
for f in city:
    g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    cityparts[f['properties']['OBJECTID']] = [proj_line(p) for p in parts if len(p) > 1]
LINK261 = 'City link LLCA-Moonlight (261)'
_m1u = unary_union([p for ps in trails.values() for p in ps])
_lk = unary_union(cityparts[261]).difference(_m1u.buffer(20))
_lk = [g for g in (list(_lk.geoms) if hasattr(_lk, 'geoms') else [_lk]) if g.length > 50]
trails[LINK261] = _lk   # only the stretch of the City link that is not already drawn in the LLCA layer
say('M1 ground lengths (km), checksum against the 7 Oct file:')
glen = {}
for n, ps in trails.items():
    glen[n] = sum(p.length for p in ps)
    say('  %-40s %.2f km  parts %d' % (n, glen[n] / 1000 * 0.9996 ** -1, len(ps)))

SNAP = 15.0
ENDSNAP = 35.0   # trail ends are drawn up to ~33 m short of each other at road crossings and lots
allparts = [(n, i, p) for n, ps in trails.items() for i, p in enumerate(ps)]
extra_pts = collections.defaultdict(list); newgeom = {}
for a, (n, i, p) in enumerate(allparts):
    cs = list(p.coords)
    for end in (0, -1):
        pt = Point(cs[end]); best = None
        for b, (n2, i2, q) in enumerate(allparts):
            if b == a: continue
            d = q.distance(pt)
            if d <= ENDSNAP and (best is None or d < best[0]): best = (d, b, q.interpolate(q.project(pt)))
        if best:
            cs[end] = (best[2].x, best[2].y); extra_pts[best[1]].append(best[2])
    newgeom[a] = cs
def insert_pts(cs, pts):
    line = LineString(cs); items = [(line.project(Point(c)), c) for c in cs] + [(line.project(p), (p.x, p.y)) for p in pts]
    # keep original vertex order stable: sort by arc position (fine for non self-overlapping lines)
    if not pts: return cs
    cum = [0.0]
    for k in range(1, len(cs)): cum.append(cum[-1] + math.dist(cs[k - 1], cs[k]))
    out = list(zip(cum, cs))
    for p in pts:
        best = None
        for k in range(1, len(cs)):
            seg = LineString([cs[k - 1], cs[k]]); d = seg.distance(p)
            if best is None or d < best[0]: best = (d, cum[k - 1] + seg.project(p))
        out.append((best[1], (p.x, p.y)))
    out.sort(key=lambda t: t[0]); return [c for _, c in out]
noded_in = []
for a, (n, i, p) in enumerate(allparts):
    noded_in.append(LineString(insert_pts(newgeom[a], extra_pts.get(a, []))))
U = unary_union(noded_in)
segs = list(U.geoms) if hasattr(U, 'geoms') else [U]
G0 = nx.MultiGraph()
def key(c): return (round(c[0], 2), round(c[1], 2))
for s in segs:
    a, b = key(s.coords[0]), key(s.coords[-1])
    if a == b and s.length < 1: continue
    G0.add_edge(a, b, length=s.length, geom=s)
# cluster nodes closer than SNAP that are junction-ish (degree != 2) so that slivers collapse
special = [n for n in G0.nodes if G0.degree(n) != 2]
parent = {n: n for n in special}
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
for a, b in itertools.combinations(special, 2):
    if math.dist(a, b) <= SNAP: parent[find(a)] = find(b)
clusters = collections.defaultdict(list)
for n in special: clusters[find(n)].append(n)
cmap = {}
for r, ms in clusters.items():
    c = (round(sum(m[0] for m in ms) / len(ms), 2), round(sum(m[1] for m in ms) / len(ms), 2))
    for m in ms: cmap[m] = c
G = nx.MultiGraph()
for a, b, d in G0.edges(data=True):
    a2, b2 = cmap.get(a, a), cmap.get(b, b)
    if a2 == b2 and d['length'] <= 2 * SNAP: continue
    G.add_edge(a2, b2, length=d['length'])
junctions = [n for n in G.nodes if G.degree(n) >= 3]; deadends = [n for n in G.nodes if G.degree(n) == 1]
say('Network: %d nodes, %d edges, %d junctions (degree>=3), %d dead ends, %d components  (7 Oct file: 33 junctions, 11 dead ends)'
    % (G.number_of_nodes(), G.number_of_edges(), len(junctions), len(deadends), nx.number_connected_components(G)))
def ll(n):
    lon, lat = Tinv.transform(n[0], n[1]); return (round(lat, 5), round(lon, 5))
KEYPTS = junctions + deadends
ACCESS = {'P1 main lot': (46.45463, -80.94689), 'P2 2420 South Bay': (46.45956, -80.94187), 'A3 Avery centre': (46.46069, -80.96419),
          'A4 Ida St': (46.43970, -80.97107), 'A5 Camp Sudaca': (46.46994, -80.91344), 'Moonlight lot': (46.47705, -80.90932)}
Gs = nx.Graph()
for a, b, d in G.edges(data=True):
    if not Gs.has_edge(a, b) or Gs[a][b]['length'] > d['length']: Gs.add_edge(a, b, length=d['length'])
nodes_arr = np.array(list(Gs.nodes))
acc_node = {}
for nm, (la, lo) in ACCESS.items():
    x, y = T.transform(lo, la); d = np.hypot(nodes_arr[:, 0] - x, nodes_arr[:, 1] - y); k = int(d.argmin())
    acc_node[nm] = (tuple(nodes_arr[k]), float(d[k])); say('  access %-20s snapped %.0f m' % (nm, d[k]))
dist_from = {}
for nm, (node, off) in acc_node.items():
    dd = nx.single_source_dijkstra_path_length(Gs, node, weight='length')
    dist_from[nm] = sorted(dd[k] for k in KEYPTS if k in dd and dd[k] > 1)

# per-trail pieces, junction positions along each piece
pieces = {}   # label -> (LineString, sorted positions of key points incl. ends, total length)
def chain_parts(ps, tol=20.0):
    left = sorted([list(p.coords) for p in ps], key=lambda c: -LineString(c).length); chains = []
    while left:
        ch = left.pop(0); grew = True
        while grew:
            grew = False
            for k, c in enumerate(left):
                if math.dist(ch[-1], c[0]) <= tol: ch = ch + c[1:]
                elif math.dist(ch[-1], c[-1]) <= tol: ch = ch + c[::-1][1:]
                elif math.dist(ch[0], c[-1]) <= tol: ch = c[:-1] + ch
                elif math.dist(ch[0], c[0]) <= tol: ch = c[::-1][:-1] + ch
                else: continue
                left.pop(k); grew = True; break
        chains.append(LineString(ch))
    return chains
for n, ps in trails.items():
    gl = sorted(chain_parts(ps), key=lambda g: -g.length)
    for i, g in enumerate(gl):
        if g.length < 30: continue
        closed = math.dist(g.coords[0], g.coords[-1]) <= 20
        pos = [0.0, g.length]
        for k in KEYPTS:
            pk = Point(k)
            if g.distance(pk) <= SNAP: pos.append(g.project(pk))
        pos = sorted(pos); ded = [pos[0]]
        for q in pos[1:]:
            if q - ded[-1] > SNAP: ded.append(q)
        if g.length - ded[-1] <= SNAP and len(ded) > 1 and ded[-1] != g.length: ded[-1] = g.length
        pieces['%s%s%s' % (n, '' if len(gl) == 1 else ' [chain %d]' % (i + 1), ' (closed ring)' if closed else '')] = (g, ded, g.length)
say('Trail pieces and number of legs between junctions:')
for lb, (g, pos, L) in pieces.items():
    legs = np.diff(pos); say('  %-48s %.0f m  %d legs: %s' % (lb, L, len(legs), ' '.join('%d' % round(x) for x in legs)))
json.dump({'junctions': [ll(n) for n in junctions], 'deadends': [ll(n) for n in deadends],
           'pieces': {lb: {'length_m': L, 'key_positions_m': [round(x, 1) for x in pos]} for lb, (g, pos, L) in pieces.items()},
           'access_dist_m': {k: [round(x) for x in v] for k, v in dist_from.items()}}, open(os.path.join(OUT, 'network.json'), 'w'), indent=1)

# ------------------------------------------------------------------ pools
def ints_in(text): return [int(x) for x in re.findall(r'\d+', str(text).replace(',', ''))]
def km_dec(Lm):
    km = round(Lm / 1000.0, 3); s = '%.3f' % km; d = s.split('.')[1]
    return dict(d1=int(d[0]), d12=int(d[:2]), d23=int(d[1:]), d3=int(d[2]), d123=int(d))
names13 = [f['properties']['Name_En'] for f in m1]
L13 = [glen[n] for n in names13]; LWM = [attr[n]['Shape__Length'] for n in names13]
GUIDE = [('Moonlight Beach Trail', 3), ('Perch Lake', 1.5), ('Thibault', 1.3), ('Beaver Pond Loop', 3), ('Chickadee Loop', 1.2), ('Red-Winged Blackbird', 0.5),
         ('Link Trail', 3), ('Mount Ramsey Trail', 3), ('NASA Trail', 0.2), ('Duck Trail', 0.625), ('Trans Canada Trail', 7), ('Lake Laurentian Loop', 10), ('Point Trails', 4.2)]
GUIDE_NUMS = [3, 1, 15, 13, 3, 12, 500, 3, 15, 3, 200, 625, 7, 3, 360, 10, 3, 4, 42, 2, 17, 5, 65, 70, 150, 100, 180]
LLCA_CITY = [f for f in city if f['properties']['Category_EN'] == 'Trail' and
             any(min(q.distance(p) for qs in list(trails.values())[:13] for q in qs) < 60 for p in cityparts[f['properties']['OBJECTID']])]
say('City trail features within 60 m of the 13 LLCA trails: %d' % len(LLCA_CITY))
alllegs = [x for lb, (g, pos, L) in pieces.items() for x in np.diff(pos)]
POOLS_A = {
    'M1 13 trail ground lengths, m': [round(x) for x in L13], 'M1 13 lengths, 10 m': [round(x / 10) for x in L13], 'M1 13 lengths, 100 m': [round(x / 100) for x in L13],
    'M1 13 lengths, km decimals 1-2': [km_dec(x)['d12'] for x in L13],
    'M1 published Shape__Length (Web Mercator m)': [round(x) for x in LWM], 'M1 Shape__Length, 10 m': [round(x / 10) for x in LWM], 'M1 Shape__Length, 100 m': [round(x / 100) for x in LWM],
    'M4 printed guide numbers': GUIDE_NUMS,
    'M2 City LLCA trail segments Length_km decimals 1-2': [km_dec(f['properties']['Length_km'] * 1000)['d12'] for f in LLCA_CITY],
    'M2 City LLCA segments, 10 m': [round(f['properties']['Length_km'] * 100) for f in LLCA_CITY],
    'M2 City LLCA segments, 100 m': [round(f['properties']['Length_km'] * 10) for f in LLCA_CITY],
    'M2 City LLCA OBJECTIDs': [f['properties']['OBJECTID'] for f in LLCA_CITY],
    'all legs between junctions, 10 m': [round(x / 10) for x in alllegs], 'all legs, 100 m': [round(x / 100) for x in alllegs],
    'all legs, km decimals 1-2': [km_dec(x)['d12'] for x in alllegs],
}
# OSM trail-ish tags
osm_w = json.load(open(os.path.join(RAW, 'm3_osm_way.json')))['elements']; osm_n = json.load(open(os.path.join(RAW, 'm3_osm_nod.json')))['elements']
trail_union = unary_union([p for ps in trails.values() for p in ps])
osm_tr = [e for e in osm_w if e.get('tags', {}).get('highway') in ('path', 'footway', 'track', 'steps', 'cycleway', 'bridleway')]
osm_tr_ll = [e for e in osm_tr if proj_line([(g['lon'], g['lat']) for g in e['geometry']]).distance(trail_union) < 150]
near_nodes = [e for e in osm_n if Point(T.transform(e['lon'], e['lat'])).distance(trail_union) < 150]
tagnums = [x for e in osm_tr_ll + near_nodes for k, v in e['tags'].items() if k not in ('source',) and not k.startswith('addr') for x in ints_in(v)]
say('OSM: %d trail-type ways in box, %d within 150 m of LLCA trails; %d tagged nodes within 150 m; numbers in their tags: %s'
    % (len(osm_tr), len(osm_tr_ll), len(near_nodes), sorted(tagnums)))
say('  tags on those ways: %s' % collections.Counter((k, v) for e in osm_tr_ll for k, v in e['tags'].items() if k != 'source').most_common(40))
say('  tags on those nodes: %s' % [e['tags'] for e in near_nodes])
POOLS_A['M3 OSM numbers in tags of trail ways and nodes near LLCA'] = tagnums
def digpairs(v):
    s = ('%.5f' % abs(v)).split('.')[1]; return [int(s[0:2]), int(s[2:4]), int(s[3:5])]
for lb, pts in (('junctions', [ll(n) for n in junctions]), ('dead ends', [ll(n) for n in deadends]), ('six access points', list(ACCESS.values()))):
    POOLS_A['F2 %s coordinate digit pairs (lat+lon, places 1-2, 3-4, 4-5)' % lb] = [d for la, lo in pts for d in digpairs(la) + digpairs(lo)]
    POOLS_A['F2 %s digit pair 4-5 only' % lb] = [digpairs(la)[2] for la, lo in pts] + [digpairs(lo)[2] for la, lo in pts]
for lb, pool in POOLS_A.items():
    pool = [p for p in pool if p is not None]
    cov = len(set(p for p in pool if 1 <= p <= 99)) / 99.0
    run_cell('A value hits', lb, A_fn(pool), UNSIGNED, note='pool %d numbers, covers %.0f%% of 1-99' % (len(set(pool)), 100 * cov))

# B ordered pools
POOLS_B = {'M1 13 lengths layer order, 100 m': [round(x / 100) for x in L13], 'M1 13 lengths layer order, 10 m': [round(x / 10) for x in L13],
           'M1 13 lengths layer order, km decimals 1-2': [km_dec(x)['d12'] for x in L13],
           'M4 guide lengths guide order, 100 m': [round(v * 10) for _, v in GUIDE], 'M4 guide lengths, km whole': [int(v) for _, v in GUIDE],
           'M2 City LLCA segments OBJECTID order, km decimals 1-2': [km_dec(f['properties']['Length_km'] * 1000)['d12'] for f in LLCA_CITY],
           'M2 City LLCA segments OBJECTID order, 100 m': [round(f['properties']['Length_km'] * 10) for f in LLCA_CITY]}
for lb, (g, pos, L) in pieces.items():
    legs = np.diff(pos)
    if len(legs) >= 3:
        POOLS_B['legs along %s, 10 m' % lb] = [round(x / 10) for x in legs]; POOLS_B['legs along %s, 100 m' % lb] = [round(x / 100) for x in legs]
        POOLS_B['legs along %s, km decimals 1-2' % lb] = [km_dec(x)['d12'] for x in legs]
for lb, P in POOLS_B.items(): run_cell('B in-order run', lb, B_fn(P), UNSIGNED, note='%d items' % len(P))

# ------------------------------------------------------------------ C nine-section objects
NINE = []   # (label, lengths_m or None, list of (lat,lon) or None)
for lb, (g, pos, L) in pieces.items():
    legs = np.diff(pos)
    if len(legs) == 9: NINE.append(('nine legs of ' + lb, list(legs), None))
    if len(pos) == 9:
        NINE.append(('nine key points along ' + lb, None, [ll((g.interpolate(q).x, g.interpolate(q).y)) for q in pos]))
bycity = collections.defaultdict(list)
for f in city: bycity[f['properties']['ROUTENAME'].strip()].append(f)
for nm, fs in bycity.items():
    if len(fs) == 9:
        fs = sorted(fs, key=lambda f: f['properties']['OBJECTID'])
        NINE.append(('City layer: nine segments named "%s", OBJECTID order %s' % (nm, [f['properties']['OBJECTID'] for f in fs]), [f['properties']['Length_km'] * 1000 for f in fs],
                     [ll(cityparts[f['properties']['OBJECTID']][0].coords[0]) for f in fs]))
        # chain order along the ground, if the nine pieces chain
        segs9 = [(f['properties']['OBJECTID'], linemerge(MultiLineString(cityparts[f['properties']['OBJECTID']]))) for f in fs]
        ends = {o: ([g.coords[0], g.coords[-1]] if g.geom_type == 'LineString' else None) for o, g in segs9}
        if all(ends.values()):
            for start in [o for o, _ in segs9]:
                order = [start]; tip = ends[start][1]; used = {start}
                while len(order) < 9:
                    cand = [(min(math.dist(tip, e) for e in ends[o]), o) for o in ends if o not in used]
                    d, o = min(cand)
                    if d > 40: break
                    e = ends[o]; tip = e[1] if math.dist(tip, e[0]) <= math.dist(tip, e[1]) else e[0]; order.append(o); used.add(o)
                if len(order) == 9:
                    Lk = {f['properties']['OBJECTID']: f['properties']['Length_km'] * 1000 for f in fs}
                    NINE.append(('City layer: nine segments named "%s", ground chain order %s' % (nm, order), [Lk[o] for o in order], None)); break
for e in osm_tr:
    if len(e['geometry']) == 9:
        NINE.append(('OSM way %d (%s), nine nodes' % (e['id'], e['tags'].get('name', e['tags'].get('highway'))), None, [(round(g['lat'], 5), round(g['lon'], 5)) for g in e['geometry']]))
for nm, ps in trails.items():
    for i, p in enumerate(ps):
        if len(p.coords) == 9: NINE.append(('%s part %d, nine vertices' % (nm, i + 1), None, [ll(c) for c in p.coords]))
osm_r = json.load(open(os.path.join(RAW, 'm3_osm_rel.json')))['elements']
for e in osm_r:
    if len(e['members']) == 9: NINE.append(('OSM relation %d %s, nine members' % (e['id'], e.get('tags', {}).get('name', '')), None, None))
say('Objects with exactly nine parts: %d' % len(NINE))
for lb, Ls, pts in NINE:
    say('  NINE: ' + lb)
    if Ls is not None:
        say('     lengths m: ' + ' '.join('%.0f' % x for x in Ls) + '   km: ' + ' '.join('%.3f' % (x / 1000) for x in Ls))
        for u, ul in ((1, 'm'), (10, '10 m'), (100, '100 m')): run_cell('C nine sections', '%s | length in %s (5%% or 1 unit)' % (lb, ul), C_len(Ls, u), MAIN)
        for dk in ('d1', 'd12', 'd23', 'd3', 'd123'):
            run_cell('C nine sections', '%s | km decimals %s' % (lb, dk), C_exact([km_dec(x)[dk] for x in Ls]), MAIN)
            run_cell('A value hits', '%s | km decimals %s' % (lb, dk), A_fn([km_dec(x)[dk] for x in Ls]), MAIN)
        run_cell('C nine sections', '%s | rank agreement with length (|rho|)' % lb, C_rank(Ls), MAIN)
    if pts is not None:
        say('     points: ' + ' '.join('%.5f,%.5f' % p for p in pts))
        for j, pl in enumerate(('places 1-2', 'places 3-4', 'places 4-5')):
            run_cell('C nine sections', '%s | latitude digit pair %s' % (lb, pl), C_exact([digpairs(la)[j] for la, lo in pts]), MAIN)
            run_cell('C nine sections', '%s | longitude digit pair %s' % (lb, pl), C_exact([digpairs(lo)[j] for la, lo in pts]), MAIN)

# ------------------------------------------------------------------ D distance along the network
for nm, J in dist_from.items():
    for u, tol in ((100, 25), (10, 25), (1, 10)):
        run_cell('D distance from access', '%s, value x %d m, junction or end within %d m' % (nm, u, tol), D_fn(J, u, tol), UNSIGNED)
for lb, (g, pos, L) in pieces.items():
    for dname, P in (('from start', pos[1:]), ('from end', [L - q for q in pos[:-1]])):
        for u, tol in ((100, 25), (10, 25)):
            run_cell('D distance along trail', '%s %s, value x %d m' % (lb, dname, u), D_fn(P, u, tol), UNSIGNED)
# junction-coverage null (7 Oct method): share of the 0.5 km..max axis within 25 m of a key point
for nm, J in dist_from.items():
    ax = np.arange(500, max(J), 5.0); cov = np.mean([np.min(np.abs(a - np.array(J))) <= 25 for a in ax])
    say('  junction coverage from %-20s: %.0f%% of the distance axis is within 25 m of a junction or end (max %.1f km)' % (nm, 100 * cov, max(J) / 1000))

# ------------------------------------------------------------------ E steps between
for lb, (g, pos, L) in pieces.items():
    starts = [('start', 0.0), ('end', L)]
    for an, (node, off) in acc_node.items():
        pa = Point(node)
        if g.distance(pa) <= 30:
            q = g.project(pa)
            if SNAP < q < L - SNAP: starts.append((an, q))
    closed = math.dist(g.coords[0], g.coords[-1]) <= 20
    for sn, q0 in starts:
        for direction in (+1, -1):
            if sn == 'start' and direction < 0 and not closed: continue
            if sn == 'end' and direction > 0 and not closed: continue
            if closed:
                Q = sorted(((q - q0) * direction) % L for q in pos[:-1]); Lt = L
            else:
                Q = sorted((q - q0) * direction for q in pos if (q - q0) * direction > 1); Lt = (L - q0) if direction > 0 else q0
            for u in (10, 100):
                run_cell('E nine successive legs', '%s from %s %s, leg = value x %d m' % (lb, sn, 'forward' if direction > 0 else 'backward', u), E_fn(Q, Lt, u), MAIN + ['SDIF'])

# ------------------------------------------------------------------ F coordinates
la0, lo0, la1, lo1 = BOX; DLA, DLO = 0.00005, 0.00007
nla = int(round((la1 - la0) / DLA)) + 1; nlo = int(round((lo1 - lo0) / DLO)) + 1
osm_lines = [proj_line([(g['lon'], g['lat']) for g in e['geometry']]) for e in osm_tr]
city_tr = [p for f in city if f['properties']['Category_EN'] == 'Trail' for p in cityparts[f['properties']['OBJECTID']]]
mapped = unary_union([p for ps in trails.values() for p in ps] + osm_lines + city_tr).buffer(30)
LA, LO = np.meshgrid(la0 + DLA * np.arange(nla), lo0 + DLO * np.arange(nlo), indexing='ij')
XX, YY = T.transform(LO.ravel(), LA.ravel())
MASK = shapely.contains_xy(mapped, np.array(XX), np.array(YY)).reshape(nla, nlo)
say('F: mapped trails (LLCA layer + City trails + OSM paths) buffered 30 m cover %.1f%% of the box' % (100 * MASK.mean()))
def on_trail(lat, lon):
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    i = np.rint((lat - la0) / DLA).astype(int); j = np.rint((lon - lo0) / DLO).astype(int)
    ok = (i >= 0) & (i < nla) & (j >= 0) & (j < nlo); r = np.zeros(lat.shape, bool); r[ok] = MASK[i[ok], j[ok]]; return r, ok
def windows(digs):
    out = []
    for w in (3, 4, 5):
        for s in range(len(digs) - w + 1): out.append(int(''.join(map(str, digs[s:s + w]))) / 10 ** w)
    return np.array(out)
def digits_of(arr): return [int(c) for v in arr for c in str(abs(int(v)))]
def F1_count(a, b):
    wa = windows(digits_of(a)); wb = windows(digits_of(b))
    LAT, LON = np.meshgrid(46 + wa, -(80 + wb), indexing='ij'); r, ok = on_trail(LAT, LON); return int(r.sum()), int(ok.sum())
def F1_dms(a, b):
    a = np.abs(a); b = np.abs(b); res = 0; inbox = 0
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            for lat, lon in ((46 + a[i] / 60 + a[i + 1] / 3600, -(80 + b[j] / 60 + b[j + 1] / 3600)) if a[i + 1] < 60 and b[j + 1] < 60 else (None, None),
                             (46 + (a[i] + a[i + 1] / 100) / 60, -(80 + (b[j] + b[j + 1] / 100) / 60)) if a[i + 1] < 100 and b[j + 1] < 100 else (None, None)):
                if lat is None: continue
                r, ok = on_trail([lat], [lon]); res += int(r[0]); inbox += int(ok[0])
    return res, inbox
NF = 3000
for sa in MAIN:
    for sb in MAIN:
        ra, na = STR[sa]; rb, nb = STR[sb]
        for tn, fn in (('F1 digit windows 46.x N / 80.x W', F1_count), ('F1 groups as deg-min-sec or deg-decimal-min', F1_dms)):
            real = fn(ra, rb); nulls = np.array([fn(na[k], nb[k])[0] for k in range(NF)])
            cells.append(dict(test='F coordinates', what='%s: lat from %s, lon from %s (reads in box: %d)' % (tn, sa, sb, real[1]), string=sa + '/' + sb, score=real[0],
                              null_mean=round(float(nulls.mean()), 3), p=float((nulls >= real[0]).mean()), note='score = reads within 30 m of a mapped trail; %d null keys' % NF))
# list the real on-trail reads for the record
say('F1 on-trail reads (real strings):')
for sa in MAIN:
    for sb in MAIN:
        da, db = digits_of(STR[sa][0]), digits_of(STR[sb][0])
        for wa in (3, 4, 5):
            for i in range(len(da) - wa + 1):
                for wb in (3, 4, 5):
                    for j in range(len(db) - wb + 1):
                        lat = 46 + int(''.join(map(str, da[i:i + wa]))) / 10 ** wa; lon = -(80 + int(''.join(map(str, db[j:j + wb]))) / 10 ** wb)
                        r, ok = on_trail([lat], [lon])
                        if r[0]:
                            x, y = T.transform(lon, lat); nearest = min(((min(p.distance(Point(x, y)) for p in ps), n) for n, ps in trails.items()))
                            say('   %s[%d:%d]/%s[%d:%d] -> %.5f, %.5f  nearest LLCA trail: %s (%.0f m)' % (sa, i, i + wa, sb, j, j + wb, lat, lon, nearest[1], nearest[0]))

# ------------------------------------------------------------------ G names
try:
    from wordfreq import top_n_list
    LEX = set(w for w in top_n_list('en', 40000) + top_n_list('fr', 40000) if len(w) >= 5 and w.isalpha())
except Exception as ex:
    LEX = set(); say('wordfreq not available: name reads scored on THE only', ex)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if 'a' <= c <= 'z')
LISTS = {'M1 EN names, layer order': [norm(f['properties']['Name_En']) for f in m1], 'M1 FR names, layer order': [norm(f['properties']['Name_Fr']) for f in m1],
         'M4 guide names, guide order': [norm(n) for n, _ in GUIDE]}
def lexscore(read):
    read = read.replace('_', ' '); best = 0
    for i in range(len(read)):
        for j in range(i + 5, len(read) + 1):
            if read[i:j] in LEX: best = max(best, j - i)
    return best
def d_read(items, a_digs, b_digs):
    out = ''
    for x, y in zip(a_digs, b_digs):
        x = 10 if x == 0 else x; y = 10 if y == 0 else y
        out += items[x - 1][y - 1] if x <= len(items) and y <= len(items[x - 1]) else '_'
    return out
def s_read(stream, vals): return ''.join(stream[v - 1] if 1 <= v <= len(stream) else '_' for v in vals)
NG = 3000
say('G name reads (real):')
for lb, items in LISTS.items():
    for rn, (A, B) in (('D1 EN digit=item, FR digit=letter', ('EN', 'FR')), ('D2 FR digit=item, EN digit=letter', ('FR', 'EN'))):
        real = d_read(items, digits_of(STR[A][0]), digits_of(STR[B][0])); sc = lexscore(real)
        ns = np.array([lexscore(d_read(items, digits_of(STR[A][1][k]), digits_of(STR[B][1][k]))) for k in range(NG)])
        say('   %s | %s -> %s  (longest word %d letters)' % (lb, rn, real, sc))
        cells.append(dict(test='G name reads', what='%s | %s' % (lb, rn), string=A + 'x' + B, score=sc, null_mean=round(float(ns.mean()), 3), p=float((ns >= sc).mean()) if sc > 0 else 1.0, note='read ' + real))
    stream = ''.join(items)
    for nm in MAIN:
        real = s_read(stream, STR[nm][0]); sc = lexscore(real)
        ns = np.array([lexscore(s_read(stream, STR[nm][1][k])) for k in range(NG)])
        say('   %s | value = nth letter of the whole list, %s -> %s  (longest word %d)' % (lb, nm, real, sc))
        cells.append(dict(test='G name reads', what='%s | value = nth letter of the list run together' % lb, string=nm, score=sc, null_mean=round(float(ns.mean()), 3), p=float((ns >= sc).mean()) if sc > 0 else 1.0, note='read ' + real))
        # value = nth trail (1..13) -> its initial
        real = ''.join(items[v - 1][0] if 1 <= v <= len(items) else '_' for v in STR[nm][0])
        cells.append(dict(test='G name reads', what='%s | value = nth name, take its initial' % lb, string=nm, score=lexscore(real), null_mean=0, p=1.0 if lexscore(real) == 0 else float('nan'), note='read ' + real))
        say('   %s | value = nth name initial, %s -> %s' % (lb, nm, real))

# ------------------------------------------------------------------ controls
say('Controls:')
ok_all = True
P = POOLS_B['M2 City LLCA segments OBJECTID order, km decimals 1-2']
if len(P) >= 9:
    plant = np.array(P[3:12] if len(P) >= 12 else P[:9])[None, :]
    a = A_fn(P)(plant)[0]; b = B_fn(P)(plant)[0]; say('  A/B planted from nine neighbouring pool numbers: A=%d B=%d (need 9, 9)' % (a, b)); ok_all &= (a == 9 and b == 9)
for lb, Ls, pts in NINE:
    if Ls is not None:
        plant = np.array([round(x / 10) for x in Ls])[None, :]; c = C_len(Ls, 10)(plant)[0]
        plant2 = np.array([km_dec(x)['d12'] for x in Ls])[None, :]; c2 = C_exact([km_dec(x)['d12'] for x in Ls])(plant2)[0]
        say('  C planted from the nine real legs of [%s]: length score %d, decimal score %d (need 9, 9)' % (lb[:50], c, c2)); ok_all &= (c == 9 and c2 == 9); break
lb, (g, pos, L) = max(pieces.items(), key=lambda kv: len(kv[1][1]))
legs = np.diff(pos)[:9]; plant = np.array([round(x / 10) for x in legs])[None, :]
e = E_fn(sorted(q for q in pos if q > 1), L, 10)(plant)[0]; say('  E planted from the first %d real legs of %s: %d stops on junctions (need %d)' % (len(legs), lb, e, len(legs))); ok_all &= (e == len(legs))
jl = ll(junctions[0]); r, okb = on_trail([jl[0]], [jl[1]]); say('  F planted position (a real junction %s): on trail = %s' % (jl, bool(r[0]))); ok_all &= bool(r[0])
say('  ALL CONTROLS PASSED' if ok_all else '  A CONTROL FAILED')

# ------------------------------------------------------------------ details for the write-up
say('\nDETAILS')
say('1. Value hits of each string on the City LLCA trail segments (10 m units; 100 m units):')
for nm in MAIN + ['stepEN', 'stepFR']:
    for u, ul in ((100, '10 m'), (10, '100 m')):
        hits = []
        for v in STR[nm][0]:
            ms = [(f['properties']['OBJECTID'], f['properties']['ROUTENAME'].strip(), round(f['properties']['Length_km'], 3)) for f in LLCA_CITY if round(f['properties']['Length_km'] * u) == v]
            if ms: hits.append('%d = %s' % (v, '; '.join('%s #%d %.3f km' % (r, o, k) for o, r, k in ms)))
        say('   %s in %s: %d of %d -> %s' % (nm, ul, len(hits), len(STR[nm][0]), ' | '.join(hits)))
say('2. Nine-section tables (string laid on the nine parts in order):')
for lb, Ls, pts in NINE:
    say('   ' + lb)
    if Ls is not None:
        say('      part      km     10m  100m  d12  d23 |  EN  FR SUM DIFF')
        for i, x in enumerate(Ls):
            k = km_dec(x); say('      %d   %7.3f  %5d %5d  %3d  %3d | %3d %3d %3d %3d' % (i + 1, x / 1000, round(x / 10), round(x / 100), k['d12'], k['d23'], EN[i], FR[i], EN[i] + FR[i], abs(EN[i] - FR[i])))
    if pts is not None:
        say('      part   lat        lon        lat pairs   lon pairs |  EN  FR SUM DIFF')
        for i, (la, lo) in enumerate(pts):
            say('      %d   %.5f  %.5f   %s   %s | %3d %3d %3d %3d' % (i + 1, la, lo, digpairs(la), digpairs(lo), EN[i], FR[i], EN[i] + FR[i], abs(EN[i] - FR[i])))
say('3. From the main lot (P1), each value as value x 100 m and value x 10 m: distance to the nearest junction or trail end')
J = np.array(dist_from['P1 main lot'])
for nm in MAIN:
    say('   %s: ' % nm + '  '.join('%d->%s' % (v, '/'.join('%dm' % round(np.min(np.abs(v * u - J))) for u in (100, 10))) for v in STR[nm][0]))
say('   junctions and ends from P1 (m): ' + ' '.join('%d' % round(x) for x in J))
say('4. The coordinate read 46.452 N, 80.94134 W (latitude digits from DIFF, longitude digits from SUM):')
x, y = T.transform(-80.94134, 46.452); pt = Point(x, y)
say('   %.0f m from the Lake Laurentian Loop line; %.0f m from the main lot P1; nearest junction or end %.0f m away at %s' % (
    min(p.distance(pt) for p in trails['Lake Laurentian Loop']), math.dist((x, y), T.transform(ACCESS['P1 main lot'][1], ACCESS['P1 main lot'][0])),
    min(math.dist((x, y), k) for k in KEYPTS), ll(min(KEYPTS, key=lambda k: math.dist((x, y), k)))))
any_pair = np.zeros(NF, bool); this_pair = None
for sa in MAIN:
    for sb in MAIN:
        v = np.array([F1_count(STR[sa][1][k], STR[sb][1][k])[0] > 0 for k in range(NF)]); any_pair |= v
        if (sa, sb) == ('DIFF', 'SUM'): this_pair = v.mean()
        say('   random keys with at least one on-trail read, lat from %s / lon from %s: %.1f%%  (real: %d reads)' % (sa, sb, 100 * v.mean(), F1_count(STR[sa][0], STR[sb][0])[0]))
say('   random keys with at least one on-trail read in ANY of the 16 pairings: %.1f%%' % (100 * any_pair.mean()))
say('5. DIFF on Beaver Pond Loop chain 1: key positions from the end (m): ' + ' '.join('%d' % round(pieces['Beaver Pond Loop [chain 1]'][2] - q) for q in pieces['Beaver Pond Loop [chain 1]'][1][::-1]))

# ------------------------------------------------------------------ output
cells_sorted = sorted(cells, key=lambda c: (c['p'] if c['p'] == c['p'] else 1, -c['score']))
with open(os.path.join(OUT, 'cells.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['test', 'what', 'string', 'score', 'null_mean', 'p', 'note']); w.writeheader(); w.writerows(cells_sorted)
valid = [c for c in cells if c['p'] == c['p']]
say('\nCELLS: %d looks in all.' % len(valid))
for thr in (0.05, 0.01, 0.001):
    k = sum(c['p'] < thr for c in valid); say('  p < %.3f: %d cells (a family this size gives about %.1f by chance if cells were independent)' % (thr, k, thr * len(valid)))
by = collections.Counter(c['test'] for c in valid); say('  by test: %s' % dict(by))
say('\nTop 30 cells by p:')
for c in cells_sorted[:30]:
    say('  p=%.4f  score %.2f (chance mean %.2f)  [%s] %s | %s | %s' % (c['p'], c['score'], c['null_mean'], c['string'], c['test'], c['what'], c['note']))
open(os.path.join(OUT, 'report.txt'), 'w').write('\n'.join(rep) + '\n')
