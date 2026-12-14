"""Parse the onomastic index of Guillén (2001) into bishops and sees."""
import re, json

raw = open('/home/claude/dl/idx_raw.txt', encoding='utf-8').read().splitlines()
lines = []
for l in raw:
    l = l.strip().replace('Ρ', 'P').replace('Τ','T')
    if not l or l.startswith(('Hombres de fe', 'XVIII', 'Antig. crist', 'INDICE')):
        continue
    if re.fullmatch(r'\d{3}', l):  # page number
        continue
    if lines and (re.match(r'^[\d,\s]+$', l) or lines[-1].rstrip().endswith(',')):
        lines[-1] += ' ' + l
    else:
        lines.append(l)

def pages(s):
    s = re.sub(r'(\d)\s+(\d)', r'\1\2', s)  # "9 1" -> "91"
    return [int(x) for x in re.findall(r'\d+', s)]

bishops, sees, other = [], [], []
text = ' '.join(lines)
# one regex pass over the whole index: "Head (inside) pages"; robust to entries merged onto one line
for m in re.finditer(r"([A-ZÁÉÍÓÚÑ][^()\d]{0,60}?)\s*\(([^()]+)\)\s*((?:\d[\d\s]*,?\s*)+)", text):
    head, inside, pg = re.sub(r'^[A-ZΡ]\s+(?=[A-ZÁÉÍÓÚ])', '', m.group(1).strip()), m.group(2).strip(), pages(m.group(3))
    mb = re.match(r'^(.+?)\.\s*((?:P|Pt|Vic|D)\.\s*.+)$', inside)
    if mb:
        bishops.append(dict(name=head, see=mb.group(1).strip(), prov=mb.group(2).strip(), pages=pg))
    elif re.match(r'^(P|Pt|Vic|D)\.\s', inside):
        sees.append(dict(see=head, prov=inside, pages=pg))
    elif any(134 <= p <= 149 for p in pg) and not re.search(r'Presb|Legado|Diácono|Notario|Monje|Tribuno|Conde', inside):
        bishops.append(dict(name=head, see=inside, prov='', pages=pg))
    else:
        other.append(m.group(0))

CYR_PG = set(range(134, 143)); ORI_PG = set(range(145, 150))
for b in bishops:
    b['in_cyr_table'] = bool(CYR_PG & set(b['pages']))
    b['in_ori_table'] = bool(ORI_PG & set(b['pages']))
json.dump(dict(bishops=bishops, sees=sees, other=other), open('index.json', 'w'), ensure_ascii=False, indent=1)
print(len(lines), 'entries;', len(bishops), 'bishops;', len(sees), 'sees;', len(other), 'other')
print('in CYR table', sum(b['in_cyr_table'] for b in bishops), '| in ORI table', sum(b['in_ori_table'] for b in bishops),
      '| both', sum(b['in_cyr_table'] and b['in_ori_table'] for b in bishops))
print('sample other:', other[:25])
