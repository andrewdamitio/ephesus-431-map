# Council of Ephesus (431): bishops, factions, sees

Two tables built from M. G. Guillén Pérez de Ploch, *Hombres de fe, hombres políticos. El Concilio de Éfeso (431) y sus participantes*, Antigüedad y Cristianismo XVIII (Murcia, 2001), open access at revistas.um.es. The book's attendance tables (ch. IV, pp. 134–149) mark each bishop against every surviving list in Schwartz's *Acta Conciliorum Oecumenicorum* I. Coordinates come from the Pleiades gazetteer (isawnyu/pleiades.datasets, Dec 2026).

## Files

- **ephesus431_bishops.csv**: 286 bishops, one row each, as the book lists them. The map counts 280: `counted` = no marks six, with the reason in `not_counted_reason` (see the review of 14 Dec 2026).
- **ephesus431_sees.csv**: 775 sees. 278 had a counted bishop in the lists. 497 are sees the book records in its geography chapter (ch. III) that sent no one.

## Faction (`faction`)

`faction` comes from which of the book's two tables a bishop appears in:

- **Cyrillian**: listed only in the Cyrillian table (194 bishops).
- **Oriental**: listed only in John of Antioch's table (62, including Nestorius).
- **switched**: listed in both tables (30). These are the book's "grupo indeciso": they signed the 21 June protest against opening the council early, and most of them later joined Cyril.

## List columns

Each list column is `yes`, `no`, `uncertain` (printed "+?"), or blank (the bishop is not in that table).

| Column | List | ACO date |
|---|---|---|
| cyr_present_jun22 | Cyril's 1st session attendance (P1) | 22 Jun |
| cyr_signed_deposition_jun22 | signatures to Nestorius' deposition (S1; this list was filled in later) | 22 Jun |
| cyr_vote_cyril_letter_jun22 | votes for the orthodoxy of Cyril's 2nd letter (V1) | 22 Jun |
| cyr_vote_vs_nestorius_jun22 | votes condemning Nestorius' reply (V2) | 22 Jun |
| cyr_present_jul10 / jul16 / jul22 | later Cyrillian attendance lists (P2–P4) | |
| cyr_signed_jul17 / jul22 | Cyrillian subscriptions (S3, S4) | |
| ori_protest_to_cyril_jun21 | protest to Cyril against opening without John (Pr1) | 21 Jun |
| ori_protest_to_emperor | protest to Theodosius II (Pr2) | 22–26 Jun |
| ori_signed_deposition_of_cyril_jun26 | John's council deposing Cyril and Memnon (S1) | 26 Jun |
| ori_listed_dissident_jul1 | Orientals named in the Cyrillian report (A1) | 1 Jul |
| ori_excommunicated_jul17 | Orientals excommunicated by the Cyrillian assembly (A2) | 17 Jul |

On the map each list is given its document name and its volume in the ACO: the Contestatio (`ori_protest_to_cyril_jun21`), ACO I.4; attendance, votes and subscriptions of 22 June, ACO I.1.2; John's council (`ori_signed_deposition_of_cyril_jun26`), ACO I.1.5; the sentence of 17 July (`ori_excommunicated_jul17`), ACO I.1.3; the subscriptions of 22 July (`cyr_signed_jul22`), ACO I.1.7. The book's tables give no page in the ACO for each name, so none is given here. Each bishop's `book_pages` is the page of the book's table on which he appears.

`codes_raw` holds every list code from both tables, including the deputation and post-council lists not broken out as columns.

## End-of-July side (`side_end_of_july`, `backed_cyril_outside_ephesus`)

The map's end-of-July colour, computed from the list columns (code in `pipeline/work/stages.py`):

| Side | Rule | Bishops |
|---|---|---|
| with Cyril | signed Cyril's deposition of Nestorius or his July lists (S1, S3, S4, P4), without having protested in June; or one of the 11 described below | 187 |
| protested, then joined Cyril | signed the June protest, then Cyril's lists, and not John's 26 June council | 29 |
| with John | signed John's 26 June council, or was listed as a dissident (1 Jul) or excommunicated (17 Jul) by Cyril's side, or signed an Oriental letter of late July or early August (A3, A4) | 59 |
| no final record | none of the above | 4 |
| Nestorius | | 1 |

