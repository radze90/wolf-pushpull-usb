# WOLF PushPull · USB-Zugriff

[Zur Anleitung](README.md) · [Durchsuchbare Tabelle herunterladen](PARAMETER.html)
· [Wertebereiche und Bedingungen](README.md#einstellmöglichkeiten-der-rls-k)

**Was kann ich ändern?** Die Spalten **HA setzt** und **CLI setzt** zeigen den
verfügbaren Schreibweg. Ein Strich bedeutet, dass es dort keinen Schreibbefehl
gibt. Die Webansicht lässt sich nach ID, Begriff oder Schreibweg filtern.
Auf GitHub die HTML-Datei herunterladen und lokal im Browser öffnen.

| Direkt einstellbar | Parameter-IDs | Bedienung |
|---|---|---|
| PP30-Modus, Sensor und Taster | 104, 105, 106 | HA · Auswahl |
| PP30-Verzögerung, Feuchtegrenzen und Dauer | 121, 129, 133 | HA · Zahl |
| Stoßlüftung und Nachtruhe | 208, 209 | HA · Schalter |
| Dauer der Stoßlüftung und Nachtruhe | 153, 401 | HA · Zahl |
| Gemeinsame Stufe | 206 | HA · Lüfter oder CLI · set/on/off |
| Filterintervall in Monaten | 350 | HA · Zahl |
| LED-Helligkeit, Standby und Wartezeit | 450, 451, 452 | HA · Zahl |
| Feuchte-, CO₂- und VOC-Grenzen | 901, 902, 903 | HA · Zahl bei konfigurierten Sensoren |
| Modbus deaktivieren | 600 | CLI · modbus off mit --apply |

**Praxisstand** · Stufenwechsel (206), Start der Nachtruhe (209) und
Deaktivieren von Modbus (600) wurden an der Anlage beobachtet. Die übrigen
Schreibwege sind im Code vorhanden, ihre Wirkung ist nicht durchgängig am
Gerät bestätigt. **203 FilterReset** hat ein Schreibbit. Der Auslösewert ist
ungeklärt. 257 ist der Restzähler, 258 die Meldung. 350 ändert nur das Intervall.

## Zugriff richtig lesen

| USB · Code | IDs | Aussage des Geräteprofils |
|---|---:|---|
| **R** · 80 oder 85 | 64 | Nur Lesebits vorhanden |
| **R/W*** · 192, 208, 213, 240 oder 255 | 218 | Mindestens ein Lese- und ein Schreibbit vorhanden |

Das Sternchen kennzeichnet eine **Möglichkeit im Profil**. Der Code nennt
weder das aktuell gewährte Zugriffsrecht noch die zulässige Befehlsfolge.
Auch Messwerte, Resetbefehle und Versionsdaten können Schreibbits tragen.
Aus der Bitmaske allein lässt sich kein sicherer Schreibbefehl ableiten.
Das gilt auch für Code 255. Auswertung gemäß [Profil](wolf_pushpull/profile.py)
und [Sicherungslogik](wolf_pushpull/settings.py) mit Lesemaske `0x55`
und Schreibmaske `0xAA`. Leserechte garantieren keine Antwort für jeden Platz.

- **18 IDs in HA** ergeben 22 Bedienelemente, da 129 und 901–903 je zwei
  Grenzen haben. Die PP30-Einstellungen gelten gemeinsam an der RLS-K.
- **26 IDs in der CLI** umfassen auch die eingeschränkte Wiederherstellung.
  **Restore** übernimmt zulässige Unterschiede aus einer gültigen Sicherung.
  Es gibt keinen freien Schreibbefehl für beliebige IDs. 400 bleibt gesperrt.
- **28 verschiedene IDs** haben mindestens einen Schreibweg. Bei 190 weiteren
  IDs mit Schreibbit bietet das Projekt keinen Schreibweg.
- **Sicherung** beschreibt die Aufnahme in Config v3. **Gruppe** benennt
  Diagnosebefehle. Sub-IDs beginnen bei 0. Bei den Katalogtabellen 50–59
  und 62–65 steht die Platzanzahl nicht für angeschlossene Geräte.
  Für 250 ist die gemessene Einheit ergänzt.

## IDs 0–99

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 1 | `Identifikation` | R · 85 | – | – | String | 1 | – | – | info |
| 2 | `V0` | R · 85 | – | – | UInt8 | 1 | – | – | info |
| 3 | `V1` | R · 85 | – | – | UInt8 | 1 | – | – | info |
| 4 | `FlashCmd` | R/W* · 255 | – | – | UInt32 | 1 | – | – | – |
| 28 | `ResetDevice` | R/W* · 255 | – | – | UInt32 | 1 | – | – | – |
| 29 | `StartBootloader` | R/W* · 255 | – | – | UInt32 | 1 | – | – | – |
| 31 | `EthMacAdr` | R/W* · 255 | – | – | UInt8 | 6 | – | – | – |
| 35 | `DeviceProductId` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 36 | `DeviceHardwareVersion` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 37 | `DeviceGUID` | R/W* · 255 | – | – | UInt32 | 2 | – | – | info |
| 38 | `DeviceSerialNumber` | R/W* · 255 | – | – | String | 1 | – | – | info |
| 39 | `FirmwareIdentification` | R/W* · 255 | – | – | String | 1 | – | – | info |
| 40 | `FirmwareVersionHigh` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 41 | `FirmwareVersionLow` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 42 | `FirmwareChecksum` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 43 | `FirmwareSize` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 44 | `FirmwareUpdateDateTime` | R/W* · 255 | – | – | UInt32 | 1 | – | – | info |
| 50 | `ParaCount` | R · 85 | – | – | Int32 | 282 | – | – | – |
| 51 | `ParaId` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 52 | `GroupId` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 53 | `Name` | R · 85 | – | – | String | 282 | – | – | – |
| 54 | `Description` | R · 85 | – | – | String | 282 | – | – | – |
| 55 | `Format` | R · 85 | – | – | String | 282 | – | – | – |
| 56 | `Access` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 57 | `DataType` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 58 | `SubIdCount` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 59 | `StoreLocation` | R · 85 | – | – | UInt16 | 282 | – | – | – |
| 62 | `GroupCount` | R · 85 | – | – | Int32 | 1 | – | – | – |
| 63 | `GroupGroupId` | R · 85 | – | – | UInt16 | 65535 | – | – | – |
| 64 | `GroupParent` | R · 85 | – | – | UInt16 | 65535 | – | – | – |
| 65 | `GroupName` | R · 85 | – | – | String | 65535 | – | – | – |
| 66 | `MinMaxDefValue` | R/W* · 255 | – | – | Float32 | 4 | – | – | – |
| 67 | `StrAccessIdx` | R · 85 | – | – | UInt32 | 1 | – | – | – |
| 92 | `FaultInfo` | R · 85 | – | – | UInt32 | 5 | – | – | errors |

## IDs 100–199

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 100 | `LuftWechselIntervall` | R/W* · 255 | – | – | Int32 | 5 | s | Erweitert | timers |
| 103 | `LuftWechselIntervallTwist` | R/W* · 255 | – | – | Int32 | 5 | s | Erweitert | timers |
| 104 | `PPB30Betriebsmodus` | R/W* · 255 | Auswahl | Restore | UInt16 | 1 | – | IBS | twinunit |
| 105 | `PPB30SensorFunktion` | R/W* · 255 | Auswahl | Restore | UInt16 | 1 | – | IBS | twinunit |
| 106 | `PPB30EingangFunktion` | R/W* · 255 | Auswahl | Restore | UInt32 | 1 | – | IBS | twinunit |
| 107 | `PPB30FeuchteIstwert` | R/W* · 255 | – | – | Float32 | 3 | %rF | – | sensors, twinunit |
| 108 | `PPB30TemperaturIstwert` | R/W* · 255 | – | – | Float32 | 3 | °C | – | sensors, twinunit |
| 109 | `LuftstufenZuluftTastgradPPB30_Fan1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 110 | `LuftstufenAbluftTastgradPPB30_Fan1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 111 | `LuftstufenZuluftTastgradPPB30_Fan2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 112 | `LuftstufenAbluftTastgradPPB30_Fan2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 113 | `DisbalanceLuftstufenZuluftTastgradPPB30_Fan1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 114 | `DisbalanceLuftstufenAbluftTastgradPPB30_Fan1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 115 | `DisbalanceLuftstufenZuluftTastgradPPB30_Fan2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 116 | `DisbalanceLuftstufenAbluftTastgradPPB30_Fan2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 117 | `LuftWechselIntervallPPB30` | R/W* · 255 | – | – | Int32 | 5 | s | Erweitert | timers |
| 118 | `PPB30ErrorId` | R/W* · 255 | – | – | UInt16 | 3 | – | – | bus, errors, twinunit |
| 119 | `PPB30ErrorSubId` | R/W* · 255 | – | – | UInt16 | 3 | – | – | bus, errors, twinunit |
| 120 | `PPB30InAbluftBetrieb` | R/W* · 255 | – | – | UInt16 | 3 | – | – | twinunit |
| 121 | `EntfeuchtungEinschaltverzeogerungPPB30` | R/W* · 255 | Zahl | Restore | Int32 | 1 | s | IBS | timers, twinunit |
| 122 | `EntfeuchtungNachlaufzeitPPB30` | R/W* · 255 | – | – | Int32 | 1 | min | Erweitert | timers, twinunit |
| 124 | `EntfeuchtungVerzoegerungRestzeit` | R/W* · 255 | – | – | Int32 | 3 | ms | – | timers, twinunit |
| 125 | `EntfeuchtungNachlaufRestzeit` | R/W* · 255 | – | – | Int32 | 3 | ms | – | timers, twinunit |
| 127 | `PPB30AktuellerTastgradFan1` | R · 85 | – | – | Float32 | 3 | % | – | fans, twinunit |
| 128 | `PPB30AktuellerTastgradFan2` | R · 85 | – | – | Float32 | 3 | % | – | fans, twinunit |
| 129 | `SchwellwertFeuchtePPB30` | R/W* · 255 | Zahl | Restore | UInt16 | 2 | %rF | IBS | twinunit |
| 130 | `DigitaleingangPPB30` | R · 85 | – | – | Int32 | 3 | – | – | twinunit |
| 132 | `LuftstufeMaxRestzeitPPB30` | R/W* · 255 | – | – | Int32 | 3 | ms | – | timers, twinunit |
| 133 | `DauerLuftstufePPB30` | R/W* · 255 | Zahl | Restore | Int32 | 1 | min | IBS | timers, twinunit |
| 134 | `PPB30FeuchteKorrigiert` | R/W* · 255 | – | – | Float32 | 3 | %rF | – | sensors, twinunit |
| 135 | `FeuchteSensorAuswertung` | R/W* · 255 | – | – | Float32 | 3 | %rF | – | sensors, twinunit |
| 136 | `TemperaturSensorAuswertung` | R/W* · 255 | – | – | Float32 | 3 | °C | – | sensors, twinunit |
| 137 | `PPB30_StatusInfo` | R/W* · 255 | – | – | UInt32 | 3 | – | – | bus, fans, twinunit |
| 138 | `NotabschaltungPPB30` | R · 85 | – | – | UInt8 | 1 | – | – | errors, twinunit |
| 140 | `AnzahlVentilatoren` | R/W* · 255 | – | Restore | Int16 | 1 | – | IBS | fans, info |
| 141 | `PPB30System` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | twinunit |
| 152 | `LuftstufeAusFreigabe` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | – |
| 153 | `LuftstufeDauer` | R/W* · 255 | Zahl | Restore | Int32 | 1 | min | IBS | timers |
| 156 | `VentilatorNullpunkt` | R/W* · 255 | – | – | Float32 | 1 | % | Erweitert | – |
| 160 | `LuftstufenZuluftTastgradFan1_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 161 | `LuftstufenZuluftTastgradFan1_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 162 | `LuftstufenZuluftTastgradFan1_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 163 | `LuftstufenZuluftTastgradFan1_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 164 | `LuftstufenZuluftTastgradFan1_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 165 | `LuftstufenAbluftTastgradFan1_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 166 | `LuftstufenAbluftTastgradFan1_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 167 | `LuftstufenAbluftTastgradFan1_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 168 | `LuftstufenAbluftTastgradFan1_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 169 | `LuftstufenAbluftTastgradFan1_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 170 | `LuftstufenZuluftTastgradFan2_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 171 | `LuftstufenZuluftTastgradFan2_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 172 | `LuftstufenZuluftTastgradFan2_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 173 | `LuftstufenZuluftTastgradFan2_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 174 | `LuftstufenZuluftTastgradFan2_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 175 | `LuftstufenAbluftTastgradFan2_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 176 | `LuftstufenAbluftTastgradFan2_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 177 | `LuftstufenAbluftTastgradFan2_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 178 | `LuftstufenAbluftTastgradFan2_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 179 | `LuftstufenAbluftTastgradFan2_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 180 | `LuftstufenZuluftTastgradFan1_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 181 | `LuftstufenAbluftTastgradFan1_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 182 | `LuftstufenZuluftTastgradFan2_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 183 | `LuftstufenAbluftTastgradFan2_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 184 | `LuftstufenZuluftTastgradFan1_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 185 | `LuftstufenAbluftTastgradFan1_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 186 | `LuftstufenZuluftTastgradFan2_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 187 | `LuftstufenAbluftTastgradFan2_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 188 | `LuftstufenZuluftTastgradFan1_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 189 | `LuftstufenAbluftTastgradFan1_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 190 | `LuftstufenZuluftTastgradFan2_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 191 | `LuftstufenAbluftTastgradFan2_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |

## IDs 200–299

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 200 | `Betriebsart` | R/W* · 255 | – | – | UInt16 | 1 | – | – | fans |
| 201 | `Luftstufe` | R/W* · 255 | – | – | UInt16 | 1 | – | – | fans |
| 202 | `Luftrichtung` | R/W* · 255 | – | – | UInt16 | 1 | – | – | fans |
| 203 | `FilterReset` | R/W* · 255 | – | – | UInt16 | 1 | – | – | – |
| 204 | `SensorBetriebAktiv` | R/W* · 255 | – | – | UInt16 | 2 | – | Erweitert | – |
| 205 | `BetriebsartPara` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | fans |
| 206 | `LuftstufePara` | R/W* · 255 | Lüfter | set/on/off | UInt16 | 1 | – | Erweitert | fans, twinunit |
| 207 | `AktLuftStufe` | R · 85 | – | – | UInt8 | 1 | – | – | fans, twinunit |
| 208 | `LuftstufeMaxAktivieren` | R/W* · 213 | Schalter | – | UInt8 | 1 | – | – | timers |
| 209 | `LuftstufeNachtAktivieren` | R/W* · 213 | Schalter | – | UInt8 | 1 | – | – | timers |
| 250 | `LuftrichtungRestzeit` | R/W* · 255 | – | – | Int32 | 1 | ms (Katalog 1/10 s) | – | fans, timers |
| 252 | `LuftstufeAusRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 253 | `LuftstufeMaxRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 254 | `TastgradSollwert` | R/W* · 255 | – | – | Float32 | 2 | % | – | fans |
| 255 | `AktuellerTastgrad` | R · 85 | – | – | Float32 | 2 | % | – | fans |
| 257 | `FilterRestlaufzeit` | R/W* · 255 | – | – | Int32 | 1 | Tag(e) | – | filter |
| 258 | `FilterAbgelaufen` | R · 85 | – | – | UInt16 | 1 | – | – | filter |
| 259 | `ExternerDigitaleingang` | R · 85 | – | – | Int32 | 1 | – | – | – |
| 260 | `NachtruheRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 262 | `DisbalanceVerzoegerungRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 263 | `DisbalanceNachlaufRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 264 | `DisbalanceAktiv` | R · 85 | – | – | UInt16 | 1 | – | – | fans |
| 265 | `SensorBetriebManuellAusRestzeit` | R/W* · 255 | – | – | Int32 | 1 | (1/10)s | – | timers |
| 266 | `IstwertFeuchte` | R/W* · 255 | – | – | Float32 | 4 | %rF | – | sensors |
| 267 | `IstwertCo2` | R/W* · 255 | – | – | UInt16 | 4 | ppm | – | sensors |
| 268 | `IstwertVoc` | R/W* · 255 | – | – | Int32 | 4 | ppm | – | sensors |
| 269 | `IstwertFeuchteSensorIntern` | R/W* · 255 | – | – | Float32 | 1 | %rF | – | sensors |
| 270 | `IstwertTemperaturSensorIntern` | R/W* · 255 | – | – | Float32 | 1 | °C | – | sensors |
| 271 | `SensorStatusWort` | R/W* · 255 | – | – | UInt16 | 4 | – | – | sensors |
| 272 | `SensorLinearFaktor` | R/W* · 255 | – | – | Float32 | 1 | % | – | sensors |
| 273 | `ErrorCode` | R/W* · 255 | – | – | UInt16 | 2 | – | – | errors |
| 274 | `ModbusSensorFeuchte` | R/W* · 255 | – | – | UInt16 | 1 | %rF | – | sensors |
| 275 | `ModbusSensorLQ` | R/W* · 255 | – | – | UInt16 | 1 | ppm | – | sensors |
| 276 | `SensorLinearFaktorMaster` | R/W* · 255 | – | – | Float32 | 1 | % | – | sensors |
| 277 | `MasterSensorBetriebVerfuegbar` | R/W* · 255 | – | – | UInt16 | 1 | – | – | sensors |
| 278 | `SteigungVentilatoren` | R/W* · 255 | – | – | Float32 | 1 | %/ms | Erweitert | – |
| 280 | `EingangInvertieren` | R/W* · 255 | – | – | Int32 | 1 | – | Erweitert | – |
| 281 | `FeuchteSensorInternKorrigiert` | R/W* · 255 | – | – | Float32 | 1 | %rF | – | sensors |
| 282 | `TemperaturSensorInternKorrigiert` | R/W* · 255 | – | – | Float32 | 1 | °C | – | sensors |
| 283 | `LuftstufeAusAktiv` | R/W* · 255 | – | – | Int32 | 1 | – | – | fans |
| 284 | `LuftstufeAusAktivMaster` | R/W* · 255 | – | – | Int32 | 1 | – | – | fans |
| 285 | `LuftstufeAusAktivSlaves` | R/W* · 255 | – | – | Int32 | 3 | – | – | bus, fans |
| 286 | `LeistungsteilSlaveErrorId` | R/W* · 255 | – | – | UInt16 | 3 | – | – | bus, errors |
| 287 | `LeistungsteilSlaveErrorSubId` | R/W* · 255 | – | – | UInt16 | 3 | – | – | bus, errors |
| 288 | `TastgradTestwert` | R/W* · 255 | – | – | Float32 | 2 | % | – | – |
| 289 | `TestModeTimer` | R/W* · 255 | – | – | Int32 | 1 | ms | – | – |
| 290 | `QuerlueftungUmdrehen` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | fans |
| 291 | `IstwertTemperatur` | R/W* · 255 | – | – | Float32 | 4 | °C | – | sensors |

## IDs 300–399

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 300 | `ErrorFlag` | R · 85 | – | – | UInt8 | 1 | – | – | errors |
| 301 | `ActualErrorId` | R · 85 | – | – | UInt16 | 1 | – | – | errors |
| 302 | `ActualErrorSubId` | R · 85 | – | – | UInt16 | 1 | – | – | errors |
| 303 | `ActualErrorSeverity` | R · 85 | – | – | UInt16 | 1 | – | – | errors |
| 304 | `ActualErrorText` | R · 85 | – | – | String | 1 | – | – | errors |
| 305 | `ActualErrorComment` | R · 85 | – | – | String | 1 | – | – | errors |
| 306 | `ActualErrorFile` | R · 85 | – | – | String | 1 | – | – | errors |
| 307 | `ActualErrorLine` | R · 85 | – | – | UInt32 | 1 | – | – | errors |
| 313 | `ErrorReset` | R/W* · 255 | – | – | UInt8 | 1 | – | – | – |
| 314 | `ActErrorCode` | R/W* · 255 | – | – | UInt16 | 1 | – | – | errors |
| 350 | `FilterStandzeit` | R/W* · 255 | Zahl | Restore | Int32 | 1 | Monat(e) | IBS | filter |

## IDs 400–499

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 400 | `ExternerEingangAuswahl` | R/W* · 255 | – | – | UInt32 | 1 | – | IBS | – |
| 401 | `NachtruheZeit` | R/W* · 255 | Zahl | Restore | Int32 | 1 | min | IBS | timers |
| 402 | `DisbalanceVerzoegerung` | R/W* · 255 | – | – | UInt16 | 1 | s | Erweitert | timers |
| 403 | `DisbalanceNachlaufzeit` | R/W* · 255 | – | Restore | UInt16 | 1 | min | IBS | timers |
| 410 | `DisbalanceLuftstufenZuluftTastgradFan1_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 411 | `DisbalanceLuftstufenZuluftTastgradFan1_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 412 | `DisbalanceLuftstufenZuluftTastgradFan1_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 413 | `DisbalanceLuftstufenZuluftTastgradFan1_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 414 | `DisbalanceLuftstufenZuluftTastgradFan1_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 415 | `DisbalanceLuftstufenAbluftTastgradFan1_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 416 | `DisbalanceLuftstufenAbluftTastgradFan1_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 417 | `DisbalanceLuftstufenAbluftTastgradFan1_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 418 | `DisbalanceLuftstufenAbluftTastgradFan1_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 419 | `DisbalanceLuftstufenAbluftTastgradFan1_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 420 | `DisbalanceLuftstufenZuluftTastgradFan2_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 421 | `DisbalanceLuftstufenZuluftTastgradFan2_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 422 | `DisbalanceLuftstufenZuluftTastgradFan2_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 423 | `DisbalanceLuftstufenZuluftTastgradFan2_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 424 | `DisbalanceLuftstufenZuluftTastgradFan2_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 425 | `DisbalanceLuftstufenAbluftTastgradFan2_1` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 426 | `DisbalanceLuftstufenAbluftTastgradFan2_2` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 427 | `DisbalanceLuftstufenAbluftTastgradFan2_3` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 428 | `DisbalanceLuftstufenAbluftTastgradFan2_4` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 429 | `DisbalanceLuftstufenAbluftTastgradFan2_5` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 430 | `DisbalanceLuftstufenZuluftTastgradFan1_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 431 | `DisbalanceLuftstufenAbluftTastgradFan1_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 432 | `DisbalanceLuftstufenZuluftTastgradFan2_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 433 | `DisbalanceLuftstufenAbluftTastgradFan2_6` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 434 | `DisbalanceLuftstufenZuluftTastgradFan1_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 435 | `DisbalanceLuftstufenAbluftTastgradFan1_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 436 | `DisbalanceLuftstufenZuluftTastgradFan2_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 437 | `DisbalanceLuftstufenAbluftTastgradFan2_7` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 438 | `DisbalanceLuftstufenZuluftTastgradFan1_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 439 | `DisbalanceLuftstufenAbluftTastgradFan1_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 440 | `DisbalanceLuftstufenZuluftTastgradFan2_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 441 | `DisbalanceLuftstufenAbluftTastgradFan2_8` | R/W* · 255 | – | – | Float32 | 5 | % | Kennlinie | – |
| 450 | `LedHelligkeit` | R/W* · 255 | Zahl | Restore | UInt16 | 1 | – | IBS | – |
| 451 | `LedHelligkeitAus` | R/W* · 255 | Zahl | Restore | UInt16 | 1 | – | IBS | – |
| 452 | `LedAutoAus` | R/W* · 255 | Zahl | Restore | UInt16 | 1 | min | IBS | timers |
| 453 | `InputState` | R/W* · 255 | – | – | Int8 | 4 | – | – | – |
| 454 | `LedAutoAusTimer` | R/W* · 255 | – | – | Int32 | 1 | ms | – | timers |

## IDs 500–599

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 500 | `Betriebsstunden` | R · 85 | – | – | Int32 | 7 | h | – | hours |
| 502 | `BetriebsstundenGesamt` | R · 85 | – | – | Int32 | 7 | h | – | hours |
| 503 | `BetriebsstundenAnzeigeTage` | R · 85 | – | – | UInt16 | 7 | d | – | hours |
| 504 | `BetriebsstundenAnzeigeStunden` | R · 85 | – | – | UInt16 | 7 | h | – | hours |
| 505 | `BetriebsstundenReset` | R/W* · 255 | – | – | UInt16 | 1 | – | – | – |

## IDs 600–699

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 600 | `ModbusKommunikationAktiviert` | R/W* · 192 | – | nur Aus | UInt16 | 1 | – | IBS | bus, info, twinunit |
| 601 | `ModbusAddress` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | bus |
| 602 | `ModbusBaudrateKonfig` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | bus |
| 603 | `ModbusOkPackets` | R · 85 | – | – | UInt16 | 1 | – | – | bus |
| 604 | `ModbusErrors` | R · 85 | – | – | UInt16 | 1 | – | – | bus |
| 605 | `ModbusResetMonitor` | R/W* · 255 | – | – | UInt16 | 1 | – | – | – |
| 606 | `ModbusLastRxPacket` | R · 85 | – | – | UInt8 | 16 | – | – | bus |
| 608 | `ModbusErrorReset` | R/W* · 213 | – | – | UInt8 | 1 | – | – | – |

## IDs 800–899

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 800 | `BusErrorCounter` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 801 | `BusNoResponseCounter` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 802 | `BusParameterMismatch` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 805 | `BusLastErrorParaId` | R · 85 | – | – | Int32 | 1 | – | – | bus |
| 806 | `BusLastErrorSlaveAdr` | R · 85 | – | – | Int32 | 1 | – | – | bus |
| 810 | `SerialBusMasterState` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 811 | `SerialBusActSlaveAdr` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 812 | `SerialBusActSlaveParaId` | R · 85 | – | – | UInt32 | 1 | – | – | bus |
| 820 | `SerialBusAddress` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | bus |
| 821 | `SerialBusMasterMode` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | bus |
| 822 | `ParameterTransferRequest` | R · 85 | – | – | UInt16 | 4 | – | – | – |

## IDs 900–999

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 900 | `AnzahlSensoren` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | sensors |
| 901 | `SchwellwertFeuchte` | R/W* · 255 | Zahl | Restore | UInt16 | 2 | %rF | IBS | – |
| 902 | `SchwellwertCo2` | R/W* · 255 | Zahl | Restore | UInt16 | 2 | ppm | IBS | – |
| 903 | `SchwellwertVoc` | R/W* · 255 | Zahl | Restore | UInt16 | 2 | ppm | IBS | – |
| 904 | `SensorInternEnable` | R/W* · 255 | – | – | UInt16 | 1 | – | Erweitert | sensors |
| 905 | `KonfigurationSensoren` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | info, sensors |
| 950 | `NtcSpannung` | R · 85 | – | – | Float32 | 1 | mV | – | sensors |
| 951 | `NtcWiderstand` | R · 85 | – | – | Float32 | 1 | Ohm | – | sensors |
| 952 | `NtcTemperatur` | R · 85 | – | – | Float32 | 1 | °C | – | sensors |
| 953 | `SensorTemperaturWarnung` | R/W* · 255 | – | – | UInt16 | 1 | – | – | errors, sensors |
| 954 | `NtcTestSpannung` | R/W* · 213 | – | – | Float32 | 1 | mV | – | – |

## IDs 1000–1099

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 1000 | `SysMsg` | R · 85 | – | – | String | 5 | – | – | – |

## IDs 1200–1299

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 1200 | `EnOceanEnable` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | filter, info |
| 1201 | `LeistungsteilAnzahl` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | bus, fans, info |
| 1202 | `PPB30Anzahl` | R/W* · 255 | – | Restore | UInt16 | 1 | – | IBS | bus, fans, info, twinunit |

## IDs 1500–1599

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 1501 | `EnOceanLearnMode` | R/W* · 240 | – | – | UInt8 | 1 | – | – | – |
| 1502 | `EnOceanTeachID` | R/W* · 240 | – | – | UInt32 | 1 | – | – | – |
| 1503 | `EnOceanTeachRORG` | R/W* · 240 | – | – | UInt8 | 1 | – | – | – |
| 1504 | `EnOceanTeachFunc` | R/W* · 240 | – | – | UInt8 | 1 | – | – | – |
| 1505 | `EnOceanTeachTyp` | R/W* · 240 | – | – | UInt8 | 1 | – | – | – |
| 1506 | `EnOceanTeachRoom` | R/W* · 240 | – | – | UInt8 | 1 | – | – | – |
| 1507 | `EnOceanDeviceID` | R/W* · 240 | – | – | UInt32 | 8 | – | Erweitert | – |
| 1508 | `EnOceanDeviceRORG` | R/W* · 240 | – | – | UInt8 | 8 | – | Erweitert | – |
| 1509 | `EnOceanDeviceFunc` | R/W* · 240 | – | – | UInt8 | 8 | – | Erweitert | – |
| 1510 | `EnOceanDeviceTyp` | R/W* · 240 | – | – | UInt8 | 8 | – | Erweitert | – |
| 1511 | `EnOceanDeviceRoom` | R/W* · 240 | – | – | UInt8 | 8 | – | Erweitert | – |
| 1512 | `EnOceanDeviceStatus` | R/W* · 240 | – | – | UInt8 | 8 | – | – | – |
| 1513 | `EnOceanDeviceValue1` | R/W* · 240 | – | – | Float32 | 8 | – | – | – |
| 1514 | `EnOceanDeviceValue2` | R/W* · 240 | – | – | Float32 | 8 | – | – | – |
| 1515 | `EnOceanDeviceMeasurements` | R/W* · 240 | – | – | UInt8 | 8 | – | – | – |
| 1516 | `EnOcean_Co2Values` | R/W* · 240 | – | – | Float32 | 8 | ppm | – | – |
| 1517 | `EnOcean_RhValues` | R/W* · 240 | – | – | Float32 | 8 | %rF | – | – |
| 1518 | `EnOcean_VocValues` | R/W* · 240 | – | – | Float32 | 8 | ppm | – | – |
| 1523 | `EnOcean_TeachInReset` | R/W* · 208 | – | – | UInt8 | 1 | – | – | – |
| 1524 | `EnOcean_TeachInAck` | R/W* · 208 | – | – | UInt8 | 1 | – | – | – |
| 1525 | `EnOcean_TeachOutDevice` | R/W* · 208 | – | – | UInt8 | 1 | – | – | – |
| 1526 | `EnOcean_ChangeRoom` | R/W* · 208 | – | – | UInt8 | 8 | – | – | – |
| 1527 | `ButtonPushStack` | R/W* · 255 | – | – | UInt16 | 4 | – | – | – |
| 1528 | `EnOceanPP45MasterId` | R · 80 | – | – | UInt32 | 4 | – | Erweitert | – |
| 1529 | `EnOcean_FilterAbgelaufen_PP45` | R · 80 | – | – | UInt32 | 4 | – | – | filter |
| 1530 | `EnOcean_FehlerNummer_PP45` | R · 80 | – | – | UInt32 | 4 | – | – | – |
| 1531 | `EnOcean_FilterRestlaufzeit_PP45` | R · 80 | – | – | UInt32 | 4 | – | – | filter |
| 1532 | `EnOcean_SensorVerfuegbar_PP45` | R/W* · 240 | – | – | UInt32 | 4 | – | – | – |
| 1533 | `EnOcean_LinearFaktor_PP45` | R/W* · 240 | – | – | Float32 | 4 | – | – | – |
| 1534 | `EnOceanPP45MasterTeachInCmd` | R/W* · 240 | – | – | UInt32 | 1 | – | – | – |
| 1535 | `EnOceanPPB30MasterTeachInCmd` | R/W* · 240 | – | – | UInt32 | 1 | – | – | – |
| 1536 | `EnOceanPPB30MasterId` | R · 80 | – | – | UInt32 | 4 | – | Erweitert | – |
| 1537 | `EnOcean_FilterAbgelaufen_PPB30` | R · 80 | – | – | UInt32 | 4 | – | – | filter |
| 1538 | `EnOcean_FehlerNummer_PPB30` | R · 80 | – | – | UInt32 | 4 | – | – | – |
| 1539 | `EnOcean_FilterRestlaufzeit_PPB30` | R · 80 | – | – | UInt32 | 4 | – | – | filter |
| 1540 | `EnOcean_LinearFaktor_PPB30` | R/W* · 240 | – | – | Float32 | 4 | – | – | – |
| 1541 | `EnOcean_Disbalance_PPB30` | R/W* · 240 | – | – | UInt32 | 4 | – | – | – |

## IDs 6000–6099

| ID | Firmwarebezeichnung | USB · Code | HA setzt | CLI setzt | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---|---|---|---:|---|---|---|
| 6000 | `PP45_SoftwareVersion` | R/W* · 192 | – | – | UInt16 | 2 | – | – | info |
