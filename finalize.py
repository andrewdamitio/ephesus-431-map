"""Turn labelled atlas regions into named lon/lat province polygons + land + diocese lines."""
import json, re, csv, numpy as np, cv2, xml.etree.ElementTree as ET
from scipy import ndimage
from svgpathtools import parse_path
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, mapping, box
from shapely.ops import unary_union

G = json.load(open('georef.json')); ORDER = G['order']; COEF = np.array(G['coef'])
def to_ll(xy):
    xy = np.asarray(xy, float)
    x, y = (xy[:, 0] - 1775) / 1000, (xy[:, 1] - 1100) / 1000
    cols = [np.ones_like(x)]
    for o in range(1, ORDER + 1):
        for i in range(o + 1): cols.append(x ** (o - i) * y ** i)
    return np.stack(cols, 1) @ COEF

lab = np.load('labels.npy'); H, W = lab.shape
votes = {int(k): v for k, v in json.load(open('region_votes.json'))['votes'].items()}

LATIN2BOOK = {
 'Moesia II': 'Misia', 'Thracia': 'Tracia', 'Haemimontus': 'Haemimontos', 'Europa': 'Europa', 'Scythia': 'Escitia',
 'Rhodope': 'Rodope', 'Macedonia II Salutaris': 'Macedonia', 'Macedonia I': 'Macedonia', 'Insulae': 'Islas',
 'Achaea': 'Acaya', 'Thessalia': 'Tesalia', 'Epirus Vetus': 'Epiro Antiguo', 'Epirus Nova': 'Epiro Nuevo',
 'Dacia ripensis': 'Dacia Ripuaria', 'Dacia mediterranea': 'Dacia Mediterranea', 'Dardania': 'Dardania',
 'Praevalitana': 'Praevalis', 'PhoeniceLibanensis': 'Fenicia Libanesia', 'Phoenice': 'Fenicia', 'Arabia': 'Arabia',
 'Palaestina I': 'Palestina I', 'Palaestina II': 'Palestina II', 'Palaestina III Salutaris': 'Palestina III',
 'Aegyptus': 'Egipto', 'Augustamnica': 'Augustámnica', 'Arcadia': 'Arcadia', 'Thebais': 'Tebas',
 'Libya Inferior': 'Libia Marmárica', 'Libya Superior': 'Libia Pentápolis', 'Creta': 'Creta', 'Cyprus': 'Chipre',
 'Syria I': 'Siria I', 'Syria II Salutaris': 'Siria II', 'Euphratensis': 'Eufratesia', 'Osroene': 'Osroena',
 'Mesopotamia': 'Mesopotamia', 'Pontus Polemoniacus': 'Ponto Polemoniaco', 'Helenopontus': 'Helenoponto',
 'Paphlagonia': 'Paflagonia', 'Honorias': 'Honoria', 'Galatia I': 'Galacia', 'Galatia II Salutaris': 'Galacia Salutaria',
 'Pamphylia': 'Pamfilia I', 'Isauria': 'Isauria', 'Caria': 'Caria', 'Lycia': 'Licia', 'Asia': 'Asia', 'Lydia': 'Lidia',
 'Hellespontus': 'Helesponto', 'Bithynia': 'Bitinia', 'Armenia I': 'Armenia I', 'Armenia II': 'Armenia II',
 'Cappadocia I': 'Capadocia I', 'Cappadocia II': 'Capadocia II', 'Cilicia I': 'Cilicia I', 'Cilicia II': 'Cilicia II',
 'Lycaonia': 'Licaonia', 'Pisidia': 'Pisidia', 'Phrygia I Pacatiana': 'Frigia Pacatiana', 'Phrygia II Salutaris': 'Frigia Salutaria',
 'Africa Proconsularis (Zeugitana)': 'África', 'Moesia I': None,
}
BOOK2LATIN = {}
for k, v in LATIN2BOOK.items():
    if v and v not in BOOK2LATIN: BOOK2LATIN[v] = k
BOOK2LATIN['Pamfilia II'] = 'Pamphylia'
OUTSIDE = {'Taurica', 'Armenia Maior', 'Satrapiae', 'Sophene', 'Sophanene', 'Arzanene', 'Belabitene', 'Anzitene',
           'Ingilene', 'Syspiritis', 'Karanitis', 'Chorzane', 'Derxene', 'Akilisine', 'Daranalis'}

