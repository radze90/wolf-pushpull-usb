# wolf-pushpull-usb

Inoffizielle Home-Assistant-Integration und eigenständige Python-CLI für die
**WOLF FWL-PushPull RLS-K** mit USB-Kennung `24a8:0000` (PP2x).

**Version 0.2.1** · HACS-Installation, Gerätedarstellung, Stufenwechsel
und das Starten der Nachtruhe wurden an einer RLS-K beobachtet. Die
Verfügbarkeit während der Nachtruhe, der Abbruch über HA, der automatische
Ablauf und die weiteren neuen Schreibfunktionen benötigen noch Praxistests.

[Home Assistant](#home-assistant) · [CLI](#schnellstart-cli) ·
[Bedienung](#bedienung) · [Lüfter und Sensoren](#lüfter-und-sensoren) ·
[Sicherungen](#sicherungen) · [Fehlersuche](#fehlersuche) ·
[Parameterverzeichnis](PARAMETER.md)

## Home Assistant

Die Integration kommuniziert lokal mit der RLS-K. Die USB-Bibliothek ist im
Integrationsordner enthalten. Für HA sind kein separates Python-Paket, kein
MQTT-Broker, kein RS485-Adapter und keine YAML-Konfiguration erforderlich.

### Voraussetzungen

- Home Assistant ab 2026.3 unter Linux mit HACS. Diese Mindestversion ist
  für die mitgelieferten lokalen [Integrationsbilder](https://developers.home-assistant.io/docs/creating_integration_brand/)
  gewählt. Zielsystem ist Home Assistant OS.
- Eine RLS-K mit USB-Datenkabel, eindeutiger Seriennummer und passendem
  282-Parameter-Profil. Der Zugriff auf sysfs und das zugehörige
  `/dev/hidraw*` muss **in Home Assistant Core** möglich sein.
- Bei Proxmox das Gerät `24a8:0000` genau einer HAOS-VM zuweisen.
  Auch konkurrierende Portzuordnungen anderer VMs prüfen. Der Host kann
  das durchgereichte Gerät währenddessen nicht für die CLI nutzen.
- Vor der Einrichtung Monitor, WOLF-Software und offene USB-Tests beenden.
  Den bisherigen Zustand der Modbus-Einstellung beibehalten.

### Über HACS installieren

1. In HACS das Menü **⋮ → Benutzerdefinierte Repositories** öffnen.
2. `https://github.com/radze90/wolf-pushpull-usb` als **Integration** hinzufügen.
3. **WOLF PushPull USB** herunterladen und Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen** öffnen
   und **WOLF PushPull USB** auswählen.
5. Die Integration sucht nun selbst nach dem PP2x. Sie prüft die Iststufe
   (207), die Parametertabelle und die USB-Identität. Angezeigte Stufe und
   Zahl der TwinUnits prüfen und die Einrichtung bestätigen.

Die Suche startet im Einrichtungsdialog. Der USB-Pfad muss nicht eingegeben
werden. Beim Einrichten und beim Neustart wird keine Lüftungsstufe geschrieben.
Für die Installation muss der öffentliche Standardbranch die aktuelle
Verzeichnisstruktur enthalten. Siehe [HACS-Anleitung](https://www.hacs.xyz/docs/faq/custom_repositories/).

### Bedienung in Home Assistant

Die Lüfterentität der RLS-K steuert die gemeinsame Stufe. Die Prozentangabe
bezeichnet eine Stufe und ist unabhängig vom PWM-Tastgrad der Motoren.

| HA-Vorgabe | Aus | 1–20 % | 21–40 % | 41–60 % | 61–80 % | 81–100 % |
|---|---:|---:|---:|---:|---:|---:|
| Stufe | 0 | 1 | 2 | 3 | 4 | 5 |
| Rückmeldung | 0 % | 20 % | 40 % | 60 % | 80 % | 100 % |

**Einschalten** übernimmt die letzte aktive Stufe der laufenden Integration.
Ist nach einem Neustart noch keine aktive Stufe bekannt, wählt sie Stufe 1.
Beim Einschalten einer laufenden Anlage ohne Prozentvorgabe bleibt die
aktuelle Stufe erhalten. Die CLI führt ihren eigenen Stufenspeicher.

Ein aktiver Anlagenfehler sperrt Stufenwechsel und neue Sondermodi. Für Aus muss
152 die Abschaltung freigeben. Zusätzlich gelten die weiter unten erklärten
Prüfungen auf Automatik, Sonderbetrieb und übereinstimmende Stufen.
Nur manuell angeforderte Stufenwechsel schreiben an 206. Eine unklare
Quittung führt zum Rücklesen und nie zu einer automatischen Wiederholung.

| Gerät | Entitäten |
|---|---|
| RLS-K | Lüftung, Iststufe, manuelle Vorgabe, Betriebsart und Richtung als Codes, Zeit bis zum Wechsel, Stoßlüftung, Nachtruhe |
| RLS-K Wartung | Filterrestzeit, Filterwechsel fällig, Betriebsstunden, Anlagenstörung |
| RLS-K Diagnose | Modbus, Zahl der TwinUnits, Busfehler, unbeantwortete Anfragen |
| Je TwinUnit | Status, Feuchte (135), Temperatur (136), beide Tastgrade, Abluftbetrieb, Gerätefehler, Busverbindung unterbrochen |

Neben der Lüfterentität gibt es zwei Schalter für die Sondermodi.
Die früheren Binärsensoren bleiben mit ihren bisherigen IDs erhalten.
Die PP45 haben keine eigenen Raumregler in HA. Die Gerätebezeichnung
„PushPull-30 1“ bezeichnet einen konfigurierten Platz. Raum erst nach
eindeutiger Zuordnung vergeben. Bei aktivem Modbus sind die TwinUnit-Werte
nicht verfügbar. Status 7 meldet einen Verbindungsverlust und sperrt die
Messwerte des betroffenen Platzes. Entfernte Plätze bleiben als nicht
verfügbar registriert.

Die Integration liest etwa alle 15 Sekunden eine gemeinsame Messrunde.
Die Restzeit ist eine Momentaufnahme. Fehlende Einzelwerte betreffen
die zugehörigen Entitäten und davon abhängige Anzeigen. Die Integration
fragt Nachtruhe (209) und Stoßlüftung (208) vor der Iststufe (207) ab.
Liefert 207 einen unbekannten Code, wird keine Stufe erfunden.
Nach drei aufeinanderfolgenden Zeitüberschreitungen entfallen weitere
Nebenabfragen dieser Runde. Eine Kontrollabfrage von 209 prüft die RLS-K.
Bei einem Verbindungsfehler, einem Profilfehler oder wenn alle drei
Statusabfragen scheitern, bleiben die Geräte bis zur Wiederverbindung
nicht verfügbar. Die nächste Runde sucht den HID-Pfad neu und prüft
die Geräteidentität und das Profil.

### Nachtruhe und Stoßlüftung

Nach dem Update über HACS Home Assistant neu starten. Die vorhandene
Integration kann eingerichtet bleiben. Auf dem Gerät **WOLF PushPull**
stehen unter **Steuerung** die Schalter und unter **Konfiguration** die
Zeitvorgaben. Der Name „Nachtruhe“ bezeichnet hier den zeitlich begrenzten
Einschlafmodus. Er ist kein Zeitplan für die ganze Nacht und kann die
Lüftung für die eingestellte Zeit anhalten. Für eine durchgehende Lüftung
auf niedriger Stufe kann eine HA-Zeitautomation den Lüfter auf 20 % setzen.

| Funktion | Schalter | Dauer vor dem Start einstellen |
|---|---|---|
| Stoßlüftung | 208 | 153, 5–90 Minuten in 5-Minuten-Schritten |
| Nachtruhe | 209 | 401, 15–120 Minuten in 5-Minuten-Schritten |

Laut [WOLF-Anleitung, Abschnitt Einschlafmodus](https://www.manualslib.de/manual/1209271/Wolf-Pushpull-Fwl-Pushpull-45.html?page=16)
pausiert die Lüftung auf Stufe 0 und kehrt nach dem Timer zur vorherigen
Stufe zurück. Ein Tastendruck am Bedienfeld beendet die Pause vorzeitig.
HA sendet beim Start 1 und beim Beenden 0 an die jeweilige ID. HA erzwingt
keinen Neustart der Lüftung. Die Einheit der Restzeiten 253 und 260 ist
noch ungeklärt.

**Fehlersuche bei Nachtruhe** · „Aus“ ist für den Lüfter plausibel.
„Nicht verfügbar“ bei beiden Geräten weist auf fehlende Daten hin.
Unter Einstellungen → System → Protokolle nach `wolf_pushpull` suchen.
`PP2x partial read` nennt die betroffenen IDs. Die Integrationsdiagnose
enthält `failed_parameters` der letzten verwertbaren Runde und bei einem
Gesamtausfall den Fehlertyp unter `last_error`. Bei einem Gesamtausfall
sind die angezeigten Diagnosedaten der letzte bekannte Stand.

Beim Start müssen Soll- und Iststufe übereinstimmen und der manuelle
Betrieb aktiv sein. 152 muss für die Nachtruhe das Abschalten erlauben.
Solange ein Sondermodus läuft, sind weitere Starts, Stufenwechsel und
Konfigurationsänderungen gesperrt. Zum Wechsel den aktiven Modus zuerst
beenden. Der Abbruch eines aktiven Modus bleibt auch bei Störung möglich.

### Einstellmöglichkeiten der RLS-K

Die 30 Werte aus der WOLF-Inbetriebnahmesoftware (IBS) sind nach Funktion
aufgeteilt. **19 Werte** haben ein Eingabefeld oder eine Auswahlliste.
Jede Änderung ist eine direkte Gerätevorgabe. Vor dem Ändern den bisherigen
Wert notieren. Es gibt keine automatische Sicherung über die HA-Oberfläche.
Die Einstellungen sind für gelegentliche Änderungen gedacht. Die dauerhafte
Speicherung nach einem Neustart der RLS-K ist noch nicht geprüft.

| ID | Einstellung | Zulässige Werte |
|---|---|---|
| 104 | PP30-Betriebsmodus | Automatikbetrieb oder Systembetrieb |
| 105, 106 | PP30-Sensor- bzw. Tasterfunktion | Abluftbetrieb oder Intensivlüftung |
| 121 | PP30-Tasterverzögerung | 0–360 Sekunden, Schritt 30 |
| 129:0, 129:1 | PP30-Feuchtegrenzen | 35–45 % und 50–85 % |
| 133 | PP30-Tasterdauer | 0–90 Minuten, Schritt 5 |
| 153 | Dauer der Stoßlüftung | 5–90 Minuten, Schritt 5 |
| 350 | Filterintervall | 1–12 Monate, kein Filterreset |
| 401 | Dauer der Nachtruhe | 15–120 Minuten, Schritt 5 |
| 450, 451 | LED-Helligkeit im Betrieb und Standby | 2–5 bzw. 0–2 |
| 452 | Zeit bis zum LED-Standby | 1–6 Minuten |
| 901:0, 901:1 | Feuchtegrenzen der RLS-K | 35–50 % und 55–85 % |
| 902:0, 902:1 | CO₂-Grenzen | 500–900 und 1000–1500 ppm, Schritt 10 |
| 903:0, 903:1 | VOC-Grenzen | 500–900 und 1000–1500 ppm, Schritt 10 |

Alle PP30-Vorgaben sind gemeinsam an der RLS-K hinterlegt. Sie sind nur
bei konfigurierter TwinUnit und ausgeschaltetem Modbus verfügbar.
Tastereinstellungen benötigen für eine Wirkung den entsprechenden Eingang.
Die sechs allgemeinen Sensorgrenzen bleiben bei 905 = 0 nicht verfügbar.
Eine konfigurierte Sensorbelegung garantiert keinen bestimmten Sensortyp.
Untere und obere Grenzwerte werden vor dem Schreiben gegeneinander geprüft.

**Elf Werte sind in HA nur lesbar.** Modbus (600) und Anzahl der TwinUnits
(1202) erscheinen wie bisher. Die übrigen neun lassen sich bei Bedarf
unter Geräte & Dienste → Entitäten als deaktivierte Diagnosesensoren
einblenden und aktivieren.

| IDs | Funktion und Grund für die Beschränkung |
|---|---|
| 140, 1201, 1202 | PP45-Belegung, Erweiterungsrolle und TwinUnits hängen vom tatsächlichen Anlagenaufbau ab. |
| 152 | Die bestehende Freigabe für Stufe 0 wird respektiert. |
| 400, 403 | Der 230-V-Eingang kann eine Sicherheitsfunktion haben. Auch der Nachlauf hängt von der angeschlossenen Technik ab. |
| 600, 601, 602 | Modbus, Adresse und Baudrate können die Kommunikation beeinflussen. |
| 905, 1200 | Sensorbelegung und Funkfreigabe erfordern passende Hardware. |

**Erweiterte Parameter außerhalb der 30 IBS-Werte** bleiben im CLI-Abbild
enthalten. Für 206 existiert die gemeinsame Stufensteuerung. Für die
folgenden Bereiche fehlen verifizierte Schreibabläufe oder Grenzwerte.

| IDs | Bereich |
|---|---|
| 100, 103, 117, 122, 141 | Richtungswechsel, PP30-Nachlauf und Systemzuordnung |
| 109–116, 160–191, 410–441 | 360 Kennlinienwerte einschließlich Disbalance |
| 156, 278, 280, 402 | Nullpunkt, Steigung, Eingangsinvertierung und Verzögerung |
| 204, 205, 290 | Sensorautomatik, Betriebsart und Richtungsumkehr |
| 820, 821, 900, 904 | Interner Bus und Sensorzuordnung |
| 1507–1511, 1528, 1536 | Funk- und Master-IDs |

Filterreset (203), Fehlerreset (313), Zählerrücksetzung (505), Anlernen,
Prüfbetrieb und Firmwarebefehle sind keine normalen Einstellungen.
Sie werden nicht über HA ausgelöst. Die vollständige Liste der IDs steht
im [Parameterverzeichnis](PARAMETER.md).

### Erstprüfung nach dem Update

1. Bisherige Stufe und beide Zeitvorgaben prüfen. Das Update selbst soll
   keine Einstellung verändern.
2. Unter Aufsicht zunächst **einen** Modus einschalten, Binärsensor und
   tatsächliche Lüftung prüfen. Anschließend wieder ausschalten und prüfen,
   ob die Ausgangsstufe zurückkehrt. Für den zweiten Modus wiederholen.
3. Bei unklarer Rückmeldung den Zustand am Bedienfeld prüfen. Keine
   Schreibbefehle auf Verdacht wiederholen. Vor zeitgesteuerten Automationen
   auch einmal den natürlichen Ablauf der gewünschten Funktion beobachten.
4. Eine LED-Helligkeit um einen Schritt ändern, Rückmeldung und Anzeige
   kontrollieren und den Ausgangswert wieder einstellen.

### Kurzer Funktionstest

1. Stufe, Fehlerflag und TwinUnit-Werte mit der bekannten Anlage vergleichen.
2. Am Bedienfeld eine zulässige Stufe wechseln und nach einer Messrunde
   die Anzeige prüfen. PP30-Rückmeldungen können zeitversetzt eintreffen.
3. Bei freigegebenem manuellem Betrieb über HA eine benachbarte Stufe
   wählen, die Reaktion prüfen und die ursprüngliche Stufe wieder einstellen.
4. Optional die Integration neu laden. Dabei darf keine Stufe wechseln.

Wenn die Einrichtung fehlschlägt, in **Einstellungen → System → Protokolle**
nach `wolf_pushpull` suchen. Bei fehlendem Gerät zuerst die USB-Zuordnung
und den Zugriff in Core prüfen. Ein abweichendes Firmwareprofil wird
abgewiesen. Die HA-Diagnosedatei enthält keine Seriennummer, USB-Pfade
oder Feuchte- und Temperaturwerte der Räume.

## Schnellstart CLI

Die CLI bleibt unabhängig von Home Assistant verwendbar. Für USB-Befehle
muss der Rechner selbst die RLS-K besitzen. Dateivergleiche bleiben offline
möglich.

Für den eingerichteten Proxmox-Host genügen diese lesenden Befehle.

```bash
cd /opt/wolf-usb
source venv/bin/activate
python wolf_usb.py --help
python wolf_usb.py list
python wolf_usb.py discover
python wolf_usb.py status 24a8:0000
```

## CLI installieren und aktualisieren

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
| [levels.py](wolf_pushpull/levels.py) | Gemeinsame Stufenprüfung, einmaliges Schreiben und Rücklesen |
| [profile.py](wolf_pushpull/profile.py) | 282 Firmwareparameter und Datentypen |
| [protocol.py](wolf_pushpull/protocol.py) | USB-Leseprotokoll und Antwortprüfung |
| [session.py](wolf_pushpull/session.py) | Sitzung, Profilprüfung und einzelne Konfigurationsschreibvorgänge |
| [settings.py](wolf_pushpull/settings.py) | Zulässige Einstellungen und Sicherungsumfang |
| [snapshots.py](wolf_pushpull/snapshots.py) | Offline-Vergleich gespeicherter Diagnosen |
| [usb.py](wolf_pushpull/usb.py) | Linux hidraw und HIDAPI |
| [values.py](wolf_pushpull/values.py) | Dekodierung, Wertebereiche, Einheiten und Anzeige |

### Home-Assistant-Code und Pflege

HACS übernimmt den Ordner [custom_components/wolf_pushpull](custom_components/wolf_pushpull/).
`config_flow.py` führt durch die Einrichtung. `client.py` kapselt blockierende
USB-Zugriffe. `coordinator.py` führt sie in einem Hintergrundthread aus
und serialisiert Lesen und Schalten. `entity.py`, `fan.py`, `sensor.py` und
`binary_sensor.py` bilden die Daten in HA ab. `controls.py` ordnet die zulässigen Parameter zu und überprüft einmalige
Schreibvorgänge durch Rücklesen. `switch.py` steuert die Modi, `number.py`
und `select.py` die Geräteeinstellungen. Die Integration liest die
Konfiguration beim Start, nach Änderungen und etwa alle fünf Minuten.
Oberflächentexte liegen unter
`translations/`. Die englische Vorlage steht in `strings.json`.

Die gemeinsam eingesetzten Module in `wolf_pushpull/` sind die Quelle.
Der Unterordner `custom_components/wolf_pushpull/api/` enthält ihre Kopie,
damit HACS ohne weitere Installationsschritte auskommt. Nach Änderungen
am gemeinsamen Code die Kopie aktualisieren und zusammen einchecken.

```bash
python3 tools/sync_api.py
python3 tools/sync_api.py --check
```

Für den Upload gehören auch `hacs.json`, `manifest.json`, `strings.json`,
beide Sprachdateien und `brand/icon.png` ins Repository. Für Updates die
Integrationsversion in `manifest.json` erhöhen. Lokale USB-Ausgaben können
Gerätekennungen enthalten. Herstellerarchive und private Sicherungen
gehören nicht in die Versionsverwaltung.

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

Einzelsteuerung pro Raum und Filterreset sind
offen. Konfigurationssicherungen und Wiederherstellung bleiben CLI-Funktionen.
