# WOLF FWL-PushPull über USB

Lüftungsstufen, Einschlafmodus und Stoßlüftung der WOLF FWL-PushPull direkt über USB in Home Assistant steuern.

**Version 0.6.1 für Home Assistant.** Die RLS-K regelt die Anlage. HA zeigt den Betriebszustand, die gemeinsame Stufe, Wartung und Störungen sowie die erkannten Geräteplätze an. Unterstützt wird das kabelgebundene System mit RLS-K, PP30, PP45 und Erweiterungen. Geprüft wird auf PP2x `24a8:0000`, Seriennummer, Modell, Versionsfelder 2/11 und das Profil mit 282 IDs.

**Bei Neueinrichtung nur Lesen.** Bestehende Stufenfreigaben bleiben erhalten. Beide Zeitfunktionen sind zunächst gesperrt. Vor der Bedienfreigabe vorhandene Lüfterautomationen prüfen und [Stufen sowie Aus/Ein getrennt abnehmen](docs/anlage-testen.md#3-stufen-und-dauerhaftes-ausein).

## Auf Proxmox und in Home Assistant testen

1. [USB-Zuordnung in der Proxmox-Shell prüfen](docs/anlage-testen.md). Die RLS-K bleibt an der HA-VM.
2. [Testversion installieren oder 0.3.1 aktualisieren](docs/testversion.md).
3. In HA unter **Entwicklerwerkzeuge → Aktionen** `wolf_pushpull.check` aufrufen. Die Antwort liefert Zustand, Geräteübersicht, Sperren und Messverlauf. Mit dem optionalen Feld „Beobachtung“ lassen sich Ereignisse am Wandbedienteil markieren.

Alle Anlagenprüfungen laufen in HA. Der Proxmox-Host benötigt weder zusätzliche Pakete noch direkten USB-Zugriff auf die RLS-K.

## Was bereits funktioniert

- Eine gemeinsame Stufenwahl mit fünf Stufen. HA und CLI prüfen dieselben Sperren und lesen Soll und Ist nach höchstens einem Schreibversuch zurück.
- Die Anlagenübersicht trennt Konfiguration, Rückmeldung und offene Zuordnungen. PP30 bekommen eigene Geräte. Die beiden PWM-Kanäle beschreiben die PP45-Ansteuerung. Motorlauf und angeschlossene Räume bleiben offen.
- Ein Prüfverlauf erfasst beide Timer, Anforderungen, Eingänge, Sperren, PP30, PWM und Erweiterungen zeitlich zusammenhängend. Die Wiedergabe funktioniert offline.

**Einschlafmodus und Stoßlüftung** lassen sich einzeln freigeben. Getrennte Tasten starten und beenden die jeweilige Funktion. Die Dauer wird separat in der RLS-K gespeichert. Daueränderung, Start und Abbruch beider Funktionen wurden an einer RLS-K mit Profil 2/11 geprüft. Der natürliche Ablauf der Stoßlüftung ist noch offen. [Kurzer HA-Test und Zeitmessung](docs/anlage-testen.md#usb-test)

## Entwicklung

[Konzept](docs/konzept/README.md) · [Prüfkriterien](docs/konzept/pruefplan.md) · [Historische Version 0.3.1](docs/bestand/README.md) · [USB-Katalog](docs/bestand/PARAMETER.md)

`wolf_pushpull/` enthält den USB-Kern, die Auswertung und die CLI. `custom_components/wolf_pushpull/` ist die eigenständige HA-Integration. Gemeinsame Module nur in der Quelle bearbeiten. `python3 tools/sync_api.py` aktualisiert die Kopie in `api/`, `python3 tools/sync_api.py --check` vergleicht sie. `python3 -m unittest discover -s tests -v` zeigt jeden Test einzeln. Private Aufnahmen, Seriennummern, Sicherungen und Herstellerunterlagen bleiben außerhalb des Repositorys.

Für lokale Entwicklung ohne Anlage prüft `python3 tools/check.py --package` die simulierten Schnittstellen und erzeugt die ZIP unter `dist/`. [Separate CLI-Prüfungen](docs/cli-pruefung.md) setzen für Live-Daten exklusiven Gerätezugriff voraus.
