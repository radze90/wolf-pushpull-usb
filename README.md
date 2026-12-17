# wolf-pushpull-usb

Inoffizielles Python-Werkzeug für die **WOLF FWL-PushPull RLS-K**.

`wolf_usb.py` liest die Raumluftsteuerung FWL-PushPull RLS-K aus, stellt die
gemeinsame Lüftungsstufe ein und vergleicht Konfigurationen. Die bisherige
Installation läuft auf dem Proxmox-Host über USB HID. Der Adapter RS485 TO ETH
wird dafür nicht benötigt. Home Assistant und MQTT sind noch nicht angebunden.

[Bedienung](#bedienung) · [Lüfter und Sensoren](#lüfter-und-sensoren) ·
[Sicherungen](#sicherungen) · [Fehlersuche](#fehlersuche) ·
[Parameterverzeichnis](PARAMETER.md)

## Schnellstart

Für den eingerichteten Proxmox-Host genügen diese lesenden Befehle.

```bash
cd /opt/wolf-usb
source venv/bin/activate
python wolf_usb.py --help
python wolf_usb.py list
python wolf_usb.py discover
python wolf_usb.py status 24a8:0000
```

## Installation und Aktualisierung

Für den direkten Aufruf gehören `wolf_usb.py` und der gesamte Paketordner
`wolf_pushpull/` nebeneinander. Auf Proxmox vor einer Aktualisierung den
Monitor beenden. Im lokalen Projektverzeichnis beide Teile übertragen.
Der zweite Befehl aktualisiert den Einstiegspunkt erst nach dem Paket.

```bash
scp -r wolf_pushpull root@pve:/opt/wolf-usb/ &&
scp wolf_usb.py root@pve:/opt/wolf-usb/
```

Bei einer neuen Installation auf Linux mit Python ab 3.9 im Projektordner mit
`python3 -m venv venv` die Umgebung anlegen. Unter Linux verwendet das
Programm die Standardbibliothek und braucht Zugriff auf das passende
`/dev/hidraw*`. Die bisherige Installation nutzt Python 3.13.
Auf dem Mac braucht die Kommunikation zusätzlich `python3 -m pip install hidapi`
in der aktivierten Umgebung. Nur ein Rechner kann den USB-Anschluss nutzen.

Alternativ lässt sich das Projekt in einer eigenen virtuellen Umgebung
installieren. Im Verzeichnis mit `pyproject.toml` ausführen.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
wolf-pushpull-usb --help
wolf-pushpull-usb list
```

Bei dieser Variante ersetzt `wolf-pushpull-usb` in allen Beispielen
`python wolf_usb.py`. Nach Änderungen erneut `python -m pip install .`
ausführen. Bei der bestehenden Proxmox-Installation reicht der direkte Aufruf.

Die Dokumentation und das Parameterverzeichnis werden zur Laufzeit nicht
benötigt. Befehle ohne Pfad beziehen sich auf das aktuelle Arbeitsverzeichnis.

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
Benutzerverzeichnis. Ohne
gültigen Eintrag verlangt `on` eine explizite Vorgabe per `set`. Bei einem Gerätewechsel oder einem Wechsel der Installationsart die Stufe
explizit wählen.

Das Programm prüft Betriebsart 200, Automatik 204 für diese Betriebsart,
Stoßlüftung 208, Nachtruhe 209 sowie Soll- und Iststufe 206/207. Es bricht
bei Sonderbetrieb, unbekannter Betriebsart oder abweichenden Stufen ab.
Ein neues Ziel wird einmal an 206 gesendet. Anschließend müssen 207 und
206 das Ziel bestätigen. Bei unklarer Rückmeldung den Zustand am Bedienfeld
und an den Lüftern prüfen. Der Befehl wiederholt den Schreibvorgang nicht.

## Lüfter und Sensoren

### Aufbau der bisher geprüften Anlage

Die RLS-K meldet eine Erweiterung (LT oder RLS), eine konfigurierte
TwinUnit und drei PP45-Paare. Vor Ort wurden fünf PP45 und zwei PP30
genannt, davon ein PP30 angeschlossen. Parameter 140 zeigt eine Einstellung.
Er zählt keine physischen Lüfter. Die Abweichung zwischen fünf und sechs
PP45 ist offen. Die Zuordnung des aktiven PP30 zu Bad oder HWR ist ebenfalls
offen. Aus der USB-Ausgabe allein keine Umkonfiguration ableiten.

Die Steuerung arbeitet über USB bei deaktiviertem externem Modbus (600 = 0).
Danach lieferte der PP30 wieder plausible Messwerte und wurde hörbar leiser.
`modbus off` zeigt die geplante Änderung. Erst `modbus off --apply` schreibt
sie nach einer Sicherung. Bei bereits deaktiviertem Modbus entfällt der Schritt.

### PushPull-45 und PushPull-30

Die PP45 wechseln die Luftrichtung. 202 zeigt den Richtungscode des ersten
PWM-Kanals. 254 und 255 liefern Soll- und Isttastgrade für zwei Kanäle.
Bei Stufe 1 wurden 61/32 und nach dem Wechsel 32/61 Prozent beobachtet.
Der Tastgrad beschreibt das elektrische Steuersignal. Daraus lässt sich
keine Drehzahl oder Luftmenge direkt ablesen.

Die TwinUnit enthält zwei Lüfter. 104 = 1 steht für Systembetrieb.
137 meldet die Stufe des PP30, 127 und 128 melden dessen Tastgrade.
Die Kennlinien der geprüften Installation ergeben auf Stufe 1 folgende Werte.

| Lüfter | Zuluft | Abluft |
|---|---|---|
| 1 | 109:0 mit 66 % | 110:0 mit 33 % |
| 2 | 111:0 mit 32 % | 112:0 mit 66 % |

Beide beobachteten Kombinationen 66/66 und 33/32 passen zu diesen Kennlinien.
Der PP30 kann zeitversetzt zur RLS-K melden. Einzelne Abweichungen mit
`monitor` über mehrere Messrunden beobachten. Die CLI schaltet die gemeinsame
Stufe. Eine separate Raumsteuerung ist bisher nicht verifiziert.

### Messwerte richtig lesen

| IDs | Bedeutung und Grenzen |
|---|---|
| 100, 103, 117 | Konfigurierte Wechselintervalle, im bisherigen Abbild jeweils 60 Sekunden |
| 107, 108 | Feuchte und Temperatur des PP30 als Rohmesswerte |
| 129:0, 129:1 | Unterer und oberer Feuchtegrenzwert des PP30, hier 40 und 85 % |
| 134 | Korrigierter Feuchtewert |
| 135, 136 | Ausgewertete PP30-Feuchte und Temperatur. Die Genauigkeit wurde noch nicht unabhängig geprüft. |
| 250 | Restzeit bis zum Richtungswechsel. 11 670 entspricht 11,670 Sekunden. Nur für diese ID ist der Faktor 1/1000 durch die Messreihe bestätigt. |
| 257, 258, 350 | Filterresttage, Ablaufmeldung und Intervall. Bei 0 Tagen und 258 = 1 die Wartung prüfen. |
| 281, 282 | Interne Sensorwerte der RLS-K. Bei deaktiviertem Sensor 904 nicht als Raumwerte verwenden. |
| 300 | Aktuelles Fehlerflag. Details mit `errors` lesen. |
| 800, 801 | Busfehler und fehlende Antworten. Einen Anstieg zwischen Snapshots prüfen. |
| 811, 812 | Momentan abgefragte Adresse und ID. Wechsel gehören zur Busabfrage. |
| 952, 953 | NTC-Temperatur und Warnung. Keine bestätigte Raumtemperatur. |

## Sicherungen

### Konfiguration sichern und vergleichen

```bash
mkdir -p backups
python wolf_usb.py config
python wolf_usb.py backup backups/stand.json
python wolf_usb.py diff backups/stand.json
python wolf_usb.py diff backups/original.json backups/stand.json
```

`diff` mit einer Datei liest die Anlage. Mit zwei Dateien vergleicht es
offline von links nach rechts. Bei einem Stufenwechsel kann auch die
manuelle Vorgabe 206 abweichen. Unterschiede allein sind kein Lesefehler.

Config v3 umfasst 30 IBS-Einstellungen, 360 Kennlinienwerte und 78 erweiterte
Werte einschließlich Funk-IDs. Im bisherigen Test wurden alle 468 gelesen
und unmittelbar danach unverändert zurückgelesen. Ältere Formate werden
abgewiesen. Das Abbild ist keine vollständige Kopie des Gerätespeichers.

Ohne Dateinamen erzeugt `backup` eine Datei mit Zeitstempel. Ein vorhandenes
Ziel wird nur mit `--replace` nach Prüfung der neuen Datei ersetzt.
Fehlende Werte erzeugen eine separate Teilsicherung. Die SHA-256-Prüfsumme
erkennt Veränderungen, bestätigt aber nicht die Herkunft der Datei.

### Wiederherstellung planen

```bash
python wolf_usb.py restore backups/original.json
```

Die Vorschau zeigt **Anlage → Ziel**. Erst `--apply` erlaubt Änderungen.
Das Programm prüft Seriennummer und Version vor dem Schreiben und sichert
den aktuellen Stand. Nur freigegebene IBS-Werte können übertragen werden.
Kennlinien, erweiterte Werte, die Funktion des 230-V-Eingangs (400) und
das Aktivieren von Modbus bleiben gesperrt. `--skip-protected` lässt sie aus.

Eine Wiederherstellung mit tatsächlichen Änderungen wurde an dieser Anlage
noch nicht bestätigt. Nur eigene, geprüfte Sicherungen verwenden. Bei einem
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
| USB-Zeitüberschreitung | Kernelmeldungen prüfen. Beim bisherigen Ausfall half das erneute Verbinden des USB-Kabels. |
| Katalogabweichung | Mit `types` und `catalog` die Firmwaredaten prüfen. Schreibschutz beibehalten. |
| Stufe wird abgelehnt | `check`, `fans` und `errors` lesen. Sonderbetrieb oder laufenden Wechsel abwarten. |
| Sensor zeigt 0 oder unplausible Werte | Belegung mit `discover`, `sensors` und `twinunit` prüfen. |

Der Rückgabecode 0 bedeutet regulären Abschluss, 1 einen abgefangenen
Fehler, 2 eine unvollständige Auswertung oder ungültige Argumente und
130 einen Abbruch per Strg+C. Bei JSON-Umleitung auch den Rückgabecode prüfen.

## Projektstruktur

`wolf_usb.py` startet die CLI. Die Module liegen in [wolf_pushpull/](wolf_pushpull/).

| Modul | Aufgabe |
|---|---|
| [backup.py](wolf_pushpull/backup.py) | Config v3, Prüfsummen, Vergleich und Wiederherstellung |
| [catalog.py](wolf_pushpull/catalog.py) | Gerätekatalog, Typprüfung und Diagnoseexport |
| [cli.py](wolf_pushpull/cli.py) | Argumente, Befehle und Rückgabecodes |
| [control.py](wolf_pushpull/control.py) | Stufenwechsel, Ein/Aus und letzte Stufe |
| [diagnostics.py](wolf_pushpull/diagnostics.py) | Geräteerkennung, Diagnosegruppen und Monitor |
| [groups.py](wolf_pushpull/groups.py) | Parameterlisten und Zuordnung der Statuscodes |
| [profile.py](wolf_pushpull/profile.py) | 282 Firmwareparameter und Datentypen |
| [protocol.py](wolf_pushpull/protocol.py) | USB-Leseprotokoll und Antwortprüfung |
| [session.py](wolf_pushpull/session.py) | Sitzung, Profilprüfung und einzelne Konfigurationsschreibvorgänge |
| [settings.py](wolf_pushpull/settings.py) | Zulässige Einstellungen und Sicherungsumfang |
| [snapshots.py](wolf_pushpull/snapshots.py) | Offline-Vergleich gespeicherter Diagnosen |
| [usb.py](wolf_pushpull/usb.py) | Linux hidraw und HIDAPI |
| [values.py](wolf_pushpull/values.py) | Dekodierung, Wertebereiche, Einheiten und Anzeige |

Für ein neues Repository nur Quellcode, `pyproject.toml`, `.gitignore` und
die beiden Markdown-Dateien übernehmen. Die lokalen USB-Ausgaben können
Gerätekennungen enthalten. Herstellerarchive und private Sicherungen gehören
nicht in die Versionsverwaltung.

## Technische Umsetzung

1. Linux sucht das PP2x anhand von HID-ID und Produktnamen in sysfs und
   prüft die Gerätenummer beim Öffnen erneut. Eine Dateisperre verhindert
   konkurrierende Zugriffe weiterer Instanzen. macOS nutzt HIDAPI.
2. `exchange` sendet 65 Bytes einschließlich Report-ID 0. Die Antwort hat
   64 Nutzbytes. Laufnummer, Funktionscode, ID, Sub-ID und Anzahl ordnen
   die Antwort zu. Lesen verwendet Code 6, Schreiben Code 7.
3. `PROFILE` enthält die 282 Firmware-IDs. `WIRE` ordnet die Datentypen
   den Little-Endian-Formaten zu. Ein UInt16 nutzt nur zwei Bytes.
   Dahinter können Reste voriger Antworten stehen.
4. `Session` verwaltet Laufnummern und prüft vor der Sicherung das
   Geräteprofil. `SETTINGS` bestimmt den Sicherungsumfang. `CONFIG` enthält
   die engeren Regeln für die Wiederherstellung.
5. `change_level` steuert die gemeinsame Stufe. `apply_config` behandelt
   Konfigurationsänderungen separat. `snapshot_diff` arbeitet nur mit Dateien.

Die nächsten offenen Funktionen sind die Home-Assistant-Anbindung, eine
mögliche Einzelsteuerung und der Filterreset. Bedienanleitungen dafür folgen
erst nach Implementierung und Prüfung des jeweiligen Programmteils.
