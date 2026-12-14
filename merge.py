"""Merge the Cyrillian and Oriental table rows into one record per bishop and derive
faction / date-specific statuses."""
import json, csv, re, unicodedata
from provinces import PROV

rows = json.load(open('rows_clean.json'))
def k(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', re.sub(r'\(.*?\)', '', s))

PLUS = {'+': 'yes', '+b': 'yes', '+?': 'uncertain', '-': 'no'}
bish = {}
for r in rows:
    key = (k(r['name']), k(r['see']))
    b = bish.setdefault(key, dict(bishop=r['name'], see=r['see'], province=r['province'],
                                  in_cyril_table=False, in_oriental_table=False, codes={}, src=set(), pages=set()))
    b['in_cyril_table' if r['table'] == 'CYR' else 'in_oriental_table'] = True
    b['src'].add(r['src']); b['pages'].add(r['page'])
    if not b['province'] and r['province']:
        b['province'] = r['province']
    for c, v in r.items():
        if c.startswith(('CYR_', 'ORI_')):
            b['codes'][c] = v

LISTS = {  # output column: (source code, description)
 'cyr_present_jun22':  ('CYR_P1', "Cyril's 1st session (22 Jun) attendance list"),
 'cyr_signed_deposition_jun22': ('CYR_S1', 'signed deposition of Nestorius (22 Jun; list later completed)'),
 'cyr_vote_cyril_letter_jun22': ('CYR_V1', "voted orthodoxy of Cyril's 2nd letter (22 Jun)"),
 'cyr_vote_vs_nestorius_jun22': ('CYR_V2', "voted Nestorius' reply heretical (22 Jun)"),
 'cyr_present_jul10': ('CYR_P2', "Cyril's 2nd session attendance (10 Jul)"),
 'cyr_present_jul16': ('CYR_P3', "Cyril's 4th session attendance (16 Jul)"),
 'cyr_signed_jul17': ('CYR_S3', "subscribed 5th session (17 Jul: excommunication of the Orientals)"),
 'cyr_present_jul22': ('CYR_P4', "Cyril's 6th session attendance (22 Jul)"),
 'cyr_signed_jul22': ('CYR_S4', "subscribed 6th session (22 Jul)"),
 'ori_protest_to_cyril_jun21': ('ORI_Pr1', 'signed protest to Cyril against opening without John (21 Jun)'),
 'ori_protest_to_emperor': ('ORI_Pr2', 'signed protest to the emperor (22–26 Jun)'),
 'ori_signed_deposition_of_cyril_jun26': ('ORI_S1', "signed John's council deposing Cyril & Memnon (26 Jun)"),
 'ori_listed_dissident_jul1': ('ORI_A1', 'named as Oriental dissident in Cyrillian report (1 Jul)'),
 'ori_excommunicated_jul17': ('ORI_A2', 'excommunicated by Cyrillian assembly (17 Jul)'),
}
out = []
for b in bish.values():
    if b['see'] == 'Constantinopla': b['province'] = 'Constantinopla'
    PFIX = {'Antioquía': None, 'Jerusalén': 'Palestina I', 'Arados y Amarados': 'Fenicia', 'Arados y Antarados': 'Fenicia'}
    if b['see'] == 'Antioquía' and b['bishop'] == 'Juan': b['province'] = 'Siria I'
    elif b['see'] in PFIX and PFIX[b['see']]: b['province'] = PFIX[b['see']]
    if b['see'] == 'Arados y Amarados': b['see'] = 'Arados y Antarados'
    rec = dict(bishop=b['bishop'], see=b['see'], province=b['province'] or '',
               diocese=PROV.get(b['province'], ('', '', None))[0],
               patriarchate=PROV.get(b['province'], ('', '', None))[1])
    for col, (code, _) in LISTS.items():
        v = b['codes'].get(code)
        rec[col] = PLUS.get(v, '') if v is not None else ''
    cy, ori = b['in_cyril_table'], b['in_oriental_table']
    # Faction by the book's own table placement; bishops in both tables are the
    # 'grupo indeciso' / switchers (bold in the book).
    if cy and ori:
        faction = 'switched'
    elif cy:
        faction = 'Cyrillian'
    else:
        faction = 'Oriental'
    rec['faction'] = faction
    rec['in_cyril_table'] = cy
    rec['in_oriental_table'] = ori
    rec['represented_not_present'] = 'repr.' in b['bishop'] or b['see'] in ('Roma', 'Cartago') or b['bishop'].startswith('Capreolo')
    rec['name_source'] = '+'.join(sorted(b['src']))
    rec['book_pages'] = ' '.join(map(str, sorted(b['pages'])))
    rec['faint_marks_read_as_yes'] = ' '.join(c for c, v in sorted(b['codes'].items()) if v == '+b')
    rec['codes_raw'] = ' '.join(f'{c}={v}' for c, v in sorted(b['codes'].items()))
    out.append(rec)

json.dump(out, open('bishops.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'bishops')
from collections import Counter
print(Counter(r['faction'] for r in out))
print('no province:', [ (r['bishop'], r['see']) for r in out if not r['province']])
for col in ['cyr_present_jun22','cyr_signed_deposition_jun22','cyr_vote_cyril_letter_jun22','cyr_vote_vs_nestorius_jun22','cyr_present_jul22','ori_protest_to_cyril_jun21','ori_signed_deposition_of_cyril_jun26','ori_excommunicated_jul17']:
    print(col, Counter(r[col] for r in out).get('yes',0), '+unc', Counter(r[col] for r in out).get('uncertain',0))
