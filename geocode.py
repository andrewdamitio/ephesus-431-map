"""Geocode episcopal sees (Spanish forms from Guillén 2001) against the Pleiades gazetteer.

Method: build a phonetic key that collapses Spanish/Latin/Greek spelling differences
(c/k/q, f/ph, i/y/j, u/v, z/s, endings), then look for Pleiades settlements whose title or
romanized names share the key (exact, then fuzzy >= 0.84), restricted to the see's province
box (+1 deg). Ties broken by place type (settlement > other) and distance to box centre.
Output: sees.csv with match_method / pleiades_id / lat / lon and a confidence label.
"""
import csv, json, re, unicodedata, difflib, math
from collections import defaultdict
from provinces import PROV, canon

PL = '/home/claude/pleiades/repo/data/gis/'

def ascii_(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()

def pkey(s):
    s = ascii_(s)
    s = re.sub(r'[^a-z ]', '', s)
    words = s.split()
    out = []
    for w in words:
        w = w.replace('ph', 'f').replace('th', 't').replace('ch', 'k').replace('qu', 'k').replace('rh', 'r')
        w = re.sub(r'c', 'k', w); w = w.replace('x', 'ks')
        w = re.sub(r'[yj]', 'i', w); w = w.replace('v', 'u').replace('w', 'u').replace('z', 's')
        w = w.replace('ae', 'e').replace('oe', 'e').replace('ou', 'u').replace('ei', 'i')
        w = re.sub(r'h', '', w)
        w = re.sub(r'(.)\1+', r'\1', w)
        w = re.sub(r'(polis|poli|pol)$', 'pol', w)
        w = re.sub(r'(ion|ium|eum|eon|on|um|us|os|is|es|as|ai|e|a|i|o|u)$', '', w) if len(w) > 4 else w
        out.append(w)
    return ''.join(out)

# ---- load Pleiades -------------------------------------------------------
types = defaultdict(set)
for r in csv.DictReader(open(PL + 'places_place_types.csv', encoding='utf-8-sig')):
    types[r['place_id']].add(r['place_type'])
places = {}
for r in csv.DictReader(open(PL + 'places.csv', encoding='utf-8-sig')):
    try:
        lat, lon = float(r['representative_latitude']), float(r['representative_longitude'])
    except ValueError:
        continue
    places[r['id']] = dict(id=r['id'], title=r['title'], lat=lat, lon=lon, names={r['title']},
                           prec=r['location_precision'])
for r in csv.DictReader(open(PL + 'names.csv', encoding='utf-8-sig')):
    p = places.get(r['place_id'])
    if p:
        for f in (r['romanized_form_1'], r['romanized_form_2'], r['romanized_form_3']):
            for part in re.split(r',\s*', f or ''):
                if part.strip():
                    p['names'].add(part.strip())
GOOD = {'settlement', 'settlement-modern', 'fortified-settlement', 'urban', 'polis', 'church',
        'city', 'station', 'fort', 'archaeological-site', 'island'}
keyed = defaultdict(set)
for pid, p in places.items():
    for n in p['names']:
        for part in re.split(r'[/(]', n):
            kk = pkey(part)
            if len(kk) >= 3:
                keyed[kk].add(pid)
KEYS = list(keyed)

# Manual overrides for sees whose Spanish form is far from Pleiades titles
# (exonyms or names changed in late antiquity). Pleiades place titles.
ALIAS = {
 'Constantinopla': 'Constantinopolis', 'Alejandría': 'Alexandria', 'Antioquía': 'Antiochia',
 'Jerusalén': 'Hierosolyma', 'Roma': 'Roma', 'Cartago': 'Carthago', 'Éfeso': 'Ephesus',
 'Esmirna': 'Smyrna', 'Cícico': 'Kyzikos', 'Tesalónica': 'Thessalonica', 'Cesarea': 'Caesarea',
 'Ancira': 'Ankyra', 'Nicomedia': 'Nikomedeia', 'Calcedonia': 'Chalcedon', 'Sardes': 'Sardis',
 'Tiro': 'Tyrus', 'Damasco': 'Damascus', 'Edesa': 'Edessa', 'Emesa': 'Emesa', 'Corinto': 'Korinthos',
 'Atenas': 'Athenae', 'Gaza': 'Gaza', 'Jope': 'Ioppe', 'Joppe': 'Ioppe', 'Rodas': 'Rhodos',
 'Mileto': 'Miletos', 'Pérgamo': 'Pergamon', 'Tebas': 'Thebai', 'Filipos': 'Philippi',
 'Larisa': 'Larisa', 'Heraclea': 'Herakleia', 'Pelusion': 'Pelusium', 'Cirene': 'Cyrene',
 'Tarsos': 'Tarsus', 'Seleucia': 'Seleukeia', 'Laodicea': 'Laodikeia', 'Apamea': 'Apameia',
 'Hierápolis': 'Hierapolis', 'Neocesarea': 'Neokaisareia', 'Melitene': 'Melitene',
 'Sárdica': 'Serdica', 'Dirraquion': 'Dyrrachium', 'Nicópolis': 'Nikopolis', 'Gortina': 'Gortyn',
 'Cnosos': 'Knossos', 'Escodra': 'Scodra', 'Amida': 'Amida', 'Bostra': 'Bostra', 'Berea': 'Beroia',
 'Ciro': 'Kyrrhos', 'Zeugma': 'Zeugma', 'Samosata': 'Samosata', 'Tomi': 'Tomis',
 'Marcianópolis': 'Marcianopolis', 'Durostoros': 'Durostorum', 'Iconion': 'Ikonion',
 'Side': 'Side', 'Perge': 'Perge', 'Atalia': 'Attaleia', 'Mira': 'Myra', 'Patara': 'Patara',
 'Tiana': 'Tyana', 'Gangra': 'Gangra', 'Amasia': 'Amaseia', 'Trapezunte': 'Trapezus',
 'Afrodisia': 'Aphrodisias', 'Mindos': 'Myndos', 'Halicarnaso': 'Halikarnassos',
 'Lesbos': 'Mytilene', 'Quíos': 'Chios', 'Paros': 'Paros', 'Ténedos': 'Tenedos',
 'Hermópolis': 'Hermopolis Magna', 'Oxirinco': 'Oxyrhynchus', 'Tinis': 'Thinis',
 'Panópolis': 'Panopolis', 'Coptos': 'Koptos', 'Ptolemais': 'Ptolemais',
}

# (see, province) specific overrides: Greek/Latin form to search in Pleiades
PALIAS = {
 ('Coloa', 'Asia'): 'Koloe', ('Magnesia', 'Asia'): 'Magnesia ad Maeandrum', ('Anea', 'Asia'): 'Anaia', ('Cima', 'Asia'): 'Kyme',
 ('Pergamo', 'Asia'): 'Pergamon', ('Cratea', 'Honoria'): 'Krateia',
 ('Comana', 'Ponto Polemoniaco'): 'Komana', ('Cucuso', 'Armenia II'): 'Kokousos',
 ('Cicico', 'Helesponto'): 'Kyzikos', ('Cícico', 'Helesponto'): 'Kyzikos',
 ('Trípoli', 'Lidia'): 'Tripolis', ('Ciatira', 'Lidia'): 'Thyateira', ('Setas', 'Lidia'): 'Saittai',
 ('Laodicea', 'Frigia Pacatiana'): 'Laodicea ad Lycum', ('Dioclea', 'Frigia Pacatiana'): 'Diokleia',
 ('lasos', 'Caria'): 'Iasos', ('Iasos', 'Caria'): 'Iasos', ('Maronea', 'Rodope'): 'Maroneia',
 ('Coela', 'Europa'): 'Koila', ('Onufis', 'Egipto'): 'Onouphis', ('Paralos', 'Egipto'): 'Paralos',
 ('Casion', 'Augustámnica'): 'Kasion', ('Hefesto', 'Augustámnica'): 'Hephaistos',
 ('Sala', 'Augustámnica'): 'Sile', ('Anteópolis', 'Tebas'): 'Antaiopolis',
 ('Maiuma', 'Palestina I'): 'Maiumas', ('Libias', 'Palestina I'): 'Livias',
 ('Parembole', 'Palestina I'): 'Parembole', ('Licostomio', 'Macedonia'): 'Lykostomion',
 ('Neva', 'Arabia'): 'Neve', ('Lampa', 'Creta'): 'Lappa', ('Megara', 'Acaya'): 'Megara',
 ('Paros', 'Islas'): 'Paros', ('Laodicea', 'Fenicia Libanesia'): 'Laodicea ad Libanum',
 ('Cleopatris', 'Egipto'): 'Kleopatris', ('Taua', 'Egipto'): 'Taua',
}
# pinned to a Pleiades id after review (homonyms the name key can't separate)
PIN = {('Hier-polis', 'Frigia Pacatiana'): '638860', ('Hierápolis', 'Frigia Pacatiana'): '638860',
       ('Apolonia', 'Bitinia'): '511151', ('lonópolis', 'Paflagonia'): '844847',
       ('Ionópolis', 'Paflagonia'): '844847', ('Pafos', 'Chipre'): '707586',
       ('Heraclea', 'Europa'): '511357', ('Estratonicia', 'Lidia'): '550898',
       ('Afroditópolis', 'Arcadia'): '736889', ('Seleucia', 'Isauria'): '648771',
       ('Tebas', 'Tesalia'): '541137'}
# matches checked by eye and rejected (wrong place / not determinable from Pleiades title)
REJECT = {('Palaiópolis', 'Asia'), ('Siae', 'Asia'), ('Afnaeon', 'Augustámnica')}

def centre(box):
    return ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)

