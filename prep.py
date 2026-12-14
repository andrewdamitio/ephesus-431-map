"""Prepare map layers for the Ephesus 431 map.

1. Land = union of the ArcGIS Diocletianic diocese polygons (eastern half), plus a small
   buffer around every located see so coastal/trans-Euphrates sees aren't cut off.
2. Provinces = Voronoi cells of every located see (present + absent; unreviewed fuzzy
   matches excluded), clipped to land, dissolved by the book's province name.
   Boundaries are therefore approximate: equidistant between sees of different provinces.
3. Per-bishop stage status (see STAGES below) and per-province tallies.
Writes map_data.json for the HTML.
"""
import json, csv
import geopandas as gpd
from shapely.geometry import Point, box, MultiPoint, mapping
from shapely.ops import voronoi_diagram, unary_union

OUT = '/home/claude/out/'
EAST = box(17.5, 22.0, 47.5, 46.5)

dio = gpd.read_file(OUT + 'roman_dioceses_from_arcgis.geojson')
dio = dio[dio.intersects(EAST)].copy()
dio['geometry'] = dio.geometry.buffer(0)

sees = list(csv.DictReader(open(OUT + 'ephesus431_sees.csv', encoding='utf-8')))
bish = list(csv.DictReader(open(OUT + 'ephesus431_bishops.csv', encoding='utf-8')))
# rows marked counted = no (not at the council, or a duplicate) stay in the CSV but are left off the map
bish = [b for b in bish if b.get('counted', 'yes') != 'no']

located = [s for s in sees if s['lat'] and s['geo_status'] != 'auto fuzzy - unreviewed']
east = [s for s in located if EAST.contains(Point(float(s['lon']), float(s['lat'])))
        and s['province'] not in ('Roma', 'África')]

# ---- land ---------------------------------------------------------------
land = unary_union(list(dio.geometry)).intersection(EAST)
pts = [Point(float(s['lon']), float(s['lat'])) for s in east]
land_ext = unary_union([land] + [p.buffer(0.25) for p in pts]).buffer(0)

# ---- Voronoi provinces ---------------------------------------------------
# de-duplicate identical coordinates (two sees sharing a Pleiades place)
seen = {}
for s, p in zip(east, pts):
    seen.setdefault((round(p.x, 4), round(p.y, 4)), []).append(s)
mp = MultiPoint([Point(k) for k in seen])
cells = voronoi_diagram(mp, envelope=EAST.buffer(2))
cell_prov = []
for c in cells.geoms:
    hits = [k for k in seen if c.contains(Point(k))]
    if not hits:
        continue
    provs = [s['province'] for s in seen[hits[0]]]
    cell_prov.append((max(set(provs), key=provs.count), c.intersection(land_ext)))
gp = gpd.GeoDataFrame([{'province': p, 'geometry': g} for p, g in cell_prov if not g.is_empty], crs=4326)
prov = gp.dissolve(by='province').reset_index()
prov['geometry'] = prov.geometry.buffer(0).simplify(0.02, preserve_topology=True)

# ---- stage logic -----------------------------------------------------------
import sys; sys.path.insert(0, '/home/claude/work')
from stages import stages
for b in bish:
    b['_st'], b['_away'] = stages(b)

# ---- see points with bishops ------------------------------------------------
# short keys; the page's LISTS table gives each document's name, date and ACO volume
LIST_LABELS = [
 ('ori_protest_to_cyril_jun21', 'con'),            # Contestatio, ACO I.4
 ('cyr_present_jun22', 'att'),                     # first session, attendance, ACO I.1.2
 ('cyr_vote_cyril_letter_jun22', 'vot'),           # votes on Cyril's Second Letter, ACO I.1.2
 ('cyr_signed_deposition_jun22', 'dep'),           # deposition of Nestorius, ACO I.1.2
 ('ori_signed_deposition_of_cyril_jun26', 'ori'),  # John's council, ACO I.1.5
 ('ori_excommunicated_jul17', 'exc'),              # sentence of 17 July, ACO I.1.3
 ('cyr_signed_jul22', 'j22'),                      # session of 22 July, ACO I.1.7
]
# English names for display (the *_en columns); the Spanish forms go along as 'es'
PROV_EN = {r['province']: r['province_en'] for r in sees + bish if r.get('province_en')}
def bname(b):
    return b['bishop_en'].replace(' (presbyter)', '')
