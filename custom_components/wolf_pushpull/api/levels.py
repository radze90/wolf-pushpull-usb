"""Gemeinsame Schreibregeln für Stufen und Zeitfunktionen der RLS-K."""

import struct
import time

from .plant import GUARD, blocked, controller, slot, valid
from .profile import PROFILE, WIRE
from .poll import fetch, identify
from .values import scalar


class Unconfirmed(ValueError):
    """Stellversuch erfolgt, ohne gesicherten Betrieb."""


def set_level(session, select_target, report, deadline=None, cancelled=None,
              feedback=None):
    return _execute(session, report, deadline, cancelled, feedback, select_target)


# Anforderung, Dauer in Minuten, Restzeit in ms, Istcode
TIMERS = {"night": (209, 401, 260, 7), "boost": (208, 153, 253, 6)}


def timer_block(data, kind, action):
    reason = blocked(data, kind if action == "stop" else None)
    if reason:
        return reason
    if action != "stop" and data.get("level") not in range(1, 6):
        return "Zuerst eine manuelle Stufe 1–5 wählen"
    if kind == "night" and action == "start" and data.get("off_allowed") != 1:
        return "Aus gesperrt (152)"
    if data.get(kind + "_duration") is None:
        return "Dauer fehlt oder ist unplausibel"


def set_timer(session, kind, action, minutes, report, deadline=None,
              cancelled=None, feedback=None):
    if kind not in TIMERS or action not in ("start", "stop", "duration"):
        raise ValueError("Unbekannte Zeitfunktion")
    if action == "duration":
        if type(minutes) is not int or not valid(TIMERS[kind][1], minutes):
            raise ValueError("Ungültige Dauer")
    elif minutes is not None:
        raise ValueError("Dauer separat einstellen")
    return _execute(session, report, deadline, cancelled, feedback,
                    None, kind, action, minutes)


def _execute(session, report, deadline, cancelled, feedback, select_target,
             kind=None, action=None, minutes=None):
    """Ein Zeitbudget einschließlich Wartezeit, Profil und beider Prüfungen."""
    if deadline is None:
        deadline = time.monotonic() + 15

    def check_time():
        if time.monotonic() >= deadline or (cancelled and cancelled.is_set()):
            raise ValueError("Auftrag abgebrochen oder Zeitbudget verbraucht")

    check_time()
    dev = session.dev
    session.write_started = None
    session.before_request = check_time
    try:
        reuse = getattr(session, "profile_current", False)
        frame = identify(session, not reuse)
        if reuse:
            if scalar(50, session.get(50)) != len(PROFILE):
                raise ValueError("Parameteranzahl geändert")
            destination = TIMERS[kind][int(action == "duration")] if kind else 206
            session.validate_write_block(destination)
    finally:
        session.before_request = None

    extra = ()
    if kind:
        request, duration, timer, code = TIMERS[kind]
        extra = (duration,)

    def verify(repeat=False, sent=False):
        for pid in (*extra, 600, 1201, 821, 1202, *GUARD.values(), 138, 264):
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
            if repeat and action == "stop" and pid == timer:
                if not 0 < value < before:
                    raise ValueError("Restzeit läuft nicht eindeutig ab")
            elif repeat and before != value:
                raise ValueError("Zustand während der Prüfung geändert")
            if not repeat and not sent:
                report(f"{slot(pid)} = {value}")
        data = controller(frame)
        if kind:
            check = action
            if sent:
                # Nach Start muss genau diese Funktion laufen, sonst Normalbetrieb.
                check = "stop" if action == "start" else "duration"
            reason = timer_block(data, kind, check)
        else:
            reason = blocked(data)
        if reason:
            raise ValueError(reason)
        return data

    data = verify()
    if kind:
        pid = duration if action == "duration" else request
        value = minutes if action == "duration" else int(action == "start")
        if action == "duration" and frame.get(pid) == value:
            if feedback is not None:
                feedback.append(frame)
            return False
    else:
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
        pid, value = 206, level
    verify(repeat=True)
    seq = session.next_id()
    check_time()
    packet = struct.pack("<BBBHHH56s", 0, seq, 7, pid, 0, 1,
                         struct.pack("<" + WIRE[pid], value))
    report(f"Einmaliger Schreibversuch auf {pid}: {value}")
    check_time()
    try:
        session.write_started = time.monotonic()
        if dev.write(packet) != len(packet):
            report("Unvollständige Übertragung. Prüfe Istwert.")
        else:
            ack = bytes(dev.read(65, 2000))
            if len(ack) == 65 and ack[0] == 0:
                ack = ack[1:]
            if len(ack) != 64 or struct.unpack_from("<BBHHH", ack) != (
                seq,
                7,
                pid,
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
            if kind:
                if action == "duration":
                    if scalar(pid, session.get(pid)) != value:
                        continue
                else:
                    remaining = scalar(timer, session.get(timer))
                    raw = scalar(207, session.get(207))
                    if action == "start":
                        if raw != code or not 0 < remaining <= frame.get(duration) * 60000:
                            continue
                    elif remaining != 0 or raw != data["target"]:
                        continue
                try:
                    after = verify(sent=True)
                    expected = minutes if action == "duration" else data[kind + "_duration"]
                    if (any(after[k] != data[k] for k in ("mode", "target", "off_allowed"))
                            or frame.get(duration) != expected
                            or (action == "start" and not 0 < frame.get(timer) < remaining)):
                        raise ValueError("Rückmeldung der Zeitfunktion widersprüchlich")
                except (ValueError, OSError) as err:
                    raise Unconfirmed(str(err)) from err
                if feedback is not None:
                    feedback.append(frame)
                return True
            actual = scalar(207, session.get(207))
            selected = scalar(206, session.get(206))
        except Unconfirmed:
            raise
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