def inbox(p, box, pad=1.0):
    return box[0] - pad <= p['lat'] <= box[1] + pad and box[2] - pad <= p['lon'] <= box[3] + pad

def rank(p, box):
    c = centre(box)
    d = math.hypot(p['lat'] - c[0], p['lon'] - c[1])
    t = types.get(p['id'], set())
    return (0 if t & GOOD else 1, 0 if p['prec'] == 'precise' else 1, d)

def rank2(p, box, kk):
    titles = [pkey(re.sub(r'\(.*?\)', '', x)) for x in p['title'].split('/') if x.strip()]
    return (0 if kk in titles else 1,) + (rank(p, box) if box else (0, 0, 0))

def geocode(see, prov):
    box = PROV.get(prov, (None, None, None))[2] if prov else None
    tries = []
    names = [see] + [x.strip() for x in re.split(r'\s+y\s+|/', see) if x.strip() != see]
    if (see, prov) in PIN:
        return places[PIN[(see, prov)]], 'pinned', 1
    if (see, prov) in REJECT:
        return None, 'rejected-on-review', 0
    if (see, prov) in PALIAS:
        names = [PALIAS[(see, prov)]] + names
    elif see in ALIAS:
        names = [ALIAS[see]] + names
    for nm in names:
        kk = pkey(nm)
        if len(kk) < 3:
            continue
        cands = [places[i] for i in keyed.get(kk, ())]
        if box:
            inb = [p for p in cands if inbox(p, box)]
        else:
            inb = cands
        if inb:
            inb.sort(key=lambda p: rank2(p, box, kk))
            return inb[0], 'exact-key', len(inb)
        # fuzzy within box
        close = difflib.get_close_matches(kk, KEYS, n=12, cutoff=0.84)
        fz = []
        for ck in close:
            for i in keyed[ck]:
                p = places[i]
                if not box or inbox(p, box):
                    fz.append((difflib.SequenceMatcher(None, kk, ck).ratio(), p))
        if fz:
            fz.sort(key=lambda x: (-round(x[0], 2), rank(x[1], box) if box else (0,)))
            return fz[0][1], f'fuzzy-{fz[0][0]:.2f}', len(fz)
    return None, 'none', 0

