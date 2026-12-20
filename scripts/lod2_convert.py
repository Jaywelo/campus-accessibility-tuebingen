#!/usr/bin/env python3
"""
LoD2 (CityGML 1.0, AdV profile) -> 3D GeoJSON for QGIS

Reads every .gml/.xml file in a folder (including subfolders) and writes ONE
GeoJSON file with the roof, wall and ground surfaces of every building as
3D polygons (EPSG:25832, heights in DHHN2016, matching the LGL DGM1).

One feature = all surfaces of one type (Dach / Wand / Boden) of one building
or building part. Uses only the Python standard library.

Usage:
    python3 lod2_convert.py <LoD2-folder> <output.geojson> [<area.geojson>]

The optional third argument is a polygon GeoJSON in EPSG:25832 (e.g. the study
area). Then only buildings whose ground surface lies inside it are kept.

Example:
    python3 lod2_convert.py 01_Data_Source/LGL/LoD2 02_Processed/lod2_flaechen.geojson 02_Processed/study_area_25832.geojson
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "gml": "http://www.opengis.net/gml",
    "bldg": "http://www.opengis.net/citygml/building/1.0",
    "core": "http://www.opengis.net/citygml/1.0",
    "gen": "http://www.opengis.net/citygml/generics/1.0",
    "xal": "urn:oasis:names:tc:ciq:xsdschema:xAL:2.0",
}
GML_ID = "{http://www.opengis.net/gml}id"

# Surface types: CityGML element -> German label (closure surfaces are skipped)
FLAECHEN = {"RoofSurface": "Dach", "WallSurface": "Wand", "GroundSurface": "Boden"}

# AdV roof type code list (RoofTypeTypeAdV)
DACHFORM = {
    "1000": "Flachdach", "2100": "Pultdach", "2200": "Versetztes Pultdach", "3100": "Satteldach",
    "3200": "Walmdach", "3300": "Krüppelwalmdach", "3400": "Mansardendach", "3500": "Zeltdach",
    "3600": "Kegeldach", "3700": "Kuppeldach", "3800": "Sheddach", "3900": "Bogendach",
    "4000": "Turmdach", "5000": "Mischform", "9999": "Sonstiges",
}


def text(el, path):
    found = el.find(path, NS)
    return found.text.strip() if found is not None and found.text else None


def zahl(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def ring(poslist_el):
    werte = [float(v) for v in poslist_el.text.split()]
    punkte = [[round(werte[i], 3), round(werte[i + 1], 3), round(werte[i + 2], 3)]
              for i in range(0, len(werte) - 2, 3)]
    if punkte and punkte[0] != punkte[-1]:
        punkte.append(punkte[0])
    return punkte


def polygone(surface_el):
    """All gml:Polygon of a semantic surface -> list of GeoJSON polygons."""
    ergebnis = []
    for poly in surface_el.iter("{http://www.opengis.net/gml}Polygon"):
        aussen = poly.find("gml:exterior//gml:posList", NS)
        if aussen is None or not aussen.text:
            continue
        ringe = [ring(aussen)]
        for innen in poly.findall("gml:interior//gml:posList", NS):
            if innen.text:
                ringe.append(ring(innen))
        if len(ringe[0]) >= 4:
            ergebnis.append(ringe)
    return ergebnis


def merkmale(obj, erbe=None):
    """Attributes of a Building or BuildingPart; missing values are taken from the parent."""
    erbe = erbe or {}
    dach = text(obj, "bldg:roofType")
    m = {
        "funktion_code": text(obj, "bldg:function") or erbe.get("funktion_code"),
        "dachform_code": dach or erbe.get("dachform_code"),
        "hoehe_m": zahl(text(obj, "bldg:measuredHeight")) or erbe.get("hoehe_m"),
        "strasse": text(obj, ".//xal:ThoroughfareName") or erbe.get("strasse"),
        "hausnummer": text(obj, ".//xal:ThoroughfareNumber") or erbe.get("hausnummer"),
        "grundriss_stand": erbe.get("grundriss_stand"),
        "alkis_ref": text(obj, "core:externalReference/core:externalObject/core:name") or erbe.get("alkis_ref"),
    }
    for attr in obj.findall("gen:stringAttribute", NS):
        if attr.get("name") == "Grundrissaktualitaet":
            m["grundriss_stand"] = text(attr, "gen:value")
    m["dachform"] = DACHFORM.get(m["dachform_code"], m["dachform_code"])
    return m


def features_von(obj, gebaeude_id, teil_id, m):
    """One feature per surface type of a building / building part."""
    nach_typ = {}
    for bb in obj.findall("bldg:boundedBy", NS):
        for kind in bb:
            typ = FLAECHEN.get(kind.tag.split("}")[-1])
            if typ:
                nach_typ.setdefault(typ, []).extend(polygone(kind))
    for typ, polys in nach_typ.items():
        if not polys:
            continue
        props = {"gebaeude_id": gebaeude_id, "teil_id": teil_id, "flaeche": typ}
        props.update(m)
        yield {"type": "Feature", "properties": props,
               "geometry": {"type": "MultiPolygon", "coordinates": polys}}


def gebiet_laden(pfad):
    """Outer rings of all polygons of a GeoJSON (must be in EPSG:25832)."""
    with open(pfad, encoding="utf-8") as f:
        gj = json.load(f)
    ringe = []
    for ft in gj.get("features", [gj]):
        g = ft.get("geometry", ft)
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
        ringe.extend(p[0] for p in polys)
    if not ringe:
        sys.exit(f"No polygon found in {pfad}")
    if abs(ringe[0][0][0]) < 1000:
        sys.exit(f"{pfad} seems to be in degrees (EPSG:4326). Please export it in EPSG:25832.")
    return ringe


def im_ring(x, y, r):
    drin = False
    j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i][0], r[i][1]
        xj, yj = r[j][0], r[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            drin = not drin
        j = i
    return drin


def im_gebiet(el, ringe):
    """Centre of the ground surface(s) of a building inside the area?"""
    pts = []
    for bb in el.iter("{http://www.opengis.net/citygml/building/1.0}GroundSurface"):
        for pl in bb.iter("{http://www.opengis.net/gml}posList"):
            w = [float(v) for v in pl.text.split()]
            pts.extend((w[i], w[i + 1]) for i in range(0, len(w) - 2, 3))
    if not pts:
        return False
    x = sum(p[0] for p in pts) / len(pts)
    y = sum(p[1] for p in pts) / len(pts)
    return any(im_ring(x, y, r) for r in ringe)


def main(ordner, ziel, gebiet=None):
    ringe = gebiet_laden(gebiet) if gebiet else None
    dateien = sorted(p for p in Path(ordner).rglob("*") if p.suffix.lower() in (".gml", ".xml"))
    if not dateien:
        sys.exit(f"No .gml/.xml files found in {ordner}")

    features, gesehen, n_geb = [], set(), 0
    for datei in dateien:
        for _, el in ET.iterparse(datei, events=("end",)):
            if el.tag != "{http://www.opengis.net/citygml/building/1.0}Building":
                continue
            gid = el.get(GML_ID)
            if gid in gesehen:          # building already read from a neighbouring tile
                el.clear()
                continue
            gesehen.add(gid)
            if ringe and not im_gebiet(el, ringe):
                el.clear()
                continue
            n_geb += 1
            m = merkmale(el)
            features.extend(features_von(el, gid, None, m))
            for teil in el.findall("bldg:consistsOfBuildingPart/bldg:BuildingPart", NS):
                features.extend(features_von(teil, gid, teil.get(GML_ID), merkmale(teil, m)))
            el.clear()
        print(f"  {datei.name}: read")

    geojson = {
        "type": "FeatureCollection",
        "name": "lod2_flaechen",
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::25832"}},
        "features": features,
    }
    Path(ziel).parent.mkdir(parents=True, exist_ok=True)
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False)

    zaehler = {}
    for ft in features:
        zaehler[ft["properties"]["flaeche"]] = zaehler.get(ft["properties"]["flaeche"], 0) + 1
    print(f"\n{len(dateien)} file(s), {n_geb} buildings, {len(features)} features -> {ziel}")
    print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(zaehler.items())))


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(*sys.argv[1:])
