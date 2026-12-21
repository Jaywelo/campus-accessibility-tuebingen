**English** · [Deutsch](README.de.md)

# Step-free across campus? Accessibility & emergency map of the Morgenstelle–Schnarrenberg campus, Tübingen

GIS portfolio project by **James K. Awelia**: Geo-engineer · GIS Analyst

![3D flight over the campus with path gradients](docs/images/preview.gif)

**[▶ Open the interactive web map](https://jaywelo.github.io/campus-accessibility-tuebingen/)** (German / English)

**🎬 Project video (English, 60 s):**

https://github.com/user-attachments/assets/683f68ba-178b-48f8-962f-86911deec453

**[🎬 Videos](https://github.com/Jaywelo/campus-accessibility-tuebingen/releases)** (60 s, German and English, 16:9)

---

## The question

The Morgenstelle science campus and the University Hospital on the Schnarrenberg sit on a hillside above Tübingen, with roughly **125 m of height difference** across the study area. For someone using a wheelchair, a walker or a pushchair, every metre of slope counts. Under the German accessibility standard **DIN 18040**, ramps may be at most **6 %** steep.

This project answers three questions:

1. **Which paths are flat?**
2. **Which entrances are step-free?**
3. **Where is the emergency department, and how do you get there?**

## Results

| | |
|---|---|
| **20 of 31** | main entrances are step-free |
| **35** | entrances checked individually |
| **96 %** | of OpenStreetMap entrance tags were thematically correct |
| **76 %** | of entrances had missing tags, which were filled in |
| **97 %** | of entrances lie within 3 m of the official ALKIS building outline |

Outputs:
- **Interactive web map** (Leaflet, German/English): path gradients, entrance accessibility, emergency points, building use
- **Two A3 print maps** (German, [PDF](maps/)): building use · accessibility & emergency
- **3D campus model**: LoD2 buildings on the DGM1 terrain model, with path gradients draped on the terrain
- **Video**: 60 s, in German and English

| Accessibility & emergency map (A3) | 3D model with building names |
|---|---|
| ![Map 2](docs/images/map2_preview.jpg) | ![3D labelled](docs/images/3d_labelled.jpg) |

## Method

1. **Study area and data model:** one GeoPackage in **ETRS89 / UTM 32N (EPSG:25832)**, the official CRS in Baden-Württemberg.
2. **Buildings:** ALKIS building outlines from LGL, grouped by use (hospital, research & teaching, administration, residential, parking, technical, ancillary).
3. **Path gradient:** the campus path network (OSM) is split into **10 m segments**. The height at each end comes from the **DGM1** terrain model (1 m grid), and each segment gets a gradient in %:
   `0–3 %` flat · `3–6 %` moderate · `6–10 %` steep · `> 10 %` very steep · stairs shown separately.
4. **Entrances:** 35 entrances were checked against OSM tags, street-level imagery, published site plans and the author's own local knowledge (studies until 2022, visits 2025–2026). Each entrance records its **source, date and confidence**.
5. **Emergency:** emergency department, ambulance entrances, defibrillators (AEDs) and barriers relevant to emergency access.
6. **3D:** LGL LoD2 CityGML was converted to 3D GeoJSON with a custom Python script ([`scripts/lod2_convert.py`](scripts/lod2_convert.py)) and clipped to the study area (178 buildings). It was then rendered in the QGIS 3D view on the DGM1 terrain.
7. **Web map:** layers exported to GeoJSON (EPSG:4326) and displayed in a hand-built Leaflet page with a language toggle.

Full methodology, checking rules and known gaps: **[docs/methodology.md](docs/methodology.md)**

Only publicly visible or published information is used. There are no utility networks, security details, restricted areas or patient data.

## Data sources

| Data | Source | Licence |
|---|---|---|
| Aerial images DOP20, buildings ALKIS, terrain DGM1, 3D buildings LoD2 | [LGL Baden-Württemberg, Open GeoData](https://opengeodata.lgl-bw.de/) | [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0) |
| Paths, entrances, bus stops, parking, green areas | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/) |
| Entrance checks | Street-level imagery, published site plans, own local knowledge | — |

The large LGL source rasters (DOP20, DGM1) and the full LoD2 tiles are **not** included because of their size. They can be downloaded free of charge from the LGL portal.

## Repository structure

```
docs/                 Web map (served by GitHub Pages) + images for this README
  index.html          Leaflet web map, German / English
  methodology.md      Full method and quality report (+ methodology.de.md)
  data/               GeoJSON layers (EPSG:4326)
data/                 campus.gpkg (EPSG:25832) + data licence
qgis/                 QGIS project, layer styles (.qml), A3 layout template
source_data/          Where to download the large rasters (not included)
maps/                 A3 print maps (PDF + PNG)
scripts/
  lod2_convert.py     CityGML LoD2 → 3D GeoJSON (standard library only)
  video/              Python scripts that render the video and its soundtrack
```

## Reproduce

- **QGIS 3.44 LTR**: open `qgis/campus_accessibility.qgz` (the A3 layouts are inside; `Template_A3_Tuebingen_Campus.qpt` is the reusable template). All vector layers load from `data/campus.gpkg`. The aerial image, terrain model and state boundaries are not included; see [source_data/README.md](source_data/README.md) for where to download them.
- **LoD2 → 3D GeoJSON:**
  ```bash
  python3 scripts/lod2_convert.py <LoD2-folder> lod2.geojson [study_area_25832.geojson]
  ```
- **Web map locally:** browsers block `fetch()` from `file://`, so serve the folder:
  ```bash
  cd docs && python3 -m http.server 8000   # then open http://localhost:8000
  ```

## Tools

QGIS · GeoPackage · SQL · Python · Leaflet · CityGML · ffmpeg

## Licence

- **Code** (scripts, web map): [MIT](LICENSE)
- **Data:** see [data/LICENSE.md](data/LICENSE.md). OSM-derived data is under ODbL 1.0, and LGL-derived data is under dl-de/by-2-0.
- **Maps, images and videos:** © James K. Awelia. They contain data © LGL BW (dl-de/by-2-0) and © OpenStreetMap contributors (ODbL).

## Contact

James K. Awelia · [GitHub](https://github.com/Jaywelo)
