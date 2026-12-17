"""Geräteerkennung, Betriebszustände und laufende Überwachung."""

import json
import math
import struct
import time
from datetime import datetime, timezone

from .groups import (
    DIAGNOSTICS,
    EXTENSIONS,
    PARAMETERS,
    PP45_COUNTS,
    TWIN_SLOTS,
    TWIN_STATES,
)
from .profile import PROFILE, WIRE
from .protocol import exchange, sample
from .values import diagnostic_entry, scalar


def status(dev):
    items = PARAMETERS
    print(f"WOLF USB | {len(items)} Einzelabfragen | Sub-ID 0")
    print("ID    Parameter                         Wert")
    errors = 0
    for index, (param, label) in enumerate(items.items()):
        if index:
            time.sleep(0.1)
        prefix = f"{param:<5} {label:<33}"
        try:
            raw = exchange(dev, param, index % 255 + 1)
        except (TimeoutError, ValueError) as err:
            print(f"{prefix} --  {err}", flush=True)
            errors += 1
            continue
        print(f"{prefix} {scalar(param, raw):>8}", flush=True)
    print(f"{len(items) - errors}/{len(items)} passende Antworten.")
    return errors


def discover(dev, identity, as_json):
    """Nur Lesefunktion 6. Fehlende Antworten niemals als Anzahl 0 werten."""
    rows = []
    issues = []

    def query(label, param, sub=0, *, raw_only=False, choices=None, unit=""):
        row = dict(name=label, parameter=param, sub_id=sub, value=None)
        if rows:
            time.sleep(0.1)
        rows.append(row)
        try:
            raw = exchange(dev, param, len(rows), sub_id=sub)
            size = struct.calcsize("<" + WIRE[param]) if param in WIRE else 8
            row["raw"] = raw[:size].hex(" ")
            if raw_only:
                row["display"] = row["raw"]
                return None
            value = scalar(param, raw)
            if unit:
                if not math.isfinite(value) or (
                    unit == "%" and not 0 < value <= 100
                ):
                    raise ValueError("unplausibler Messwert")
                row["display"] = f"{value:.2f} {unit}".strip() + " (ungeprüft)"
            elif choices is not None:
                if not 0 <= value < len(choices):
                    raise ValueError(f"unbekannter Code {value}")
                row["display"] = str(choices[value])
            else:
                row["display"] = str(value)
            row["value"] = value
            return value
        except (ValueError, OSError) as exc:
            row["error"] = str(exc)
            row["display"] = "unbekannt – " + str(exc)
            issues.append(f"{param}[{sub}]")
            return None

    query("Steuerung (erstes Versionsfeld)", 6000)
    query("Iststufe", 207)
    code = query("PushPull-45 (Konfigurationswert)", 140, choices=PP45_COUNTS)
    extensions = query("Erweiterung / Rolle", 1201, choices=EXTENSIONS)
    twins = query("TwinUnits konfiguriert", 1202, choices=range(4))
    sensors = query(
        "Sensorkonfiguration",
        905,
        choices=(
            "keine",
            "intern",
            "intern + 1 extern",
            "intern + 2 extern",
            "intern + 3 extern",
            "1 extern",
            "2 extern",
            "3 extern",
        ),
    )
    radio = query("EnOcean konfiguriert", 1200, choices=("nein", "ja"))
    modbus = query("Modbus laut Konfiguration", 600, choices=("aus", "ein"))
    notes = [
        "PP45-Anzahl ist eine Einstellung, keine Einzelzählung der Lüfter.",
        "Messwerte und Funkbelegung belegen keine aktuelle Erreichbarkeit.",
    ]
    if modbus == 1 and (
        twins or extensions or radio or sensors in range(2, 8)
    ):
        notes.append("Modbus und Busgeräte aktiv. WOLF-Einstellungen prüfen.")
    if twins:
        query(
            "TwinUnit-Betriebsmodus",
            104,
            choices=("Automatik", "Systembetrieb"),
        )
        for index in range(twins):
            label = f"TwinUnit {index + 1}"
            state = query(label + " Status", 137, index, choices=TWIN_STATES)
            if state == 7:
                notes.append(label + " meldet keine Kommunikation.")
            elif state is not None:
                query(label + " Feuchte", 135, index, unit="%")
    if sensors is not None:
        if 1 <= sensors <= 4:
            query("Feuchte intern", 281, unit="%")
            query("Temperatur intern", 282, unit="°C")
        external = (0, 0, 1, 2, 3, 1, 2, 3)[sensors]
        for index in range(external):
            query(
                f"Externer Sensor {index + 1} (Rohdaten)",
                271,
                index,
                raw_only=True,
            )
    if radio == 1:
        # WOLF liest die Belegung als UInt32, 0 = unbelegter Platz.
        for param, label, size in (
            (1507, "EnOcean", 8),
            (1528, "PP45 RC", 4),
            (1536, "PP30 RC", 4),
        ):
            for index in range(size):
                entry = query(f"{label} Platz {index + 1}", param, index)
                if entry is not None:
                    rows[-1]["display"] = "belegt" if entry else "frei"

    rows.sort(key=lambda row: (row["parameter"], row["sub_id"]))
    report = dict(
        usb=identity,
        pp45_setting=PP45_COUNTS[code] if code is not None else None,
        twin_units=twins,
        extension_code=extensions,
        readings=rows,
        notes=notes,
        incomplete=issues,
    )
    if as_json:
        print(
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        )
    else:
        print(
            f"WOLF PushPull | USB {identity} | Konfiguration und Rückmeldungen"
        )
        for r in rows:
            key = f"{r['parameter']}[{r['sub_id']}]"
            detail = ""
            if r.get("value") is not None and r["parameter"] not in (
                1507,
                1528,
                1536,
            ):
                if str(r["value"]) != r["display"] and isinstance(
                    r["value"], int
                ):
                    detail = f" (Code {r['value']})"
            print(f"{key:10} {r['name']:34} {r['display']}{detail}")
        print(f"{len(rows)} Abfragen, {len(issues)} ungeklärt")
        for note in notes:
            print("Hinweis:", note)
    return bool(issues)


