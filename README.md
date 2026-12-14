# The Council of Ephesus, 431: bishops and sees

A map of the bishops named in the signature lists of the Council of Ephesus (431), by see and by the side each took between 21 June and the end of July, when the council divided between Cyril of Alexandria and John of Antioch.

Version 1.0, December 2026. Map: https://andrewdamitio.github.io/ephesus-431-map/

![The sides at the end of July](ephesus431_end_of_july.png)

## The map

Each filled circle is a see whose bishop appears in the lists, coloured by his side at the selected date: blue for Cyril, red for John. Open circles, off by default, are sees known in 431 with no bishop in the lists. A dashed outline marks a location that is approximate or uncertain. Provinces are shaded by the share of their bishops with John, in five classes. Selecting a see shows its bishop, the lists that name him, with their volume in the *Acta Conciliorum Oecumenicorum* (ACO), and the page of the source table.

There are four dates: the Contestatio of 21 June (ACO I.4); the first session of Cyril's council, 22 June (ACO I.1.2); John's council, 26 June (ACO I.1.5); and the July sessions (ACO I.1.3, I.1.7).

At the end of July 280 bishops are counted. The book lists 286; six are not counted, for reasons given in `DATA.md`.

| Side at the end of July | Bishops |
|---|---|
| With Cyril | 187 |
| Protested in June, then with Cyril | 29 |
| With John | 59 |
| Side not recorded | 4 |
| Nestorius | 1 |

Eleven of the 187 with Cyril are known only from letters written outside the sessions, most from a group acting for him in Constantinople.

| List | Date | Edition | Bishops |
|---|---|---|---|
| Contestatio of the bishops waiting for John | 21 June | ACO I.4 | 65 |
| Attendance, first session of Cyril's council | 22 June | ACO I.1.2 | 157 |
| Votes approving Cyril's Second Letter to Nestorius | 22 June | ACO I.1.2 | 126 |
| Subscriptions to the deposition of Nestorius | 22 June | ACO I.1.2 | 197 |
| John's council: subscriptions to the deposition of Cyril and Memnon | 26 June | ACO I.1.5 | 54 |
| Named in the sentence against John and his bishops | 17 July | ACO I.1.3 | 43 |
| Subscriptions, session of 22 July | 22 July | ACO I.1.7 | 194 |

The figures count the 280 bishops only.

## Data

| File | Contents |
|---|---|
| `ephesus431_bishops.csv` | 286 bishops, as the book lists them; `counted` marks the 280 on the map. Faction, see, province, side at the end of July, and a column for each attendance and signature list. |
| `ephesus431_sees.csv` | 775 sees: 278 with a counted bishop, 497 without. Coordinates, certainty rating and gazetteer identifiers. |
| `provinces_c400_atlas.geojson` | 87 province outlines traced from a map of the empire c. 400, with end-of-July tallies. |
| `DATA.md` | Column definitions, validation against the source's own totals, corrections and location rules. |

Names are kept in the book's Spanish forms (`bishop`, `see`, `province`, `diocese`). English forms are in the `_en` columns: places after the Barrington Atlas as published in Pleiades, persons in the conventional Latin spelling. The map uses the English forms.

The GeoJSON tallies leave out Rome's legates and the bishop of Constantinople, who lie in no province shape. The book has one Macedonia where the atlas has two. Each Macedonian bishop and see is counted in the atlas province that contains it, or the nearest one.

## Method

The bishops and lists come from the tables of M. G. Guillén Pérez de Ploch, which mark every bishop against the lists in E. Schwartz's ACO I. The tables were read from the open-access scans by OCR and checked against the book's own list totals (`DATA.md`).

Sees were matched to the Pleiades gazetteer and checked against the Digital Atlas of the Roman Empire (DARE). Sees that neither settled were placed from excavation reports and other gazetteers. Ratings for the sees with a counted bishop:

| Rating | Sees |
|---|---|
| confirmed | 203 |
| located | 42 |
| approximate | 5 |
| uncertain | 12 |
| unlocated | 16 |

Province outlines are traced from Cplakidas, *The Roman Empire ca. 400 AD* (Wikimedia Commons), fitted to coordinates through 370 of its city markers; the median error is about 6 km and 90% of markers lie within 14 km. The coastline is modern, from Natural Earth. The southern edge of the Thebaid is an editorial cut at 28°E, as the atlas leaves the desert open.

The lists were copied, corrected and supplemented after the sessions, so a name in a list does not prove presence on that day. The 16 bishops whose sees cannot be located are included in the totals and listed beside the map.

## How to cite

*The Council of Ephesus, 431: Bishops and Sees*, version 1.0 (December 2026), https://andrewdamitio.github.io/ephesus-431-map/.

## Sources and licences

- Bishops and lists: M. G. Guillén Pérez de Ploch, *Hombres de fe, hombres políticos. El Concilio de Éfeso (431) y sus participantes*, Antigüedad y Cristianismo 18 (Murcia, 2001), open access at revistas.um.es.
- Acts: E. Schwartz (ed.), *Acta Conciliorum Oecumenicorum* I (Berlin, 1922–30); English translation by R. Price and T. Graumann, *The Council of Ephesus of 431: Documents and Proceedings* (Liverpool, 2020).
- Sees: [Pleiades](https://pleiades.stoa.org) (CC BY) and the [Digital Atlas of the Roman Empire](https://imperium.ahlfeldt.se).
- Province outlines: after [The Roman Empire ca. 400 AD](https://commons.wikimedia.org/wiki/File:The_Roman_Empire_ca._400_AD.svg) by Cplakidas, CC BY-SA; the derived shapes are under the same licence.
- Coastline: [Natural Earth](https://www.naturalearthdata.com), public domain.
- Map library: [Leaflet](https://leafletjs.com).

Data are under CC BY-SA 4.0 and code under the MIT licence; see `LICENSE.md`.
