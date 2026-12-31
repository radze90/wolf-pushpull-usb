"""Synchroner Linux-Adapter. Die Fachlogik ist mit der CLI identisch."""

import logging
from contextlib import contextmanager

from .api.levels import set_level
from .api.poll import poll
from .api.protocol import Reader
from .api.usb import open_linux

_LOGGER = logging.getLogger(__name__)


@contextmanager
def connection(expected_serial):
    dev, info = open_linux(0x24A8, 0)
    try:
        session = Reader(dev, info)
        session.serial = session.serial.strip()
        if not session.serial or (
            expected_serial is not None and session.serial != expected_serial
        ):
            raise ValueError("PP2x USB-Identität fehlt oder hat gewechselt")
        yield session
    finally:
        dev.close()


def read_state(serial=None, verify=True, previous=None, mapping=None, details=False, recording=False):
    with connection(serial) as session:
        return poll(session, verify, previous, mapping, details, recording)


def write_level(serial, target, last, deadline, cancelled):
    previous = None

    def select(current):
        nonlocal last, previous
        previous = current
        if current:
            last = current
        if target is not None:
            return target
        if not current and not last:
            raise ValueError("Bitte zuerst eine Stufe von 1 bis 5 wählen")
        return current or last

    with connection(serial) as session:
        feedback = []
        confirmed = set_level(session, select, _LOGGER.debug, deadline,
                              cancelled, feedback)
        return confirmed or last, feedback[0], previous != confirmed
