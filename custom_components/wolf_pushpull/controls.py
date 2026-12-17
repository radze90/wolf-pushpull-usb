"""Explizite Zuordnung der zugelassenen Einstellungen zu WOLF-Adressen."""

import struct
import time

from .api.profile import WIRE
from .api.settings import CONFIG, address

# Schalter, Zahlen und Auswahllisten sind die vollständige Schreibfreigabe.
MODES = {"boost": "208:0", "night": "209:0"}
NUMBERS = {
    "twin_delay": ("121:0", "s"),
    "twin_humidity_min": ("129:0", "%"),
    "twin_humidity_max": ("129:1", "%"),
    "twin_duration": ("133:0", "min"),
    "boost_duration": ("153:0", "min"),
    "filter_interval": ("350:0", None),
    "night_duration": ("401:0", "min"),
    "led_brightness": ("450:0", None),
    "led_standby": ("451:0", None),
    "led_timeout": ("452:0", "min"),
    "humidity_min": ("901:0", "%"),
    "humidity_max": ("901:1", "%"),
    "co2_min": ("902:0", "ppm"),
    "co2_max": ("902:1", "ppm"),
    "voc_min": ("903:0", "ppm"),
    "voc_max": ("903:1", "ppm"),
}
CHOICES = {
    "twin_mode": ("104:0", ("automatic", "system")),
    "twin_sensor": ("105:0", ("exhaust", "intensive")),
    "twin_button": ("106:0", ("exhaust", "intensive")),
}
READ_ONLY = {
    "pp45_setting": "140:0",
    "off_allowed": "152:0",
    "input_function": "400:0",
    "supply_delay": "403:0",
    "bus_address": "601:0",
    "baud": "602:0",
    "sensor_setup": "905:0",
    "radio": "1200:0",
    "extension": "1201:0",
}
WRITABLE = {key: pair[0] for key, pair in {**NUMBERS, **CHOICES}.items()}
SETTINGS = {**WRITABLE, **READ_ONLY}


def valid(key, value):
    if type(value) is not int:
        return False
    if key in MODES:
        return value in (0, 1)
    _, options, (low, high, step), _ = CONFIG[SETTINGS[key]]
    if options:
        return value in options
    return low <= value <= high and (value - low) % step == 0


def read_settings(reader):
    values = {}
    for key, slot in sorted(
        SETTINGS.items(), key=lambda item: address(item[1])
    ):
        value = reader.optional(*address(slot))
        if valid(key, value):
            values[key] = value
    return values


def preflight(reader, key, target):
    """Ein aktiver Sondermodus darf auch bei Sperren beendet werden."""
    get = reader.number
    if key in MODES and target == 0:
        return
    if get(300):
        raise ValueError("Anlagenfehler aktiv (300)")
    if get(208) or get(209):
        raise ValueError("Zuerst den aktiven Sondermodus beenden")
    if key in MODES:
        mode = get(200)
        if mode not in (0, 1) or get(204, mode):
            raise ValueError("Automatik oder unbekannte Betriebsart")
        level = get(207)
        if level > 5 or get(206) != level:
            raise ValueError("Soll- und Iststufe prüfen")
        if key == "night" and get(152) != 1:
            raise ValueError("Abschaltung gesperrt (152)")
    if key.startswith("twin_") and (not get(1202) or get(600)):
        raise ValueError("Keine TwinUnit am internen Bus")
    if key.startswith(("humidity_", "co2_", "voc_")) and not get(905):
        raise ValueError("Keine Sensoren konfiguriert")
    if key.endswith(("_min", "_max")):
        pid, sub = address(WRITABLE[key])
        other = get(pid, 1 - sub)
        low, high = (other, target) if sub else (target, other)
        if low >= high:
            raise ValueError("Untergrenze muss kleiner als Obergrenze sein")


def write_once(reader, key, target):
    """Sende genau eine typgerechte Änderung und prüfe den Gerätezustand."""
    if key not in MODES and key not in WRITABLE:
        raise ValueError("Schreibgeschützter Parameter")
    if not valid(key, target):
        raise ValueError("Ungültiger Zielwert")
    slot = MODES[key] if key in MODES else WRITABLE[key]
    pid, sub = address(slot)
    current = reader.number(pid, sub)
    if not valid(key, current):
        raise ValueError(f"{slot} liefert einen unbekannten Wert")
    if current == target:
        return
    preflight(reader, key, target)
    if reader.number(pid, sub) != current:
        raise ValueError(f"{slot} wurde zwischenzeitlich geändert")

    seq = reader.next_id()
    payload = struct.pack("<" + WIRE[pid], target)
    packet = struct.pack("<BBBHHH56s", 0, seq, 7, pid, sub, 1, payload)
    if reader.dev.write(packet) != len(packet):
        raise OSError("Unvollständige Übertragung")
    ack = bytes(reader.dev.read(65, 2000))
    if len(ack) == 65 and ack[0] == 0:
        ack = ack[1:]
    expected = (seq, 7, pid, sub, 1)
    matched = len(ack) == 64 and struct.unpack_from("<BBHHH", ack) == expected
    for delay in (0.5, 1, 2):
        time.sleep(delay)
        if reader.number(pid, sub) == target:
            if matched:
                return
            raise ValueError(f"{slot} übernommen, USB-Quittung unklar")
    raise ValueError(f"{slot} nicht bestätigt. Bedienfeld prüfen")
