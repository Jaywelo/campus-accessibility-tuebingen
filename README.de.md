[English](README.md) · **Deutsch**

# Barrierefrei über den Campus? Karte zu Barrierefreiheit & Notfall am Campus Morgenstelle–Schnarrenberg, Tübingen

GIS-Portfolioprojekt von **James K. Awelia**: Geo-Ingenieur · GIS-Analyst

![3D-Flug über den Campus mit Wegesteigung](docs/images/preview.gif)

**[▶ Interaktive Webkarte öffnen](https://jaywelo.github.io/campus-accessibility-tuebingen/)** (Deutsch / Englisch)

**🎬 Projektvideo (Deutsch, 60 s):**

https://github.com/user-attachments/assets/14216982-1098-40fc-97fb-55faddc11ba8


**[🎬 Videos](https://github.com/Jaywelo/campus-accessibility-tuebingen/releases)** (60 s, Deutsch und Englisch, 16:9)

---

## Die Frage

Der naturwissenschaftliche Campus Morgenstelle und das Universitätsklinikum auf dem Schnarrenberg liegen am Hang über Tübingen. Im Untersuchungsgebiet gibt es rund **125 m Höhenunterschied**. Mit Rollstuhl, Rollator oder Kinderwagen zählt jeder Meter Steigung. Nach **DIN 18040** dürfen Rampen höchstens **6 %** steil sein.

Das Projekt beantwortet drei Fragen:

1. **Welche Wege sind flach?**
2. **Welche Eingänge sind stufenlos?**
3. **Wo ist die Notaufnahme, und wie kommt man hin?**

## Ergebnisse

| | |
|---|---|
| **20 von 31** | Haupteingängen sind stufenlos |
| **35** | Eingänge einzeln geprüft |
| **96 %** | der OSM-Angaben zu Eingängen waren thematisch korrekt |
| **76 %** | der Eingänge hatten fehlende Angaben, die gezielt ergänzt wurden |
| **97 %** | der Eingänge liegen höchstens 3 m vom amtlichen ALKIS-Gebäudeumriss entfernt |

Ergebnisse im Überblick:
- **Interaktive Webkarte** (Leaflet, Deutsch/Englisch): Wegesteigung, Barrierefreiheit der Eingänge, Notfallpunkte, Gebäudenutzung
- **Zwei Druckkarten A3** ([PDF](maps/)): Gebäudenutzung · Barrierefreiheit & Notfall
- **3D-Campusmodell:** LoD2-Gebäude auf dem Geländemodell DGM1, Wegesteigung auf das Gelände projiziert
- **Video:** 60 s, auf Deutsch und Englisch

| Karte Barrierefreiheit & Notfall (A3) | 3D-Modell mit Gebäudenamen |
|---|---|
| ![Karte 2](docs/images/map2_preview.jpg) | ![3D beschriftet](docs/images/3d_labelled.jpg) |

## Methodik

1. **Untersuchungsgebiet und Datenmodell:** ein GeoPackage in **ETRS89 / UTM 32N (EPSG:25832)**, dem amtlichen Bezugssystem in Baden-Württemberg.
2. **Gebäude:** ALKIS-Gebäudeumrisse des LGL, gruppiert nach Nutzung (Klinikum, Forschung & Lehre, Verwaltung, Wohnen, Parken, Technik, Nebengebäude).
3. **Wegesteigung:** Das Wegenetz (OSM) wird in **10-m-Abschnitte** geteilt. Die Höhen an beiden Enden stammen aus dem Geländemodell **DGM1** (1-m-Raster), daraus ergibt sich die Steigung in %:
   `0–3 %` flach · `3–6 %` mäßig · `6–10 %` steil · `> 10 %` sehr steil · Treppen gesondert.
4. **Eingänge:** 35 Eingänge wurden mit OSM-Angaben, Straßenbildern, veröffentlichten Lageplänen und eigener Ortskenntnis (Studium bis 2022, Besuche 2025–2026) abgeglichen. Jeder Eingang hat **Quelle, Datum und Verlässlichkeit**.
5. **Notfall:** Notaufnahme, Liegendanfahrt, Defibrillatoren (AED) und Schranken mit Bedeutung für die Notfallzufahrt.
6. **3D:** LoD2-CityGML des LGL wurde mit einem eigenen Python-Skript ([`scripts/lod2_convert.py`](scripts/lod2_convert.py)) in 3D-GeoJSON umgewandelt und auf das Untersuchungsgebiet zugeschnitten (178 Gebäude). Die Darstellung erfolgte in der QGIS-3D-Ansicht auf dem DGM1.
7. **Webkarte:** Ebenen als GeoJSON (EPSG:4326) exportiert und in einer selbst gebauten Leaflet-Seite mit Sprachumschalter dargestellt.

Vollständige Methodik, Prüfregeln und bekannte Lücken: **[docs/methodology.de.md](docs/methodology.de.md)**

Verwendet wurden nur öffentlich sichtbare oder veröffentlichte Informationen. Leitungsnetze, Sicherheitsdetails, Sperrbereiche und Patientendaten sind nicht enthalten.

## Datenquellen

| Daten | Quelle | Lizenz |
|---|---|---|
| Luftbilder DOP20, Gebäude ALKIS, Gelände DGM1, 3D-Gebäude LoD2 | [LGL Baden-Württemberg, Open GeoData](https://opengeodata.lgl-bw.de/) | [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0) |
| Wege, Eingänge, Haltestellen, Parken, Grünflächen | © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright) | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/) |
| Prüfung der Eingänge | Straßenbilder, veröffentlichte Lagepläne, eigene Ortskenntnis | — |

Die großen Ausgangsdaten des LGL (DOP20, DGM1) und die vollständigen LoD2-Kacheln sind wegen ihrer Größe **nicht** enthalten. Sie stehen kostenlos im LGL-Portal zum Download bereit.

## Aufbau des Repositorys

```
docs/                 Webkarte (über GitHub Pages) + Bilder für diese README
  index.html          Leaflet-Webkarte, Deutsch / Englisch
  methodology.de.md   Vollständige Methodik und Qualitätsbericht (+ methodology.md)
  data/               GeoJSON-Ebenen (EPSG:4326)
data/                 campus.gpkg (EPSG:25832) + Datenlizenz
qgis/                 QGIS-Projekt, Ebenenstile (.qml), A3-Layoutvorlage
source_data/          Bezugsquellen der großen Rasterdaten (nicht enthalten)
maps/                 Druckkarten A3 (PDF + PNG)
scripts/
  lod2_convert.py     CityGML LoD2 → 3D-GeoJSON (nur Standardbibliothek)
  video/              Python-Skripte für Video und Soundtrack
```

## Nachvollziehen

- **QGIS 3.44 LTR:** `qgis/campus_accessibility.qgz` öffnen (die A3-Layouts sind enthalten; `Template_A3_Tuebingen_Campus.qpt` ist die wiederverwendbare Vorlage). Alle Vektorebenen werden aus `data/campus.gpkg` geladen. Luftbild, Geländemodell und Ländergrenzen sind nicht enthalten; Bezugsquellen siehe [source_data/README.md](source_data/README.md).
- **LoD2 → 3D-GeoJSON:**
  ```bash
  python3 scripts/lod2_convert.py <LoD2-Ordner> lod2.geojson [study_area_25832.geojson]
  ```
- **Webkarte lokal:** Browser blockieren `fetch()` bei `file://`, daher den Ordner über einen Server öffnen:
  ```bash
  cd docs && python3 -m http.server 8000   # dann http://localhost:8000 öffnen
  ```

## Werkzeuge

QGIS · GeoPackage · SQL · Python · Leaflet · CityGML · ffmpeg

## Lizenz

- **Code** (Skripte, Webkarte): [MIT](LICENSE)
- **Daten:** siehe [data/LICENSE.md](data/LICENSE.md). Aus OSM abgeleitete Daten stehen unter ODbL 1.0, aus LGL-Daten abgeleitete unter dl-de/by-2-0.
- **Karten, Bilder und Videos:** © James K. Awelia. Sie enthalten Daten © LGL BW (dl-de/by-2-0) und © OpenStreetMap-Mitwirkende (ODbL).

## Kontakt

James K. Awelia · [GitHub](https://github.com/Jaywelo)
