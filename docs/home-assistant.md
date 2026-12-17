# FWL-PushPull RLS-K · Parameter in Home Assistant

[Installation](../README.md) · [CLI](cli.md) · [Alle 282 USB-IDs](../PARAMETER.md)

Die folgenden Tabellen beschreiben die implementierten Funktionen. Eine
Adresse wie `129:1` bezeichnet Parameter 129, Untereintrag 1. Die Integration
liest Betriebswerte etwa alle 15 Sekunden und Einstellungen beim Start,
nach Konfigurationsänderungen und etwa alle fünf Minuten.

## Gerätezuordnung

Die **RLS-K** ist der USB-Endpunkt. Sie verarbeitet die gemeinsame
Stufenvorgabe und kann kabelgebundene **FWL-PushPull-45** direkt über
Fan1 und Fan2 ansteuern. Ein zusätzliches **RLS-LT** erhält seine Vorgaben
über den internen RS‑485-Bus und steuert die an ihm angeschlossenen Lüfter.

| HA-Gerät | Zuordnung |
|---|---|
| RLS-K | Gemeinsame Lüftung, Schalter, Einstellungen und Anlagendiagnose |
| FWL-PushPull-45 PWM 1 / 2 | Eine logische Gruppe für beide Kanäle der Steuerung. Eine Zuordnung einzelner Lüfter zu Räumen oder Leistungsteilen fehlt im Profil. |
| FWL-PushPull-30 1–3 | Ein Gerät je konfigurierter TwinUnit mit zwei Motoren und eigenen Sensoren. Die Einstellungen gelten gemeinsam. |

Die RLS-K zeigt die Diagnose der Leistungsteile unter „Erweiterung“ mit
Platznummer an. Beim Update von 0.3.0 werden diese Entitäten samt Kennungen
übernommen und die leeren Erweiterungsgeräte entfernt. Gerätebezogene
Automationen für ehemalige Erweiterungen müssen auf die RLS-K umgestellt werden.

Eine Platznummer beschreibt die Konfiguration. Sie belegt keine Erreichbarkeit.
Mit externem Modbus oder unbekanntem Busmodus bleiben die Messwerte der
Erweiterungen und TwinUnits unverfügbar. Bei einem Update bleiben die
eindeutigen Kennungen der Entitäten erhalten. Wer Geräte als Auslöser
verwendet, sollte die Zuordnung von 140, 202 und 250 nach dem Neustart prüfen.

