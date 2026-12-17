# Änderungen

## 0.3.1

- Die RLS-K übernimmt die Diagnoseentitäten der Erweiterungen.
- Der Diagnoseverlauf zeigt PP30-Betriebsmodus, Status und Tastgrade
  beider Lüftergruppen für den direkten Vergleich.

## 0.3.0

- Eigenes Gerät für beide PP45-Kanäle und je ein Gerät pro konfigurierter
  Erweiterung. Bisherige eindeutige Entitätskennungen bleiben erhalten.
- Neue Sensoren für PWM, Zeitgeber, PP30, Eingänge, Bus und Fehlercodes.
- Diagnoseexport mit zwölf Abfragen und optionales USB-Debug-Protokoll.
- Alle neuen Parameter sind schreibgeschützt in Home Assistant.

## 0.2.2

- Bei bestätigter Nachtruhe und inaktiver Stoßlüftung erscheint der
  Sonderwert 7 von Parameter 207 als Stufe 0. In allen anderen Fällen
  bleibt der Wert 7 eine Warnung.
- Die HA-Diagnose enthält den Rohwert unter `controller.level_raw`.
  Unbekannte Stufen werden zusammen mit dem Zustand von 209 und 208
  protokolliert. Die Schreibprüfungen bleiben unverändert.

## 0.2.1

- Einzelne fehlende Messwerte lassen andere Entitäten verfügbar.
- Die Diagnose enthält fehlgeschlagene Parameter und den Fehlertyp.

## 0.2.0

- Schalter für Nachtruhe und Stoßlüftung sowie Konfigurationsfelder
  für die RLS-K und gemeinsame TwinUnit-Einstellungen ergänzt.

## 0.1.0

- Erste Home-Assistant-Integration mit USB-Stufensteuerung, Sensoren
  und HACS-Unterstützung.
