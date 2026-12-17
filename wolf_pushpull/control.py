"""Gemeinsame Lüftungsstufe prüfen, speichern und ändern."""

from pathlib import Path
from tempfile import NamedTemporaryFile

from .levels import set_level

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

    def select_target(current):
        target = level
        if action == "check":
            print("Vorprüfung bestanden. Keine Änderung.")
            return
        if action == "off":
            target = 0
        elif action == "on":
            if current:
                print("Bereits eingeschaltet. Keine Änderung.")
                return
            saved = MEMORY.read_text().strip() if MEMORY.is_file() else ""
            if saved not in ("1", "2", "3", "4", "5"):
                raise ValueError(
                    "Keine Stufe gespeichert. Bitte set mit 1–5 verwenden."
                )
            target = int(saved)
        elif action != "set" or target not in range(1, 6):
            raise ValueError("Ungültige Stufe")
        if current == target:
            print("Ziel bereits erreicht. Keine Änderung.")
            return
        if action == "off":
            remember(current)
            print(f"Stufe {current} für on gespeichert.")
        return target

    set_level(dev, select_target, lambda message: print(message, flush=True))