if __name__ == '__main__':
    bishops = json.load(open('bishops.json'))
    idx = json.load(open('index.json'))
    sees = {}
    for b in bishops:
        see = 'Roma' if b['see'] == 'Legado romano' else b['see']
        prov = 'Roma' if see == 'Roma' else b['province']
        sees.setdefault((see, prov), dict(see=see, province=prov, bishops=[]))['bishops'].append(b)
    # sees listed in the book's geography chapter (pp. 59-117) with no bishop at Ephesus
    present_keys = {(pkey(s), p) for s, p in sees}
    absent = 0
    for s in idx['sees']:
        if not any(59 <= p <= 117 for p in s['pages']):
            continue
        prov = canon(s['prov'])
        if not prov:
            continue
        if (pkey(s['see']), prov) in present_keys:
            continue
        present_keys.add((pkey(s['see']), prov))
        sees[(s['see'], prov)] = dict(see=s['see'], province=prov, bishops=[])
        absent += 1
    out = []
    for (see, prov), v in sees.items():
        p, how, n = geocode(see, prov)
        dio, pt, _ = PROV.get(prov, ('', '', None))
        out.append(dict(see=see, province=prov, diocese=dio, patriarchate=pt,
                        has_bishop_at_ephesus=bool(v['bishops']),
                        n_bishops=len(v['bishops']),
                        pleiades_id=p['id'] if p else '', pleiades_title=p['title'] if p else '',
                        lat=round(p['lat'], 5) if p else '', lon=round(p['lon'], 5) if p else '',
                        match_method=('alias+' if (see in ALIAS or (see, prov) in PALIAS) else '') + how, n_candidates=n,
                        confidence=('' if not p else 'high' if (how == 'pinned' or 'alias' in how or (see in ALIAS or (see, prov) in PALIAS)) or (how == 'exact-key' and n == 1)
                                    else 'medium' if how == 'exact-key' else 'low')))
    json.dump(out, open('sees.json', 'w'), ensure_ascii=False, indent=1)
    pres = [o for o in out if o['has_bishop_at_ephesus']]
    print('sees total', len(out), '| present', len(pres), '| absent', absent)
    for grp, rows in [('present', pres), ('absent', [o for o in out if not o['has_bishop_at_ephesus']])]:
        m = [o for o in rows if o['pleiades_id']]
        ex = [o for o in m if 'exact' in o['match_method']]
        print(f'{grp}: matched {len(m)}/{len(rows)} ({100*len(m)/len(rows):.0f}%), exact-key {len(ex)}')
