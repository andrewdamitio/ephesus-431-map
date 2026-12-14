"""Which side each bishop was on at each date. Shared by map/prep.py and work/export.py."""
import re

Y = lambda r, k: r.get(k) == 'yes'

# Cyrillian documents from outside the Ephesus sessions: the 13 Aug letter of the bishops lobbying
# in Constantinople and the council's reply (A1, A2), the case of the bishops of Europa (A3), and
# the deputation and post-council letters (D1-D10). The imperial sacra (C1) is left out: it names
# bishops of both sides.
AWAY_CYR = {'A1', 'A2', 'A3'} | {f'D{i}' for i in range(1, 11)}
# Oriental subscriptions after 17 July: letters to the clergy and people of Hierapolis and Antioch.
LATE_ORI = {'A3', 'A4'}


def _plus(r, table):
    """List codes in one table (CYR or ORI) that the bishop is marked on."""
    out = set()
    for tok in (r.get('codes_raw') or '').split():
        m = re.match(rf'{table}_(\w+)=(\+b|\+\?|\+)$', tok)
        if m:
            out.add(m.group(1))
    return out


def stages(r):
    if r.get('bishop') == 'Nestorio' and r.get('see') == 'Constantinopla':
        return {'jun21': 'nestorius', 'jun22': 'nestorius', 'jun26': 'nestorius', 'final': 'nestorius'}, False
    cyr_jun22 = Y(r, 'cyr_present_jun22') or Y(r, 'cyr_vote_cyril_letter_jun22')
    protest = Y(r, 'ori_protest_to_cyril_jun21') or Y(r, 'ori_protest_to_emperor')
    john_jun26 = Y(r, 'ori_signed_deposition_of_cyril_jun26')
    cyr_final = Y(r, 'cyr_signed_deposition_jun22') or Y(r, 'cyr_signed_jul22') or Y(r, 'cyr_present_jul22') or Y(r, 'cyr_signed_jul17')
    ori_final = john_jun26 or Y(r, 'ori_excommunicated_jul17') or Y(r, 'ori_listed_dissident_jul1')
    s = {}
    # 21 Jun: who protested opening the council before John and the legates arrived
    s['jun21'] = 'john' if protest else 'none'
    # 22 Jun: Cyril's first session (present / voted) vs. protesters who stayed away
    s['jun22'] = 'cyril' if cyr_jun22 else ('john' if protest else 'none')
    # 26 Jun: John's council deposes Cyril and Memnon
    s['jun26'] = 'cyril' if cyr_jun22 else ('john' if john_jun26 else ('waver' if protest else 'none'))
    # End of July: final sides; protesters who ended up signing with Cyril = switched
    away = False
    if cyr_final and protest and not john_jun26:
        s['final'] = 'switched'
    elif cyr_final and not ori_final:
        s['final'] = 'cyril'
    elif ori_final and not cyr_final:
        s['final'] = 'john'
    elif cyr_final and ori_final:
        s['final'] = 'switched'
    elif _plus(r, 'ORI') & LATE_ORI:
        # signed one of the Orientals' letters of late July / early August
        s['final'] = 'john'
    elif (_plus(r, 'CYR') & AWAY_CYR) and not _plus(r, 'ORI'):
        # backed Cyril in documents from outside the sessions (mostly the Constantinople group)
        s['final'] = 'cyril'; away = True
    else:
        s['final'] = 'none'
    return s, away


SIDE_LABEL = {'cyril': 'with Cyril', 'switched': 'protested, then joined Cyril', 'john': 'with John',
              'none': 'no final record', 'nestorius': 'Nestorius'}
