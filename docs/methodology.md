**English** · [Deutsch](methodology.de.md)

# Methodology: campus map Morgenstelle–Schnarrenberg (Tübingen)

## RULES / METHOD

### Data sources
| Data | Source | Licence |
|---|---|---|
| Aerial image DOP20 | LGL Baden-Württemberg (Open GeoData) | dl-de/by-2-0 |
| Buildings (ALKIS) | LGL Baden-Württemberg | dl-de/by-2-0 |
| Terrain model DGM1 (flight 2020) | LGL Baden-Württemberg | dl-de/by-2-0 |
| Paths, bus stops, car parks, green areas, entrances, emergency | OpenStreetMap (QuickOSM / Geofabrik, retrieved Dec 2026) | ODbL |
| Street-level imagery | Mapillary, Panoramax | – |
| Local knowledge | own (studies until 2022, visits 2025–2026) | – |

Coordinate reference system: EPSG:25832 (ETRS89 / UTM 32N)
Attribution: © LGL, www.lgl-bw.de, dl-de/by-2-0 · © OpenStreetMap contributors (ODbL)

### Buildings
- Use groups derived from the ALKIS field `funktion` (7 groups: hospital, research and teaching, administration and services, residential, parking, technical and utilities, ancillary buildings).

### Path gradient
- Paths split into 10 m segments.
- Gradient = |height at end − height at start| / length × 100 (heights from DGM1).
- Bridges and tunnels: no value (the DGM shows the ground surface, not the structure).
- Only paved paths are assessed: `highway=track` and unpaved `highway=path` are excluded.
- Classes: 0–3 % / 3–6 % / 6–10 % / > 10 %; stairs as a separate class.

### Car parks and emergency
- Car parks: OSM polygons only; point features discarded (duplicates of the polygons).
- Hydrants, dry risers and fire brigade inlets excluded (fire brigade infrastructure, sensitivity rule).

### Entrances: checking rules
- Checked: all main and emergency entrances (35); all other entrances unchecked from OSM.
- `entrance=emergency` = emergency exit; emergency department = `emergency_ward_entrance=yes`.

**konfidenz (confidence)**
| Value | Rule |
|---|---|
| high | Confirmed by recent street-level imagery (≤ ~3 years), site plan or reliable local knowledge |
| medium | Unchecked OSM data or only older imagery |
| low | Derived from the aerial image only, or sources contradict each other |

**Recording rules**
| Situation | geprueft (checked) | quelle (source) | quelle_datum (source date) | pruefergebnis (result) |
|---|---|---|---|---|
| Not looked at | no | OSM | retrieval date | – |
| Confirmed (imagery) | yes | Mapillary | image date | confirmed |
| Confirmed (local knowledge) | yes | local knowledge | visit date | confirmed |
| Missing value added | yes | source of the addition | its date | added |
| Value corrected | yes | source of the correction | its date | corrected |
| Not verifiable | yes | OSM | retrieval date | unclear |

**wheelchair (the entrance itself only, not the route to it)**
- `yes`: step-free access at the door
- `limited`: small step/threshold, steep ramp, or a door on a terrace/platform that can only be reached by stairs from outside
- `no`: steps only
- NULL: unknown

### Cleaning and linking the entrances
- Entrances outside the study area removed (28 features, all unchecked: houses, private access). Cause: the OSM query used the bounding box instead of the polygon. Remaining: 174 entrances.
- Entrance ↔ building link via "Join attributes by nearest": each entrance receives the ALKIS ID (`geb_oid`), `funktion` and `nutzungsgruppe` of the nearest building, plus the distance (`abstand_geb_m`).
- Plausibility rule: distance ≤ 3 m = plausible; > 3 m = check and explain in `bemerkung`.
- Entrances on shared walls returned two matches (2 cases); these were assigned by hand to the building they actually serve.

## RESULTS / QUALITY

### Entrance check
| pruefergebnis (result) | Count |
|---|---|
| confirmed | 5 |
| added | 19 |
| corrected | 1 |
| unclear | 10 |
| not checked | 139 |

Of the 35 main and emergency entrances checked, 25 could be verified. The OSM data proved thematically very accurate (96 % correct) but clearly incomplete: 76 % lacked information, mainly on accessibility (`wheelchair`), which was added. 29 % could not be verified for lack of recent street-level imagery.

### Known gaps
- No recent street-level imagery (2022 or later) inside the Morgenstelle campus.
- 61 % of OSM entrances have no type (`entrance=yes`).
- Temporal inconsistency: some new buildings are missing from ALKIS/DOP20 but already mapped in OSM.
- Underground structures (e.g. underground car parks) have no building outline in ALKIS.

### Positional consistency entrance – building
| Distance to nearest ALKIS building | Count |
|---|---|
| ≤ 3 m | 169 (97 %) |
| 3–10 m | 2 |
| > 10 m | 3 |

The cases > 10 m:
- 2 entrances at a new building: not yet in ALKIS and DOP20 (construction site when they were captured), but already mapped with entrances in OSM.
- 1 entrance to a private underground car park (level −1): underground, so it has no ALKIS building outline.

The coordinates are consistent (97 % ≤ 3 m). The deviations are due to timing or content, not to the coordinate system.

### Bus stops
All 8 bus stops checked against local knowledge (03/2026): position and attributes fully confirmed (100 %).