`backed_cyril_outside_ephesus` = yes for 14 of the "with Cyril" bishops who are on none of the session lists. They appear, with no mark in the Oriental table, in Cyril's side's documents from outside the sessions:
- the 13 August letter from bishops lobbying for Cyril in Constantinople, and the council's reply (A1, A2);
- the case of the bishops of Europa (A3);
- the deputation and post-council letters (D1–D10).

The imperial sacra (C1) doesn't count, because it names bishops of both sides. These 14 are Celestine of Rome (through his legates), Maximian of Constantinople, Eleusius of Neocaesarea (who voted by proxy on 22 June), and eleven bishops known only from those letters. Since 14 Dec 2026, Celestine, Maximian and the unnamed bishop of Sausadia and Aphrodisias (A3 only) are not counted, which leaves 11 on the map.

The 4 counted as "no final record":
- three bishops on the 22 June attendance or vote lists only: Eutychius of Erythrae, Protimius of Conana, and Acacius of Arca, who may be a duplicate of Caesarius of Arca;
- Cyriacus of Diocletianopolis, in a September Oriental list only.

Two more were in this group until 14 Dec 2026 and are no longer counted: Protimius of Comana, the same man as Protimius of Conana, and Acacius of Beroea, who was not at the council.

These columns were added on 13 Dec 2026. Earlier versions of the map left the 14 grey and Evagrius of Valencia grey, which gave Cyril 177, John 58 and 21 with no record.

## Validation against the book's own totals

| List | Book's text | This table |
|---|---|---|
| Cyrillian attendance, 22 Jun | 155 | 158 |
| Cyrillian attendance, 22 Jul | 157 | 168 |
| Votes for Cyril's letter | 125 | 127 |
| Votes condemning Nestorius | 35 | 34 |
| Oriental signatures, 26 Jun | 53 (from 59, less 5 named absentees) | 54 |
| A2 exclusions named in the text (Tranquilino, Jacobo, Geroncio, Diógenes of Seleucobelos, Policronio of Epifania, Rabula, Julián of Larisa, Ciro of Tiro, Petronio, Teoctisto) | not on the list | all read as `no` |

A spot check of 12 random rows against the page images found every cell correct. The 22 Jul attendance count (+11) is the one real gap. It probably comes from faint marks: the scan often loses the vertical stroke of a "+", and those cells are read as `yes`. Each bishop's `faint_marks_read_as_yes` column lists which of his cells were read this way, so you can audit them.

## Names

The columns `bishop`, `see`, `province` and `diocese` keep the book's Spanish forms. The English forms are in `bishop_en`, `see_en`, `province_en` and `diocese_en` (added 14 Dec 2026), and the map uses them. Places follow the Barrington Atlas as published in Pleiades, choosing among a place's Pleiades names the one closest to the book's, with conventional English for well-known cities (Antioch, Beroea, Caesarea, Thebes); unlocated sees have the usual Latin form. Persons have the conventional Latin spelling (Juan → John, Cenobio → Zenobius, Salda → Saidas). Provinces follow the Notitia Dignitatum (Libia Marmárica → Libya Inferior, Libia Pentápolis → Libya Superior, Dacia Ripuaria → Dacia Ripensis, Misia → Moesia II, Islas → Insulae). The book's dioceses become Asiana, Egypt, Oriens, Pontica, Thrace, Illyricum, Palestine and The West; "Autocéfalos" becomes "Autocephalous churches".

In the Spanish columns, 248 of the 316 table lines were matched to the book's own index. 68 were read by hand from the page images (`name_source` = manual). A few OCR slips from the index remain in the names. For example, "lonópolis" is Ionópolis, "lasos" is Iasos, "Hier-polis" is Hierápolis and "Asterie" is Asterio. The coordinates for these sees are correct.

