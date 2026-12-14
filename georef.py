"""Georeference Cplakidas's 'The Roman Empire ca. 400 AD' SVG.

Control points: city markers in the SVG's 'Cities' layer, paired with their labels, and the
labels matched by name to Pleiades places. A transform from layer pixel coords (x, y) to
(lon, lat) is fitted with RANSAC (affine), then refined as a polynomial on the inliers.
Writes georef.json: polynomial coefficients, control points, residuals (km).
"""
import xml.etree.ElementTree as ET, re, csv, json, math, unicodedata, random
import numpy as np
from collections import defaultdict

S = '{http://www.w3.org/2000/svg}'; LAB = '{http://www.inkscape.org/namespaces/inkscape}label'
SP = '{http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd}'
root = ET.parse('r400.svg').getroot()
lay = {g.get(LAB): g for g in root.findall(S + 'g')}

def mat(tr):
    if not tr: return np.eye(3)
    m = re.match(r'(\w+)\(([^)]*)\)', tr); k = m.group(1); v = [float(x) for x in re.split(r'[ ,]+', m.group(2).strip())]
    if k == 'matrix': a, b, c, d, e, f = v; return np.array([[a, c, e], [b, d, f], [0, 0, 1]])
    if k == 'translate': return np.array([[1, 0, v[0]], [0, 1, v[1] if len(v) > 1 else 0], [0, 0, 1]])
    if k == 'scale': sy = v[1] if len(v) > 1 else v[0]; return np.array([[v[0], 0, 0], [0, sy, 0], [0, 0, 1]])
    raise ValueError(tr)

markers = []
for k in lay['Cities']:
    if k.tag == S + 'path' and k.get(SP + 'type') == 'arc':
        p = mat(k.get('transform')) @ np.array([float(k.get(SP + 'cx')), float(k.get(SP + 'cy')), 1])
        markers.append((p[0], p[1]))
    elif k.tag == S + 'rect':
        x, y, w, h = (float(k.get(a)) for a in ('x', 'y', 'width', 'height'))
        p = mat(k.get('transform')) @ np.array([x + w / 2, y + h / 2, 1]); markers.append((p[0], p[1]))
markers = np.array(markers)

def font_size(e):
    st = e.get('style') or ''
    m = re.search(r'font-size:([\d.]+)px', st)
    if m: return float(m.group(1))
    for ch in e:
        m = re.search(r'font-size:([\d.]+)px', ch.get('style') or '')
        if m: return float(m.group(1))
    return 12.0

labels = []
for k in lay['Cities']:
    if k.tag != S + 'text': continue
    name = re.sub(r'\s+', ' ', ''.join(k.itertext())).strip()
    if not name: continue
    tspan = k.find(S + 'tspan')
    x = float((tspan.get('x') if tspan is not None and tspan.get('x') else k.get('x')).split()[0])
    y = float((tspan.get('y') if tspan is not None and tspan.get('y') else k.get('y')).split()[0])
    p = mat(k.get('transform')) @ np.array([x, y, 1])
    fs = font_size(k)
    labels.append(dict(name=name, x=p[0], y=p[1], w=0.55 * fs * len(name), fs=fs))

# pair labels with markers: distance from marker to the label's box (left/right side)
def box_dist(m, L):
    x0, x1, y0, y1 = L['x'], L['x'] + L['w'], L['y'] - L['fs'], L['y']
    dx = max(x0 - m[0], 0, m[0] - x1); dy = max(y0 - m[1], 0, m[1] - y1)
    return math.hypot(dx, dy)
pairs = []
for i, L in enumerate(labels):
    for j, m in enumerate(markers):
        if abs(m[0] - L['x']) < 250 and abs(m[1] - L['y']) < 60:
            pairs.append((box_dist(m, L), i, j))
pairs.sort(); used_l, used_m, match = set(), set(), {}
for d, i, j in pairs:
    if d > 14 or i in used_l or j in used_m: continue
    used_l.add(i); used_m.add(j); match[i] = j
print('labels', len(labels), 'markers', len(markers), 'paired', len(match))

# Pleiades name index
PL = '/home/claude/pleiades/repo/data/gis/'
def k_(s): return re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
coords = {}
for r in csv.DictReader(open(PL + 'places.csv', encoding='utf-8-sig')):
    try: coords[r['id']] = (float(r['representative_longitude']), float(r['representative_latitude']), r['title'], r['location_precision'])
    except ValueError: pass
types = defaultdict(set)
for r in csv.DictReader(open(PL + 'places_place_types.csv', encoding='utf-8-sig')):
    types[r['place_id']].add(r['place_type'])