def clean(t): return re.sub(r'\s+', ' ', t).strip()
# multi-line labels arrive as separate texts; rebuild the province names a region holds
JOIN = {('Galatia II', 'Salutaris'): 'Galatia II Salutaris', ('Phrygia II', 'Salutaris'): 'Phrygia II Salutaris',
        ('Pacatiana', 'Phrygia I'): 'Phrygia I Pacatiana', ('Macedonia II', 'Salutaris'): 'Macedonia II Salutaris',
        ('Dacia', 'ripensis'): 'Dacia ripensis', ('Dacia', 'mediterranea'): 'Dacia mediterranea',
        ('(Zeugitana)', 'Africa Proconsularis'): 'Africa Proconsularis (Zeugitana)'}
region_name = {}
for k, v in votes.items():
    names = sorted({clean(x) for x in v if not clean(x).isupper()})
    names = [n for n in names if n not in ('Thabraca', 'Thuburbo Maius')]
    for pair, joined in JOIN.items():
        if all(p in names for p in pair):
            names = [n for n in names if n not in pair] + [joined]
    names = [n for n in names if n not in OUTSIDE]
    if 'Arabia' in names and 'Palaestina II' in names:   # 'Palaestina II' label runs over the Jordan into Arabia
        names = ['Arabia']
    if len(names) == 1:
        region_name[k] = names[0]
    elif len(names) > 1:
        region_name[k] = ' / '.join(names)   # western merges; not used for 431 shading
    else:
        region_name[k] = 'OUTSIDE' if any(clean(x) in OUTSIDE for x in v) else None

# unlabelled regions: name from the book provinces of sees that fall inside them
sees = [s for s in csv.DictReader(open('/home/claude/out/ephesus431_sees.csv', encoding='utf-8'))
        if s['lat'] and s['geo_status'] != 'auto fuzzy - unreviewed']
inv = None
from numpy.linalg import lstsq
# inverse transform (lon/lat -> svg px) by fitting a cubic on a grid
gx, gy = np.meshgrid(np.linspace(0, W, 60), np.linspace(0, H, 40)); grid = np.stack([gx.ravel(), gy.ravel()], 1)
gll = to_ll(grid)
def design(ll):
    x, y = (ll[:, 0] - 20) / 10, (ll[:, 1] - 38) / 10
    cols = [np.ones_like(x)]
    for o in range(1, 4):
        for i in range(o + 1): cols.append(x ** (o - i) * y ** i)
    return np.stack(cols, 1)
ICOEF = lstsq(design(gll), grid, rcond=None)[0]
def to_px(ll): return design(np.asarray(ll, float)) @ ICOEF

reg_sees = {}
for s in sees:
    px = to_px([[float(s['lon']), float(s['lat'])]])[0]; x, y = int(round(px[0])), int(round(px[1]))
    if 0 <= x < W and 0 <= y < H:
        r = lab[y, x]
        if r == 0:  # on a border line or coast: nearest region within 6 px
            win = lab[max(0, y - 6):y + 7, max(0, x - 6):x + 7]; vals = win[win > 0]
            r = np.bincount(vals).argmax() if len(vals) else 0
        if r: reg_sees.setdefault(int(r), []).append(s['province'])
n_named_by_sees = 0
for r, provs in reg_sees.items():
    if region_name.get(r) is None:
        bp = max(set(provs), key=provs.count)
        if bp in BOOK2LATIN:
            region_name[r] = BOOK2LATIN[bp]; n_named_by_sees += 1
# small unlabelled Aegean islands -> Insulae
areas = np.bincount(lab.ravel())
cents = ndimage.center_of_mass(np.ones_like(lab), lab, range(lab.max() + 1))
for r in range(1, lab.max() + 1):
    if region_name.get(r) is None and areas[r] > 15:
        lo, la = to_ll([[cents[r][1], cents[r][0]]])[0]
        if 23.4 < lo < 28.6 and 35.6 < la < 40.3 and areas[r] < 4000:
            region_name[r] = 'Insulae'
