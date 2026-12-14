import json, csv, re, unicodedata, sys, subprocess, urllib.parse
sys.path.insert(0,'/home/claude/work')
from geocode import pkey
D=json.load(open('dare_all.geojson'))['features']
W=json.load(open('wd2.json'))['results']['bindings']
def a(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
Q={  # see -> search forms (Latin/Greek/English variants)
'Arcadiópolis':['Arcadiopolis','Arkadiupolis'],'Evaza':['Euaza','Evaza'],'Palaiópolis':['Palaeopolis','Palaiopolis'],
'Siae':['Siae','Sion','Siai'],'Valentinianópolis':['Valentinianopolis'],'Teodosiana':['Theodosiana','Theodosiopolis'],
'Valencia':['Valentia','Valentinianopolis'],'Trípoli':['Tripolis'],'Orimna':['Orymna','Orimna'],'Comana':['Komana','Comana'],
'Gracianópolis':['Gratianopolis'],'Afnaeon':['Aphnaion','Daphnai','Aphnaeum'],'Aquea':['Achaea','Achaia'],'Casion':['Kasion','Casium'],
'Cleopatris':['Kleopatris','Cleopatris'],'Copritis':['Coprithis','Koprithis'],'Helearquia':['Heliarchia','Elearchia'],
'Onufis':['Onuphis','Onouphis'],'Paralos':['Paralos','Paralus'],'Taua':['Taua','Tava'],'Septimiace':['Septimiace'],
'Distis':['Distis','Dysthis'],'Himeria':['Himeria','Imeria'],'Maiuma':['Maiumas','Maiuma','Constantia'],'Parembole':['Parembole'],
'Licostomio':['Lykostomion','Lycostomium'],'Cesarea':['Caesarea','Kaisareia']}
PROVBOX={}
from provinces import PROV
for see,forms in Q.items():
    keys={pkey(f) for f in forms}
    hits=[]
    for f in D:
        anc=f['properties'].get('ancient') or ''
        if any(pkey(x) in keys for x in anc.split('/') if x): hits.append(('DARE',anc,f['properties']['name'],f['geometry']['coordinates'],f['properties']['precision']))
    for b in W:
        labs=[b[k]['value'] for k in ('la','en','it','es') if k in b]
        if any(any(pkey(w) in keys for w in re.split(r'[ ,()]+',l)) for l in labs):
            c=(b.get('coord') or b.get('locCoord') or {}).get('value','')
            hits.append(('WD-titular',labs[0],b['ts']['value'].split('/')[-1],c,''))
    print('==',see, forms); 
    for h in hits[:8]: print('   ',h)