[WOLF-Montageanleitung, Geräteübersicht und Abschnitt 8.7](https://www.heima24.de/shop/images/products/media/ma-fwl-30.pdf#page=14)

## Stufen und Sondermodi

| ID | Entität | Funktion |
|---|---|---|
| 200 | Betriebsart | Zeigt den vom Gerät gemeldeten Code. Die Betriebsart lässt sich in HA derzeit nur ablesen. |
| 201 | Bedienfeld | Gemeldete Stufe zum Vergleich mit 206 und 207. |
| 204:0–1 | Sensorautomatik | Aktivitätsmeldung je Betriebsart. Vor einer Änderung wird die aktuelle Betriebsart erneut geprüft. |
| 205 | Betriebsartvorgabe | Angeforderter Code zum Vergleich mit 200. |
| 206 | Lüftung und manuelle Stufenvorgabe | Die Lüfterentität schreibt die gewünschte Stufe. Der Sensor zeigt den zurückgelesenen Sollwert. |
| 207 | Aktuelle Lüftungsstufe | Die Steuerung meldet die Iststufe. Aus ihr ergibt sich die Prozentanzeige der Lüfterentität. |
| 208 | Stoßlüftung | Schalter zum Starten und Beenden. Der Binärsensor „Stoßlüftung aktiv“ zeigt die Rückmeldung. |
| 209 | Nachtruhe | Schalter für die zeitlich begrenzte Lüftungspause. Der Binärsensor „Nachtruhe aktiv“ zeigt die Rückmeldung. |

Eine Vorgabe von 0 % schaltet aus. Positive Werte werden auf die nächste
20-Prozent-Stufe aufgerundet. 45 % entsprechen beispielsweise Stufe 3.
Der Prozentwert beschreibt die Stufenauswahl, der PWM-Tastgrad die Motoransteuerung.

Stufe und Sondermodi lassen sich nur bei passender Soll- und Iststufe im
manuellen Betrieb starten. Eine Störung oder ein aktiver Sondermodus sperrt
weitere Starts. Aus und Nachtruhe setzen die Abschaltfreigabe 152 voraus.
Zum Beenden eines Sondermodus den zugehörigen Schalter ausschalten.

Die RLS-K verwaltet den Timer. Die Integration sendet keinen automatischen
Einschaltbefehl nach Ablauf. Während bestätigter Nachtruhe (209 = 1, 208 = 0)
stellt HA den Sonderwert 7 von 207 als Aus dar. Der Rohwert bleibt in der
Diagnose unter `controller.level_raw` erhalten. Andere unbekannte
Stufenkombinationen machen die Stufenanzeige unverfügbar.

## Konfiguration

Die Eingabefelder schreiben direkt in die RLS-K. Die Integration prüft den
Wertebereich, sendet eine Änderung einmal und liest das Ergebnis zurück.
Bei unklarer Rückmeldung vor einem weiteren Versuch das Bedienfeld prüfen.
Ein erfolgreicher Rücklesewert allein belegt keine Speicherung über einen Neustart.

### Gemeinsame Einstellungen der FWL-PushPull-30

Die RLS-K verwendet einen Satz Einstellungen für alle TwinUnits. Die Felder
sind verfügbar, wenn mindestens eine TwinUnit konfiguriert und externer Modbus
deaktiviert ist.

| Adresse | Funktion | Werte |
|---|---|---|
| 104 | Legt fest, ob die TwinUnits im Automatik- oder Systembetrieb arbeiten. | 0 Automatik, 1 Systembetrieb |
| 105 | Wählt die Reaktion auf eine Sensoranforderung. | 0 Abluft, 1 Intensivlüftung |
| 106 | Wählt die Reaktion auf den angeschlossenen Taster. | 0 Abluft, 1 Intensivlüftung |
| 121 | Verzögert den Beginn der Tasterfunktion. | 0–360 s, Schritt 30 s |
| 129:0 | Untere Feuchteschwelle der TwinUnits. | 35–45 % r. F. |
| 129:1 | Obere Feuchteschwelle der TwinUnits. | 50–85 % r. F. |
| 133 | Legt die Dauer der Tasterfunktion fest. | 0–90 min, Schritt 5 min |

### PP30 und PP45 vergleichen

Im **Systembetrieb** folgt die TwinUnit im Normalbetrieb der RLS-K.
Im **Automatikbetrieb** regelt sie die Luftmenge stufenlos anhand ihrer
eigenen Sensorwerte. Aus, Extern Aus und Abluftbetrieb können weiterhin
wirken. Parameter 104 gilt für alle TwinUnits. Eine manuelle Stufenvorgabe
je PP30 ist im USB-Profil bisher nicht belegt.

1. Ohne aktiven Sondermodus die Ausgangsstufe und den PP30-Betriebsmodus
   notieren. An der RLS-K Stufe 1 wählen.
2. Unter **Konfiguration → PP30 Betriebsmodus** auf **Automatikbetrieb**
   wechseln. Die Rückmeldung abwarten und etwa eine Minute beobachten.
3. Die zentrale Stufe für eine Minute auf 2 stellen und wieder auf 1 setzen.
   PP45-Isttastgrade, PP30-Betriebszustand und beide PP30-Tastgrade vergleichen.
4. Den ursprünglichen Betriebsmodus und die Ausgangsstufe wiederherstellen.
   Die Einstellung 104 bleibt bis zur nächsten Änderung bestehen.

Im Diagnoseexport zeigt `history` den Modus `twin_mode`, die zentrale Stufe
`level_raw`, die Richtung `direction` und die PP45-Werte `actual_1` und
`actual_2`. Unter `twins` stehen pro Platz `status`, `exhaust`, `pwm_1` und
`pwm_2`. Bei Richtungswechseln können die Kanalwerte tauschen. Möglichst
Messungen mit gleicher Richtung und ähnlicher Feuchte vergleichen.

[WOLF-Bedienungsanleitung, Abschnitt 7.6](https://www.manualslib.de/manual/1162063/Wolf-Fwl-Pushpull.html?page=18)

### Zeitvorgaben und Anzeige

| ID | Funktion | Werte |
|---|---|---|
| 153 | Dauer der Stoßlüftung vor dem Start festlegen. | 5–90 min, Schritt 5 min |
| 350 | Wartungsintervall der Gerätefilter einstellen. Ein Filterreset über 203 ist nicht implementiert. | 1–12 Monate |
| 401 | Dauer der Nachtruhe vor dem Start festlegen. | 15–120 min, Schritt 5 min |
| 450 | LED-Helligkeit während der Bedienung. | 2–5 |
| 451 | LED-Helligkeit im Standby. | 0–2 |
| 452 | Wartezeit bis zur Standby-Anzeige. | 1–6 min |

### Sensorgrenzen der RLS-K

Diese sechs Felder sind bei Sensorbelegung 905 = 0 nicht verfügbar. Ob ein
Grenzwert wirkt, hängt vom angeschlossenen Sensor ab. Die PP30-Feuchtegrenzen
werden separat unter 129 eingestellt.

| Messgröße | Untergrenze | Obergrenze | Schritt |
|---|---|---|---|
| Feuchte | 901:0 · 35–50 % | 901:1 · 55–85 % | 1 % |
| CO₂ | 902:0 · 500–900 ppm | 902:1 · 1.000–1.500 ppm | 10 ppm |
| VOC | 903:0 · 500–900 ppm | 903:1 · 1.000–1.500 ppm | 10 ppm |

## FWL-PushPull-45 und Erweiterungen

| Adresse | Gerät | Anzeige |
|---|---|---|
| 100:0–4 | PP45 | Fünf Wechselintervalle in Sekunden, optional. Anzeige 1 entspricht Index 0. |
| 140 | PP45 | Konfigurierte Lüfterzahl, optional. Die Codes 0–4 stehen für 2, 4, 6, 3 und 5 Lüfter. |
| 202 | PP45 | Luftrichtung von PWM 1 als Code. |
| 250 | PP45 | Restzeit bis zum Richtungswechsel in Sekunden, Rohwert geteilt durch 1.000. |
| 254:0–1 | PP45 | Solltastgrad von PWM 1 und 2 in Prozent. |
| 255:0–1 | PP45 | Aktueller Tastgrad je Kanal in Prozent. Die Drehzahl einzelner Motoren ist daraus nicht ablesbar. |
| 285:0–2 | RLS-K | Meldung „Stufe Aus“ je Platz. Index 0 gehört zu Platz 1. |
| 286, 287 | RLS-K | Fehler-ID und Unter-ID desselben Platzes. |
| 290 | PP45 | Meldet die Umkehrung der Querlüftung. |

## Messwerte je TwinUnit

Die Nummer im Gerätenamen bezeichnet den konfigurierten Platz. Die Zuordnung
zum Raum erfolgt in Home Assistant. Bei aktivem Modbus sperrt die Integration
die PP30-Anzeigen, weil die Werte veraltet sein können.

| ID | Anzeige | Bedeutung |
|---|---|---|
| 107, 108 | Rohwerte | Relative Feuchte und Temperatur vor der Auswertung, optional. |
| 118, 119 | Gerätefehler | Fehler-ID und Unter-ID. Bei 118 ungleich 0 meldet der Binärsensor ein Problem. |
| 120 | Abluftbetrieb | Zeigt, ob die TwinUnit Abluftbetrieb meldet. |
| 124, 125 | Entfeuchtung | Verbleibende Einschaltverzögerung und Nachlaufzeit, von ms in Sekunden umgerechnet. |
| 127, 128 | Tastgrad Lüfter 1 und 2 | PWM-Ansteuerung in Prozent. Ein Richtungswechsel kann beide Werte bei gleichbleibender Stufe verändern. |
| 130 | Digitaleingang | Zeigt den Eingangszustand am jeweiligen PP30. |
| 132 | Maximalstufe | Restzeit in Sekunden aus Millisekunden. |
| 134 | Korrigierte Luftfeuchte | Optionaler Zwischenwert vor der Auswertung. |
| 135 | Luftfeuchtigkeit | Ausgewertete relative Feuchte. Die Anzeige akzeptiert Werte über 0 bis 100 %. |
| 136 | Temperatur | Ausgewertete Temperatur in °C. |
| 137 | Betriebszustand und Busverbindung | 0 Aus, 1–5 Stufe, 6 Intensivlüftung, 7 Verbindungsverlust, 8 Taster, 9 Abluft, 10 Sensorbetrieb, 11 Nachtruhe. Bei 7 fehlen die übrigen TwinUnit-Messwerte. |

## Betrieb und Wartung der RLS-K

| Adresse | Anzeige | Bedeutung |
|---|---|---|
| 138 | PP30-Notabschaltung | Gemeinsame Meldung für die TwinUnits. |
| 252, 253 | Stufe Aus und Stoßlüftung | Restzeiten als Rohwerte. 252 ist optional. |
| 257 | Filterrestlaufzeit | Restzeit bis zur Filterwartung in Tagen. |
| 258 | Filterwechsel fällig | Aktive Wartungsmeldung. Sie ist unabhängig von der Anlagenstörung. |
| 259 | 230-V-Eingang | Aktivitätsmeldung zur Funktion 400. |
| 260 | Nachtruhe | Restzeit als Rohwert. |
| 262, 263, 264 | Disbalance | Verzögerung und Nachlauf als optionale Rohwerte sowie aktueller Aktivitätsstatus. |
| 265 | Sensorbetrieb manuell aus | Restzeit als Rohwert, optional. |
| 283, 284 | Stufe Aus | Rückmeldung für das System und die Zentrale. |
| 300–303, 314 | Anlagenstörung | Sammelmeldung, Fehler-ID, Unter-ID, Schweregrad und Fehlercode. |
| 502:6 | Betriebsstunden | Gesamtzähler über alle Stufen. |
| 600 | Modbus aktiviert | Status der externen Modbus-Kommunikation. |
| 800, 801 | Busfehler und unbeantwortete Busanfragen | Kumulative Zähler. Ein Anstieg zwischen zwei Messungen zeigt neue Ereignisse an. |
| 802, 805, 806 | Busdiagnose | Parameterabweichungen, Parameter und Adresse des letzten Busfehlers. |
| 810–812 | Busmaster | Statuscode sowie optional die gerade abgefragte Adresse und Parameter-ID. |
| 952, 953 | Temperatur der Steuerung | NTC-Messwert in °C und Temperaturwarnung. Der NTC erfasst keine Raumtemperatur. |
| 1202 | Konfigurierte TwinUnits | Anzahl der PP30-Plätze, für die HA Geräte anlegt. Die Erreichbarkeit meldet 137. |

## Optionale Diagnosesensoren

Für die Timer 252, 253, 260, 262, 263 und 265 ist der Zeitmaßstab noch offen.
Die Integration zeigt deshalb die Zählerstände ohne Zeiteinheit.

Die folgenden und alle als optional markierten Anzeigen sind standardmäßig deaktiviert. Sie lassen sich unter
**Einstellungen → Geräte & Dienste → Entitäten** einzeln aktivieren.

| ID | Anzeige | Bedeutung |
|---|---|---|
| 117:0–4 | PP30-Wechselintervalle | Fünf gemeinsame Intervalle in Sekunden. Anzeige 1 entspricht Index 0. |
| 122 | PP30-Entfeuchtungsnachlauf | Gemeinsame Dauer in Minuten. |
| 141 | PP30-System | Systemcode der Zentrale. |
| 152 | Abschaltung freigegeben | 0 gesperrt, 1 erlaubt. |
| 207 | Iststufe roh | Enthält auch Sonderwerte wie 7. |
| 400 | Funktion des 230-V-Eingangs | 0 Einschlafmodus, 1 Stoßlüftung, 2 Sicherheitsfunktion, 3 Zuluft für Abluftventilator. |
| 403 | Zuluftnachlauf | Nachlaufzeit in Minuten, 0 bedeutet kein Nachlauf. |
| 502:0–5 | Betriebsstunden | Sechs Einzelzähler in Stunden nach Firmwareindex. |
| 601 | Modbus-Adresse | Eingestellte Geräteadresse. |
| 602 | Modbus-Baudrate | HA übersetzt Code 0 in 9.600 und Code 1 in 19.200 Baud. |
| 820, 821 | Interner Bus | Eigene Adresse und Master-Modus. |
| 900, 904 | Sensoren | Anzahl und Freigabecode des internen Sensors. |
| 905 | Sensorbelegung | 0 keine, 1 intern, 2–4 intern plus ein bis drei externe, 5–7 nur ein bis drei externe Sensoren. |
| 1200 | EnOcean aktiviert | 0 aus, 1 ein. |
| 1201 | Erweiterung | 0 keine, 1 LT/RLS, 2–3 Anzahl der Leistungsteile, 4–6 Slave 1–3. |

## Fehlersuche

Fehlt nur ein Wert, enthält die Integrationsdiagnose unter `failed_parameters`
die betroffene Adresse. Bei einem Gesamtausfall zeigt `last_error` den
Fehlertyp. Die Diagnosedaten enthalten dann den letzten bekannten Stand.
Die nächste Abfrage sucht den USB-Pfad erneut. Bei wiederholten Fehlern
USB-Zuordnung und Systemprotokoll zum selben Zeitpunkt prüfen.

### Diagnosedaten

Unter **Einstellungen → Geräte & Dienste → WOLF PushPull USB** im Menü
des Eintrags **Diagnosedaten herunterladen** wählen. Der Export übernimmt
den aktuellen Stand aus dem Speicher ohne neue USB-Anfragen.

- `controller` enthält die Werte der Zentrale und beider PWM-Kanäle.
- `extensions` und `twins` folgen der Platzreihenfolge ab Platz 1.
- `history` enthält bis zu zwölf abgeschlossene Abfragen seit dem letzten
  Laden mit UTC-Zeit, Dauer, fehlgeschlagenen Adressen und ausgewählten
  Betriebswerten. Teilabfragen können Lücken enthalten.

Wechselintervalle, Betriebsstundenzähler 502:0–5, 122, 141, 820, 821,
900 und 904 werden mit den Einstellungen aktualisiert. Auch deaktivierte
Diagnoseentitäten nutzen diese gemeinsamen Abfragen.

### Debug-Protokoll

1. **Einstellungen → Geräte & Dienste → WOLF PushPull USB** öffnen.
2. Im Menü **Debug-Protokollierung aktivieren** wählen.
3. Eine Abfrage abwarten, einen Modus starten, zwei weitere Abfragen
   abwarten und den Modus wieder beenden.
4. Nach der nächsten Abfrage **Debug-Protokollierung deaktivieren** und
   das angebotene Protokoll herunterladen.

`PP2x read` zeigt Adresse, Parameternamen, typisierten Rohwert und Dauer
einschließlich Abfragepause. `PP2x request` kennzeichnet Bedienbefehle,
`PP2x poll` den Lesezyklus. Für die Nachtruhe 207, 209 und 260 vergleichen,
für Stoßlüftung 207, 208 und 253. Der Debug-Modus verändert die Abfragerate
nicht. Die Integration blendet PP30-Klimawerte im Debug-Protokoll und im
Diagnoseexport aus. Vor dem Teilen das HA-Protokoll auf weitere private
Angaben prüfen.

[Home Assistant · Debug-Protokollierung](https://www.home-assistant.io/docs/configuration/troubleshooting/)
