# Deine Senderliste ändern – Schritt für Schritt

## 1. USB-Stick bereitlegen

Ein USB-Stick ist ein kleiner tragbarer Speicher für Dateien. Nimm einen leeren Stick oder sichere zuerst alles, was darauf gespeichert ist.

**Was ist FAT32?** FAT32 ist eine Art, wie Dateien auf einem USB-Stick gespeichert werden. Viele Fernseher können FAT32 lesen. Wenn dein Stick nicht erkannt wird, schau in die Anleitung des Fernsehers. Das Formatieren löscht alle Dateien auf dem Stick. Sichere sie zuerst.

## 2. Die Senderliste vom Fernseher holen

1. Suche am Fernseher seitlich oder hinten einen Anschluss mit der Aufschrift USB. Stecke den Stick vorsichtig hinein.
2. Drücke auf der Fernbedienung Einstellungen oder Menü.
3. Suche nach Sender, Empfang oder Kanäle. Wähle „Senderliste exportieren“ oder „Auf USB kopieren“. Die Menünamen unterscheiden sich je nach Modell.
4. Warte, bis der Fernseher die Übertragung bestätigt. Ziehe den Stick erst danach ab.
5. Stecke ihn in einen USB-Anschluss deines Computers.

## 3. Liste öffnen und sortieren

Starte den Editor wie in [START-HIER](../START-HIER.md) erklärt. Klicke auf **Datei auswählen**. Öffne die Datei `servicelist.db` auf dem Stick, eventuell in einem Unterordner. Der Editor legt automatisch eine Notfall-Sicherung an, wenn die Datei unterstützt wird. Die Datei auf deinem Stick bleibt unverändert.

Klicke auf einen Sender. **Nach oben** und **Nach unten** verschieben ihn um eine Zeile. Gib eine Position ein, um ihn weiter zu verschieben. **Rückgängig** nimmt den letzten Schritt zurück. **Sendernummern ohne Lücken ab 1** nummeriert die ganze ausgewählte Liste neu.

## 4. Prüfen und speichern

Klicke auf **Liste speichern**. Die Vorschau zeigt für jeden betroffenen Sender die alte und die neue Nummer. Auch indirekt verschobene Sender stehen in der Tabelle. Klicke auf **TV-Datei herunterladen**. Eine zweite Kopie bleibt im Sicherungsordner.

## 5. Die neue Liste auf den Fernseher bringen

1. Öffne den Ordner Downloads oder den gewählten Speicherort.
2. Sichere den gesamten ursprünglichen USB-Export separat.
3. Kopiere die neue `servicelist.db` an die Stelle der ursprünglichen Datei auf dem Stick. Achte auf den exakten Dateinamen (kein „(1)“).
4. Wirf den Stick am Computer sicher aus und stecke ihn in den Fernseher.
5. Wähle in den Sendereinstellungen „Senderliste importieren“ oder „Von USB laden“. Warte auf die Bestätigung.
6. Teste einige Sender. Starte den Fernseher neu und prüfe die Reihenfolge.

Wenn etwas nicht funktioniert, lade unter **Sicherungen** die Originaldatei herunter und importiere sie zurück. Bei Geräten mit weiteren Exportdateien müssen diese ebenfalls erhalten bleiben. Ein erfolgreicher Import ist nicht für alle Modelle bestätigt.

## 6. Deine Reihenfolge für später behalten

CSV ist eine kleine Tabelle. **Reihenfolge sichern (CSV)** speichert deine Sortierung, nicht die vollständigen Empfangsdaten. Wenn dein Fernseher die Liste verändert, exportiere eine neue Senderliste, öffne sie im Editor und wähle **Reihenfolge laden (CSV)**. Prüfe die Treffer und wende sie an. Die neuen Empfangsdaten bleiben erhalten.

## 7. Notfall-Sicherungen

Unter **Sicherungen** siehst du gespeicherte Dateien und bearbeitete Exporte. Du kannst jede Version herunterladen oder wieder öffnen. Identische Dateien werden anhand ihres SHA-256-Fingerabdrucks erkannt. Die Sicherungen bleiben nach dem Beenden im Ordner `backups/` der Anwendung. Kopiere den Ordner zusätzlich an einen sicheren Ort. Wenn du das Programmverzeichnis löschst, löschst du auch seine Sicherungen. Nicht öffentlich teilen.

Nur die Originale und erzeugten Exporte werden dauerhaft gesichert, nicht jeder einzelne ungespeicherte Verschiebeschritt. Während der Sitzung ist Rückgängig möglich.
