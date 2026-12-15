# VIDAA Channel Editor – starten

1. ZIP vollständig in einen normalen, beschreibbaren Ordner entpacken (nicht im ZIP öffnen).
2. Windows: `Start-Windows.bat` doppelklicken. Linux: `Start-Linux.sh` ausführen (im Dateimanager ggf. Eigenschaften → Ausführen erlauben; alternativ `sh Start-Linux.sh`). macOS: `Start-macOS.command` öffnen (ggf. im Finder per Rechtsklick → Öffnen oder `sh Start-macOS.command`).
3. Der Browser öffnet sich automatisch. Falls nicht, die angezeigte lokale Adresse in den Browser kopieren.
4. Senderliste öffnen, sortieren, als neue DB herunterladen. Mit **Beenden** im Browser die Anwendung stoppen. Original sichern und erst dann am TV importieren.

## Was wird beim Start gemacht?

Ein ggf. mitgeliefertes portables Programm wird bevorzugt. Ansonsten wird vorhandenes Python 3.10+ mit SQLite verwendet. Falls keines vorhanden ist, lädt der Starter eine festgelegte Version des Werkzeugs uv und eine private Python-3.12-Laufzeit über HTTPS herunter. Die uv-Datei wird gegen die veröffentlichte SHA-256-Prüfsumme geprüft. Alles bleibt im versteckten Ordner `.runtime` neben der App; kein sudo, kein Administrator, kein globaler PATH, keine Windows-Registrierung der Python-Installation. Der erste Download benötigt Internet und zusätzlichen Speicherplatz. Weitere Starts sind offline möglich. Senderdaten werden nie an den Download-Anbieter gesendet.

Ohne Internet beim ersten Start: Ein portables Release verwenden, sobald verfügbar, oder den bereits vorbereiteten vollständigen Ordner derselben Plattform kopieren. Bei Fehlern: ZIP erneut vollständig entpacken, prüfen, ob der Ordner beschreibbar ist und ob GitHub erreichbar ist. Keine Sicherheitsfunktionen abschalten. Für Entwickler gibt es `VIDAA_OFFLINE=1` (kein Bootstrap-Download), `VIDAA_FORCE_PORTABLE=1` (System-Python überspringen) und `--no-browser`.

Die portablen Release-Pakete werden durch einen vorbereiteten GitHub-Workflow gebaut; sie sind in diesem Quellcode-ZIP noch nicht enthalten. Zum Entfernen genügt es, den entpackten Ordner zu löschen (eigene Exportdateien vorher sichern). Mehr: [Anleitung](docs/guide-de.md).

**Deine Sicherungen:** Beim Öffnen wird das Original automatisch im Ordner `backups/` gespeichert. Auch erzeugte TV-Dateien werden dort gespeichert. Unter Sicherungen im Browser kannst du frühere Dateien wieder öffnen oder herunterladen. Kopiere diesen Ordner vor einem Versionswechsel oder vor dem Löschen der Anwendung an einen sicheren Ort.
