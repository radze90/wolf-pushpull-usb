"""Gespeicherte Diagnoseaufnahmen ohne USB-Verbindung vergleichen."""

import json
from pathlib import Path

from .groups import DIAGNOSTICS
from .profile import PROFILE
from .settings import address
from .values import interpret, render


def load_snapshot(filename: str) -> tuple[dict, dict]:
    doc = json.loads(Path(filename).read_text(encoding="utf-8"))
    if (
        not isinstance(doc, dict)
        or not isinstance(doc.get("groups"), dict)
        or not isinstance(doc.get("created"), str)
        or not isinstance(doc.get("failed"), list)
        or not doc["groups"]
    ):
        raise ValueError(f"{filename} ist kein Diagnose-Snapshot.")
    rows = {}
    for group, items in doc["groups"].items():
        if group not in DIAGNOSTICS or not isinstance(items, dict):
            raise ValueError(f"Ungültige Diagnosegruppe {group}")
        for key, entry in items.items():
            pid, sub = address(key)
            if (
                pid not in DIAGNOSTICS[group]
                or not 0 <= sub < PROFILE[pid][2]
                or not isinstance(entry, dict)
                or entry.get("datatype") != PROFILE[pid][1]
            ):
                raise ValueError(f"Ungültiger Snapshot-Eintrag {key}")
            if "error" in entry:
                if not isinstance(entry["error"], str):
                    raise ValueError(f"Ungültiger Fehler {key}")
            else:
                raw = entry.get("raw")
                if not isinstance(raw, str) or interpret(
                    pid, bytes.fromhex(raw)
                ) != entry.get("value"):
                    raise ValueError(f"Abweichende Rohdaten {key}")
            if key in rows and rows[key] != entry:
                raise ValueError(f"Widersprüchliche Werte für {key}")
            rows[key] = entry
    if not rows:
        raise ValueError("Leerer Snapshot")
    return doc, rows


def snapshot_diff(old: str, new: str) -> bool:
    before, left = load_snapshot(old)
    after, right = load_snapshot(new)
    print(f"{before['created']} → {after['created']}")
    incomplete = False
    for doc in (before, after):
        missing = sorted(set(DIAGNOSTICS) - doc["groups"].keys())
        if missing or doc["failed"]:
            print(f"Fehlende Gruppen {missing}, Lesefehler {doc['failed']}")
            incomplete = True
    for key in ("38:0", "37:0", "37:1", "6000:0", "6000:1"):
        if (
            key not in left
            or key not in right
            or "error" in left[key]
            or left[key].get("raw") != right[key].get("raw")
        ):
            print("Gerät oder Version abweichend oder unbekannt.")
            incomplete = True
            break
    changed = unchanged = unknown = 0
    for key in sorted(left.keys() | right.keys(), key=address):
        a, b = left.get(key), right.get(key)
        pid, _ = address(key)
        if not a or not b or "error" in a or "error" in b:
            unknown += 1
        elif a["raw"] == b["raw"]:
            unchanged += 1
            continue
        else:
            changed += 1
        # Ältere Snapshots enthalten für Parameter 250 eine falsche Anzeige.
        old_text = render(key, a) if a else "nicht enthalten"
        new_text = render(key, b) if b else "nicht enthalten"
        if old_text == new_text and a and b and "raw" in a and "raw" in b:
            old_text += f" [{a['raw']}]"
            new_text += f" [{b['raw']}]"
        print(f"{key} {PROFILE[pid][0]}  {old_text} → {new_text}")
    print(
        f"{changed} Änderungen, {unknown} ungeklärt, {unchanged} unverändert."
    )
    return incomplete or bool(unknown)
