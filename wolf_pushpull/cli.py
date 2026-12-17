"""WOLF PushPull über USB HID auslesen, sichern und steuern.

Linux nutzt hidraw, macOS das Python-Paket hidapi. Alle Schreibzugriffe
sind auf die RLS-K mit der USB-Kennung 24a8:0000 beschränkt.
"""

import argparse
import sys
import time

from .backup import (
    apply_config,
    diff_docs,
    load_backup,
    save_backup,
    show_config,
)
from .catalog import catalog, dump_device, show_types
from .control import change_level
from .diagnostics import diagnose_group, discover, print_monitor_status, status
from .groups import DIAGNOSTICS
from .session import Session
from .settings import SETTINGS
from .snapshots import snapshot_diff
from .usb import DEVICE_ID, VENDORS, list_devices, open_hidapi, open_linux

LEVEL_COMMANDS = ("check", "off", "on", "set")


def parse_args() -> argparse.Namespace:
    """Trenne lokale Dateivergleiche und USB-Befehle bei der Eingabe."""
    parser = argparse.ArgumentParser(
        prog="wolf-pushpull-usb", description=__doc__
    )
    commands = parser.add_subparsers(dest="mode", metavar="BEFEHL")
    commands_help = {
        "backup": "Konfiguration als JSON sichern",
        "bus": "Buszustand und Fehlerzähler lesen",
        "catalog": "Parametertabelle des Geräts lesen",
        "check": "Freigabe für Stufenwechsel prüfen",
        "config": "Konfiguration anzeigen",
        "diff": "Sicherung mit Anlage oder zweiter Datei vergleichen",
        "discover": "Konfigurierte Geräte und Rückmeldungen anzeigen",
        "dump": "Feste Parameterplätze als JSON lesen",
        "errors": "Fehlermeldungen auslesen",
        "fans": "Stufen, Richtung und Tastgrade lesen",
        "filter": "Filterstatus und Restlaufzeit anzeigen",
        "hours": "Betriebsstunden auslesen",
        "info": "Geräte- und Firmwaredaten anzeigen",
        "list": "USB-Geräte auflisten",
        "modbus": "Deaktivierung prüfen oder mit --apply ausführen",
        "monitor": "Status fortlaufend lesen",
        "off": "Stufe merken und ausschalten",
        "on": "Gespeicherte Stufe wieder einschalten",
        "restore": "Sicherung prüfen oder mit --apply übernehmen",
        "sensors": "Sensorkanäle auslesen",
        "set": "Lüftungsstufe 1 bis 5 einstellen",
        "snapshot": "Diagnose als JSON ausgeben",
        "snapshot-diff": "Zwei Diagnosen offline vergleichen",
        "status": "Aktuelle Betriebswerte anzeigen",
        "timers": "Zeitvorgaben und Restzeiten lesen",
        "twinunit": "PushPull-30 auslesen",
        "types": "Datentypen mit Geräteprofil vergleichen",
    }
    for name, description in commands_help.items():
        cmd = commands.add_parser(
            name, help=description, description=description
        )
        if name in LEVEL_COMMANDS or name in ("discover", "status"):
            if name == "discover":
                cmd.add_argument("identity", nargs="?", default=DEVICE_ID)
            else:
                cmd.add_argument("identity", metavar="VID:PID")
        if name == "set":
            cmd.add_argument("level", type=int, choices=range(1, 6))
        if name in DIAGNOSTICS or name in ("catalog", "discover"):
            cmd.add_argument(
                "--json", action="store_true", help="JSON-Ausgabe"
            )
        if name == "snapshot-diff":
            cmd.add_argument("old")
            cmd.add_argument("new")
        if name == "backup":
            cmd.add_argument(
                "--replace",
                action="store_true",
                help="Nur durch vollständige Sicherung ersetzen",
            )
            cmd.add_argument(
                "file", nargs="?", help="JSON-Datei, sonst Zeitstempel"
            )
        if name in ("diff", "restore"):
            cmd.add_argument("file")
        if name == "diff":
            cmd.add_argument(
                "second", nargs="?", help="Zweite Sicherung statt Anlage"
            )
        if name == "restore":
            cmd.add_argument(
                "--skip-protected",
                action="store_true",
                help="Geschützte Änderungen auslassen",
            )
        if name == "modbus":
            cmd.add_argument("state", choices=["off"])
        if name in ("restore", "modbus"):
            cmd.add_argument(
                "--apply", action="store_true", help="Nach Sicherung schreiben"
            )
        if name == "monitor":
            cmd.add_argument(
                "--interval",
                type=int,
                default=5,
                help="Pause in Sekunden (mindestens 2)",
            )
    args = parser.parse_args()
    if args.mode == "backup" and args.replace and not args.file:
        parser.error("--replace erfordert einen Dateinamen")
    if args.mode == "monitor" and args.interval < 2:
        parser.error("Mindestens 2 Sekunden Pause")
    return args


def run(args: argparse.Namespace):
    if args.mode in (None, "list"):
        return list_devices()
    if args.mode == "snapshot-diff":
        return snapshot_diff(args.old, args.new)
    if args.mode == "diff" and args.second:
        print(f"{args.file} → {args.second}")
        return diff_docs(load_backup(args.file), load_backup(args.second))

    identity = getattr(args, "identity", DEVICE_ID)
    vid, pid = (int(x, 16) for x in identity.split(":"))
    if args.mode in LEVEL_COMMANDS and (vid, pid) != (0x24A8, 0):
        raise ValueError("Steuerung nur für PP2x 24a8:0000")
    if vid not in VENDORS or not 0 <= pid <= 65535:
        raise ValueError("Gerätekennung prüfen")
    if pid == 0 and vid != 0x24A8:
        raise ValueError("PID 0000 ist nur für 24a8:0000 freigegeben")
    opener = open_linux if sys.platform.startswith("linux") else open_hidapi
    dev, info = opener(vid, pid)
    try:
        if args.mode == "discover":
            return discover(dev, identity, args.json)
        if args.mode == "status":
            return status(dev)
        if args.mode in LEVEL_COMMANDS:
            return change_level(dev, args.mode, getattr(args, "level", None))
        return run_session(Session(dev, info), args)
    finally:
        dev.close()


def run_session(session: Session, args: argparse.Namespace):
    mode = args.mode
    if mode == "dump":
        return dump_device(session)
    if mode == "catalog":
        return catalog(session, args)
    if mode == "types":
        return show_types(session)
    if mode in DIAGNOSTICS or mode == "snapshot":
        return diagnose_group(session, args)
    if mode == "monitor":
        while True:
            print_monitor_status(session)
            time.sleep(args.interval)
    previous = load_backup(args.file) if mode in ("restore", "diff") else None
    current = session.read_config()
    if mode == "backup":
        save_backup(current, args.file, args.replace)
        total = len(SETTINGS)
        success = total - len(current["missing"])
        print(f"{success}/{total} Einzelwerte gelesen.")
        if current["missing"]:
            print("Fehlende Werte:", ", ".join(current["missing"]))
        return bool(current["missing"])
    if mode == "config":
        return show_config(current)
    if mode == "diff":
        print("Backup → Anlage")
        return diff_docs(previous, current)
    return apply_config(session, args, current, previous)


def main() -> int:
    try:
        return 2 if run(parse_args()) else 0
    except KeyboardInterrupt:
        return 130
    except (ValueError, OSError, ImportError) as error:
        print(error, file=sys.stderr)
        return 1
