# Methodik – Campuskarte Morgenstelle–Schnarrenberg (Tübingen)

## REGELN / METHODIK

### Datengrundlagen
| Daten | Quelle | Lizenz |
|---|---|---|
| Luftbild DOP20 | LGL Baden-Württemberg (Open GeoData) | dl-de/by-2-0 |
| Gebäude (ALKIS) | LGL Baden-Württemberg | dl-de/by-2-0 |
| Geländemodell DGM1 (Befliegung 2020) | LGL Baden-Württemberg | dl-de/by-2-0 |
| Wege, Haltestellen, Parkplätze, Grünflächen, Eingänge, Notfall | OpenStreetMap (QuickOSM / Geofabrik, Abruf Dez. 2026) | ODbL |
| Straßenbilder | Mapillary, Panoramax | – |
| Ortskenntnis | eigene (Studium bis 2022, Besuche 2025–2026) | – |

Koordinatensystem: EPSG:25832 (ETRS89 / UTM 32N)
Quellenvermerk: © LGL, www.lgl-bw.de, dl-de/by-2-0 · © OpenStreetMap contributors (ODbL)

### Gebäude
- Nutzungsgruppen aus ALKIS-Feld `funktion` (7 Gruppen: Krankenhaus, Forschung und Lehre, Verwaltung und Dienstleistung, Wohnen, Parken, Technik und Versorgung, Nebengebäude).

### Wegesteigung
- Wege in 10-m-Segmente geteilt.
- Steigung = |Höhe Ende − Höhe Anfang| / Länge × 100 (Höhen aus DGM1).
- Brücken und Tunnel: keine Angabe (DGM zeigt Geländeoberfläche).
- Nur befestigte Wege bewertet: `highway=track` und unbefestigte `highway=path` ausgeschlossen.
- Klassen: 0–3 % / 3–6 % / 6–10 % / > 10 %; Treppen als eigene Klasse.

### Parkplätze und Notfall
- Parkplätze: nur OSM-Flächen; Punktobjekte verworfen (Duplikate der Flächen).
- Hydranten, Steigleitungs- und Feuerwehreinspeisungen ausgeschlossen (Feuerwehr-Infrastruktur, Sensitivitätsregel).

### Eingänge – Prüfregeln
- Geprüft: alle Haupt- und Notfalleingänge (35); übrige Eingänge ungeprüft aus OSM.
- `entrance=emergency` = Notausgang; Notaufnahme = `emergency_ward_entrance=yes`.

**konfidenz**
| Wert | Regel |
|---|---|
| hoch | Bestätigt durch aktuelles Straßenbild (≤ ~3 Jahre), Lageplan oder sichere Ortskenntnis |
| mittel | Ungeprüfte OSM-Daten oder nur ältere Bilder |
| niedrig | Nur aus Luftbild abgeleitet oder Quellen widersprüchlich |

**Erfassungsregeln**
| Situation | geprueft | quelle | quelle_datum | pruefergebnis |
|---|---|---|---|---|
| Nicht angesehen | nein | OSM | Abrufdatum | – |
| Bestätigt (Bild) | ja | Mapillary | Bilddatum | bestätigt |
| Bestätigt (Ortskenntnis) | ja | Ortskenntnis | Besuchsdatum | bestätigt |
| Fehlendes ergänzt | ja | Quelle der Ergänzung | deren Datum | ergänzt |
| Wert korrigiert | ja | Quelle der Korrektur | deren Datum | korrigiert |
| Nicht verifizierbar | ja | OSM | Abrufdatum | unklar |

**wheelchair (nur der Eingang selbst, nicht der Weg dorthin)**
- `yes`: stufenloser Zugang an der Tür
- `limited`: kleine Stufe/Schwelle, steile Rampe – oder Tür auf Terrasse/Plattform, die von außen nur über Treppe erreichbar ist
- `no`: nur über Stufen
- NULL: unbekannt

### Bereinigung und Verknüpfung der Eingänge
- Eingänge außerhalb des Untersuchungsgebiets entfernt (28 Objekte, alle ungeprüft: Wohnhäuser, private Zugänge). Ursache: OSM-Abfrage über das umschließende Rechteck statt über das Polygon. Verbleibend: 174 Eingänge.
- Verknüpfung Eingang ↔ Gebäude über „Join attributes by nearest“: Jeder Eingang erhält die ALKIS-ID (`geb_oid`), `funktion` und `nutzungsgruppe` des nächstgelegenen Gebäudes sowie den Abstand (`abstand_geb_m`).
- Plausibilitätsregel: Abstand ≤ 3 m = plausibel; > 3 m = prüfen und in `bemerkung` erläutern.
Bei Eingängen auf gemeinsamen Wänden lieferte der Join zwei Treffer (2 Fälle); manuell dem fachlich zutreffenden Gebäude zugeordnet.



## ERGEBNISSE / QUALITÄT

### Prüfung der Eingänge
| pruefergebnis | Anzahl |
|---|---|
| bestätigt | 5 |
| ergänzt | 19 |
| korrigiert | 1 |
| unklar | 10 |
| nicht geprüft | 139 |

Von 35 geprüften Haupt- und Notfalleingängen waren 25 verifizierbar. Die OSM-Daten erwiesen sich als thematisch sehr genau (96 % korrekt), aber deutlich unvollständig: Bei 76 % fehlten Angaben, vor allem zur Barrierefreiheit (`wheelchair`), die ergänzt wurden. 29 % ließen sich mangels aktueller Straßenbilder nicht verifizieren.

### Bekannte Lücken
- Keine aktuellen Straßenbilder (ab 2022) im Inneren des Campus Morgenstelle.
- 61 % der OSM-Eingänge ohne Typangabe (`entrance=yes`).
- Zeitliche Inkonsistenz: Neubauten fehlen teilweise in ALKIS/DOP20, sind in OSM aber bereits erfasst.
- Unterirdische Anlagen (z. B. Tiefgaragen) haben in ALKIS keinen Gebäudeumring.

### Lagekonsistenz Eingang – Gebäude
| Abstand zum nächsten ALKIS-Gebäude | Anzahl |
|---|---|
| ≤ 3 m | 169 (97 %) |
| 3–10 m | 2 |
| > 10 m | 3 |

Erläuterung der Fälle > 10 m:
- 2 Eingänge an einem Neubau: Gebäude in ALKIS und DOP20 noch nicht erfasst (Baustelle zum Aufnahmezeitpunkt), in OSM bereits mit Eingängen kartiert.
- 1 Eingang einer privaten Tiefgarage (Ebene -1): unterirdisch, daher ohne ALKIS-Gebäudeumring.

Die Koordinaten sind konsistent (97 % ≤ 3 m); die Abweichungen sind zeitlich bzw. inhaltlich bedingt, nicht durch das Koordinatensystem.

### Bushaltestellen
Alle 8 Haltestellen per Ortskenntnis (03/2026) geprüft: Lage und Attribute vollständig bestätigt (100 %).