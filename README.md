# WOLF FWL-PushPull RLS-K

Die inoffizielle Home-Assistant-Integration steuert die **FWL-PushPull RLS-K** lokal über USB.
Sie regelt die gemeinsame Lüftungsstufe, schaltet Nachtruhe und Stoßlüftung
und zeigt die PP45-Kanäle als Gruppe und die TwinUnits als eigene Geräte an.

[Parameter in Home Assistant](docs/home-assistant.md) · [Kommandozeile und Sicherungen](docs/cli.md) · [USB-Katalog](PARAMETER.md) · [Änderungen](CHANGELOG.md)

## Kompatibilität

| Komponente | Voraussetzung |
|---|---|
| Steuerung | WOLF FWL-PushPull RLS-K, USB-Gerät PP2x (`24a8:0000`), Seriennummer und passendes Profil mit 282 Parameter-IDs |
| FWL-PushPull-45 | Ein gemeinsames Gerät für beide PWM-Kanäle mit Richtung, Soll- und Isttastgrad |
| RLS-LT / RLS | Diagnose je Erweiterungsplatz an der RLS-K |
| FWL-PushPull-30 | Eigenes Gerät je konfigurierter TwinUnit mit Status, Temperatur und Luftfeuchtigkeit |
| Home Assistant | Ab 2026.3 unter Linux mit Zugriff auf das USB-HID-Gerät |

[Wie die RLS-K, das Leistungsteil und die Lüfter zusammenarbeiten](docs/home-assistant.md#gerätezuordnung)

## Installation

1. Die RLS-K per USB-Datenkabel anschließen. Bei Proxmox das Gerät `24a8:0000`
   ausschließlich an die Home-Assistant-VM durchreichen.
2. Unter **Einstellungen → Marketplace → Über Link hinzufügen** das Repository
   `https://github.com/radze90/wolf-pushpull-usb` hinzufügen.
   In HACS dafür **⋮ → Benutzerdefinierte Repositories → Integration** wählen.
3. **WOLF PushPull USB** herunterladen und Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach
   **WOLF PushPull USB** suchen. Die erkannte Steuerung prüfen und bestätigen.

Die Integration enthält die USB-Bibliothek. Ein separater Dienst, MQTT und eine
manuelle Python-Installation entfallen.

## Bedienung

Unter **Steuerung** schaltet die Entität **Lüftung** die Anlage ein und aus.
Beim Einschalten übernimmt sie die letzte aktive Stufe der laufenden Integration.
Ist keine bekannt, startet sie mit Stufe 1.

| Stufe | Aus | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Anzeige in HA | 0 % | 20 % | 40 % | 60 % | 80 % | 100 % |

**Nachtruhe** pausiert die Lüftung zeitweise. **Stoßlüftung** fordert zeitweise
die höchste Stufe an. Zuerst die Dauer einstellen, dann den Schalter aktivieren.
Für einen Stufenwechsel den laufenden Sondermodus beenden.

Im [Automatikbetrieb der PP30](docs/home-assistant.md#pp30-und-pp45-vergleichen)
regeln die TwinUnits ihren Luftstrom anhand der eigenen Sensorwerte.
Die PP45 folgen weiter der Stufenvorgabe der RLS-K.

## Einstellmöglichkeiten der RLS-K

Unter **Konfiguration** stehen je nach Ausstattung folgende Einstellungen zur Verfügung.

| Bereich | Parameter | Einstellbereich |
|---|---|---|
| PP30 | 104–106 | System- oder Automatikbetrieb, Sensor- und Tasterfunktion |
| PP30-Taster | 121, 133 | Verzögerung 0–360 s, Dauer 0–90 min |
| PP30-Feuchte | 129 | Untergrenze 35–45 %, Obergrenze 50–85 % |
| Stoßlüftung | 153 | 5–90 min |
| Filterintervall | 350 | 1–12 Monate, ohne Filterreset |
| Nachtruhe | 401 | 15–120 min |
| LED-Anzeige | 450–452 | Helligkeit 2–5, Standby 0–2, Wartezeit 1–6 min |
| RLS-K-Sensoren | 901–903 | Unter- und Obergrenzen für Feuchte, CO₂ und VOC |

Die [Parameterreferenz](docs/home-assistant.md) erklärt alle Bedienelemente,
Messwerte, Diagnosecodes und Sperren. Die [CLI](docs/cli.md) ergänzt
Konfigurationssicherungen, Vergleiche und Diagnoseexporte.

## Diagnose

Unter **Einstellungen → Geräte & Dienste → WOLF PushPull USB** lassen sich
die Diagnosedaten mit den letzten zwölf Abfragen herunterladen und die
[Debug-Protokollierung](docs/home-assistant.md#debug-protokoll) einschalten.

## Entwicklung

Nach Änderungen an gemeinsamen USB-Modulen die Kopie für die Integration aktualisieren und prüfen.

```bash
python3 tools/sync_api.py
python3 tools/sync_api.py --check
```
