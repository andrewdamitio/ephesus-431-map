"""Canonical ecclesiastical provinces as organized in Guillén (2001), with civil diocese,
patriarchate, and a rough lat/lon box (assumption, used only to disambiguate homonymous
place names during geocoding)."""
import re, unicodedata, difflib

# province: (diocese, patriarchate, (lat_min, lat_max, lon_min, lon_max))
PROV = {
 # Patriarchate of Constantinople — Diocese of Pontus
 'Capadocia I': ('D. Ponto', 'Constantinopla', (37.5, 39.6, 34.0, 37.5)),
 'Capadocia II': ('D. Ponto', 'Constantinopla', (37.2, 39.0, 33.5, 36.0)),
 'Galacia': ('D. Ponto', 'Constantinopla', (39.0, 41.2, 31.8, 34.6)),
 'Galacia Salutaria': ('D. Ponto', 'Constantinopla', (38.6, 40.4, 30.6, 32.8)),
 'Bitinia': ('D. Ponto', 'Constantinopla', (39.6, 41.3, 28.5, 31.5)),
 'Honoria': ('D. Ponto', 'Constantinopla', (40.5, 41.8, 31.0, 33.0)),
 'Paflagonia': ('D. Ponto', 'Constantinopla', (40.5, 42.1, 32.5, 35.0)),
 'Helenoponto': ('D. Ponto', 'Constantinopla', (40.3, 42.0, 34.5, 37.5)),
 'Ponto Polemoniaco': ('D. Ponto', 'Constantinopla', (40.0, 41.6, 36.5, 41.5)),
 'Armenia I': ('D. Ponto', 'Constantinopla', (39.2, 41.0, 36.5, 39.5)),
 'Armenia II': ('D. Ponto', 'Constantinopla', (37.8, 39.8, 35.5, 39.5)),
 # Diocese of Asia
 'Asia': ('D. Asia', 'Constantinopla', (37.0, 39.9, 25.8, 29.2)),
 'Helesponto': ('D. Asia', 'Constantinopla', (39.2, 40.6, 26.0, 29.3)),
 'Lidia': ('D. Asia', 'Constantinopla', (37.9, 39.4, 27.3, 29.8)),
 'Caria': ('D. Asia', 'Constantinopla', (36.5, 38.2, 26.9, 29.6)),
 'Frigia Pacatiana': ('D. Asia', 'Constantinopla', (37.3, 39.5, 28.8, 31.0)),
 'Frigia Salutaria': ('D. Asia', 'Constantinopla', (38.2, 39.9, 29.8, 31.8)),
 'Licia': ('D. Asia', 'Constantinopla', (36.0, 37.2, 28.8, 30.8)),
 'Licaonia': ('D. Asia', 'Constantinopla', (37.0, 38.8, 31.5, 34.0)),
 'Pisidia': ('D. Asia', 'Constantinopla', (37.0, 38.6, 29.6, 31.9)),
 'Pamfilia I': ('D. Asia', 'Constantinopla', (36.3, 37.6, 30.5, 32.6)),
 'Pamfilia II': ('D. Asia', 'Constantinopla', (36.3, 37.6, 30.0, 32.6)),
 'Islas': ('D. Asia', 'Constantinopla', (35.8, 39.4, 24.5, 28.3)),
 # Diocese of Thrace
 'Europa': ('D. Tracia', 'Constantinopla', (40.3, 41.7, 26.3, 29.2)),
 'Tracia': ('D. Tracia', 'Constantinopla', (41.8, 43.0, 24.0, 26.8)),
 'Haemimontos': ('D. Tracia', 'Constantinopla', (41.6, 43.0, 26.0, 28.2)),
 'Rodope': ('D. Tracia', 'Constantinopla', (40.6, 41.7, 24.0, 26.6)),
 'Misia': ('D. Tracia', 'Constantinopla', (42.8, 44.3, 23.5, 28.0)),
 'Escitia': ('D. Tracia', 'Constantinopla', (43.4, 45.5, 27.5, 29.8)),
 'Constantinopla': ('D. Tracia', 'Constantinopla', (40.8, 41.3, 28.7, 29.2)),
 # Autocephalous
 'Iberia': ('Autocéfalos', 'Arzobispados autocéfalos', (40.5, 42.8, 42.0, 46.8)),
 'Zechia': ('Autocéfalos', 'Arzobispados autocéfalos', (43.5, 45.5, 36.5, 41.0)),
 # Patriarchate of Alexandria
 'Egipto': ('D. Egipto', 'Alejandría', (30.3, 31.7, 29.5, 31.6)),
 'Augustámnica': ('D. Egipto', 'Alejandría', (29.8, 31.6, 31.0, 34.0)),
 'Arcadia': ('D. Egipto', 'Alejandría', (27.5, 30.2, 29.0, 31.5)),
 'Tebas': ('D. Egipto', 'Alejandría', (23.0, 28.3, 30.0, 34.0)),
 'Libia Marmárica': ('D. Egipto', 'Alejandría', (30.5, 32.6, 23.5, 29.5)),
 'Libia Pentápolis': ('D. Egipto', 'Alejandría', (31.5, 33.2, 19.5, 23.5)),
 # Patriarchate of Antioch — Diocese of the East
 'Cilicia I': ('D. Oriente', 'Antioquía', (36.4, 37.6, 33.8, 35.6)),
 'Cilicia II': ('D. Oriente', 'Antioquía', (36.5, 37.8, 35.3, 36.7)),
 'Isauria': ('D. Oriente', 'Antioquía', (36.0, 37.5, 32.0, 34.3)),
 'Siria I': ('D. Oriente', 'Antioquía', (35.3, 36.9, 35.6, 37.5)),
 'Siria II': ('D. Oriente', 'Antioquía', (34.6, 36.0, 35.7, 37.5)),
 'Eufratesia': ('D. Oriente', 'Antioquía', (35.8, 38.0, 36.5, 38.8)),
 'Osroena': ('D. Oriente', 'Antioquía', (35.8, 37.6, 38.0, 40.5)),
 'Mesopotamia': ('D. Oriente', 'Antioquía', (36.5, 38.5, 39.0, 42.0)),
 'Fenicia': ('D. Oriente', 'Antioquía', (32.8, 35.2, 35.0, 36.2)),
 'Fenicia Libanesia': ('D. Oriente', 'Antioquía', (32.5, 35.5, 35.5, 38.8)),
 'Arabia': ('D. Oriente', 'Antioquía', (30.5, 33.5, 35.4, 37.8)),
 'Chipre': ('D. Oriente', 'Antioquía', (34.5, 35.8, 32.2, 34.7)),
 # Patriarchate of Jerusalem
 'Palestina I': ('Palestina', 'Jerusalén', (31.0, 32.9, 34.2, 35.6)),
 'Palestina II': ('Palestina', 'Jerusalén', (32.3, 33.4, 35.0, 36.2)),
 'Palestina III': ('Palestina', 'Jerusalén', (29.4, 31.6, 34.2, 35.9)),
 # Vicariate of Thessalonica (Illyricum)
 'Macedonia': ('Ilírico', 'Vicariato de Tesalónica', (39.8, 41.6, 20.5, 24.6)),
 'Acaya': ('Ilírico', 'Vicariato de Tesalónica', (36.3, 38.9, 21.0, 24.5)),
 'Tesalia': ('Ilírico', 'Vicariato de Tesalónica', (38.6, 40.2, 21.2, 23.3)),
 'Epiro Antiguo': ('Ilírico', 'Vicariato de Tesalónica', (38.5, 40.2, 19.8, 21.4)),
 'Epiro Nuevo': ('Ilírico', 'Vicariato de Tesalónica', (40.0, 42.0, 19.2, 21.0)),
 'Creta': ('Ilírico', 'Vicariato de Tesalónica', (34.8, 35.8, 23.4, 26.4)),
 'Praevalis': ('Ilírico', 'Vicariato de Tesalónica', (41.6, 43.0, 18.8, 20.6)),
 'Dacia Mediterranea': ('Ilírico', 'Vicariato de Tesalónica', (42.2, 43.6, 21.5, 24.0)),
 'Dacia Ripuaria': ('Ilírico', 'Vicariato de Tesalónica', (43.3, 44.8, 21.8, 24.6)),
 'Dardania': ('Ilírico', 'Vicariato de Tesalónica', (41.8, 43.4, 20.2, 22.0)),
 # West
 'Roma': ('Occidente', 'Occidente', (41.0, 42.5, 11.8, 13.2)),
 'África': ('Occidente', 'Occidente', (35.5, 37.5, 8.5, 11.5)),
}
ALIAS = {'frigiapac': 'Frigia Pacatiana', 'frigiasal': 'Frigia Salutaria',
         'galaciasal': 'Galacia Salutaria', 'pamfiliah': 'Pamfilia II',
         'palestinah': 'Palestina II', 'augustmnica': 'Augustámnica',
         'libiapentpolis': 'Libia Pentápolis', 'libiapentopolis': 'Libia Pentápolis',
         'chjipre': 'Chipre', 'cjiipre': 'Chipre', 'siriall': 'Siria II', 'cilicia11': 'Cilicia II',
         'pamfilia11': 'Pamfilia II', 'palestina111': 'Palestina III', 'palestinaili': 'Palestina III',
         'palestina1': 'Palestina I', 'capadocia': 'Capadocia I', 'capadociali': 'Capadocia II',
         'armenta': 'Armenia II', 'pamfilia': 'Pamfilia I', 'helesporso': 'Helesponto',
         'proevalis': 'Praevalis', 'epironueva': 'Epiro Nuevo', 'europa': 'Europa'}

def key(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

KEYS = {key(p): p for p in PROV}

def canon(label):
    """Map an OCR'd/indexed province label (with or without 'P.') to canonical name."""
    s = re.sub(r'^\W*(p|pt|d|v)\s*[.,_ ]\s*', '', label.strip(), flags=re.I)
    k = key(s)
    if not k:
        return None
    if k in KEYS:
        return KEYS[k]
    if k in ALIAS:
        return ALIAS[k]
    m = difflib.get_close_matches(k, list(KEYS) + list(ALIAS), n=1, cutoff=0.72)
    if m:
        return KEYS.get(m[0]) or ALIAS.get(m[0])
    return None