## Corrections (13 Dec 2026)

A parsing bug had merged some of the book's index entries, so a few bishops got the wrong province. Teodoro of Atalia moved to Pamfilia II, Triboniano of Aspendos and Matidiano of Coracesion to Pamfilia I, and Juan of Antioch to Siria I. Five sees had matched a namesake and are now pinned to the right place: Heraclea in Europa (Perinthus), Estratonicia in Lydia, Afroditópolis in Arcadia, Seleucia in Isauria (on the Calycadnus) and Tebas in Thessaly (Phthiotic Thebes). Faction and list data did not change.

Map shading fix (13 Dec 2026, later): the traced atlas never closes off the Sahara, so the Thebais region ran west under Tripolitania to the edge of the map. It is now cut at 28°E, just west of the Dakhla oasis. That line is an editorial cut, not an ancient boundary. It changes no tallies, only the shaded shape.

Province shapes, gaps closed (13 Dec 2026, later still): the provinces were cut out of the atlas image along 5-pixel border lines, which left a strip of unshaded land about 2 km wide between neighbours. Each province now extends up to 2 km into that strip, land only, so neighbours meet. Islands and coastal slivers that no province covered (Kythera, Gavdos, Zakynthos, Malta, Lampedusa, the Gallipoli peninsula and others) were attached to the nearest province if under 1,000 km² and within 130 km. Land beyond the frontier stays unshaded. These are drawing fixes: they change no tallies. `provinces_c400_atlas.geojson` carries the same shapes.

Diocese lines rebuilt (13 Dec 2026): the atlas drew only some diocese borders, so Thracia had no border with Asia Minor, and Italy and Africa had no dioceses. Each province is now assigned to its diocese following the Notitia Dignitatum. Macedonia II Salutaris, which the Notitia splits between Macedonia and Dacia, is counted in Macedonia. A diocese line is drawn wherever provinces of different dioceses meet; where one side is in the western empire, it is drawn as the East/West border. Crossings at sea follow the atlas, except through the Dardanelles, the Sea of Marmara and the Bosporus (see Straits and lakes below). Labels sit inside each diocese, placed to avoid covering bishops' dots. The map no longer offers the second outline option, "estimated from see locations"; only the atlas outlines are drawn.

Frontier line (13 Dec 2026): the atlas marked the frontier only against Persia and north of the Danube. The solid line is now drawn wherever a Roman province meets land outside the empire. That adds the desert edges of Byzacena and Tripolitania in southern Tunisia, and of Libya, Egypt, Palestine and Arabia. In the deserts it follows the outer edge of the atlas provinces, not a fortified line. Egypt's western edge is the editorial cut at 28°E described above. Where the source map is cropped, as on the western edges of Africa and Gaul, nothing lies beyond the shapes, so no frontier is drawn there.

Straits and lakes (13 Dec 2026): the atlas image closed both straits, joining Thrace to Asia Minor at the Dardanelles and the Bosporus, and drew a coarse Sea of Marmara. Between 26.12°E and 30.15°E, 39.88°N and 41.45°N, the land is now the Natural Earth 1:10m coastline (public domain). Province shapes were cut to it, and land the atlas had shown as sea was given to the neighbouring province on the same shore. One sea line now runs from the Aegean through the Dardanelles, the Marmara and the Bosporus to the Black Sea. It replaces the hand-drawn line and the atlas runs it overlapped. Lake Balaton, which the image had broken into three pieces, is now the single Natural Earth outline. Two Tunisian salt flats that the image showed as lakes, Sebkhet Sidi el-Hani near Sousse and the eastern end of Chott el-Fejej, are now land in Byzacena. Where the image's western crop edge (9°E) cut through Chott el-Fejej, the salt flat showed as an inlet of open sea; it is now land, split between Byzacena and Tripolitania along their border. Off Libya, the atlas drew the coast of the Gulf of Sirte and Cyrenaica as a double line, which left 46 thin offshore strips of land, like reefs. They were removed, together with a 520 km² hollow inland in Cyrenaica, south of Cyrene, where there is no lake. Three diocese lines that duplicated the East/West border there were dropped.

