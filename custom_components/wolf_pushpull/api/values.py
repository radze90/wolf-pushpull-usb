"""Dekodierung und Darstellung der WOLF-Parameterwerte."""

import math
import struct

from .groups import TWIN_STATES
from .profile import PROFILE, WIRE
from .settings import CONFIG, address


def scalar(param, data):
    return struct.unpack_from("<" + WIRE[param], data)[0]


def four_bytes(param: int, data: bytes) -> bytes:
    """Fülle kurze Werte mit Nullen auf, da Restbytes veraltet sein können."""
    size = struct.calcsize("<" + WIRE[param])
    if len(data) < size or size > 4:
        raise ValueError(f"Ungültige Datenbreite für {param}")
    return data[:size].ljust(4, b"\x00")


def text_value(raw: bytes) -> str:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    return "".join(c if c.isprintable() else " " for c in text).rstrip()


def interpret(pid, raw):
    if PROFILE[pid][1] == "String":
        return text_value(raw)
    if len(raw) != struct.calcsize("<" + WIRE[pid]):
        raise ValueError(f"Falsche Datenbreite für {pid}")
    v = scalar(pid, raw)
    if isinstance(v, float) and not math.isfinite(v):
        return str(v)
    return v


def decode_setting(key, raw):
    _, states, limits, unit = CONFIG[key]
    number = scalar(address(key)[0], raw)
    if states:
        return states.get(number), number in states
    low, high, step = limits
    if low <= number <= high and (number - low) % step == 0:
        return f"{number:g}{unit}", True
    return None, False


def render(key: str, item: dict) -> str:
    if "error" in item:
        return "nicht verfügbar (" + item["error"] + ")"
    pid, sub = address(key)
    value = item["value"]
    unit = PROFILE[pid][4]
    if key in CONFIG:
        label, valid = decode_setting(key, bytes.fromhex(item["raw"]))
        if valid:
            return label
    if pid == 137 and value in range(len(TWIN_STATES)):
        return f"{TWIN_STATES[value]} ({value})"
    if pid in (253, 260):
        return f"{value} (Rohwert, Zeitskala ungeprüft)"
    if pid == 250:  # Gemessen in ms, abweichend vom Katalog.
        return f"{value / 1000:.3f} s"
    if unit == "(1/10)s":
        return f"{value / 10:g} s"
    if pid == 300:
        return f"{value} (Fehlerflag)"
    if isinstance(value, float):
        return f"{value:.3f} {unit}".strip()
    return f"{value} {unit}".strip()


def diagnostic_entry(key, sample_data):
    pid, _ = address(key)
    name, dtype, _, _, unit = PROFILE[pid]
    entry = dict(
        sample_data,
        name=name,
        datatype=dtype,
        unit=unit,
        display=render(key, sample_data),
    )
    if pid == 250:
        entry.update(unit="ms", catalog_unit=unit)
        if "value" in entry:
            entry["seconds"] = entry["value"] / 1000
    return entry
