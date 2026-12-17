"""Synchroner Zugriff auf genau eine identifizierte RLS-K."""

import logging
import math
import time
from contextlib import contextmanager
from dataclasses import dataclass

from .api.levels import set_level
from .api.profile import CODES, PROFILE
from .api.protocol import exchange, metadata
from .api.usb import open_linux
from .api.values import scalar
from .controls import read_settings, write_once

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class Reading:
    serial: str
    main: dict
    twins: tuple[dict, ...]


@contextmanager
def connection(expected_serial):
    """Prüfe auch nach einem Wechsel der hidraw-Nummer die USB-Identität."""
    dev, info = open_linux(0x24A8, 0)
    try:
        serial = info["serial_number"].strip()
        if not serial or (expected_serial and serial != expected_serial):
            raise ValueError("PP2x serial number missing or changed")
        yield dev, serial
    finally:
        dev.close()


class Reader:
    """Kurzlebige Sitzung ohne Schreibzugriff auf die Gerätekonfiguration."""

    def __init__(self, dev):
        self.dev = dev
        self.seq = 0

    def next_id(self):
        if self.seq:
            time.sleep(0.08)
        self.seq = self.seq % 255 + 1
        return self.seq

    def get(self, pid, sub=0):
        return exchange(self.dev, pid, self.next_id(), sub_id=sub)

    def number(self, pid, sub=0):
        return scalar(pid, self.get(pid, sub))

    def verify(self):
        table = metadata(self, (51, 56, 57, 58))
        expected = [
            (pid, access, CODES[dtype], count)
            for pid, (_, dtype, count, access, _) in PROFILE.items()
        ]
        if sorted(table) != sorted(expected):
            raise ValueError("Unsupported PP2x parameter profile")

    def twin(self, index):
        status = self.number(137, index)
        result = {"status": status, "lost": status == 7}
        if status == 7:
            return result
        for key, pid in (
            ("error", 118),
            ("exhaust", 120),
            ("pwm_1", 127),
            ("pwm_2", 128),
            ("humidity", 135),
            ("temperature", 136),
        ):
            value = self.number(pid, index)
            if not math.isfinite(value):
                continue
            if key == "humidity" and not 0 < value <= 100:
                continue
            if key.startswith("pwm_") and not 0 <= value <= 100:
                continue
            result[key] = value
        return result


def read_state(serial=None, verify=False, settings=None):
    """Erfasse einen konsistent typisierten Satz zeitversetzter Messungen."""
    with connection(serial) as (dev, actual):
        reader = Reader(dev)
        get = reader.number
        level = get(207)
        if level > 5:
            raise ValueError("Invalid PP2x level")
        if verify:
            reader.verify()
        count = get(1202)
        if count > 3:
            raise ValueError("Invalid TwinUnit count")
        main = {
            "level": level,
            "mode": get(200),
            "direction": get(202),
            "target": get(206),
            "boost": get(208),
            "night": get(209),
            "remaining": get(250) / 1000,
            "filter_days": get(257),
            "filter_due": get(258),
            "fault": get(300),
            "hours": get(502, 6),
            "modbus": get(600),
            "bus_errors": get(800),
            "timeouts": get(801),
            "count": count,
        }
        if serial is not None:
            main.update(
                read_settings(reader) if settings is None else settings
            )
        twins = tuple(
            {} if main["modbus"] else reader.twin(index)
            for index in range(count)
        )
        return Reading(actual, main, twins)


def write_level(serial, target, last):
    """Nur 206 schreiben. Beim Einschalten eine laufende Stufe beibehalten."""
    with connection(serial) as (dev, _):
        if scalar(300, exchange(dev, 300, 240)):
            raise ValueError("RLS-K error active (300)")
        if target == 0 and scalar(152, exchange(dev, 152, 241)) != 1:
            raise ValueError("Off disabled (152)")

        def select(current):
            nonlocal last
            if current:
                last = current
            return last if target is None else target

        confirmed = set_level(dev, select, _LOGGER.debug)
        return confirmed or last


def write_control(serial, key, value):
    with connection(serial) as (dev, _):
        write_once(Reader(dev), key, value)