Coastline replaced (13 Dec 2026): the atlas image drew coasts as thick lines, which closed off gulfs, such as the northern Adriatic, and left false strips and holes. The whole map now uses the Natural Earth 1:10m coastline (public domain), simplified to about 500 m, with its natural lakes cut out; modern reservoirs such as Lake Nasser are left out. The coast is modern, so silted-up ancient harbours, such as Ephesus and Miletus, sit inland, and about 50 coastal sees are drawn just offshore, most within 2 km and none more than 5 km. Each province was cut to the new coast. Coastal land the atlas had shown as sea was given to the nearest province, within 20 km, by growing every province, and the land outside the empire, outward in steps. Islands that the atlas had left in no province were attached to the nearest province within 60 km. Inland borders and the frontier are unchanged, and no tally changes. All other lakes and enclosed gulfs in the atlas are real water and were kept. None of this changes any tally.

## Review of the see list (14 Dec 2026)

Twenty-seven rows of `ephesus431_sees.csv` were removed. Twenty-six were not sees: they are the headings of the book's geography chapter, where it lists the provinces of a diocese, and had been read as sees of that diocese. They are, under Asia, Asia, Caria, Frigia, Frigia Pacatiana, Frigia Salutarla, Helesponto, Islas, Licaonia, Licia, Lidia, Pamfilia, Pamfilia I, Pamfilia fl and Pisidia; under Constantinopla, Asia, Ponto, Tracia and Zechia; under Tracia, Escitia, Europa, Haemimontos, Misia, Rodope and Tracia; Arabia under Augustámnica; and Eubea under Acaya. Fifteen of them had been matched to the region, river or mountain of that name and drawn as sees that sent no one. The twenty-seventh, Sela in Augustámnica, repeats Sala (Sele), which has a bishop; it had been matched to Aila on the Red Sea.

Eight sees that sent no one had matched the wrong place. Atenas had been matched to Anthene in the Peloponnese and Elis to Helisson; both are now placed by hand at the cities. Oce had been matched to Phocaea, a different see; Lisias to Lysinoe in Pisidia, not Lysias in Phrygia; and Ariana to Jericho, in another province. In Palestine I, Dioclecianópolis had been matched to Ascalon and Arca to Ptolemais (Acre); Antioquía in Isauria had been matched to Antioch in Pisidia, where it sat on that see's dot. These six are now unlocated. The province tallies of known sees drop by the removed rows: Achaea by 1, Asia by 14, Augustamnica by 2 and Thracia by 6.

## Location certainty (`location_certainty`, `location_note`, `location_source`, `dare_check_km`)

Every located see was cross-checked against a second gazetteer, the Digital Atlas of the Roman Empire (DARE, imperium.ahlfeldt.se). The two aren't fully independent, because both draw partly on the Barrington Atlas.

| Rating | Meaning | Sees with a bishop |
|---|---|---|
| confirmed | Pleiades and DARE agree within 1 km, or the site is excavated | 203 |
| located | They agree within 6 km, or only one gazetteer has the place | 42 |
| approximate | Only a district, lagoon, island or rough position is known | 5 |
| uncertain | The gazetteers disagree by more than 6 km, the literature says the site is unknown, or Pleiades marks the identification with "?" | 12 |
| unlocated | No confident identification, or no site to place | 16 |

Seven sees that weren't in Pleiades were placed by hand. Two are at excavated sites: Tripolis on the Maeander, from the Pamukkale University excavations recorded on vici.org, and Komana Pontike, from the METU excavations recorded in Wikidata and Pleiades. Four are approximate or uncertain: Kasion (at Mount Casius), Maiuma of Gaza and Taua (from DARE), and Arcadiopolis (at Tire, a disputed identification). A fifth, Paralos, was drawn at its lagoon until the review of 14 Dec 2026 (below).

The cross-check also caught four wrong points. Smyrna had been matched to Old Smyrna at Bayraklı instead of the Roman city. Paros, Rhodes and Tenedos had been placed at the centre of the island instead of the town.