sees_out = []
by_see = {}
for b in bish:
    if not b['lat']:
        continue
    k = (b['lat'], b['lon'])
    by_see.setdefault(k, []).append(b)
for (lat, lon), bs in by_see.items():
    sees_out.append(dict(
        lat=round(float(lat), 4), lon=round(float(lon), 4),
        see=bs[0]['see_en'], es=bs[0]['see'], province=bs[0]['province_en'], diocese=bs[0]['diocese_en'],
        cert=bs[0].get('location_certainty',''), lnote=bs[0].get('location_note',''),
        bishops=[dict(name=bname(b), proxy='the deacon Besula' if b['bishop'].startswith('Capreolo') else None, es=b['bishop'], pp=b['book_pages'], faction=b['faction'], st=b['_st'], away=b['_away'],
                      represented=b['represented_not_present'] == 'yes',
                      lists=[lab for k, lab in LIST_LABELS if b[k] == 'yes'])
                 for b in bs]))
absent = [dict(lat=round(float(s['lat']), 4), lon=round(float(s['lon']), 4), see=s['see_en'], es=s['see'], province=s['province_en'], cert=s.get('location_certainty',''))
          for s in located if s['has_bishop_at_ephesus'] == 'no']
# bishops whose see could not be placed: listed beside the map instead of drawn
unplaced = [dict(name=bname(b), es=b['bishop'], pp=b['book_pages'], see=b['see_en'], es_see=b['see'], province=b['province_en'], diocese=b['diocese_en'], st=b['_st'], away=b['_away'],
                 represented=b['represented_not_present'] == 'yes',
                 lists=[lab for k, lab in LIST_LABELS if b[k] == 'yes'],
                 why=b.get('location_note') or b.get('geo_status', ''))
            for b in bish if not b['lat']]

# ---- province tallies -----------------------------------------------------
tally = {}
for b in bish:
    t = tally.setdefault(b['province'], {'n_bishops': 0, 'n_sees_known': 0, 'st': {}})
    t['n_bishops'] += 1
    for stg, v in b['_st'].items():
        t['st'].setdefault(stg, {}).setdefault(v, 0)
        t['st'][stg][v] += 1
for s in sees:
    if s['province'] in tally or True:
        tally.setdefault(s['province'], {'n_bishops': 0, 'n_sees_known': 0, 'st': {}})['n_sees_known'] += 1

def r3(geom):
    g = mapping(geom)
    def rnd(c):
        if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
            return [round(c[0], 3), round(c[1], 3)]
        return [rnd(x) for x in c]
    g['coordinates'] = rnd(g['coordinates'])
    return g

dio_east = dio.dissolve(by='diocese').reset_index()
dio_east['geometry'] = dio_east.geometry.simplify(0.02, preserve_topology=True)
data = dict(
    dioceses=[dict(name=r['diocese'], geom=r3(r.geometry)) for _, r in dio_east.iterrows()],
    provinces=[dict(name=r['province'], geom=r3(r.geometry), tally=tally.get(r['province'], {})) for _, r in prov.iterrows()],
    sees=sees_out, absent=absent, unplaced=unplaced,
    totals={stg: {} for stg in ['jun21', 'jun22', 'jun26', 'final']},
)
for b in bish:
    for stg, v in b['_st'].items():
        data['totals'][stg][v] = data['totals'][stg].get(v, 0) + 1
