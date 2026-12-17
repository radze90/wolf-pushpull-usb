"""Synchronisiere den USB-Kern für HACS aus der CLI-Quelle."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "wolf_pushpull"
TARGET = ROOT / "custom_components" / "wolf_pushpull" / "api"
MODULES = (
    "__init__",
    "groups",
    "levels",
    "profile",
    "protocol",
    "settings",
    "usb",
    "values",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Nur vergleichen")
    args = parser.parse_args()
    for module in MODULES:
        path = TARGET / f"{module}.py"
        content = (SOURCE / path.name).read_bytes()
        if args.check:
            if not path.exists() or path.read_bytes() != content:
                raise SystemExit(f"Abweichung in {path.name}")
        else:
            TARGET.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)


if __name__ == "__main__":
    main()