A second round of research moved two more sees onto excavated sites. Saittai moved to the ruins at Sidas Kale (vici.org). The Pleiades point had been about 9 km south of them. Parnassos moved to Değirmenyolu (Parlasan), where an episcopal palace and a church have been excavated. Hephaestus stays "uncertain": the literature says its site is unknown, and the two gazetteers' guesses are 32 km apart. The remaining "uncertain" sees are open questions in the scholarship itself (Lyrbe, Gaba, Keretapa, Kormasa/Palaiopolis, Seleukobelos, Sennea, Metelis, Arcadiopolis).

For the sees that sent no one, island sees now sit at their town (Kos, Aegina, Skyros, Skopelos, Naxos, Samos, Thasos, Tenedos), not at the island's centre. Euboea and Lemnos stay at the island centre, marked approximate. Loose name matches are kept only where DARE confirms them within 6 km. That kept 43 and dropped 9.

A third round of research (13 Dec 2026) placed seven of the 20 sees Pleiades couldn't locate, using identifications from the wider literature. The source for each is in `location_source`.

- **Orymna** (confirmed): the ruins at Ormana, identified by the surviving name and an inscription.
- **Palaiopolis** in Asia (approximate): near Beydağ.
- **Parembole** (approximate): the nomadic see of the Saracen encampments, drawn at the Laura of Euthymius, where the camps were pitched.
- **Valentia** (uncertain): Ramsay's identification with Takina at Yarışlı.
- **Aphnaion** (uncertain): probably Daphnae, at Tell Defenneh.
- **Lykostomion** (uncertain): at the northern exit of the Tempe gorge, probably Pyrgetos.
- **Gratianopolis** (uncertain): possibly the Byzantine ruins near Gratini.

The 16 sees still unlocated have no known site, or only a region (Himeria near Europos, Valentinianopolis in the upper Cayster valley), or rival candidates (Onouphis). The reason for each is in `location_note`. The map lists their bishops beside the legend.

Review of 14 Dec 2026. A dot now needs at least a proposed site for the town. Three dots that only marked a region were removed, and their bishops moved to the list beside the legend. They still count in every total.

- **Iberia** (Jeremías): Iberia is a country, the Caucasian kingdom in modern Georgia, not a city. The dot sat at the centre of the region. He appears only in the 13 August letter from Cyril's supporters in Constantinople and the council's reply (A1, A2).
- **Hephaestus** (Juan): the literature says the site is unknown, and the gazetteers' guesses lie 32 km apart.
- **Paralos** (Atanasio): the town site is unknown. The dot sat on the lagoon the town was named after.

Rome and Constantinople were rated "approximate" by mistake; both are now "confirmed". The three papal legates are drawn at Rome because Rome sent them, and their note now says so: the Italian sees of Arcadius and Projectus are not recorded. Two rows of `ephesus431_sees.csv` were bishops' names read as sees, "Jeremías" (Iberia) and "Hermógenes" (Cilicia II). Hermogenes was bishop of Rhosus, which is already listed. Both rows were removed.

Questions about the book's list. These were reviewed further on 14 Dec 2026; the outcome follows the list.

- **Possible duplicates.** Perrebius of Lykostomion (book p. 141, under Macedonia) and Perrebius of Pharsalus (p. 142, Thessaly) have identical marks on every list. They may be one man, listed under two sees. Protimius of Conana (Pisidia) and Protimius of Comana (Pontus Polemoniacus) both appear only on the 22 June attendance and vote lists, and the two names differ by one letter. Acacius of Arca appears only on the 22 June attendance list, beside Acacius of nearby Melitene.
- **Not at the council.** Acacius of Beroea, the aged bishop of Aleppo, is named only as someone the Orientals wrote to. Maximian of Constantinople was still a priest in summer 431: he was made bishop on 25 October, and the book lists him only in the deputation and post-council letters (D4–D9). Celestine of Rome did not travel and is counted through his legates, who are also counted. Philip, one of those legates, was a priest, not a bishop.

