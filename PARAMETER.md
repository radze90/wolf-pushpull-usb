# Parameter der WOLF PushPull RLS-K

[Zur Anleitung](README.md)

Die 282 IDs stammen aus dem in [profile.py](wolf_pushpull/profile.py) hinterlegten Geräteprofil. Eine ID kann mehrere Plätze haben. Bei drei Plätzen sind die Sub-IDs 0, 1 und 2. Die Tabellen 50–59 und 62–65 enthalten interne Katalogangaben. Insbesondere 65535 ist hier keine Anzahl angeschlossener Geräte.

Die Spalte **Sicherung** beschreibt die Aufnahme in Config v3. Sie erteilt keine Schreibfreigabe. **Gruppe** benennt die Diagnosebefehle, die diese ID je nach Anlagenbelegung lesen. Die Einheit folgt dem Katalog. Für 250 ist die gemessene Einheit ergänzt.


## IDs 0–99

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 1 | `Identifikation` | String | 1 | – | – | info |
| 2 | `V0` | UInt8 | 1 | – | – | info |
| 3 | `V1` | UInt8 | 1 | – | – | info |
| 4 | `FlashCmd` | UInt32 | 1 | – | – | – |
| 28 | `ResetDevice` | UInt32 | 1 | – | – | – |
| 29 | `StartBootloader` | UInt32 | 1 | – | – | – |
| 31 | `EthMacAdr` | UInt8 | 6 | – | – | – |
| 35 | `DeviceProductId` | UInt32 | 1 | – | – | info |
| 36 | `DeviceHardwareVersion` | UInt32 | 1 | – | – | info |
| 37 | `DeviceGUID` | UInt32 | 2 | – | – | info |
| 38 | `DeviceSerialNumber` | String | 1 | – | – | info |
| 39 | `FirmwareIdentification` | String | 1 | – | – | info |
| 40 | `FirmwareVersionHigh` | UInt32 | 1 | – | – | info |
| 41 | `FirmwareVersionLow` | UInt32 | 1 | – | – | info |
| 42 | `FirmwareChecksum` | UInt32 | 1 | – | – | info |
| 43 | `FirmwareSize` | UInt32 | 1 | – | – | info |
| 44 | `FirmwareUpdateDateTime` | UInt32 | 1 | – | – | info |
| 50 | `ParaCount` | Int32 | 282 | – | – | – |
| 51 | `ParaId` | UInt16 | 282 | – | – | – |
| 52 | `GroupId` | UInt16 | 282 | – | – | – |
| 53 | `Name` | String | 282 | – | – | – |
| 54 | `Description` | String | 282 | – | – | – |
| 55 | `Format` | String | 282 | – | – | – |
| 56 | `Access` | UInt16 | 282 | – | – | – |
| 57 | `DataType` | UInt16 | 282 | – | – | – |
| 58 | `SubIdCount` | UInt16 | 282 | – | – | – |
| 59 | `StoreLocation` | UInt16 | 282 | – | – | – |
| 62 | `GroupCount` | Int32 | 1 | – | – | – |
| 63 | `GroupGroupId` | UInt16 | 65535 | – | – | – |
| 64 | `GroupParent` | UInt16 | 65535 | – | – | – |
| 65 | `GroupName` | String | 65535 | – | – | – |
| 66 | `MinMaxDefValue` | Float32 | 4 | – | – | – |
| 67 | `StrAccessIdx` | UInt32 | 1 | – | – | – |
| 92 | `FaultInfo` | UInt32 | 5 | – | – | errors |

