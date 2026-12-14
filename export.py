import sys; sys.path.insert(0, '/home/claude/work')
from stages import stages, SIDE_LABEL
"""Write the two delivered CSVs from bishops.json + sees.json."""
import json, csv
B = json.load(open('bishops.json')); S = json.load(open('sees.json'))
smap = {(s['see'], s['province']): s for s in S}
def status(s):
    if not s.get('pleiades_id') and not s.get('lat'): return 'unlocated'
    if s.get('match_method') == 'manual-research': return 'researched by hand (see location_source)'
    if s['has_bishop_at_ephesus']:
        return 'checked by eye' if s['confidence'] in ('medium', 'low') or 'alias' in s['match_method'] or 'pinned' in s['match_method'] or 'dare' in s['match_method'] else 'auto (exact name, unique in province)'
    if s['confidence'] == 'low':
        return 'auto fuzzy, confirmed by DARE' if s.get('lat') else 'unlocated'
    return {'high': 'auto (exact name, unique in province)', 'medium': 'auto (exact name, several candidates)'}.get(s['confidence'], 'auto')
LOC = ['lat', 'lon', 'location_certainty', 'location_note', 'location_source', 'dare_check_km', 'pleiades_id', 'pleiades_title', 'geo_status']
cols = ['bishop', 'see', 'province', 'diocese', 'patriarchate', 'faction', 'cyr_present_jun22', 'cyr_signed_deposition_jun22',
        'cyr_vote_cyril_letter_jun22', 'cyr_vote_vs_nestorius_jun22', 'cyr_present_jul10', 'cyr_present_jul16', 'cyr_signed_jul17',
        'cyr_present_jul22', 'cyr_signed_jul22', 'ori_protest_to_cyril_jun21', 'ori_protest_to_emperor',
        'ori_signed_deposition_of_cyril_jun26', 'ori_listed_dissident_jul1', 'ori_excommunicated_jul17', 'represented_not_present',
        'side_end_of_july', 'backed_cyril_outside_ephesus'] \
       + LOC + ['name_source', 'faint_marks_read_as_yes', 'book_pages', 'codes_raw']
order = {'Occidente': 0, 'Constantinopla': 1, 'Arzobispados autocéfalos': 2, 'Alejandría': 3, 'Antioquía': 4, 'Jerusalén': 5, 'Vicariato de Tesalónica': 6}
with open('/home/claude/out/ephesus431_bishops.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for b in sorted(B, key=lambda b: (order.get(b['patriarchate'], 9), b['diocese'], b['province'], b['see'])):
        see = 'Roma' if b['see'] == 'Legado romano' else b['see']; prov = 'Roma' if see == 'Roma' else b['province']
        s = smap.get((see, prov), {})
        row = {k: b.get(k, '') for k in cols}
        for k in LOC: row[k] = s.get(k, '') if k != 'geo_status' else (status(s) if s else 'unlocated')
        if not s: row['location_certainty'] = 'unlocated'
        row['represented_not_present'] = 'yes' if b['represented_not_present'] else 'no'
        st, away = stages(b)
        row['side_end_of_july'] = SIDE_LABEL[st['final']]; row['backed_cyril_outside_ephesus'] = 'yes' if away else 'no'
        w.writerow(row)
scols = ['see', 'province', 'diocese', 'patriarchate', 'has_bishop_at_ephesus', 'n_bishops'] + LOC + ['match_method']
with open('/home/claude/out/ephesus431_sees.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=scols); w.writeheader()
    for s in sorted(S, key=lambda s: (order.get(s['patriarchate'], 9), s['diocese'], s['province'], s['see'])):
        row = {k: ('yes' if s.get(k) is True else 'no' if s.get(k) is False else s.get(k, '')) for k in scols}
        row['geo_status'] = status(s)
        w.writerow(row)
print('exported')