Outcome. The test for counting a bishop is not whether he sat in the sessions, since the map shows sides, and a bishop who signed for Cyril from Constantinople took a side as clearly as one in the church at Ephesus. A bishop counts if:

1. he was a bishop in 431;
2. he took a side by an act of his own: he attended, voted, signed, served on a deputation, or was listed by either side as acting with the other (the 1 July and 17 July Oriental lists). Being written to, addressed in the emperor's letter (C1), or the subject of a case does not count; and
3. his side is not already counted through someone else.

Six of the book's 286 fail, and their rows stay in `ephesus431_bishops.csv` with `counted` = no and the reason:

- **Maximian of Constantinople** (test 1) was a priest until 25 October 431. Constantinople still has Nestorius.
- **Philip**, one of the papal legates (test 1), was a priest.
- **Acacius of Beroea** (test 2) is only written to by the Orientals and addressed in the emperor's letter; he stayed in Beroea. Beroea is now drawn as a see that sent no one.
- **The unnamed bishop of Sausadia and Aphrodisias** (test 2) is known only from the case of the bishops of Europa (A3), which concerns him. Sausadia is now drawn as a see that sent no one.
- **Celestine of Rome** (test 3) took Cyril's side through his legates, the bishops Arcadius and Projectus, who are counted.
- **Protimius of Comana** is the same man as Protimius of Conana. The editors of the council's acts assigned him to Comana Pontica. Later study of the manuscripts corrected this to Conana in Pisidia (E. Honigmann, *Patristic Studies*, 1953, pp. 74–77; S. Destephen, *Prosopographie du diocèse d'Asie*, p. 827). The book has both entries. Comana is now drawn as a see that sent no one.

The end-of-July totals become: with Cyril 187, protested then joined Cyril 29, with John 59, no final record 4, Nestorius 1; 280 in all. All 11 bishops known only from Cyril's letters pass the test: each signed the 13 August letter (A1) or served on a deputation (D7, D8). So do the bishops represented by a proxy, such as Capreolus of Carthage, whose deacon Bessula signed for him. So does Cyriacus of Diocletianopolis, who signed an Oriental letter in September; he stays "no final record" because the map's last date is the end of July.

The other questions stay open, and the book's entries are kept:

- **Perrebius.** The book's index ties Perrebius of Lykostomion only to its geography chapter (p. 112) and its table (p. 141). Its narrative and its appendices name only Perrebius of Pharsalus (pp. 114, 142, 306–339). The standard list of the bishops of Pharsalus (after Le Quien) has a Perrebius at Ephesus in 431. Together with the identical marks on every list, this suggests one man listed twice, but no source we could check says so.
- **Acacius and Caesarius of Arca.** The standard list of the bishops of Arca has only Acacius in 431. The book has Acacius on the 22 June attendance list alone, and Caesarius on the deposition and the July lists. They may be one bishop, under two names in different lists.
- **Eleusius of Neocaesarea** voted by proxy on 22 June and stays counted, as the book counts him.

## Coordinates (`geo_status`)

- **researched by hand** and **manual (literature)**: 15 sees placed or moved using other sources (see above).
- **checked by eye**: present sees whose match was fuzzy, had several candidates, or used a manual alias. All were reviewed, and the wrong ones were corrected, pinned, or dropped. Examples: Magnesia → Magnesia ad Maeandrum, Pafos → Nea Paphos, Apolonia (Bithynia) → Apollonia ad Rhyndacum.
- **auto (exact name, unique in province)**: one Pleiades match by name inside the province's area. Reliable but not reviewed one by one.
- **auto fuzzy, confirmed by DARE**: sees that sent no one, with a loose name match that DARE confirms within 6 km (35). Loose matches that DARE doesn't confirm have been dropped.
- **unlocated**: 16 present sees and 117 absent sees. Pleiades has no confident match for these.

The province boxes in `provinces.py` are rough assumptions. They are used only to separate places that share a name, such as Heraclea, Laodicea or Apamea.
