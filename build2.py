"""Clean the OCR'd attendance matrices into one record per bishop.

Inputs : raw_CYR.json / raw_ORI.json (cell marks per table line), index.json (book's index)
Output : bishops.csv (one row per bishop) + qa_report.txt
"""
import json, re, csv, unicodedata, difflib
from provinces import PROV, canon

idx = json.load(open('index.json'))
PAGE = {f't-{16+i}.png': 134 + i for i in range(9)}
PAGE.update({f't-{27+i}.png': 145 + i for i in range(5)})
CODES = {'CYR': json.load(open('raw_CYR.json'))['codes'], 'ORI': json.load(open('raw_ORI.json'))['codes']}

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', s)

# Manual readings checked against the page images / the book's index where OCR failed.
# key: (table, printed page, substring of OCR text) -> (name, see, province or None)
FIX = {
 ('CYR', 134, 'Arcadio'): ('Arcadio', 'Legado romano', 'Roma'),
 ('CYR', 134, 'Proyecto'): ('Proyecto', 'Legado romano', 'Roma'),
 ('CYR', 134, 'Felipe'): ('Felipe (presbítero)', 'Legado romano', 'Roma'),
 ('CYR', 134, 'Capreolo'): ('Capreolo (repr. por el diácono Bessula)', 'Cartago', 'África'),
 ('CYR', 134, 'Celestin'): ('Celestino', 'Roma', 'Roma'),
 ('CYR', 134, 'Maximiano'): ('Maximiano', 'Constantinopla', 'Constantinopla'),
 ('CYR', 134, 'Teodosio'): ('Teodosio', 'Mastaura', 'Asia'),
 ('CYR', 134, 'Áninetos'): ('Teodoro', 'Aninetos', 'Asia'),
 ('CYR', 134, 'Dafro'): ('Dafno', 'Magnesia', 'Asia'),
 ('CYR', 135, 'Focea'): ('Teoctisto', 'Focea', 'Asia'),
 ('CYR', 135, 'Siae'): ('Nestorio', 'Siae', 'Asia'),
 ('CYR', 135, 'Coela'): ('Cirilo', 'Coela', 'Europa'),
 ('CYR', 135, 'Afrodisia'): ('Obispo (sin nombre)', 'Sausadia y Afrodisia', 'Europa'),
 ('CYR', 135, 'Ancina'): ('Teodoto', 'Ancira', 'Galacia'),
 ('CYR', 135, 'Ablab'): ('Ablabio', 'Amorion', 'Galacia Salutaria'),
 ('CYR', 136, 'laudiópolis'): ('Olimpio (repr.)', 'Claudiópolis', 'Honoria'),
 ('CYR', 136, 'Gongral'): ('Bosporio (repr.)', 'Gangra', 'Paflagonia'),
 ('CYR', 136, 'Argino'): ('Argino (repr.)', 'Pompeiópolis', 'Paflagonia'),
 ('CYR', 136, 'Neacesar'): ('Eleusio (repr.)', 'Neocesarea', 'Ponto Polemoniaco'),
 ('CYR', 136, 'Metitene'): ('Acacio', 'Melitene', 'Armenia II'),
 ('CYR', 136, 'fArca'): ('Acacio', 'Arca', 'Armenia II'),
 ('CYR', 136, 'Arsgrucia'): ('Acacio', 'Ariaracia', 'Armenia II'),
 ('CYR', 136, 'Parion'): ('Hesiquio', 'Parion', 'Helesponto'),
 ('CYR', 136, 'Germa'): ('Timoteo', 'Germa', 'Helesponto'),
 ('CYR', 137, '\x00A'): ('Cómodo', 'Trípoli', 'Lidia'),
 ('CYR', 137, 'Pabas'): ('Rufino', 'Tabas', 'Caria'),
 ('CYR', 137, 'FanisH'): ('Fania', 'Harpasa', 'Caria'),
 ('CYR', 137, 'Laodices'): ('Aristonico', 'Laodicea', 'Frigia Pacatiana'),
 ('CYR', 137, 'Sinada'): ('Severo', 'Sinada', 'Frigia Salutaria'),
 ('CYR', 137, 'Olimpo'): ('Aristocrito', 'Olimpo', 'Licia'),
 ('CYR', 138, 'Sozópolis'): ('Severo', 'Sozópolis', 'Pisidia'),
 ('CYR', 138, 'Conana'): ('Protimio', 'Conana', 'Pisidia'),
 ('CYR', 138, 'Libanio'): ('Libanio', 'Palaiópolis', 'Pamfilia II'),
 ('CYR', 138, 'Codrala'): ('Severo', 'Codrula', 'Pamfilia II'),
 ('CYR', 138, 'Paros'): ('Atanasio', 'Paros', 'Islas'),
 ('CYR', 139, 'Ouios'): ('Entrequio', 'Quíos', 'Islas'),
 ('CYR', 139, 'iberia'): ('Jeremías', 'Iberia', 'Iberia'),
 ('CYR', 139, 'Paralos'): ('Atanasio', 'Paralos', 'Egipto'),
 ('CYR', 139, 'Onufis'): ('Adelfio', 'Onufis', 'Egipto'),
 ('CYR', 140, 'Ostracina'): ('Abraham', 'Ostracina', 'Augustámnica'),
 ('CYR', 140, 'Caston'): ('Lampetio', 'Casion', 'Augustámnica'),
 ('CYR', 140, 'Pelusion'): ('Eusebio', 'Pelusion', 'Augustámnica'),
 ('CYR', 140, 'Septimiace'): ('Sopatro', 'Septimiace', 'Libia Marmárica'),
 ('CYR', 140, 'Damis'): ('Daniel', 'Darnis', 'Libia Marmárica'),
 ('CYR', 141, 'Teuquira'): ('Zenón', 'Teuquira', 'Libia Pentápolis'),
 ('CYR', 141, 'Barca'): ('Cenobio', 'Barca', 'Libia Pentápolis'),
 ('CYR', 141, 'Olbia'): ('Publio', 'Olbia', 'Libia Pentápolis'),
 ('CYR', 141, 'Distis'): ('Samuel', 'Distis', 'Libia Pentápolis'),
 ('CYR', 141, 'Curion'): ('Zenón', 'Curion', 'Chipre'),
 ('CYR', 141, 'Solos'): ('Evagrio', 'Solos', 'Chipre'),
 ('CYR', 141, 'Rafia'): ('Romano', 'Rafia', 'Palestina I'),
 ('CYR', 141, 'Gadara'): ('Teodoro', 'Gadara', 'Palestina II'),
 ('CYR', 141, 'Gaba'): ('Rufino', 'Gaba', 'Palestina II'),
 ('CYR', 141, 'Licostomio'): ('Perrebio', 'Licostomio', 'Macedonia'),
 ('CYR', 142, 'Naupactos'): ('Calícrates', 'Naupactos', 'Acaya'),
 ('CYR', 142, 'Coronea'): ('Agatocles', 'Coronea', 'Acaya'),
 ('CYR', 142, 'Megara'): ('Nicias', 'Megara', 'Acaya'),
 ('CYR', 142, 'Equiros'): ('Teodoro', 'Equinos', 'Tesalia'),
 ('CYR', 142, 'Dodone'): ('Teodoro', 'Dodone', 'Epiro Antiguo'),
 ('CYR', 142, 'Escodra'): ('Senecion', 'Escodra', 'Praevalis'),
 ('ORI', 145, 'Tiana'): ('Euterio', 'Tiana', 'Capadocia II'),
 ('ORI', 145, 'Parnaso'): ('Eustacio', 'Parnaso', 'Capadocia II'),
 ('ORI', 146, 'Valencia'): ('Evagrio', 'Valencia', 'Frigia Pacatiana'),
 ('ORI', 146, 'Sinada'): ('Severo', 'Sinada', 'Frigia Salutaria'),
 ('ORI', 146, 'Sozópolis'): ('Severo', 'Sozópolis', 'Pisidia'),
 ('ORI', 146, 'Libanio'): ('Libanio', 'Palaiópolis', 'Pamfilia II'),
 ('ORI', 146, 'Ténedos'): ('Anastasio', 'Ténedos', 'Islas'),
 ('ORI', 147, 'Claudiápolis'): ('Geroncio', 'Claudiópolis', 'Isauria'),
 ('ORI', 148, 'Amida'): ('Asterio', 'Amida', 'Mesopotamia'),
}

