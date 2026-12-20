# Source data (not included) / Ausgangsdaten (nicht enthalten)

The QGIS project expects these files in this folder. They are too large for GitHub but free to download.
Das QGIS-Projekt erwartet diese Dateien in diesem Ordner. Sie sind zu groß für GitHub, aber kostenlos verfügbar.

| File | What | Source |
|---|---|---|
| `dop20_campus.vrt` (+ tiles) | Aerial image DOP20 / Luftbild | [LGL Open GeoData](https://opengeodata.lgl-bw.de/) – DOP20 RGB |
| `dgm1_campus.tif` | Terrain model DGM1 (1 m) / Geländemodell | [LGL Open GeoData](https://opengeodata.lgl-bw.de/) – DGM1, XYZ → GeoTIFF |
| `slope_campus.tif` | Slope from DGM1 (QGIS *Slope*) / Hangneigung | derived / abgeleitet |
| `VG2500_LAN.shp` | German states for the locator map / Bundesländer für die Übersichtskarte | [BKG VG2500](https://gdz.bkg.bund.de/) (dl-de/by-2-0) |

All vector layers (buildings, paths, entrances, emergency, LoD2 …) are in `../data/campus.gpkg`.
Alle Vektorebenen liegen in `../data/campus.gpkg`.
