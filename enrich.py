"""Second pass on see locations (13 Dec 2026).

1. Places 7 previously unlocated sees from archaeological / gazetteer sources (MANUAL).
2. Replaces island / region centroids and an archaic-period site with the late-antique city (FIXES).
3. Cross-checks every located see against DARE (Digital Atlas of the Roman Empire) and
   rates each location: confirmed / located / approximate / uncertain / unlocated.
Reads and rewrites sees.json; writes location_notes.json (for the README/map).
"""
import json, math, re, csv
from geocode import pkey

S = json.load(open('sees.json'))
D = json.load(open('/home/claude/geo2/dare_all.geojson'))['features']
PL = {r['id']: r for r in csv.DictReader(open('/home/claude/pleiades/repo/data/gis/places.csv', encoding='utf-8-sig'))}

# (see, province): (lat, lon, certainty, source, note)
MANUAL = {
 ('Trípoli', 'Lidia'): (38.03957, 28.95087, 'confirmed', 'vici.org 2276; excavations of Pamukkale Univ. (B. Duman)',
                        'Tripolis ad Maeandrum, excavated ruins at Yenicekent (Buldan, Denizli)'),
 ('Comana', 'Ponto Polemoniaco'): (40.35737, 36.63859, 'confirmed', 'Wikidata Q2140586 / Pleiades 857095; METU excavations (B. Erciyas)',
                        'Komana Pontike, excavated site at Gümenek near Tokat'),
 ('Casion', 'Augustámnica'): (31.2116, 33.0779, 'approximate', 'Pleiades 687872 (Casius Mons)',
                        'Town of Kasion beside Mt Casius (Ras Qasrun, N Sinai coast); placed at the mountain'),
 ('Arcadiópolis', 'Asia'): (38.08877, 27.73508, 'uncertain', 'iDAI.gazetteer (Tire); identification per Wikipedia, unsourced',
                        'Identified with modern Tire; Pleiades lists Arkadiupolis as unlocated'),
 ('Maiuma', 'Palestina I'): (31.5232, 34.43391, 'approximate', 'DARE (Gazaion Limen/Constantia, ±2 km)',
                        'Assumed to be Maiumas of Gaza (Constantia), Gaza\'s port'),
 ('Taua', 'Egipto'): (30.76541, 31.00693, 'approximate', 'DARE (Ezbet Tuwa near Tanta, ±2 km)',
                        'Identified by the surviving village name Tuwa'),
 ('Setas', 'Lidia'): (38.781326, 28.632538, 'confirmed', 'vici.org 42627 (Saittai/Sidas Kale; theatre recorded to ±5 m)',
                        'Saittai, ruins at Sidas Kale near Gümele/İçikler; Pleiades point lies ~9 km south'),
 ('Parnaso', 'Capadocia II'): (39.054632, 33.586987, 'confirmed', 'DARE (Değirmenyolu/Parlasan, ±20 m); Arslan, Niewöhner & Yeğin, Anatolian Studies 73 (2023)',
                        'Parnassos at Değirmenyolu (Parlasan), where the episcopal palace and a church have been excavated'),
 ('Paralos', 'Egipto'): (31.47815, 30.86148, 'approximate', 'Pleiades 727187 (Paralios Limne)',
                        'Placed at the lagoon (Lake Burullus) the town took its name from; town site unknown'),
}
# late-antique city instead of island/region centroid or Archaic site
FIXES = {
 ('Esmirna', 'Asia'): '550893',     # Smyrna/Eurydikeia (Roman city), not Old Smyrna at Bayraklı
 ('Paros', 'Islas'): '599867',      # Paros (settlement)
 ('Rodas', 'Islas'): '590030',      # Rhodos (settlement)
}
DARE_FIX = {('Ténedos', 'Islas'): (39.8278355, 26.0497905, 'DARE (Bozcaada town)')}
# island sees whose see-city is known: use the town (DARE), not the island centre
ISLAND_TOWN = {'Cos': (36.893617, 27.290683, 'DARE (Kos town)'), 'Egina': (37.74991, 23.42372, 'DARE (Aigina town)'),
               'Esciro': (38.903, 24.5654, 'DARE (Skyros, Kastro)'), 'Escopelo': (39.119096, 23.719616, 'DARE (Skopelos town)')}
UNLOC_NOTE = {
 'Evaza': 'Euaza: Pleiades lists it but the site is unknown', 'Siae': 'Siai: site unknown (Pleiades unlocated)',
 'Valentinianópolis': 'Auliou Kome/Valentinianopolis: site unknown', 'Teodosiana': 'Theodosiana: site unknown',
 'Valencia': 'Oualentia: site unknown', 'Afnaeon': 'Aphnaion: site unknown', 'Cleopatris': 'Kleopatris (Delta): site unknown',
 'Helearquia': 'Helearchia: site unknown', 'Onufis': 'Onouphis: two candidate sites ~45 km apart',
 'Septimiace': 'Septimiake: known only as a district', 'Distis': 'Disthis: site unknown',
 'Parembole': 'Bishop of the Saracen encampments: a nomadic see with no fixed site',
 'Licostomio': 'Lykostomion: in the Tempe gorge, exact site unknown',
}

def km(lat1, lon1, lat2, lon2):
    return 111.2 * math.hypot((lon1 - lon2) * math.cos(math.radians((lat1 + lat2) / 2)), lat1 - lat2)
idx = {}
for f in D:
    for nm in (f['properties'].get('ancient') or '').split('/'):
        nm = re.sub(r'\(.*?\)|\?|\*', '', nm).strip()
        if nm: idx.setdefault(pkey(nm), []).append(f)

