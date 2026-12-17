"""Konfiguration sichern, vergleichen und kontrolliert wiederherstellen."""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from .profile import PROFILE
from .settings import BUS, CONFIG, FORMAT, SETTINGS, category
from .values import decode_setting, four_bytes, interpret, render


def checksum(data: dict) -> str:
    payload = json.dumps(
        data, sort_keys=True, allow_nan=False, separators=(",", ":")
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def save_backup(data, filename=None, replace=False) -> Path:
    """Ersetze das Ziel erst nach erfolgreicher Prüfung aller Werte."""
    if not filename:
        filename = (
            "wolf-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json"
        )
    path = Path(filename)
    if data["missing"]:
        path = path.with_name(
            path.name
            + ".partial-"
            + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            + ".json"
        )
        replace = False
    if path.exists() and not replace:
        raise ValueError(
            f"{path} existiert bereits. Andere Datei oder --replace wählen."
        )
    if path.is_symlink() or path.suffix.lower() != ".json":
        raise ValueError("Bitte eine reguläre .json-Datei angeben.")
    tmp = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as out:
            tmp = Path(out.name)
            json.dump(
                dict(data, sha256=checksum(data)),
                out,
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
            )
            out.flush()
            os.fsync(out.fileno())
        if load_backup(tmp) != data:
            raise ValueError("Prüfung der gespeicherten Werte fehlgeschlagen.")
        if replace:
            os.replace(tmp, path)
        else:
            os.link(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    print(
        "Teilsicherung:" if data["missing"] else "Sicherung:",
        path.resolve(),
        flush=True,
    )
    return path


def load_backup(filename: str) -> dict:
    """Prüfe Format, Prüfsumme, Datentypen und vollständige Schlüsselliste."""
    doc = json.loads(Path(filename).read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("format") != FORMAT:
        raise ValueError(
            "Nur Sicherungen im Format Config v3 werden unterstützt."
        )
    if doc.pop("sha256", None) != checksum(doc):
        raise ValueError("Backup beschädigt oder verändert.")
    values = doc.get("settings")
    if (
        doc.get("device") != "24a8:0000 PP2x"
        or not isinstance(values, dict)
        or set(values) != set(SETTINGS)
        or not isinstance(doc.get("serial"), str)
    ):
        raise ValueError("Falsches Geräteprofil oder unvollständiger Katalog.")
    for key, entry in values.items():
        pid, _ = SETTINGS[key]
        if (
            not isinstance(entry, dict)
            or entry.get("datatype") != PROFILE[pid][1]
        ):
            raise ValueError(f"Ungültiger Eintrag {key}")
        if "error" in entry:
            if (
                not isinstance(entry["error"], str)
                or "raw" in entry
                or "value" in entry
            ):
                raise ValueError(f"Fehlerhafter Eintrag {key}")
            continue
        if not isinstance(entry.get("raw"), str):
            raise ValueError(f"Rohdaten fehlen: {key}")
        raw = bytes.fromhex(entry["raw"])
        if (
            raw.hex() != entry["raw"]
            or len(raw) > 255
            or interpret(pid, raw) != entry.get("value")
        ):
            raise ValueError(f"Inkonsistente Daten: {key}")
    version = doc.get("version")
    if (
        not isinstance(version, list)
        or len(version) != 2
        or any(type(n) is not int or not 0 <= n <= 65535 for n in version)
        or doc.get("missing") != [k for k in SETTINGS if "error" in values[k]]
    ):
        raise ValueError("Versions- oder Fehlerliste inkonsistent.")
    return doc


def compare(before, after, keys):
    changed, blocked = [], []
    for key in keys:
        left, right = before["settings"][key], after["settings"][key]
        if "error" in left or "error" in right:
            blocked.append(key)
        elif left["raw"] == right["raw"]:
            continue
        elif key in CONFIG and not all(
            decode_setting(key, bytes.fromhex(e["raw"]))[1]
            for e in (left, right)
        ):
            blocked.append(key)
        else:
            changed.append(key)
        pid, _ = SETTINGS[key]
        print(
            f"{key} {PROFILE[pid][0]} ({category(key)}): "
            f"{render(key, left)} → {render(key, right)}  "
            f"[{left.get('raw', '?')} → {right.get('raw', '?')}]"
        )
    print(
        f"{len(changed)} Änderungen, {len(blocked)} ungeklärt, "
        f"{len(keys) - len(changed) - len(blocked)} unverändert."
    )
    return changed, blocked


def diff_docs(before, after):
    if any(before[k] != after[k] for k in ("serial", "version")):
        print("Achtung: Seriennummer oder Versionsdaten weichen ab.")
    _, blocked = compare(before, after, SETTINGS)
    if before["missing"] or after["missing"]:
        print(
            "Achtung: Teilsicherung. Fehlende Werte:",
            sorted(set(before["missing"] + after["missing"])),
        )
        return True
    return bool(blocked)


def show_config(data):
    for key, (pid, _) in SETTINGS.items():
        value = render(key, data["settings"][key])
        print(f"{key:9} {PROFILE[pid][0]:42} {value}")
    print(f"{len(SETTINGS)} Konfigurationswerte")
    if data["missing"]:
        print("Fehlende Werte:", ", ".join(data["missing"]))
    return bool(data["missing"])


def apply_config(session, args, current, previous):
    """Zeige Änderungen vorab und schreibe nur nach expliziter Freigabe."""
    mode = args.mode
    if mode == "modbus":
        keys = [BUS]
        target = dict(current, settings=dict(current["settings"]))
        target["settings"][BUS] = dict(raw="0000", value=0)
        print("Ziel ist der interne Bus bei deaktiviertem Modbus.")
    elif mode == "restore":
        keys, target = SETTINGS, previous
        print("Nur freigegebene IBS-Einstellungen werden übertragen.")
    else:
        raise ValueError("Unbekannter Modus")
    print("Anlage → Ziel")
    changed, blocked = compare(current, target, keys)
    if mode == "restore":
        protected = [
            k
            for k in changed
            if k not in CONFIG
            or k == "400:0"
            or (k == BUS and target["settings"][BUS]["value"] != 0)
        ]
        if protected:
            print("Nur Vergleich, gesperrt:", ", ".join(protected))
            if args.skip_protected:
                changed = [k for k in changed if k not in protected]
                print("Diese Änderungen werden ausgelassen.")
            elif args.apply:
                raise ValueError(
                    "Abbruch. Geschützte Werte mit --skip-protected auslassen."
                )
    if blocked:
        raise ValueError("Ungeklärte Werte. Kein Schreibvorgang.")
    if not changed:
        return
    if not args.apply:
        print("Vorschau. --apply sichert vor dem Schreiben.")
        return
    if current["missing"] or target["missing"]:
        raise ValueError(
            "Keine Schreibfreigabe bei unvollständiger Sicherung."
        )
    if mode == "restore":
        if not current["serial"] or any(
            current[k] != target[k] for k in ("serial", "version")
        ):
            raise ValueError(
                "Seriennummer fehlt oder Gerät/Version weicht ab."
            )
    changed.sort(key=lambda k: k == BUS)
    save_backup(current)
    done = []
    try:
        for key in changed:
            pid, _ = SETTINGS[key]
            session.write_once(
                key,
                four_bytes(
                    pid, bytes.fromhex(current["settings"][key]["raw"])
                ),
                four_bytes(pid, bytes.fromhex(target["settings"][key]["raw"])),
            )
            done.append(key)
    except (ValueError, OSError, KeyboardInterrupt):
        print(
            "Abbruch. Bereits bestätigt:",
            done,
            "Zuletzt versucht:",
            key,
            "Zustand mit config prüfen. Kein automatisches Zurücksetzen.",
        )
        raise
    print("Änderungen bestätigt. Nach erneutem Verbinden nochmals prüfen.")
    if BUS in changed:
        print("Geräte mit discover und twinunit prüfen.")
