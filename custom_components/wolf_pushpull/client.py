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
    failures: dict[str, str]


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
        self.failures = {}
        self.timeouts = 0

    def next_id(self):
        if self.seq:
            time.sleep(0.08)
        self.seq = self.seq % 255 + 1
        return self.seq

    def get(self, pid, sub=0):
        return exchange(self.dev, pid, self.next_id(), sub_id=sub)

    def number(self, pid, sub=0):
        return scalar(pid, self.get(pid, sub))

    def optional(self, pid, sub=0, allowed=None):
        """Isoliere Lesefehler. Schreibprüfungen verwenden weiter number()."""
        if self.timeouts >= 3:
            return None
        slot = f"{pid}:{sub}"
        try:
            value = self.number(pid, sub)
            self.timeouts = 0
            if allowed is not None and value not in allowed:
                self.failures[slot] = f"Unexpected value {value}"
                return None
            return value
        except TimeoutError as err:
            self.timeouts += 1
            self.failures[slot] = str(err)
        except ValueError as err:
            self.timeouts = 0
            self.failures[slot] = str(err)
        return None

    def verify(self):
        table = metadata(self, (51, 56, 57, 58))
        expected = [
            (pid, access, CODES[dtype], count)
            for pid, (_, dtype, count, access, _) in PROFILE.items()
        ]
        if sorted(table) != sorted(expected):
            raise ValueError("Unsupported PP2x parameter profile")

    def twin(self, index):
        status = self.optional(137, index)
        if status is None:
            return {}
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
            value = self.optional(pid, index)
            if value is None or not math.isfinite(value):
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
        # Der Wechsel in die Nachtruhe kann die Stufenanzeige verändern.
        # Die beiden Schalter bleiben unabhängig von der Stufe bedienbar.
        main = {}
        for key, pid, allowed in (
            ("night", 209, (0, 1)),
            ("boost", 208, (0, 1)),
            ("level", 207, range(6)),
        ):
            value = reader.optional(pid, allowed=allowed)
            if value is not None:
                main[key] = value
        if not main:
            raise ValueError(f"No valid PP2x status: {reader.failures}")
        if verify:
            reader.verify()
        for key, pid, sub in (
            ("mode", 200, 0),
            ("direction", 202, 0),
            ("target", 206, 0),
            ("remaining", 250, 0),
            ("filter_days", 257, 0),
            ("filter_due", 258, 0),
            ("fault", 300, 0),
            ("hours", 502, 6),
            ("modbus", 600, 0),
            ("bus_errors", 800, 0),
            ("timeouts", 801, 0),
        ):
            value = reader.optional(pid, sub)
            if value is not None:
                main[key] = value / 1000 if pid == 250 else value

        count = reader.optional(1202, allowed=range(4))
        if count is not None:
            main["count"] = count
        if serial is not None:
            main.update(
                read_settings(reader) if settings is None else settings
            )
        twins = tuple(
            reader.twin(index) if main.get("modbus") == 0 else {}
            for index in range(count or 0)
        )
        if reader.timeouts >= 3:
            # Bei ausbleibenden Nebenwerten einmal die Zentrale prüfen.
            # Keine alte Anzeige als aktuellen Schalterzustand weitergeben.
            night = reader.number(209)
            if night not in (0, 1):
                raise ValueError("Invalid PP2x response for 209")
            main["night"] = night
            reader.failures.pop("209:0", None)
        return Reading(actual, main, twins, reader.failures)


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
