"""Gemeinsame Schreibregeln für die manuelle Stufe der RLS-K."""

import struct
import time

from .protocol import exchange
from .values import scalar


def set_level(dev, select_target, report):
    """Ermittle das Ziel erst nach der Vorprüfung. None belässt die Stufe."""

    def get(param, seq, sub=0):
        raw = exchange(dev, param, seq, sub_id=sub)
        value = scalar(param, raw)
        report(f"{param}[{sub}] = {value}")
        return value

    mode = get(200, 1)
    if mode not in (0, 1):
        raise ValueError("Unbekannte Betriebsart. Nichts geschrieben.")
    automatic = get(204, 2, mode)
    boost = get(208, 3)
    night = get(209, 4)
    manual = get(206, 5)
    current = get(207, 6)
    if automatic or boost or night:
        raise ValueError(
            "Sonderbetrieb oder Automatik prüfen. Nichts geschrieben."
        )
    if current > 5 or manual != current:
        raise ValueError(
            "206 und 207 müssen dieselbe Stufe 0–5 melden. Nichts geschrieben."
        )
    level = select_target(current)
    if level is None or level == current:
        return current
    if type(level) is not int or not 0 <= level <= 5:
        raise ValueError("Ungültige Stufe")
    packet = struct.pack("<BBBHHHH54x", 0, 7, 7, 206, 0, 1, level)
    report(f"Einmaliger Schreibversuch auf 206: {current} → {level}")
    try:
        if dev.write(packet) != len(packet):
            report("Unvollständige Übertragung. Prüfe Istwert.")
        else:
            ack = bytes(dev.read(65, 2000))
            if len(ack) == 65 and ack[0] == 0:
                ack = ack[1:]
            if len(ack) != 64 or struct.unpack_from("<BBHHH", ack) != (
                7,
                7,
                206,
                0,
                1,
            ):
                report("Keine passende Quittung. Nur Rücklesen folgt.")
    except OSError as err:
        report(f"Übertragung unklar: {err}. Nur Rücklesen folgt.")
    # Keine Wiederholung des Schreibens, auch bei verlorener Quittung.
    for index, delay in enumerate((0.5, 1, 2)):
        time.sleep(delay)
        try:
            actual = scalar(207, exchange(dev, 207, 8 + index * 2))
            selected = scalar(206, exchange(dev, 206, 9 + index * 2))
        except (ValueError, OSError) as err:
            report(f"Rücklesen fehlgeschlagen: {err}")
            continue
        if actual == selected == level:
            report(f"Stufe {level} zurückgelesen. Bitte am Gerät prüfen.")
            return level
    raise ValueError(
        "Ziel nicht bestätigt. Bitte sofort am Bedienfeld prüfen "
        "und ggf. die vorherige Stufe dort wiederherstellen."
    )