## IDs 100–199

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 100 | `LuftWechselIntervall` | Int32 | 5 | s | Erweitert | timers |
| 103 | `LuftWechselIntervallTwist` | Int32 | 5 | s | Erweitert | timers |
| 104 | `PPB30Betriebsmodus` | UInt16 | 1 | – | IBS | twinunit |
| 105 | `PPB30SensorFunktion` | UInt16 | 1 | – | IBS | twinunit |
| 106 | `PPB30EingangFunktion` | UInt32 | 1 | – | IBS | twinunit |
| 107 | `PPB30FeuchteIstwert` | Float32 | 3 | %rF | – | sensors, twinunit |
| 108 | `PPB30TemperaturIstwert` | Float32 | 3 | °C | – | sensors, twinunit |
| 109 | `LuftstufenZuluftTastgradPPB30_Fan1` | Float32 | 5 | % | Kennlinie | – |
| 110 | `LuftstufenAbluftTastgradPPB30_Fan1` | Float32 | 5 | % | Kennlinie | – |
| 111 | `LuftstufenZuluftTastgradPPB30_Fan2` | Float32 | 5 | % | Kennlinie | – |
| 112 | `LuftstufenAbluftTastgradPPB30_Fan2` | Float32 | 5 | % | Kennlinie | – |
| 113 | `DisbalanceLuftstufenZuluftTastgradPPB30_Fan1` | Float32 | 5 | % | Kennlinie | – |
| 114 | `DisbalanceLuftstufenAbluftTastgradPPB30_Fan1` | Float32 | 5 | % | Kennlinie | – |
| 115 | `DisbalanceLuftstufenZuluftTastgradPPB30_Fan2` | Float32 | 5 | % | Kennlinie | – |
| 116 | `DisbalanceLuftstufenAbluftTastgradPPB30_Fan2` | Float32 | 5 | % | Kennlinie | – |
| 117 | `LuftWechselIntervallPPB30` | Int32 | 5 | s | Erweitert | timers |
| 118 | `PPB30ErrorId` | UInt16 | 3 | – | – | bus, errors, twinunit |
| 119 | `PPB30ErrorSubId` | UInt16 | 3 | – | – | bus, errors, twinunit |
| 120 | `PPB30InAbluftBetrieb` | UInt16 | 3 | – | – | twinunit |
| 121 | `EntfeuchtungEinschaltverzeogerungPPB30` | Int32 | 1 | s | IBS | timers, twinunit |
| 122 | `EntfeuchtungNachlaufzeitPPB30` | Int32 | 1 | min | Erweitert | timers, twinunit |
| 124 | `EntfeuchtungVerzoegerungRestzeit` | Int32 | 3 | ms | – | timers, twinunit |
| 125 | `EntfeuchtungNachlaufRestzeit` | Int32 | 3 | ms | – | timers, twinunit |
| 127 | `PPB30AktuellerTastgradFan1` | Float32 | 3 | % | – | fans, twinunit |
| 128 | `PPB30AktuellerTastgradFan2` | Float32 | 3 | % | – | fans, twinunit |
| 129 | `SchwellwertFeuchtePPB30` | UInt16 | 2 | %rF | IBS | twinunit |
| 130 | `DigitaleingangPPB30` | Int32 | 3 | – | – | twinunit |
| 132 | `LuftstufeMaxRestzeitPPB30` | Int32 | 3 | ms | – | timers, twinunit |
| 133 | `DauerLuftstufePPB30` | Int32 | 1 | min | IBS | timers, twinunit |
| 134 | `PPB30FeuchteKorrigiert` | Float32 | 3 | %rF | – | sensors, twinunit |
| 135 | `FeuchteSensorAuswertung` | Float32 | 3 | %rF | – | sensors, twinunit |
| 136 | `TemperaturSensorAuswertung` | Float32 | 3 | °C | – | sensors, twinunit |
| 137 | `PPB30_StatusInfo` | UInt32 | 3 | – | – | bus, fans, twinunit |
| 138 | `NotabschaltungPPB30` | UInt8 | 1 | – | – | errors, twinunit |
| 140 | `AnzahlVentilatoren` | Int16 | 1 | – | IBS | fans, info |
| 141 | `PPB30System` | UInt16 | 1 | – | Erweitert | twinunit |
| 152 | `LuftstufeAusFreigabe` | UInt16 | 1 | – | IBS | – |
| 153 | `LuftstufeDauer` | Int32 | 1 | min | IBS | timers |
| 156 | `VentilatorNullpunkt` | Float32 | 1 | % | Erweitert | – |
| 160 | `LuftstufenZuluftTastgradFan1_1` | Float32 | 5 | % | Kennlinie | – |
| 161 | `LuftstufenZuluftTastgradFan1_2` | Float32 | 5 | % | Kennlinie | – |
| 162 | `LuftstufenZuluftTastgradFan1_3` | Float32 | 5 | % | Kennlinie | – |
| 163 | `LuftstufenZuluftTastgradFan1_4` | Float32 | 5 | % | Kennlinie | – |
| 164 | `LuftstufenZuluftTastgradFan1_5` | Float32 | 5 | % | Kennlinie | – |
| 165 | `LuftstufenAbluftTastgradFan1_1` | Float32 | 5 | % | Kennlinie | – |
| 166 | `LuftstufenAbluftTastgradFan1_2` | Float32 | 5 | % | Kennlinie | – |
| 167 | `LuftstufenAbluftTastgradFan1_3` | Float32 | 5 | % | Kennlinie | – |
| 168 | `LuftstufenAbluftTastgradFan1_4` | Float32 | 5 | % | Kennlinie | – |
| 169 | `LuftstufenAbluftTastgradFan1_5` | Float32 | 5 | % | Kennlinie | – |
| 170 | `LuftstufenZuluftTastgradFan2_1` | Float32 | 5 | % | Kennlinie | – |
| 171 | `LuftstufenZuluftTastgradFan2_2` | Float32 | 5 | % | Kennlinie | – |
| 172 | `LuftstufenZuluftTastgradFan2_3` | Float32 | 5 | % | Kennlinie | – |
| 173 | `LuftstufenZuluftTastgradFan2_4` | Float32 | 5 | % | Kennlinie | – |
| 174 | `LuftstufenZuluftTastgradFan2_5` | Float32 | 5 | % | Kennlinie | – |
| 175 | `LuftstufenAbluftTastgradFan2_1` | Float32 | 5 | % | Kennlinie | – |
| 176 | `LuftstufenAbluftTastgradFan2_2` | Float32 | 5 | % | Kennlinie | – |
| 177 | `LuftstufenAbluftTastgradFan2_3` | Float32 | 5 | % | Kennlinie | – |
| 178 | `LuftstufenAbluftTastgradFan2_4` | Float32 | 5 | % | Kennlinie | – |
| 179 | `LuftstufenAbluftTastgradFan2_5` | Float32 | 5 | % | Kennlinie | – |
| 180 | `LuftstufenZuluftTastgradFan1_6` | Float32 | 5 | % | Kennlinie | – |
| 181 | `LuftstufenAbluftTastgradFan1_6` | Float32 | 5 | % | Kennlinie | – |
| 182 | `LuftstufenZuluftTastgradFan2_6` | Float32 | 5 | % | Kennlinie | – |
| 183 | `LuftstufenAbluftTastgradFan2_6` | Float32 | 5 | % | Kennlinie | – |
| 184 | `LuftstufenZuluftTastgradFan1_7` | Float32 | 5 | % | Kennlinie | – |
| 185 | `LuftstufenAbluftTastgradFan1_7` | Float32 | 5 | % | Kennlinie | – |
| 186 | `LuftstufenZuluftTastgradFan2_7` | Float32 | 5 | % | Kennlinie | – |
| 187 | `LuftstufenAbluftTastgradFan2_7` | Float32 | 5 | % | Kennlinie | – |
| 188 | `LuftstufenZuluftTastgradFan1_8` | Float32 | 5 | % | Kennlinie | – |
| 189 | `LuftstufenAbluftTastgradFan1_8` | Float32 | 5 | % | Kennlinie | – |
| 190 | `LuftstufenZuluftTastgradFan2_8` | Float32 | 5 | % | Kennlinie | – |
| 191 | `LuftstufenAbluftTastgradFan2_8` | Float32 | 5 | % | Kennlinie | – |

