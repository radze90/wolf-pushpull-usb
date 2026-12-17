# FWL-PushPull RLS-K · Kommandozeile

[Startseite](../README.md) · [Parameter in HA](home-assistant.md) · [USB-Katalog](../PARAMETER.md)

## Einrichtung

Im Projektordner mit Python ab 3.9 ausführen. Linux nutzt hidraw. Auf
macOS installiert das Paket zusätzlich HIDAPI. Für Gerätebefehle muss der
Rechner die RLS-K exklusiv über USB erreichen. Wenn die RLS-K an eine
HAOS-VM durchgereicht ist, funktionieren auf dem Host nur Dateivergleiche.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
wolf-pushpull-usb --help
```

Die Beispiele verwenden den direkten Aufruf aus dem Projektordner.
Nach der Installation lässt sich `python wolf_usb.py` durch
`wolf-pushpull-usb` ersetzen.

```bash
python wolf_usb.py list
python wolf_usb.py discover
python wolf_usb.py status 24a8:0000
```

## Bedienung

### Lesen

Alle Beispiele in diesem Abschnitt lassen die Einstellungen unverändert.

```bash
python wolf_usb.py check 24a8:0000
python wolf_usb.py fans
python wolf_usb.py twinunit
python wolf_usb.py monitor --interval 5
```

`check` prüft die Voraussetzungen für einen Stufenwechsel. `monitor` wartet
nach jeder Messrunde fünf Sekunden. Eine Runde dauert zusätzlich so lange wie
die USB-Abfragen. Mit **Strg+C** beenden, bevor ein weiterer Befehl startet.

| Befehl | Inhalt |
|---|---|
| `bus` | Interner Bus, aktuelle Adresse und Fehlerzähler |
| `catalog` | IDs, Gruppen, Typen und Zugriffscodes aus der Firmware, Namen aus dem lokalen Profil |
| `discover` | Gerätekonfiguration und verfügbare Rückmeldungen |
| `errors` | Anlagenfehler, TwinUnit-Fehler und Warnungen |
| `fans` | Soll- und Iststufe, Luftrichtung und PWM-Tastgrade |
| `filter` | Wartungsintervall, Resttage und Ablaufmeldung |
| `hours` | Betriebsstunden nach Stufen und gesamt |
| `info` | Identifikation, Softwarestand und Anlagenaufbau |
| `sensors` | Sensorbelegung, Rohwerte und ausgewertete Messwerte |
| `timers` | Zeitvorgaben und laufende Zeitgeber |
| `twinunit` | PP30-Betriebsmodus, Lüfter, Feuchte und Temperatur |
| `types` | Abweichungen zwischen Gerät und lokalem Typenprofil |

Außer `types` unterstützen alle Befehle in dieser Tabelle `--json`.
Die vollständige Syntax zeigt `python wolf_usb.py BEFEHL --help`.

### Gemeinsame Stufe ändern

**Jeder dieser Befehle kann die Anlage unmittelbar umschalten.** Die Beispiele
einzeln nach Bedarf verwenden. Für die Funktionsprüfung reicht der Lesemodus.

| Befehl | Wirkung |
|---|---|
| `python wolf_usb.py set 24a8:0000 3` | Stufe 3 vorgeben. Die Eingabe erlaubt 1 bis 5. |
| `python wolf_usb.py off 24a8:0000` | Aktuelle Stufe lokal merken und Stufe 0 anfordern. |
| `python wolf_usb.py on 24a8:0000` | Bei ausgeschalteter Anlage die gemerkte Stufe anfordern. |

Die letzte Stufe liegt in `.wolf-24a8-0000-stufe` beim direkten Aufruf
neben dem Skript und bei einer regulären Paketinstallation im
Benutzerverzeichnis. Ohne gültigen Eintrag verlangt `on` eine explizite Vorgabe per `set`. Bei einem Gerätewechsel oder einem Wechsel der Installationsart die Stufe
explizit wählen.

Das Programm prüft Betriebsart 200, Automatik 204 für diese Betriebsart,
Stoßlüftung 208, Nachtruhe 209 sowie Soll- und Iststufe 206/207. Es bricht
bei Sonderbetrieb, unbekannter Betriebsart oder abweichenden Stufen ab.
Ein neues Ziel wird einmal an 206 gesendet. Anschließend müssen 207 und
206 das Ziel bestätigen. Bei unklarer Rückmeldung den Zustand am Bedienfeld
und an den Lüftern prüfen. Der Befehl wiederholt den Schreibvorgang nicht.

### Modbus deaktivieren

`python wolf_usb.py modbus off` zeigt die geplante Änderung von 600.
Erst `--apply` sichert den Zustand und deaktiviert die externe
Modbus-Kommunikation. Vorher prüfen, ob eine externe Steuerung sie benötigt.

## Sicherungen

### Konfiguration sichern und vergleichen

```bash
mkdir -p backups
python wolf_usb.py config
python wolf_usb.py backup backups/stand.json
python wolf_usb.py diff backups/stand.json
python wolf_usb.py backup backups/spaeter.json
python wolf_usb.py diff backups/stand.json backups/spaeter.json
```

`diff` mit einer Datei liest die Anlage. Mit zwei Dateien vergleicht es
offline von links nach rechts. Bei einem Stufenwechsel kann auch die
manuelle Vorgabe 206 abweichen. Unterschiede allein sind kein Lesefehler.

Config v3 umfasst 30 IBS-Einstellungen, 360 Kennlinienwerte und 78 erweiterte
Werte einschließlich Funk-IDs. Insgesamt sind es 468 Werte. Ältere Formate werden abgewiesen. Das Abbild ist keine vollständige Kopie des Gerätespeichers.

Ohne Dateinamen erzeugt `backup` eine Datei mit Zeitstempel. Ein vorhandenes
Ziel wird nur mit `--replace` nach Prüfung der neuen Datei ersetzt.
Fehlende Werte erzeugen eine separate Teilsicherung. Die SHA-256-Prüfsumme
erkennt Veränderungen, bestätigt aber nicht die Herkunft der Datei.

### Wiederherstellung planen

```bash
python wolf_usb.py restore backups/stand.json
```

Die Vorschau zeigt **Anlage → Ziel**. Erst `--apply` erlaubt Änderungen.
Das Programm prüft Seriennummer und Version vor dem Schreiben und sichert
den aktuellen Stand. Nur freigegebene IBS-Werte können übertragen werden.
Kennlinien, erweiterte Werte, die Funktion des 230-V-Eingangs (400) und
das Aktivieren von Modbus bleiben gesperrt. `--skip-protected` lässt sie aus.

Nur eigene, geprüfte Sicherungen verwenden. Bei einem
Abbruch können bereits bestätigte Änderungen bestehen bleiben. Dann erneut
mit `diff` vergleichen. Es gibt keine automatische Rückabwicklung.

### Laufenden Betrieb vergleichen

```bash
python wolf_usb.py snapshot > vorher.json
# Nach einer Zustandsänderung oder zu einem späteren Zeitpunkt
python wolf_usb.py snapshot > nachher.json
python wolf_usb.py snapshot-diff vorher.json nachher.json
```

Ein Snapshot enthält neun Diagnosegruppen. Die Abfragen erfolgen nacheinander.
Doppelte Parameter liest das Programm pro Snapshot einmal und vergleicht sie
einmal. Der Vergleich funktioniert offline und verwendet die Rohdaten auch
für ältere Zeitdarstellungen. Snapshots lassen sich nicht zurückschreiben.

Für spezielle Fehlersuche liest `python wolf_usb.py dump > dump.json` die
festen Plätze außerhalb der Katalogtabellen. Parameter 66 lieferte bisher
für alle vier Plätze eine leere Antwort. Solche Lücken erscheinen in
`failed`. Für Sicherung und Betrieb ist kein Dump erforderlich.
JSON-Dateien können Seriennummern und Gerätekennungen enthalten.

## Fehlersuche

| Beobachtung | Nächster Schritt |
|---|---|
| `lsusb -d 24a8:0000` erkennt PP2x, aber kein hidraw-Gerät | Mit `lsusb -t` die Treiberbindung und in Proxmox die USB-Zuordnungen prüfen. Eine VM kann auch über den physischen Port auf das Gerät zugreifen. |
| PP2x belegt | Monitor und andere Programme mit USB-Zugriff beenden. |
| USB-Zeitüberschreitung | Kernelmeldungen prüfen. USB-Pfad und Treiberbindung kontrollieren. |
| Katalogabweichung | Mit `types` und `catalog` die Firmwaredaten prüfen. Schreibschutz beibehalten. |
| Stufe wird abgelehnt | `check`, `fans` und `errors` lesen. Sonderbetrieb oder laufenden Wechsel abwarten. |
| Sensor zeigt 0 oder unplausible Werte | Belegung mit `discover`, `sensors` und `twinunit` prüfen. |

Der Rückgabecode 0 bedeutet regulären Abschluss, 1 einen abgefangenen
Fehler, 2 eine unvollständige Auswertung oder ungültige Argumente und
130 einen Abbruch per Strg+C. Bei JSON-Umleitung auch den Rückgabecode prüfen.
