"""Gemeinsame Schreibregeln für die manuelle Stufe der RLS-K."""

import struct
import time

from .plant import GUARD, blocked, controller, slot
from .poll import fetch, identify
from .values import scalar


class Unconfirmed(ValueError):
    """Stellversuch erfolgt, ohne gesicherten Betrieb."""


def set_level(session, select_target, report, deadline=None, cancelled=None,
              feedback=None):
    """Ein Zeitbudget einschließlich Wartezeit, Profil und beider Prüfungen."""
    if deadline is None:
        deadline = time.monotonic() + 15

    def check_time():
        if time.monotonic() >= deadline or (cancelled and cancelled.is_set()):
            raise ValueError("Auftrag abgebrochen oder Zeitbudget verbraucht")

    check_time()
    dev = session.dev
    session.before_request = check_time
    try:
        frame = identify(session)
    finally:
        session.before_request = None

    def verify(repeat=False, sent=False):
        for pid in (600, 1201, 821, 1202, *GUARD.values(), 138, 264):
            if pid == 138 and not frame.get(1202):
                continue
            if pid == 264 and frame.get(400) != 3:
                continue
            if pid in (204, (204, 1)) and slot(pid) != slot(204, frame.get(200)):
                continue
            if not sent:
                check_time()
            before = frame.get(pid)
            value = fetch(session, frame, pid)
            if value is None:
                raise ValueError(f"Pflichtwert {slot(pid)} fehlt")
            if repeat and before != value:
                raise ValueError("Zustand während der Prüfung geändert")
            if not repeat and not sent:
                report(f"{slot(pid)} = {value}")
        data = controller(frame)
        reason = blocked(data)
        if reason:
            raise ValueError(reason)
        return data

    data = verify()
    current = data["level"]
    level = select_target(current)
    if level is not None and (type(level) is not int or level not in range(6)):
        raise ValueError("Ungültige Stufe")
    if level == 0 and data["off_allowed"] != 1:
        raise ValueError("Aus gesperrt (152)")
    if level is None or level == current:
        if feedback is not None:
            feedback.append(frame)
        return current
    verify(repeat=True)
    seq = session.next_id()
    check_time()
    packet = struct.pack("<BBBHHHH54x", 0, seq, 7, 206, 0, 1, level)
    report(f"Einmaliger Schreibversuch auf 206: {current} → {level}")
    check_time()
    try:
        if dev.write(packet) != len(packet):
            report("Unvollständige Übertragung. Prüfe Istwert.")
        else:
            ack = bytes(dev.read(65, 2000))
            if len(ack) == 65 and ack[0] == 0:
                ack = ack[1:]
            if len(ack) != 64 or struct.unpack_from("<BBHHH", ack) != (
                seq,
                7,
                206,
                0,
                1,
            ):
                report("Keine passende Quittung. Nur Rücklesen folgt.")
    except OSError as err:
        report(f"Übertragung unklar: {err}. Nur Rücklesen folgt.")
    # Keine Wiederholung des Schreibens, auch bei verlorener Quittung.
    for delay in (0.5, 1, 2):
        time.sleep(delay)
        try:
            actual = scalar(207, session.get(207))
            selected = scalar(206, session.get(206))
        except (ValueError, OSError) as err:
            report(f"Rücklesen fehlgeschlagen: {err}")
            continue
        if actual == selected == level:
            try:
                after = verify(sent=True)
                if (after["level"] != level or after["mode"] != data["mode"]
                        or after["off_allowed"] != data["off_allowed"]):
                    raise ValueError("Stufe, Betriebsart oder Aus-Freigabe geändert")
            except (OSError, ValueError) as err:
                raise Unconfirmed(
                    f"Ziel gelesen, Betrieb inzwischen geändert oder unklar: {err}"
                ) from err
            if feedback is not None:
                feedback.append(frame)
            report(f"Stufe {level} zurückgelesen. Bitte am Gerät prüfen.")
            return level
    raise Unconfirmed(
        "Ziel nicht bestätigt. Bitte sofort am Bedienfeld prüfen "
        "und ggf. die vorherige Stufe dort wiederherstellen."
    )
