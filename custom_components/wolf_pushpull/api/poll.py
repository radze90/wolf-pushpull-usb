"""Gezielter Leseplan für CLI und HA. Ausschließlich USB-Funktion 6."""

import time

from .plant import (
    BUS, EQUIPMENT, EXTENSION, FAST, FAULT, GUARD, MODEL, SLOW, TWIN,
    TWIN_CONFIG, VERSION, Frame, accessories, controller, evaluate, master,
    slot, sources,
)
from .protocol import string_bytes
from .values import scalar, text_value


class SlotTimeout(Exception):
    """Nebenabfragen abbrechen, Zentrale antwortet."""


def identify(session, verify=True):
    if not session.serial.strip():
        raise ValueError("USB-Seriennummer fehlt")
    if text_value(string_bytes(session, 1, 0)) != MODEL:
        raise ValueError("Keine FWL-PushPull RLS-K")
    if verify:
        session.validate_profile()
    frame = Frame(time.time())
    for i, expected in enumerate(VERSION):
        number = scalar(6000, session.get(6000, i))
        if number != expected:
            raise ValueError("Ungeprüfte Softwareversion (6000)")
        frame.put(slot(6000, i), number, time.time())
    return frame


def fetch(session, frame, pid, sub=0):
    if isinstance(pid, tuple):
        pid, sub = pid
    key = slot(pid, sub)
    try:
        value = scalar(pid, session.get(pid, sub))
    except (TimeoutError, ValueError) as err:
        frame.put(key, None, time.time(), type(err).__name__)
        return
    frame.put(key, value, time.time())
    return frame.get(pid, sub)


def poll(session, verify=True, previous=None, mapping=None, details=False, recording=True):
    started = time.monotonic()
    stamp = time.time()
    frame = identify(session, verify)
    frame.started = stamp
    mapping = mapping or {}
    timeouts = 0

    def read(pid, sub=0, auxiliary=False):
        nonlocal timeouts
        value = fetch(session, frame, pid, sub)
        if frame.failed.get(slot(pid, sub)) == "TimeoutError":
            timeouts += 1
            if timeouts >= 3:
                if not auxiliary or fetch(session, frame, 300) is None:
                    raise TimeoutError("Zentrale antwortet nicht")
                timeouts = 0
                raise SlotTimeout
        else:
            timeouts = 0
        return value

    for pid in (*EQUIPMENT.values(), *GUARD.values()):
        if not recording and not details and pid in (140, 905, 900, 904):
            key = slot(pid)
            if (previous and previous.get(pid) is not None
                    and 0 <= time.time() - previous.times[key] < 30):
                frame.put(key, previous.get(pid), previous.times[key])
                continue
        read(pid)
    changed = previous is None or any(
        frame.get(p) != previous.get(p)
        for p in (200, 205, 206, 207, 208, 209, 283, 284)
    ) or any(bool(frame.get(p)) != bool(previous.get(p)) for p in (253, 260))
    if changed and controller(frame)["operation"] == "unclear":
        # Nur bei einem möglichen Übergang erneut lesen, nie schreiben.
        for pid in (200, 205, 204, (204, 1), 208, 209, 253, 260, 283, 284, 206, 207):
            read(pid)
    for pid in FAST.values():
        if pid == 264 and frame.get(400) != 3 and not details:
            continue
        if not recording and not details and pid in (201, 202, 254, (254, 1), 800, 801, 802):
            if previous and previous.get(pid) is not None and (
                0 <= time.time() - previous.times[slot(pid)] < 30
            ):
                frame.put(slot(pid), previous.get(pid), previous.times[slot(pid)])
                continue
        read(pid)
    if details:
        for pid in (100, 502):
            for sub in range(5 if pid == 100 else 6):
                read(pid, sub)
        for pid in (250, 262, 263, 290, 350, 403, 450, 451,
                    452, 601, 602, 952, 953):
            read(pid)
    if details or frame.get(300):
        for pid in FAULT.values():
            read(pid)
    for pid in SLOW.values():
        key = slot(pid)
        if (not details and previous and key in previous.values and key not in previous.failed
                and 0 <= time.time() - previous.times[key] < 300):
            frame.put(key, previous.values[key], previous.times[key])
        else:
            read(pid)
    if master(frame):
        if details or (previous and any(
            frame.get(p) != previous.get(p) for p in (800, 801, 802)
        )):
            for pid in BUS.values():
                read(pid)
        if frame.get(1202):
            if details:
                for sub in range(5):
                    read(117, sub)
                for pid in (122, 129, (129, 1), 141):
                    read(pid)
            for pid in TWIN_CONFIG.values():
                read(pid)
            for i in range(frame.get(1202)):
                try:
                    status = read(137, i, True)
                    if status is None or status == 7:
                        continue
                    for pid in TWIN.values():
                        if pid != 137:
                            read(pid, i, True)
                    if details:
                        for pid in (124, 125, 130, 132):
                            read(pid, i, True)
                    # Keine Nutzdaten bei inzwischen verlorener Kommunikation.
                    read(137, i, True)
                except SlotTimeout:
                    continue
        for i in range(frame.get(1201)):
            try:
                for pid in EXTENSION.values():
                    read(pid, i, True)
            except SlotTimeout:
                continue
        setup = accessories(frame)
        if setup and setup[1]:
            try:
                for i in range(4):
                    read(271, i, True)
            except SlotTimeout:
                pass
    for pid in sources(frame, mapping).values():
        read(pid)
    if not any(frame.get(p) is not None for p in (200, 206, 207, 300)):
        raise ValueError("Keine verwertbare Antwort der Zentrale")
    frame.duration = round(time.monotonic() - started, 3)
    state = evaluate(frame, time.time(), mapping)
    state.serial = session.serial
    return state