OK = {'settlement', 'fortified-settlement', 'urban', 'polis', 'station', 'fort', 'settlement-modern'}
byname = defaultdict(set)
for pid, (lo, la, title, prec) in coords.items():
    if not (types[pid] & OK): continue
    for part in title.split('/'):
        byname[k_(re.sub(r'\(.*?\)', '', part))].add(pid)
for r in csv.DictReader(open(PL + 'names.csv', encoding='utf-8-sig')):
    if r['place_id'] in coords and types[r['place_id']] & OK:
        for f in (r['romanized_form_1'], r['romanized_form_2']):
            for part in re.split(r',\s*', f or ''):
                if part: byname[k_(part)].add(r['place_id'])

cps = []  # (x, y, name, candidates [(lon,lat,pid)])
for i, j in match.items():
    nm = labels[i]['name']
    nm0 = re.sub(r'\(.*?\)', '', nm).strip()
    cands = [(coords[p][0], coords[p][1], p) for p in byname.get(k_(nm0), ())]
    if cands:
        cps.append((markers[j][0], markers[j][1], nm, cands))
print('control-point candidates', len(cps), '| unique-name', sum(len(c[3]) == 1 for c in cps))

def design(xy, order):
    x, y = (xy[:, 0] - 1775) / 1000, (xy[:, 1] - 1100) / 1000
    cols = [np.ones_like(x)]
    for o in range(1, order + 1):
        for i in range(o + 1):
            cols.append(x ** (o - i) * y ** i)
    return np.stack(cols, 1)
def fit(xy, ll, order):
    A = design(xy, order)
    return np.linalg.lstsq(A, ll, rcond=None)[0]
def pred(coef, xy, order): return design(xy, order) @ coef
def km(a, b):
    dlon = (a[:, 0] - b[:, 0]) * np.cos(np.radians((a[:, 1] + b[:, 1]) / 2)); dlat = a[:, 1] - b[:, 1]
    return 111.2 * np.hypot(dlon, dlat)

# RANSAC on unique-name points (affine)
uniq = [(c[0], c[1], c[3][0][0], c[3][0][1], c[2]) for c in cps if len(c[3]) == 1]
U = np.array([u[:4] for u in uniq])
random.seed(0); best = None
for _ in range(3000):
    s = U[random.sample(range(len(U)), 3)]
    coef = fit(s[:, :2], s[:, 2:], 1)
    r = km(pred(coef, U[:, :2], 1), U[:, 2:])
    inl = r < 60
    if best is None or inl.sum() > best.sum(): best = inl
coef = fit(U[best, :2], U[best, 2:], 1)
print('RANSAC affine inliers', best.sum(), 'of', len(U))

# resolve homonyms with the current fit, then iterate with higher order
def resolve(coef, order, tol):
    pts = []
    for x, y, nm, cands in cps:
        p = pred(coef, np.array([[x, y]]), order)[0]
        d = [(math.hypot((lo - p[0]) * math.cos(math.radians(la)), la - p[1]) * 111.2, lo, la, pid) for lo, la, pid in cands]
        d.sort()
        if d[0][0] < tol and (len(d) == 1 or d[1][0] > 2 * d[0][0] or d[1][0] > 80):
            pts.append((x, y, d[0][1], d[0][2], nm, d[0][3], d[0][0]))
    return pts
order = 1
for order, tol in [(1, 80), (2, 40), (3, 25), (3, 20)]:
    pts = resolve(coef, max(1, order - 1) if order > 1 else 1, tol) if order == 1 else resolve(coef, prev, tol)
    P = np.array([p[:4] for p in pts])
    coef = fit(P[:, :2], P[:, 2:], order); prev = order
    r = km(pred(coef, P[:, :2], order), P[:, 2:])
    print(f'order {order}: {len(P)} control points, median {np.median(r):.1f} km, p90 {np.percentile(r,90):.1f} km, max {r.max():.1f} km')

# leave-one-out check on final model
loo = []
for i in range(len(P)):
    m = np.ones(len(P), bool); m[i] = False
    c = fit(P[m, :2], P[m, 2:], order)
    loo.append(km(pred(c, P[i:i+1, :2], order), P[i:i+1, 2:])[0])
loo = np.array(loo)
print(f'leave-one-out: median {np.median(loo):.1f} km, p90 {np.percentile(loo,90):.1f} km')
json.dump(dict(order=order, coef=coef.tolist(),
               control=[dict(x=p[0], y=p[1], lon=p[2], lat=p[3], name=p[4], pleiades=p[5], resid_km=float(e))
                        for p, e in zip(pts, r)],
               loo_median_km=float(np.median(loo)), loo_p90_km=float(np.percentile(loo, 90))),
          open('georef.json', 'w'), indent=1)
worst = sorted(zip(r, [p[4] for p in pts]), reverse=True)[:12]
print('worst', [(n, round(e)) for e, n in worst])