json.dump(data, open('/home/claude/map/map_data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('provinces', len(prov), '| see markers', len(sees_out), '| absent sees', len(absent))
print('bishops without coords', sum(1 for b in bish if not b['lat']))
print('totals', json.dumps(data['totals']))
import os; print('json KB', os.path.getsize('/home/claude/map/map_data.json') // 1024)

# ---- atlas layers (Cplakidas c. 400 AD SVG, georeferenced) -------------------
from shapely.geometry import shape as _shape
A = json.load(open('/home/claude/svg/atlas_layers.json'))
BB = box(9.0, 22.0, 48.0, 47.5)
def tally_for(books):
    t = {'n_bishops': 0, 'n_sees_known': 0, 'st': {}}
    for bk in books:
        x = tally.get(bk)
        if not x: continue
        t['n_bishops'] += x['n_bishops']; t['n_sees_known'] += x['n_sees_known']
        for stg, d in x['st'].items():
            for k, v in d.items():
                t['st'].setdefault(stg, {}).setdefault(k, 0); t['st'][stg][k] += v
    return t
atlas = []
for p in A['provinces']:
    g = _shape(p['geom']).intersection(BB)
    if g.is_empty: continue
    nm = p['latin'] if '/' not in p['latin'] else p['latin'].split(' / ')[0]
    # the atlas never closes off the Sahara, so Thebais's region ran west to Tunisia; cut it
    # just west of the Dakhla oasis (an editorial cut, not an ancient boundary)
    if nm == 'Thebais': g = g.intersection(box(28.0, 22.0, 48.0, 47.5))
    atlas.append(dict(name=nm, book=p['book'], geom=r3(g), tally=tally_for(p['book'])))
# a book province drawn as several atlas shapes (only the book's Macedonia, split into
# Macedonia I and II Salutaris): count each bishop and see in the shape it lies in or the
# nearest one, so no shape inherits bishops it never had; unlocated sees go to the shape
# with the most bishops
from shapely.geometry import Point as _Pt
_by_book = {}
for a in atlas:
    for bk in a['book']:
        _by_book.setdefault(bk, []).append(a)
for bk, As in _by_book.items():
    if len(As) < 2: continue
    shp = [_shape(a['geom']) for a in As]
    ts = [{'n_bishops': 0, 'n_sees_known': 0, 'st': {}} for _ in As]
    near = lambda lat, lon: min(range(len(As)), key=lambda i: shp[i].distance(_Pt(lon, lat)))
    for s in sees_out:
        if s['province'] != PROV_EN.get(bk, bk): continue
        t = ts[near(s['lat'], s['lon'])]; t['n_sees_known'] += 1
        for b in s['bishops']:
            t['n_bishops'] += 1
            for stg, v in b['st'].items():
                t['st'].setdefault(stg, {}).setdefault(v, 0); t['st'][stg][v] += 1
    for s in absent:
        if s['province'] == PROV_EN.get(bk, bk): ts[near(s['lat'], s['lon'])]['n_sees_known'] += 1
    top = max(range(len(As)), key=lambda i: ts[i]['n_bishops'])
    ts[top]['n_sees_known'] += tally.get(bk, {}).get('n_sees_known', 0) - sum(t['n_sees_known'] for t in ts)
    for a, t in zip(As, ts): a['tally'] = t
land = _shape(A['land']).intersection(BB).simplify(0.015, preserve_topology=True)
from shapely.geometry import LineString as _LS
lines = []
for l in A['lines']:
    g = _LS(l['coords']).intersection(BB)
    if g.is_empty: continue
    for part in getattr(g, 'geoms', [g]):
        lines.append(dict(kind=l['kind'], coords=[[round(x, 3), round(y, 3)] for x, y in part.coords]))
for a in atlas:
    a['book'] = [PROV_EN.get(x, x) for x in a['book']]
data['atlas'] = atlas; data['land'] = r3(land); data['lines'] = lines
# city labels, placed at their sees
CITIES = [('Constantinople', 'Constantinopla', 'Constantinopla'), ('Ephesus', 'Efeso', 'Asia'), ('Alexandria', 'Alejandría', 'Egipto'),
          ('Antioch', 'Antioquía', 'Siria I'), ('Jerusalem', 'Jerusalén', 'Palestina I'), ('Rome', 'Roma', 'Roma'),
          ('Thessalonica', 'Tesalónica', 'Macedonia'), ('Caesarea', 'Cesarea', 'Capadocia I'), ('Edessa', 'Edesa', 'Osroena')]
data['cities'] = [dict(name=n, lat=round(float(s['lat']), 4), lon=round(float(s['lon']), 4))
                  for n, see, pr in CITIES for s in sees if s['see'] == see and s['province'] == pr]
data['georef'] = dict(n=len(json.load(open('/home/claude/svg/georef.json'))['control']),
                      loo_median_km=round(json.load(open('/home/claude/svg/georef.json'))['loo_median_km'], 1),
                      loo_p90_km=round(json.load(open('/home/claude/svg/georef.json'))['loo_p90_km'], 1))
json.dump(data, open('/home/claude/map/map_data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('atlas provinces', len(atlas), '| lines', len(lines), '| json KB', os.path.getsize('/home/claude/map/map_data.json') // 1024)