# agreement check: sees in each named region vs the book's province for them
agree = tot = 0; disagree = []
for r, provs in reg_sees.items():
    nm = region_name.get(r)
    if nm in LATIN2BOOK and LATIN2BOOK[nm]:
        want = {LATIN2BOOK[nm]} | ({'Pamfilia II'} if nm == 'Pamphylia' else set())
        for p in provs:
            tot += 1
            if p in want: agree += 1
            else: disagree.append((nm, p))
from collections import Counter
print(f'sees agreeing with atlas province: {agree}/{tot} ({100*agree/tot:.0f}%)')
print('top disagreements', Counter(disagree).most_common(15))
print('regions named by sees', n_named_by_sees)

# fill border-line pixels with the nearest region so neighbours share edges
named = np.zeros_like(lab)
names = sorted({v for v in region_name.values() if v and v != 'OUTSIDE'})
idx = {n: i + 1 for i, n in enumerate(names)}
for r, nm in region_name.items():
    if nm in idx: named[lab == r] = idx[nm]
land = cv2.imread('base.png').astype(np.int16)
b, g, rr = land[..., 0], land[..., 1], land[..., 2]
sea = ((b > g + 4) & (b > rr + 30)).astype(np.uint8)
sea = cv2.morphologyEx(sea, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
landmask = sea == 0
dist, (iy, ix) = ndimage.distance_transform_edt(named == 0, return_indices=True)
filled = named[iy, ix]
filled[(~landmask) | (dist > 6)] = 0
filled[(lab > 0) & (named == 0)] = 0  # keep outside-empire land empty

def mask_to_geom(m):
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    polys = []
    if hier is None: return None
    hier = hier[0]
    for i, c in enumerate(cs):
        if hier[i][3] != -1 or len(c) < 4: continue
        shell = to_ll(c[:, 0, :] + 0.5)
        holes = []
        ch = hier[i][2]
        while ch != -1:
            if len(cs[ch]) >= 4: holes.append(to_ll(cs[ch][:, 0, :] + 0.5))
            ch = hier[ch][0]
        p = Polygon(shell, holes).buffer(0)
        if p.area > 1e-4: polys.append(p)
    return unary_union(polys) if polys else None

out = []
for nm, i in idx.items():
    gm = mask_to_geom(filled == i)
    if gm is None: continue
    gm = gm.simplify(0.01, preserve_topology=True)
    book = LATIN2BOOK.get(nm)
    out.append(dict(latin=nm, book=[book] + (['Pamfilia II'] if nm == 'Pamphylia' else []) if book else [], geom=mapping(gm)))
# land (everything that's land in the atlas) for the background
land_geom = mask_to_geom(landmask.astype(np.uint8)).simplify(0.01, preserve_topology=True)

# diocese / frontier lines from the Borders layer (wider strokes), moved to lon/lat
S = '{http://www.w3.org/2000/svg}'; LAB = '{http://www.inkscape.org/namespaces/inkscape}label'
root = ET.parse('r400.svg').getroot(); lay = {g.get(LAB): g for g in root.findall(S + 'g')}
dlines = []
for p in lay['Borders'].findall(S + 'path'):
    st = p.get('style') or ''
    w = float(re.search(r'stroke-width:([\d.]+)', st).group(1)); col = re.search(r'stroke:(#\w+)', st).group(1)
    if w < 2.5 and col == '#000000': continue
    kind = 'east-west' if col == '#b40000' else ('frontier' if 'dasharray:none' in st or 'stroke-dasharray' not in st else 'diocese')
    pts = []
    for seg in parse_path(p.get('d')):
        n = max(2, int(seg.length() / 6)); pts += [(z.real, z.imag) for z in (seg.point(t) for t in np.linspace(0, 1, n))]
    ll = to_ll(pts)
    dlines.append(dict(kind=kind, coords=[[round(a, 3), round(b_, 3)] for a, b_ in ll]))
print('province polygons', len(out), '| line paths', len(dlines), {k: sum(d['kind'] == k for d in dlines) for k in ('diocese', 'frontier', 'east-west')})
json.dump(dict(provinces=out, land=mapping(land_geom), lines=dlines), open('atlas_layers.json', 'w'))