## IDs 200–299

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 200 | `Betriebsart` | UInt16 | 1 | – | – | fans |
| 201 | `Luftstufe` | UInt16 | 1 | – | – | fans |
| 202 | `Luftrichtung` | UInt16 | 1 | – | – | fans |
| 203 | `FilterReset` | UInt16 | 1 | – | – | – |
| 204 | `SensorBetriebAktiv` | UInt16 | 2 | – | Erweitert | – |
| 205 | `BetriebsartPara` | UInt16 | 1 | – | Erweitert | fans |
| 206 | `LuftstufePara` | UInt16 | 1 | – | Erweitert | fans, twinunit |
| 207 | `AktLuftStufe` | UInt8 | 1 | – | – | fans, twinunit |
| 208 | `LuftstufeMaxAktivieren` | UInt8 | 1 | – | – | timers |
| 209 | `LuftstufeNachtAktivieren` | UInt8 | 1 | – | – | timers |
| 250 | `LuftrichtungRestzeit` | Int32 | 1 | ms (Katalog 1/10 s) | – | fans, timers |
| 252 | `LuftstufeAusRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 253 | `LuftstufeMaxRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 254 | `TastgradSollwert` | Float32 | 2 | % | – | fans |
| 255 | `AktuellerTastgrad` | Float32 | 2 | % | – | fans |
| 257 | `FilterRestlaufzeit` | Int32 | 1 | Tag(e) | – | filter |
| 258 | `FilterAbgelaufen` | UInt16 | 1 | – | – | filter |
| 259 | `ExternerDigitaleingang` | Int32 | 1 | – | – | – |
| 260 | `NachtruheRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 262 | `DisbalanceVerzoegerungRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 263 | `DisbalanceNachlaufRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 264 | `DisbalanceAktiv` | UInt16 | 1 | – | – | fans |
| 265 | `SensorBetriebManuellAusRestzeit` | Int32 | 1 | (1/10)s | – | timers |
| 266 | `IstwertFeuchte` | Float32 | 4 | %rF | – | sensors |
| 267 | `IstwertCo2` | UInt16 | 4 | ppm | – | sensors |
| 268 | `IstwertVoc` | Int32 | 4 | ppm | – | sensors |
| 269 | `IstwertFeuchteSensorIntern` | Float32 | 1 | %rF | – | sensors |
| 270 | `IstwertTemperaturSensorIntern` | Float32 | 1 | °C | – | sensors |
| 271 | `SensorStatusWort` | UInt16 | 4 | – | – | sensors |
| 272 | `SensorLinearFaktor` | Float32 | 1 | % | – | sensors |
| 273 | `ErrorCode` | UInt16 | 2 | – | – | errors |
| 274 | `ModbusSensorFeuchte` | UInt16 | 1 | %rF | – | sensors |
| 275 | `ModbusSensorLQ` | UInt16 | 1 | ppm | – | sensors |
| 276 | `SensorLinearFaktorMaster` | Float32 | 1 | % | – | sensors |
| 277 | `MasterSensorBetriebVerfuegbar` | UInt16 | 1 | – | – | sensors |
| 278 | `SteigungVentilatoren` | Float32 | 1 | %/ms | Erweitert | – |
| 280 | `EingangInvertieren` | Int32 | 1 | – | Erweitert | – |
| 281 | `FeuchteSensorInternKorrigiert` | Float32 | 1 | %rF | – | sensors |
| 282 | `TemperaturSensorInternKorrigiert` | Float32 | 1 | °C | – | sensors |
| 283 | `LuftstufeAusAktiv` | Int32 | 1 | – | – | fans |
| 284 | `LuftstufeAusAktivMaster` | Int32 | 1 | – | – | fans |
| 285 | `LuftstufeAusAktivSlaves` | Int32 | 3 | – | – | bus, fans |
| 286 | `LeistungsteilSlaveErrorId` | UInt16 | 3 | – | – | bus, errors |
| 287 | `LeistungsteilSlaveErrorSubId` | UInt16 | 3 | – | – | bus, errors |
| 288 | `TastgradTestwert` | Float32 | 2 | % | – | – |
| 289 | `TestModeTimer` | Int32 | 1 | ms | – | – |
| 290 | `QuerlueftungUmdrehen` | UInt16 | 1 | – | Erweitert | fans |
| 291 | `IstwertTemperatur` | Float32 | 4 | °C | – | sensors |

## IDs 300–399

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 300 | `ErrorFlag` | UInt8 | 1 | – | – | errors |
| 301 | `ActualErrorId` | UInt16 | 1 | – | – | errors |
| 302 | `ActualErrorSubId` | UInt16 | 1 | – | – | errors |
| 303 | `ActualErrorSeverity` | UInt16 | 1 | – | – | errors |
| 304 | `ActualErrorText` | String | 1 | – | – | errors |
| 305 | `ActualErrorComment` | String | 1 | – | – | errors |
| 306 | `ActualErrorFile` | String | 1 | – | – | errors |
| 307 | `ActualErrorLine` | UInt32 | 1 | – | – | errors |
| 313 | `ErrorReset` | UInt8 | 1 | – | – | – |
| 314 | `ActErrorCode` | UInt16 | 1 | – | – | errors |
| 350 | `FilterStandzeit` | Int32 | 1 | Monat(e) | IBS | filter |

## IDs 400–499

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 400 | `ExternerEingangAuswahl` | UInt32 | 1 | – | IBS | – |
| 401 | `NachtruheZeit` | Int32 | 1 | min | IBS | timers |
| 402 | `DisbalanceVerzoegerung` | UInt16 | 1 | s | Erweitert | timers |
| 403 | `DisbalanceNachlaufzeit` | UInt16 | 1 | min | IBS | timers |
| 410 | `DisbalanceLuftstufenZuluftTastgradFan1_1` | Float32 | 5 | % | Kennlinie | – |
| 411 | `DisbalanceLuftstufenZuluftTastgradFan1_2` | Float32 | 5 | % | Kennlinie | – |
| 412 | `DisbalanceLuftstufenZuluftTastgradFan1_3` | Float32 | 5 | % | Kennlinie | – |
| 413 | `DisbalanceLuftstufenZuluftTastgradFan1_4` | Float32 | 5 | % | Kennlinie | – |
| 414 | `DisbalanceLuftstufenZuluftTastgradFan1_5` | Float32 | 5 | % | Kennlinie | – |
| 415 | `DisbalanceLuftstufenAbluftTastgradFan1_1` | Float32 | 5 | % | Kennlinie | – |
| 416 | `DisbalanceLuftstufenAbluftTastgradFan1_2` | Float32 | 5 | % | Kennlinie | – |
| 417 | `DisbalanceLuftstufenAbluftTastgradFan1_3` | Float32 | 5 | % | Kennlinie | – |
| 418 | `DisbalanceLuftstufenAbluftTastgradFan1_4` | Float32 | 5 | % | Kennlinie | – |
| 419 | `DisbalanceLuftstufenAbluftTastgradFan1_5` | Float32 | 5 | % | Kennlinie | – |
| 420 | `DisbalanceLuftstufenZuluftTastgradFan2_1` | Float32 | 5 | % | Kennlinie | – |
| 421 | `DisbalanceLuftstufenZuluftTastgradFan2_2` | Float32 | 5 | % | Kennlinie | – |
| 422 | `DisbalanceLuftstufenZuluftTastgradFan2_3` | Float32 | 5 | % | Kennlinie | – |
| 423 | `DisbalanceLuftstufenZuluftTastgradFan2_4` | Float32 | 5 | % | Kennlinie | – |
| 424 | `DisbalanceLuftstufenZuluftTastgradFan2_5` | Float32 | 5 | % | Kennlinie | – |
| 425 | `DisbalanceLuftstufenAbluftTastgradFan2_1` | Float32 | 5 | % | Kennlinie | – |
| 426 | `DisbalanceLuftstufenAbluftTastgradFan2_2` | Float32 | 5 | % | Kennlinie | – |
| 427 | `DisbalanceLuftstufenAbluftTastgradFan2_3` | Float32 | 5 | % | Kennlinie | – |
| 428 | `DisbalanceLuftstufenAbluftTastgradFan2_4` | Float32 | 5 | % | Kennlinie | – |
| 429 | `DisbalanceLuftstufenAbluftTastgradFan2_5` | Float32 | 5 | % | Kennlinie | – |
| 430 | `DisbalanceLuftstufenZuluftTastgradFan1_6` | Float32 | 5 | % | Kennlinie | – |
| 431 | `DisbalanceLuftstufenAbluftTastgradFan1_6` | Float32 | 5 | % | Kennlinie | – |
| 432 | `DisbalanceLuftstufenZuluftTastgradFan2_6` | Float32 | 5 | % | Kennlinie | – |
| 433 | `DisbalanceLuftstufenAbluftTastgradFan2_6` | Float32 | 5 | % | Kennlinie | – |
| 434 | `DisbalanceLuftstufenZuluftTastgradFan1_7` | Float32 | 5 | % | Kennlinie | – |
| 435 | `DisbalanceLuftstufenAbluftTastgradFan1_7` | Float32 | 5 | % | Kennlinie | – |
| 436 | `DisbalanceLuftstufenZuluftTastgradFan2_7` | Float32 | 5 | % | Kennlinie | – |
| 437 | `DisbalanceLuftstufenAbluftTastgradFan2_7` | Float32 | 5 | % | Kennlinie | – |
| 438 | `DisbalanceLuftstufenZuluftTastgradFan1_8` | Float32 | 5 | % | Kennlinie | – |
| 439 | `DisbalanceLuftstufenAbluftTastgradFan1_8` | Float32 | 5 | % | Kennlinie | – |
| 440 | `DisbalanceLuftstufenZuluftTastgradFan2_8` | Float32 | 5 | % | Kennlinie | – |
| 441 | `DisbalanceLuftstufenAbluftTastgradFan2_8` | Float32 | 5 | % | Kennlinie | – |
| 450 | `LedHelligkeit` | UInt16 | 1 | – | IBS | – |
| 451 | `LedHelligkeitAus` | UInt16 | 1 | – | IBS | – |
| 452 | `LedAutoAus` | UInt16 | 1 | min | IBS | timers |
| 453 | `InputState` | Int8 | 4 | – | – | – |
| 454 | `LedAutoAusTimer` | Int32 | 1 | ms | – | timers |

## IDs 500–599

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 500 | `Betriebsstunden` | Int32 | 7 | h | – | hours |
| 502 | `BetriebsstundenGesamt` | Int32 | 7 | h | – | hours |
| 503 | `BetriebsstundenAnzeigeTage` | UInt16 | 7 | d | – | hours |
| 504 | `BetriebsstundenAnzeigeStunden` | UInt16 | 7 | h | – | hours |
| 505 | `BetriebsstundenReset` | UInt16 | 1 | – | – | – |

## IDs 600–699

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 600 | `ModbusKommunikationAktiviert` | UInt16 | 1 | – | IBS | bus, info, twinunit |
| 601 | `ModbusAddress` | UInt16 | 1 | – | IBS | bus |
| 602 | `ModbusBaudrateKonfig` | UInt16 | 1 | – | IBS | bus |
| 603 | `ModbusOkPackets` | UInt16 | 1 | – | – | bus |
| 604 | `ModbusErrors` | UInt16 | 1 | – | – | bus |
| 605 | `ModbusResetMonitor` | UInt16 | 1 | – | – | – |
| 606 | `ModbusLastRxPacket` | UInt8 | 16 | – | – | bus |
| 608 | `ModbusErrorReset` | UInt8 | 1 | – | – | – |

## IDs 800–899

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 800 | `BusErrorCounter` | UInt32 | 1 | – | – | bus |
| 801 | `BusNoResponseCounter` | UInt32 | 1 | – | – | bus |
| 802 | `BusParameterMismatch` | UInt32 | 1 | – | – | bus |
| 805 | `BusLastErrorParaId` | Int32 | 1 | – | – | bus |
| 806 | `BusLastErrorSlaveAdr` | Int32 | 1 | – | – | bus |
| 810 | `SerialBusMasterState` | UInt32 | 1 | – | – | bus |
| 811 | `SerialBusActSlaveAdr` | UInt32 | 1 | – | – | bus |
| 812 | `SerialBusActSlaveParaId` | UInt32 | 1 | – | – | bus |
| 820 | `SerialBusAddress` | UInt16 | 1 | – | Erweitert | bus |
| 821 | `SerialBusMasterMode` | UInt16 | 1 | – | Erweitert | bus |
| 822 | `ParameterTransferRequest` | UInt16 | 4 | – | – | – |

## IDs 900–999

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 900 | `AnzahlSensoren` | UInt16 | 1 | – | Erweitert | sensors |
| 901 | `SchwellwertFeuchte` | UInt16 | 2 | %rF | IBS | – |
| 902 | `SchwellwertCo2` | UInt16 | 2 | ppm | IBS | – |
| 903 | `SchwellwertVoc` | UInt16 | 2 | ppm | IBS | – |
| 904 | `SensorInternEnable` | UInt16 | 1 | – | Erweitert | sensors |
| 905 | `KonfigurationSensoren` | UInt16 | 1 | – | IBS | info, sensors |
| 950 | `NtcSpannung` | Float32 | 1 | mV | – | sensors |
| 951 | `NtcWiderstand` | Float32 | 1 | Ohm | – | sensors |
| 952 | `NtcTemperatur` | Float32 | 1 | °C | – | sensors |
| 953 | `SensorTemperaturWarnung` | UInt16 | 1 | – | – | errors, sensors |
| 954 | `NtcTestSpannung` | Float32 | 1 | mV | – | – |

## IDs 1000–1099

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 1000 | `SysMsg` | String | 5 | – | – | – |

## IDs 1200–1299

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 1200 | `EnOceanEnable` | UInt16 | 1 | – | IBS | filter, info |
| 1201 | `LeistungsteilAnzahl` | UInt16 | 1 | – | IBS | bus, fans, info |
| 1202 | `PPB30Anzahl` | UInt16 | 1 | – | IBS | bus, fans, info, twinunit |

## IDs 1500–1599

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 1501 | `EnOceanLearnMode` | UInt8 | 1 | – | – | – |
| 1502 | `EnOceanTeachID` | UInt32 | 1 | – | – | – |
| 1503 | `EnOceanTeachRORG` | UInt8 | 1 | – | – | – |
| 1504 | `EnOceanTeachFunc` | UInt8 | 1 | – | – | – |
| 1505 | `EnOceanTeachTyp` | UInt8 | 1 | – | – | – |
| 1506 | `EnOceanTeachRoom` | UInt8 | 1 | – | – | – |
| 1507 | `EnOceanDeviceID` | UInt32 | 8 | – | Erweitert | – |
| 1508 | `EnOceanDeviceRORG` | UInt8 | 8 | – | Erweitert | – |
| 1509 | `EnOceanDeviceFunc` | UInt8 | 8 | – | Erweitert | – |
| 1510 | `EnOceanDeviceTyp` | UInt8 | 8 | – | Erweitert | – |
| 1511 | `EnOceanDeviceRoom` | UInt8 | 8 | – | Erweitert | – |
| 1512 | `EnOceanDeviceStatus` | UInt8 | 8 | – | – | – |
| 1513 | `EnOceanDeviceValue1` | Float32 | 8 | – | – | – |
| 1514 | `EnOceanDeviceValue2` | Float32 | 8 | – | – | – |
| 1515 | `EnOceanDeviceMeasurements` | UInt8 | 8 | – | – | – |
| 1516 | `EnOcean_Co2Values` | Float32 | 8 | ppm | – | – |
| 1517 | `EnOcean_RhValues` | Float32 | 8 | %rF | – | – |
| 1518 | `EnOcean_VocValues` | Float32 | 8 | ppm | – | – |
| 1523 | `EnOcean_TeachInReset` | UInt8 | 1 | – | – | – |
| 1524 | `EnOcean_TeachInAck` | UInt8 | 1 | – | – | – |
| 1525 | `EnOcean_TeachOutDevice` | UInt8 | 1 | – | – | – |
| 1526 | `EnOcean_ChangeRoom` | UInt8 | 8 | – | – | – |
| 1527 | `ButtonPushStack` | UInt16 | 4 | – | – | – |
| 1528 | `EnOceanPP45MasterId` | UInt32 | 4 | – | Erweitert | – |
| 1529 | `EnOcean_FilterAbgelaufen_PP45` | UInt32 | 4 | – | – | filter |
| 1530 | `EnOcean_FehlerNummer_PP45` | UInt32 | 4 | – | – | – |
| 1531 | `EnOcean_FilterRestlaufzeit_PP45` | UInt32 | 4 | – | – | filter |
| 1532 | `EnOcean_SensorVerfuegbar_PP45` | UInt32 | 4 | – | – | – |
| 1533 | `EnOcean_LinearFaktor_PP45` | Float32 | 4 | – | – | – |
| 1534 | `EnOceanPP45MasterTeachInCmd` | UInt32 | 1 | – | – | – |
| 1535 | `EnOceanPPB30MasterTeachInCmd` | UInt32 | 1 | – | – | – |
| 1536 | `EnOceanPPB30MasterId` | UInt32 | 4 | – | Erweitert | – |
| 1537 | `EnOcean_FilterAbgelaufen_PPB30` | UInt32 | 4 | – | – | filter |
| 1538 | `EnOcean_FehlerNummer_PPB30` | UInt32 | 4 | – | – | – |
| 1539 | `EnOcean_FilterRestlaufzeit_PPB30` | UInt32 | 4 | – | – | filter |
| 1540 | `EnOcean_LinearFaktor_PPB30` | Float32 | 4 | – | – | – |
| 1541 | `EnOcean_Disbalance_PPB30` | UInt32 | 4 | – | – | – |

## IDs 6000–6099

| ID | Firmwarebezeichnung | Typ | Plätze | Einheit | Sicherung | Gruppe |
|---:|---|---|---:|---|---|---|
| 6000 | `PP45_SoftwareVersion` | UInt16 | 2 | – | – | info |
