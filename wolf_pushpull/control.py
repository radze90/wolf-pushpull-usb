"""Gemeinsame Lüftungsstufe prüfen, speichern und ändern."""

import struct
import time
from pathlib import Path
from tempfile import NamedTemporaryFile

from .protocol import exchange
from .values import scalar

# Im Quellordner bleibt die bisherige Stufendatei erhalten. Bei einer
# Paketinstallation gehört der Zustand ins Benutzerverzeichnis.
_SOURCE = Path(__file__).resolve().parents[1]
_STATE_DIR = _SOURCE if (_SOURCE / "wolf_usb.py").is_file() else Path.home()
MEMORY = _STATE_DIR / ".wolf-24a8-0000-stufe"


def remember(level: int) -> None:
    with NamedTemporaryFile(mode="w", dir=MEMORY.parent, delete=False) as tmp:
        tmp.write(str(level))
    Path(tmp.name).replace(MEMORY)


def change_level(dev, action, level):
    """Prüfe Sonderbetrieb und bestätige den Zielwert über 206 und 207."""

    def get(param, seq, sub=0):
        raw = exchange(dev, param, seq, sub_id=sub)
        value = scalar(param, raw)
        print(f"{param}[{sub}] = {value}", flush=True)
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
    if action == "check":
        print("Vorprüfung bestanden. Keine Änderung.")
        return
    if action == "off":
        level = 0
    elif action == "on":
        if current:
            print("Bereits eingeschaltet. Keine Änderung.")
            return
        saved = MEMORY.read_text().strip() if MEMORY.is_file() else ""
        if saved not in ("1", "2", "3", "4", "5"):
            raise ValueError(
                "Keine gespeicherte Stufe. Bitte set mit Stufe 1–5 verwenden."
            )
        level = int(saved)
    elif action != "set" or level not in range(1, 6):
        raise ValueError("Ungültige Stufe")
    if current == level:
        print("Ziel bereits erreicht. Keine Änderung.")
        return
    if action == "off":
        remember(current)
        print(f"Stufe {current} für on gespeichert.")
    packet = struct.pack("<BBBHHHH54x", 0, 7, 7, 206, 0, 1, level)
    print(
        f"Einmaliger Schreibversuch auf 206: {current} → {level}", flush=True
    )
    try:
        if dev.write(packet) != len(packet):
            print("Unvollständige Übertragung. Prüfe Istwert.")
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
                print("Keine passende Quittung. Nur Rücklesen folgt.")
    except OSError as err:
        print(f"Übertragung unklar: {err}. Nur Rücklesen folgt.")
    # Keine Wiederholung des Schreibens, auch bei verlorener Quittung.
    for index, delay in enumerate((0.5, 1, 2)):
        time.sleep(delay)
        try:
            actual = get(207, 8 + index * 2)
            selected = get(206, 9 + index * 2)
        except (ValueError, OSError) as err:
            print(f"Rücklesen fehlgeschlagen: {err}")
            continue
        if actual == selected == level:
            print(f"Stufe {level} zurückgelesen. Bitte am Gerät prüfen.")
            return
    raise ValueError(
        "Ziel nicht bestätigt. Bitte sofort am Bedienfeld prüfen "
        "und ggf. die vorherige Stufe dort wiederherstellen."
    )
