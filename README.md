# Ephesus, 431: how the bishops split

An interactive map of the Council of Ephesus (431). It shows each bishop's see, which side he took as the council split between Cyril of Alexandria and John of Antioch, and how that changed between 21 June and the end of July. Provinces are shaded by the balance of their bishops, like an election results map.

![The end-of-July alignment](images/ephesus431_end_of_july.jpg)

**Open the map:** `index.html` (or the GitHub Pages address once Pages is switched on for this repository).

## What's on the map

- **Dots:** one per see whose bishop appears in the council's lists, coloured by his side on the chosen date. Hover to see the bishop; click to see every list he signed.
- **Hollow dots:** sees that existed in 431 but sent no one.
- **Dashed ring:** a see whose location is approximate or uncertain. Hover for the reason.
- **Province shading:** blue when all of a province's bishops were with Cyril, red when all were with John, purple when split.
- **Dates:**
  - 21 June: the protest against opening early.
  - 22 June: Nestorius deposed.
  - 26 June: John's rival council.
  - End of July: final sides.

End of July, 280 bishops. The book lists 286; six are not counted (see `DATA.md`):

| Side | Bishops |
|---|---|
| With Cyril (11 of them only in Cyril's letters from outside the sessions, mostly a group lobbying in Constantinople) | 187 |
| Protested in June, then joined Cyril | 29 |
| With John | 59 |
| No final record | 4 |
| Nestorius | 1 |

## Data

| File | What it is |
|---|---|
| `data/ephesus431_bishops.csv` | 286 bishops, as the book lists them; the `counted` column marks the 280 the map counts. Faction, see, province, end-of-July side, and a yes/no column for every surviving attendance and signature list. |
| `data/ephesus431_sees.csv` | 802 sees (278 that sent a counted bishop, 524 that didn't). Coordinates, certainty rating and gazetteer IDs. |
| `data/provinces_c400_atlas.geojson` | 87 province outlines traced from a c. 400 AD atlas map, with end-of-July tallies. |
| `data/DATA.md` | Column definitions, validation against the source's own totals, corrections, location-certainty rules. |

A note on the GeoJSON tallies: Rome's legates (4) and the Constantinople bishops (2) sit in no province shape. The book lists one Macedonia where the atlas has two. Each Macedonian bishop and see is counted in the shape it lies in, or the nearest one. The one Macedonian see without a location is counted in Macedonia I, so Macedonia I has 2 bishops and 11 sees, and Macedonia II Salutaris has none and 3.

## How it was built

1. **Who signed what.** M. G. Guillén Pérez de Ploch's tables mark every bishop against the lists in Eduard Schwartz's *Acta Conciliorum Oecumenicorum* I. Those lists were kept by the council's own secretaries. The book's tables were read from the open-access scans with image processing and OCR. The results were checked against the book's own list totals (see `DATA.md`).
2. **Where the sees were.** Sees were matched to the Pleiades gazetteer. They were then cross-checked against a second gazetteer, the Digital Atlas of the Roman Empire (DARE). Sees the gazetteers couldn't settle were placed from excavation reports and other gazetteers. Each see carries a certainty rating:

   | Rating | Present sees |
   |---|---|
   | confirmed | 203 |
   | located | 42 |
   | approximate | 5 |
   | uncertain | 12 |
   | unlocated | 16 |
3. **Province outlines.** These were traced from Cplakidas's *The Roman Empire ca. 400 AD* (Wikimedia Commons). The map was fitted to real coordinates through 370 of its city markers. A typical city lands about 6 km off, and 90% land within 14 km. 89% of located sees fall in the province the book assigns them.

## Caveats

- **Not ballots.** Signature lists are not secret ballots. They were copied, corrected and padded after the fact.
- **Editorial boundary.** One boundary is an editorial cut, not an ancient one: Thebais is cut at 28°E, because the atlas leaves the Sahara open.
- **Unlocated sees.** 13 sees that sent a bishop couldn't be placed. Their bishops count in the totals and are listed beside the map's legend, but aren't drawn.

## Credits and licences

- **Bishops and lists:** M. G. Guillén Pérez de Ploch, *Hombres de fe, hombres políticos. El Concilio de Éfeso (431) y sus participantes*, Antigüedad y Cristianismo XVIII (Murcia, 2001). Open access at revistas.um.es.
- **Sees:** [Pleiades](https://pleiades.stoa.org) (CC BY) and the [Digital Atlas of the Roman Empire](https://imperium.ahlfeldt.se). See each site for its terms.
- **Province outlines and coastline:** after [The Roman Empire ca. 400 AD](https://commons.wikimedia.org/wiki/File:The_Roman_Empire_ca._400_AD.svg) by Cplakidas, CC BY-SA. The derived shapes are share-alike too.
- **Map library:** [Leaflet](https://leafletjs.com).

See `LICENSE.md`. To rebuild from scratch, see `pipeline/README.md`.
