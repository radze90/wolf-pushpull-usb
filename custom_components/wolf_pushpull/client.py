"""Synchroner Linux-Adapter. Die Fachlogik ist mit der CLI identisch."""

import logging
import time
from contextlib import contextmanager

from .api.levels import set_level, set_timer
from .api.poll import poll
from .api.protocol import Reader
from .api.usb import linux_candidates, open_linux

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


class Link:
    """Nur unter der USB-Sperre verwenden. Profil gilt nur am offenen Handle."""

    def __init__(self, serial):
        self.serial = serial
        self.session = None
        self.expires = 0

    def close(self):
        if self.session is not None:
            session, self.session = self.session, None
            self.expires = 0
            session.dev.close()

    @contextmanager
    def connect(self):
        try:
            if self.session is None:
                dev, info = open_linux(0x24A8, 0)
                self.session = Reader(dev, info)
                self.session.serial = self.session.serial.strip()
                self.info = info.copy()
            if (not self.serial or self.session.serial != self.serial
                    or list(linux_candidates()) != [self.info]):
                raise ValueError("USB-Zuordnung geändert")
            self.session.profile_current = time.monotonic() < self.expires
            yield self.session
        except BaseException:
            self.close()
            raise

    def read(self, verify, previous, mapping, details, recording):
        with self.connect() as session:
            full = verify or not session.profile_current
            state = poll(session, full, previous, mapping, details, recording)
            if state.frame.failed:
                self.expires = 0
            elif full:
                self.expires = time.monotonic() + 300
            return state


def write_timer(link, kind, action, minutes, deadline, cancelled):
    with link.connect() as session:
        feedback = []
        sent = set_timer(session, kind, action, minutes, _LOGGER.debug,
                         deadline, cancelled, feedback)
        return None, feedback[0], sent


def write_level(link, target, last, deadline, cancelled):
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

    with link.connect() as session:
        feedback = []
        confirmed = set_level(session, select, _LOGGER.debug, deadline,
                              cancelled, feedback)
        return confirmed or last, feedback[0], previous != confirmed
