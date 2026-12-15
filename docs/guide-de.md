# Anleitung: Senderliste sichern, sortieren und zurückspielen

## 1. Am Fernseher exportieren

Stecke einen unterstützten USB-Stick ein (oft FAT32, aber abhängig vom Gerät). Suche unter Einstellungen → Sender/Empfang nach einem Menü wie „Senderliste exportieren“, „Senderliste übertragen“ oder „Auf USB kopieren“. Die Bezeichnungen sind Beispiele, keine verifizierte Anleitung für jedes Modell. Notiere Modell und Firmware aus den Geräteeinstellungen. Wenn kein Exportmenü vorhanden ist, prüfe das Handbuch; verwende keine undokumentierten Service-Menüs.

## 2. Original sichern

Am Computer den USB-Stick im Dateimanager öffnen und nach `servicelist.db` suchen. Kopiere den vollständigen Exportordner in eine Sicherung. Behalte den Originalexport unverändert. Manche Fernseher verwenden andere Dateinamen, Container oder Formate; diese sind nicht automatisch kompatibel.

## 3. Editor starten und Datei öffnen

Im Projektordner `python3 app.py` starten (Windows: `py app.py`). Im Browser „Start & Import“ öffnen, Datei hineinziehen oder über den normalen Dateidialog auswählen. Alternativ im Dateimanager den gewünschten Ordner öffnen und die Datei ins Browserfenster ziehen. Die App sendet keine Daten ins Internet.

## 4. Sender bearbeiten

Wähle eine Senderliste (TV oder Radio), dann eine Zeile. „Nach oben“ / „Nach unten“ verschiebt die Zeile um eine Position in der **gesamten** Liste. Mit „An Position verschieben“ gibst du die Zielposition ein; Drag-and-drop verschiebt den Sender zur Zielzeile. Suche und Empfangsfilter wirken nur auf die Anzeige. Die Spalte TV-Nummer zeigt alt → neu. Standardmäßig bleiben vorhandene Nummernplätze erhalten; „Fortlaufend ab 1 nummerieren“ entfernt Lücken in der gewählten Liste. Änderungen werden zunächst nur im Arbeitsspeicher vorgenommen. Rückgängig macht den letzten Schritt rückgängig; Zurücksetzen stellt die ursprüngliche Liste wieder her. TV und Radio können in einer Sitzung bearbeitet werden.

## 5. CSV sichern und später wiederherstellen

„CSV-Profil sichern“ speichert die Reihenfolge der aktiven Liste. Nach einem neuen Sendersuchlauf exportiere die frische Datenbank vom Fernseher, öffne sie und wähle „CSV importieren“. Prüfe die vorgeschlagenen Treffer, wähle bei mehreren Kandidaten die passende Variante anhand der bisherigen Nummer, DVB-Kennung und HD-/Empfangsmerkmale. Fehlende Einträge bleiben unberücksichtigt. Erst mit „Reihenfolge anwenden“ werden die Treffer nach vorne gesetzt, übrige Sender behalten ihre relative Reihenfolge und die Liste wird ab 1 nummeriert. CSV ist kein Ersatz für die DB.

## 6. Neue Datenbank exportieren und testen

„Prüfen & exportieren“ → „Datenbank herunterladen“. Das Ergebnis heißt `servicelist.db` (der Browser kann bei Namenskonflikten einen Zusatz vergeben). Kopiere es auf den USB-Stick in den ursprünglichen Exportordner, mit dem ursprünglichen Dateinamen. Importiere über das normale Menü des Fernsehers. Prüfe mehrere Sender, Radio sowie die Reihenfolge nach einem Neustart. Ein erneuter Export hilft zu kontrollieren, ob die Änderungen erhalten blieben. Wenn etwas nicht stimmt: die Originaldatei zurückspielen. Ein SQL-Dump ist nur für Sicherung oder Analyse gedacht und kann private technische Daten enthalten.

## 7. Kompatibilität melden

Unter „Kompatibilität“ Modell, Hersteller und Firmware eintragen und einen Bericht herunterladen. Wenn das Format nicht unterstützt wird, nutze das separate Skript aus CONTRIBUTING.md. Poste nur den geprüften Bericht und das Testergebnis im GitHub-Issue, niemals die komplette DB. Die genaue Gerätekompatibilität ist noch Gegenstand der Tests.