for s in S:
    key = (s['see'], s['province'])
    s.update(location_certainty='', location_source='', location_note='', dare_check_km='')
    if key in MANUAL:
        lat, lon, cert, src, note = MANUAL[key]
        s.update(lat=lat, lon=lon, pleiades_id=s.get('pleiades_id') or '', location_certainty=cert,
                 location_source=src, location_note=note, match_method='manual-research')
        continue
    if key in FIXES:
        p = PL[FIXES[key]]
        s.update(pleiades_id=p['id'], pleiades_title=p['title'], lat=round(float(p['representative_latitude']), 5),
                 lon=round(float(p['representative_longitude']), 5), match_method='pinned-after-crosscheck')
    if s['see'] in ISLAND_TOWN and '(island)' in (s.get('pleiades_title') or ''):
        lat, lon, src = ISLAND_TOWN[s['see']]
        s.update(lat=lat, lon=lon, match_method=s['match_method'] + '+island-town', location_source=src)
        s['pleiades_title'] = s['pleiades_title'].replace(' (island)', '')
    if key in DARE_FIX:
        lat, lon, src = DARE_FIX[key]
        s.update(lat=round(lat, 5), lon=round(lon, 5), match_method='dare-after-crosscheck')
        s['location_source'] = src
    if key == ('Hefesto', 'Augustámnica'):
        s.update(location_certainty='uncertain', location_source=f"Pleiades {s.get('pleiades_id','')} (Barrington grid position)",
                 location_note='Site unknown in the literature; Pleiades and DARE guesses lie 32 km apart')
        continue
    if not s['lat']:
        s['location_certainty'] = 'unlocated'
        s['location_note'] = UNLOC_NOTE.get(s['see'], 'no confident identification found')
        continue
    title0 = s.get('pleiades_title') or ''
    if '(island)' in title0:
        base = title0.split('(island)')[0].split('/')[-1].strip()
        cands = [p for p in PL.values() if p['title'] in (f'{base} (settlement)', base) and p['representative_latitude']]
        cands = [p for p in cands if km(float(s['lat']), float(s['lon']), float(p['representative_latitude']), float(p['representative_longitude'])) < 40]
        if cands:
            p = cands[0]
            s.update(pleiades_id=p['id'], pleiades_title=p['title'], lat=round(float(p['representative_latitude']), 5),
                     lon=round(float(p['representative_longitude']), 5), match_method=s['match_method'] + '+island-town')
    lat, lon = float(s['lat']), float(s['lon'])
    title = s.get('pleiades_title') or ''
    keys = {pkey(x) for x in re.sub(r'\(.*?\)|\?|\*', '', title).split('/') if x.strip()} | {pkey(s['see'])}
    cands = [f for k in keys for f in idx.get(k, [])]
    cands = [f for f in cands if km(lat, lon, f['geometry']['coordinates'][1], f['geometry']['coordinates'][0]) < 60]
    d = None
    if cands:
        f = min(cands, key=lambda f: km(lat, lon, f['geometry']['coordinates'][1], f['geometry']['coordinates'][0]))
        d = km(lat, lon, f['geometry']['coordinates'][1], f['geometry']['coordinates'][0])
        s['dare_check_km'] = round(d, 1)
    if s.get('confidence') == 'low' and not s['has_bishop_at_ephesus'] and (d is None or d > 6):
        s.update(lat='', lon='', location_certainty='unlocated', location_source='',
                 location_note='Only a loose name match in Pleiades, not confirmed by DARE; dropped')
        continue
    prec = PL.get(s.get('pleiades_id') or '', {}).get('location_precision', '')
    if not s['location_source']:
        s['location_source'] = f"Pleiades {s['pleiades_id']}" if s.get('pleiades_id') else ''
    import difflib
    comps = [c.strip() for c in title.split('/') if c.strip()]
    best_c = max(comps, key=lambda c: difflib.SequenceMatcher(None, pkey(c), pkey(s['see'])).ratio()) if comps else ''
    if '?' in best_c:   # the '?' must sit on the name that identifies this see, not on an alternate name
        s['location_certainty'] = 'uncertain'; s['location_note'] = f'Pleiades marks the identification ({best_c}) as uncertain'
    elif '(island)' in title:
        s['location_certainty'] = 'approximate'; s['location_note'] = 'Placed at the centre of the island; the see-town is not pinned'
    elif prec == 'rough' or '(region' in title:
        s['location_certainty'] = 'approximate'; s['location_note'] = 'Only a rough location is known'
    elif d is not None and d > 6:
        s['location_certainty'] = 'uncertain'; s['location_note'] = f'Pleiades and DARE place it {d:.0f} km apart'
    elif d is not None and d <= 1:
        s['location_certainty'] = 'confirmed'; s['location_note'] = 'Pleiades and DARE agree within 1 km'
    elif d is not None:
        s['location_certainty'] = 'located'; s['location_note'] = f'Pleiades and DARE agree within {d:.0f} km'
    else:
        s['location_certainty'] = 'located'; s['location_note'] = 'Pleiades only (no DARE entry to compare)'

json.dump(S, open('sees.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
for grp in (True, False):
    print('present' if grp else 'absent', Counter(s['location_certainty'] for s in S if s['has_bishop_at_ephesus'] == grp))
_x=([ (s['see'], s['location_note']) for s in S if s['has_bishop_at_ephesus'] and s['location_certainty'] == 'uncertain'])
