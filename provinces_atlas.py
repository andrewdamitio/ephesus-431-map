"""Province polygons from the c. 400 AD atlas SVG (Cplakidas, Wikimedia Commons, CC BY-SA).

1. Land mask from the SVG's own relief raster (sea = blue pixels; rivers removed by opening).
2. All border paths of the 'Borders' layer drawn onto the mask as 5 px lines.
3. Connected land regions = provinces; each named from the 'Provinces' layer labels inside it.
4. Regions vectorised (cv2 contours) and moved to lon/lat with the fitted georeference.
"""
import xml.etree.ElementTree as ET, re, json, numpy as np, cv2
from svgpathtools import parse_path
from shapely.geometry import Polygon, Point, mapping
from shapely.ops import unary_union

S = '{http://www.w3.org/2000/svg}'; LAB = '{http://www.inkscape.org/namespaces/inkscape}label'
root = ET.parse('r400.svg').getroot(); lay = {g.get(LAB): g for g in root.findall(S + 'g')}
im = cv2.imread('base.png').astype(np.int16)
H, W = im.shape[:2]
b, g, r = im[..., 0], im[..., 1], im[..., 2]
sea = ((b > g + 4) & (b > r + 30)).astype(np.uint8)
sea = cv2.morphologyEx(sea, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))     # drop rivers
sea = cv2.morphologyEx(sea, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
land = (1 - sea).astype(np.uint8)

lines = np.zeros((H, W), np.uint8)
for p in lay['Borders'].findall(S + 'path'):
    path = parse_path(p.get('d'))
    for seg in path:
        n = max(2, int(seg.length() / 2))
        pts = np.array([[z.real, z.imag] for z in (seg.point(t) for t in np.linspace(0, 1, n))], np.int32)
        cv2.polylines(lines, [pts], False, 1, 5)
regions = (land & (1 - lines)).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(regions, connectivity=4)
print('regions', n - 1)

def mat(tr):
    if not tr: return np.eye(3)
    m = re.match(r'(\w+)\(([^)]*)\)', tr); k = m.group(1); v = [float(x) for x in re.split(r'[ ,]+', m.group(2).strip())]
    if k == 'matrix': a, b_, c, d, e, f = v; return np.array([[a, c, e], [b_, d, f], [0, 0, 1]])
    if k == 'translate': return np.array([[1, 0, v[0]], [0, 1, v[1] if len(v) > 1 else 0], [0, 0, 1]])
    if k == 'rotate':
        a = np.radians(v[0]); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    if k == 'scale': sy = v[1] if len(v) > 1 else v[0]; return np.array([[v[0], 0, 0], [0, sy, 0], [0, 0, 1]])
    return np.eye(3)

# province labels: every tspan line separately, sampled along its text width
labs = []
for t in lay['Provinces'].iter(S + 'text'):
    M = mat(t.get('transform'))
    fs = float((re.search(r'font-size:([\d.]+)px', t.get('style') or '') or re.search(r'x', 'x0')).group(1)) if re.search(r'font-size:([\d.]+)px', t.get('style') or '') else 14.0
    spans = t.findall(S + 'tspan') or [t]
    full = re.sub(r'\s+', ' ', ''.join(t.itertext())).strip()
    for sp in spans:
        txt = re.sub(r'\s+', ' ', ''.join(sp.itertext())).strip()
        if not txt or not sp.get('x'): continue
        x, y = float(sp.get('x').split()[0]), float(sp.get('y').split()[0])
        pts = []
        for f in np.linspace(0, 1, 9):
            q = M @ np.array([x + f * 0.5 * fs * len(txt), y - 0.35 * fs, 1])
            pts.append((int(q[0]), int(q[1])))
        labs.append(dict(text=full, line=txt, pts=pts))
print('label lines', len(labs))

# vote: which region does each label line sit in
votes = {}
for L in labs:
    hits = [lab[y, x] for x, y in L['pts'] if 0 <= x < W and 0 <= y < H and lab[y, x] > 0]
    if hits:
        reg = max(set(hits), key=hits.count)
        votes.setdefault(int(reg), []).append(L['text'])
json.dump(dict(votes={k: v for k, v in votes.items()}), open('region_votes.json', 'w'), ensure_ascii=False, indent=0)
np.save('labels.npy', lab)
big = [(i, stats[i, cv2.CC_STAT_AREA]) for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 300]
print('regions >300px', len(big), '| labelled', len(votes))
for k, v in sorted(votes.items()):
    print(k, stats[k, cv2.CC_STAT_AREA], sorted(set(v)))