def clean_ocr(nm):
    nm = re.sub(r'^[\s\-—–|_.,:;]+', '', nm)
    m = re.match(r"^(.+?)\s*[\(\[{¡íilf]\s*([A-ZÁÉÍÓÚ].*?)[\)\]}!;:?.]*\s*\W*$", nm)
    if m:
        return m.group(1).strip(), re.sub(r'[\)\]}!;:?.,]+$', '', m.group(2)).strip()
    return nm, ''

recs = []
qa = []
for table in ['CYR', 'ORI']:
    d = json.load(open(f'raw_{table}.json'))
    codes = d['codes']
    started, last_page, prov = False, None, None
    for r in d['rows']:
        if r['page'] != last_page:
            started, last_page = False, r['page']
        nm, cells = r['name'], r['cells']
        pg = PAGE[r['page']]
        if not started:
            if 'OMBRE' in nm.upper() or (pg == 141 and table == 'CYR' and sum(c.startswith('+') for c in cells) > 20 and r['sw'] > 1.5):
                started = True
            continue
        if r['sw'] > 4:
            continue
        nmarks = sum(c in ('+', '-', '+?', '+b') for c in cells)
        lab = re.match(r'^[\s\-—–|_.,:;£E]*(P\s*[.,_ ]|D\s*[.,]|PT\b|V\s*\.|VICAR|OCCID|ARZOB|Y,)', nm.upper())
        if nmarks <= 3 or (lab and nmarks < len(cells) - 2):
            if lab:
                c = canon(nm)
                if c:
                    prov = c
                elif re.search(r'OCCID', nm.upper()):
                    prov = 'Roma'
            continue
        if not norm(nm):
            continue
        cells = ['-' if c == '' else c for c in cells]
        fix = None
        for (t, p, sub), v in FIX.items():
            if t == table and p == pg and (sub in nm or (sub == '\x00A' and nm.strip() == 'A')):
                fix = v; break
        if fix:
            name, see, pv = fix
            src = 'manual'
        else:
            # match to index bishops, restricted by province context
            cands = idx['bishops']
            def sc(b):
                s = difflib.SequenceMatcher(None, norm(nm), norm(b['name'] + b['see'].split('.')[0])).ratio()
                if prov and canon(b['prov'] or '') == prov: s += 0.08
                if pg in b['pages']: s += 0.04
                return s
            best = max(cands, key=sc)
            raw = difflib.SequenceMatcher(None, norm(nm), norm(best['name'] + best['see'].split('.')[0])).ratio()
            if raw >= 0.8:
                name, see, pv, src = best['name'], best['see'].split('.')[0].strip(), canon(best['prov']) if best['prov'] else prov, 'index'
                if pv and prov and pv != prov:
                    qa.append(f'province disagreement: {name} ({see}) index={pv} table-section-OCR={prov}; using index')
            else:
                name, see = clean_ocr(nm); pv = prov; src = 'ocr'
                qa.append(f'UNMATCHED {table} p{pg}: {nm!r} -> {name} ({see})')
        pv = pv or prov
        rec = dict(table=table, page=pg, ocr=nm, name=name, see=see, province=pv, src=src,
                   italic=r['slant'] >= 0.12)
        rec.update({f'{table}_{c}': v for c, v in zip(codes, cells)})
        recs.append(rec)

json.dump(recs, open('rows_clean.json', 'w'), ensure_ascii=False, indent=1)
open('qa_report.txt', 'w').write('\n'.join(qa))
print(len(recs), 'table rows;', sum(r['src'] == 'ocr' for r in recs), 'unmatched;', len(qa), 'qa notes')
print('\n'.join(qa[:40]))