def diagnose_group(session, args):
    """Lies jeden Wert pro Aufruf nur einmal, auch bei mehreren Gruppen."""
    groups = list(DIAGNOSTICS) if args.mode == "snapshot" else [args.mode]
    cache = {}
    failed = []

    def fetch(pid, sub=0):
        k = f"{pid}:{sub}"
        if k not in cache:
            try:
                cache[k] = sample(session, pid, sub)
            except (ValueError, OSError) as exc:
                cache[k] = {"error": str(exc)}
                failed.append(k)
        return cache[k]

    report = {
        "created": datetime.now(timezone.utc).isoformat(),
        "groups": {},
        "note": "Zeitversetzte Abfrage. Sensorbelegung beachten.",
    }
    for group in groups:
        rows = report["groups"][group] = {}
        for pid in DIAGNOSTICS[group]:
            n = PROFILE[pid][2]
            if pid in TWIN_SLOTS:
                total = fetch(1202).get("value")
                if total in range(4):
                    n = total
            if (
                pid in (1529, 1531, 1537, 1539)
                and fetch(1200).get("value") == 0
            ):
                continue
            for sub in range(n):
                key = f"{pid}:{sub}"
                item = fetch(pid, sub)
                rows[key] = diagnostic_entry(key, item)
    report["failed"] = failed
    if args.mode == "snapshot" or args.json:
        print(
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        )
    else:
        print(report["note"])
        for key, row in report["groups"][args.mode].items():
            print(f"{key:9} {row['name']:40} {row['display']}")
    return bool(failed)


def print_monitor_status(session):
    def number(param, sub=0):
        return scalar(param, session.get(param, sub))

    count = number(1202)
    if count > 3:
        raise ValueError("Unbekannte TwinUnit-Anzahl")
    bus = number(600)
    parts = [
        datetime.now().strftime("%H:%M:%S"),
        f"Modbus={bus}",
        f"Soll={number(206)} Ist={number(207)}",
        f"Betriebsart={number(200)}",
        f"Stoß={number(208)} Nacht={number(209)}",
        f"Fehlerflag={number(300)}",
    ]
    for sub in range(count):
        try:
            state = number(137, sub)
            label = (
                TWIN_STATES[state]
                if state < len(TWIN_STATES)
                else f"Code {state}"
            )
            raw = session.get(135, sub)
            humidity = scalar(135, raw)
            text = (
                f"{humidity:.1f} % r.F."
                if 0.1 <= humidity <= 100 and state != 7
                else "unplausibel/fehlt"
            )
            parts.append(f"PP30 #{sub + 1}: {label}, {text}")
        except (ValueError, OSError) as exc:
            parts.append(f"PP30 #{sub + 1}: {exc}")
    if count and bus:
        parts.append("Busdaten evtl. veraltet")
    print(" | ".join(parts), flush=True)
