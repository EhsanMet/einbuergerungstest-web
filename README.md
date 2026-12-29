# Einbürgerungstest – Sachsen-Anhalt

Übungs-Website für den BAMF-Fragenkatalog (300 allgemeine Fragen + 10 Fragen Sachsen-Anhalt).

Funktionen: Üben mit sofortiger Rückmeldung, Fragen markieren (★), Filter (markiert / falsch / unbeantwortet), Suche nach Stichwort oder Nummer. Fortschritt wird im Browser (localStorage) gespeichert.

## Lokal starten
```
python -m http.server 8080
```
Dann http://localhost:8080 öffnen.

## GitHub Pages
Repository anlegen, alle Dateien (ohne `scripts/`, optional) pushen und unter *Settings → Pages* den Branch `main` / Root aktivieren.

## Daten neu erzeugen
```
python scripts/fetch_bamf.py     # lädt Fragen + Bilder vom BAMF
powershell -File scripts/ocr.ps1 -Dir assets/images -Out data/ocr.json
python scripts/build_data.py     # erzeugt data/questions.json
```
Die Fragetexte liegen beim BAMF nur als Bild vor; der OCR-Text dient nur der Suche.
