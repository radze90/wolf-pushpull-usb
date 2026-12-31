"""Auswertung einer Leserunde. Keine Abhängigkeit von HA oder einem USB-Gerät."""

import math
from copy import deepcopy
from dataclasses import dataclass, field

from .groups import EXTENSIONS, PP45_COUNTS
from .settings import CONFIG, address

MODEL = "FWL-PushPull RLS-K"
VERSION = (2, 11)
# Reihenfolge ist auch Lesereihenfolge. Namen bleiben über Updates stabil.
EQUIPMENT = {
    "modbus": 600, "extension": 1201, "bus_master": 821, "count": 1202,
    "pp45_setting": 140, "sensor_setup": 905, "sensor_count": 900,
    "internal_enabled": 904,
}
GUARD = {
    "mode": 200, "mode_target": 205, "automatic_0": 204,
    "automatic_1": (204, 1), "fault": 300, "input_function": 400,
    "inverted": 280, "external_input": 259, "off_allowed": 152,
    "off_timer": 252, "test_timer": 289, "radio": 1200,
    "off_active": 283, "master_off": 284, "manual_timer": 265,
    "boost": 208, "night": 209, "boost_timer": 253, "night_timer": 260,
    "target": 206, "level_raw": 207,
}
FAST = {
    "imbalance": 264, "filter_due": 258, "filter_days": 257, "panel_level": 201,
    "direction": 202, "target_1": 254, "target_2": (254, 1),
    "actual_1": 255, "actual_2": (255, 1),
    "bus_errors": 800, "timeouts": 801, "mismatches": 802,
}
SLOW = {
    "night_duration": 401, "boost_duration": 153,
    "hours": (502, 6), "bus_address_internal": 820,
}
FAULT = {"fault_id": 301, "fault_sub_id": 302, "severity": 303,
         "fault_code": 314}
BUS = {"last_parameter": 805, "last_address": 806, "master_state": 810,
       "active_address": 811, "active_parameter": 812}
TWIN_CONFIG = {"twin_mode": 104, "twin_sensor": 105, "twin_shutdown": 138}
TWIN = {"status": 137, "error_id": 118, "sub_error": 119,
        "exhaust": 120, "pwm_1": 127, "pwm_2": 128,
        "humidity": 135, "temperature": 136}
EXTENSION = {"extension_off": 285, "extension_error": 286,
             "extension_sub_error": 287}
BINARY = {104, 105, 120, 138, 152, 204, 208, 209, 258, 259, 280, 283,
          284, 285, 300, 600, 821, 904}
RANGES = {137: 12, 140: 5, 200: 2, 205: 2, 206: 6, 207: 8,
          400: 4, 900: 5, 905: 8, 1201: 7, 1202: 4}
BINARY.update((264, 1200))
PRIVATE = {37, 38, 107, 108, 134, 135, 136, 266, 267, 268, 269, 270, 281, 282, 291}
CHANNELS = {"humidity": 266, "co2": 267, "voc": 268}
DIRECT = ((2, 3, 4, 5, 6), (0, 2, 3, 4), (0, 2), (0,))


def slot(pid, sub=0):
    if isinstance(pid, tuple):
        pid, sub = pid
    return f"{pid}:{sub}"


# Historische Snapshots enthalten auch IDs, Funk und unbenutzte Kanäle.
OBSERVED = {
    address(slot(pid))[0]
    for group in (EQUIPMENT, GUARD, FAST, SLOW, FAULT, BUS, TWIN_CONFIG, TWIN, EXTENSION)
    for pid in group.values()
} | {6000, 271}
PUBLIC = (OBSERVED | {100, 117, 122, 124, 125, 129, 130, 132, 141,
                      250, 262, 263, 290, 350, 403, 450, 451, 452,
                      502, 601, 602, 952, 953}) - PRIVATE


def required():
    return {slot(p) for p in (600, 821, 1201, 1202, *GUARD.values())}



def valid(pid, value):
    if type(value) not in (int, float) or not math.isfinite(value):
        return False
    if pid in BINARY:
        return value in (0, 1)
    if pid in RANGES:
        return value in range(RANGES[pid])
    if pid in (153, 401):
        low, high, step = CONFIG[slot(pid)][2]
        return low <= value <= high and not (value - low) % step
    if pid in (127, 128, 254, 255):
        return 0 <= value <= 100
    if pid in (135, 266, 269, 281):
        return 0 < value <= 100
    if pid == 136:
        return -50 <= value <= 80
    if pid in (267, 268):
        return value > 0
    if pid in (252, 289, 253, 257, 260, 265, 502):
        return value >= 0
    return True


@dataclass
class Frame:
    """Unix-Zeit je Adresse, auch für fehlgeschlagene Leseversuche."""

    started: float
    values: dict = field(default_factory=dict)
    times: dict = field(default_factory=dict)
    failed: dict = field(default_factory=dict)
    duration: float = 0
    skipped: set = field(default_factory=set)

    def put(self, key, value, when, failure=None):
        if self.times.get(key, -1) > when:
            return
        self.skipped.discard(key)
        self.times[key] = when
        self.values.pop(key, None)
        self.failed.pop(key, None)
        if failure:
            self.failed[key] = failure
        elif not valid(address(key)[0], value):
            self.failed[key] = "invalid"
            if type(value) in (float, int) and math.isfinite(value):
                self.values[key] = value
        else:
            self.values[key] = value

    def get(self, pid, sub=0):
        key = slot(pid, sub)
        return self.values.get(key) if key not in self.failed else None

    def fields(self, mapping, sub=0):
        return {name: v for name, pid in mapping.items()
                if (v := self.get(pid, sub)) is not None}

    def export(self):
        def public(k):
            return address(k)[0] in PUBLIC

        missing = required()
        if self.get(1202):
            missing.add("138:0")
        if self.get(400) == 3:
            missing.add("264:0")
        missing -= self.values.keys()
        return {
            "missing": sorted(missing),
            "started": self.started, "duration_s": self.duration,
            "values": {k: v for k, v in self.values.items() if public(k)},
            "times": {k: v for k, v in self.times.items() if public(k)},
            "failed": self.failed, "not_applicable": sorted(self.skipped),
        }


def master(frame):
    return (frame.get(600) == 0 and frame.get(821) == 1
            and frame.get(1201) in range(4))


def external_off(data):
    function = data.get("input_function")
    if function not in range(4):
        return None
    if function != 2:
        return False
    if "external_input" not in data or "inverted" not in data:
        return None
    return data["external_input"] != data["inverted"]


def operation(data):
    """Profil 2/11: Die Anforderung 209 blieb auch nach Ablauf gesetzt."""
    if any(data.get(k) is None for k in ("off_timer", "off_active", "master_off")):
        return "unclear"
    if (external_off(data) or data.get("off_active") or data.get("master_off")
            or data.get("off_timer")):
        return "shutdown"
    night = data.get("night_timer")
    boost = data.get("boost_timer")
    if (None in (night, boost, data.get("night"), data.get("boost"))
            or data.get("manual_timer") != 0 or external_off(data) is None):
        return "unclear"
    if night or boost:
        if (night and not boost and data["boost"] == 0
                and data.get("level_raw") == 7 and night <= 120 * 60000):
            return "night"
        if (boost and not night and data.get("level_raw") == 6
                and boost <= 90 * 60000):
            return "boost"
        return "unclear"
    if data["boost"]:
        return "unclear"
    mode = data.get("mode")
    level = data.get("level")
    if mode is None or level is None or data.get("mode_target") != mode:
        return "unclear"
    auto = data.get(f"automatic_{mode}")
    if auto == 1:
        return "automatic"
    if (auto != 0 or data.get("target") != level
            or external_off(data) is None
            or (level and (data.get("off_active") != 0
                           or data.get("master_off") != 0))):
        return "unclear"
    return f"level_{level}" if level else "off"


def blocked(data, active=None):
    """Gemeinsame Sperre für Anzeige, letzte manuelle Stufe und Auftrag."""
    if not data.get("master"):
        return "Interner Bus und Masterrolle nicht bestätigt"
    if data.get("fault") != 0:
        return "Störung oder fehlende Störungsmeldung (300)"
    if data.get("radio") != 0:
        return "Funk aktiv oder unbekannt (1200)"
    if data.get("test_timer") != 0:
        return "Testbetrieb aktiv oder unbekannt (289)"
    if data.get("count") is None:
        return "PP30-Anzahl unbekannt (1202)"
    if data["count"] and data.get("twin_shutdown") != 0:
        return "PP30-Notabschaltung gemeldet oder unbekannt (138)"
    if data.get("input_function") in (2, 3) and data.get("inverted") != 0:
        return "Invertierter Eingang ungeklärt (280)"
    if data.get("input_function") == 3 and (
        data.get("imbalance") != 0 or data.get("external_input") != 0
    ):
        return "Zuluftausgleich aktiv oder unbekannt (259/264)"
    if data.get("operation") == "automatic":
        return "Automatik aktiv"
    if data.get("off_timer") != 0 or data.get("operation") == "shutdown":
        return "Abschaltung gemeldet oder ungeklärt (252/283/284/Eingang)"
    if active is not None:
        mode = data.get("mode")
        if (active not in ("night", "boost") or data.get("operation") != active
                or mode is None or data.get("mode_target") != mode
                or data.get(f"automatic_{mode}") != 0
                or data.get("target") not in range(1, 6)):
            return "Zeitfunktion oder manuelle Rückkehrstufe unklar"
    else:
        if data.get("operation") == "night":
            return "Einschlafmodus aktiv"
        if data.get("operation") == "boost":
            return "Stoßlüftung aktiv"
        if any(data.get(k) for k in ("boost", "boost_timer", "night_timer")):
            return "Zeitfunktion angefordert oder Restzeit gemeldet"
        if data.get("operation") == "unclear":
            return "Betriebsart, Automatik oder Soll-/Istzustand ungeklärt"
    if any(data.get(k) is None for k in (
        "off_active", "master_off", "inverted", "external_input", "off_allowed"
    )):
        return "Sperrzustand unbekannt"
    if data["master_off"] or data["off_active"]:
        return "Abschaltung gemeldet (283/284)"
    return None


def controller(frame):
    data = frame.fields({**EQUIPMENT, **GUARD, **FAST, **SLOW, **FAULT, **BUS})
    data["master"] = master(frame)
    if frame.get(1202) and data["master"]:
        data.update(frame.fields(TWIN_CONFIG))
    if data.get("level_raw") in range(6):
        data["level"] = data["level_raw"]
    if "pp45_setting" in data:
        data["pp45_setting"] = PP45_COUNTS[data["pp45_setting"]]
    data["operation"] = operation(data)
    if data["operation"] in ("night", "boost"):
        timer = data[data["operation"] + "_timer"]
        data["remaining_minutes"] = math.ceil(timer / 60000)
    elif data["operation"] not in ("unclear", "shutdown"):
        data["remaining_minutes"] = 0
    return data


def accessories(frame):
    """Belegung ohne Annahme über Statusbits oder Kanalreihenfolge."""
    setup = frame.get(905)
    if setup is None:
        return None
    internal = 1 <= setup <= 4
    external = (0, 0, 1, 2, 3, 1, 2, 3)[setup]
    if (frame.get(904) != int(internal)
            or frame.get(900) != external + int(internal)):
        return None
    return internal, external


def sources(frame, mapping):
    """Nur vor Ort belegte Messkanäle. Keine Ableitung aus 271."""
    setup = accessories(frame)
    if mapping.get("_setup") is not None and mapping["_setup"] != frame.get(905):
        mapping = {}
    if setup is None:
        return {}
    internal, count = setup
    result = {}
    if frame.get(821) != 1 or frame.get(1201) not in range(4):
        return {}
    if internal and mapping.get("internal_humidity") in (269, 281):
        result["internal_humidity"] = (mapping["internal_humidity"], 0)
    if master(frame):
        for i in range(count):
            for kind, pid in CHANNELS.items():
                key = f"external_{i + 1}_{kind}"
                channel = mapping.get(key)
                if type(channel) is int and channel in range(4):
                    result[key] = (pid, channel)
    return result


@dataclass
class Reading:
    main: dict
    twins: tuple
    extensions: tuple
    overview: dict
    frame: Frame
    capabilities: dict
    serial: str = ""


def evaluate(frame, now, mapping=None):
    """Nur frische Werte zusammenführen. Fehlende Plätze nicht ergänzen."""
    mapping = mapping or {}
    frame = deepcopy(frame)
    for key, stamp in frame.times.items():
        if key.startswith("6000:"):
            continue
        limit = 360 if address(key)[0] in (153, 401, 502, 820) else 45
        if not 0 <= now - stamp <= limit:
            frame.failed[key] = "stale"
    data = controller(frame)
    count = data.get("count") if data["master"] else None
    role = data.get("extension")
    total = role if data["master"] else None
    twins, extensions = [], []
    if count:
        data.update(frame.fields(TWIN_CONFIG))
    for i in range(count or 0):
        status = frame.get(137, i)
        twin = {}
        if status is not None:
            twin.update(status=status, lost=status == 7)
            if status != 7:
                if (frame.values.get(slot(135, i)) == 0
                        and frame.get(136, i) == 0):
                    frame.failed[slot(136, i)] = "zero_pair"
                twin.update(frame.fields(TWIN, i))
                if "error_id" in twin:
                    twin["error"] = bool(twin["error_id"])
        twins.append(twin)
    for i in range(total or 0):
        extensions.append(frame.fields(EXTENSION, i))
    setup = accessories(frame)
    known = sources(frame, mapping)
    data.update(frame.fields(known))
    overview = {
        "bus": "internal_master" if data["master"] else "unconfirmed",
        "role": EXTENSIONS[role] if role is not None else None,
        "pp45": {"setting": data.get("pp45_setting"), "physical": None,
                 "direct_options": DIRECT[count] if count is not None else None,
                 "channels": [data.get("actual_1"), data.get("actual_2")]},
        "pp30": [
            {"slot": i, "via": "RLS-K / RS-485", "room": None,
             "motor": None, "status": t.get("status"),
             "feedback": ("lost" if t.get("lost") else "observed"
                          if "humidity" in t or "temperature" in t
                          else "unknown"), "error": t.get("error_id")}
            for i, t in enumerate(twins, 1)
        ],
        "extensions": [
            {"slot": i, "via": "RLS-K / RS-485", "reachable": None,
             "type": "LT/RLS" if role == 1 else "LT", **e}
            for i, e in enumerate(extensions, 1)
        ],
        "internal_rh": setup[0] if setup else None,
        "external_sensors": setup[1] if setup else None,
        "confirmed_channels": {k: slot(v) for k, v in known.items()},
        "source": "USB", "assignment": "open",
        "configured_pp30": data.get("count"),
        "sensor_slots": [
            {"slot": i, "quantities": [
                kind for kind in CHANNELS if f"external_{i}_{kind}" in known
            ] or None}
            for i in range(1, setup[1] + 1)
        ] if setup else None,
        "time_functions": {
            # Praxisnachweis für Dauer, Start und Abbruch, keine Schreibfreigabe.
            "usb_commands_verified": (frame.get(6000), frame.get(6000, 1)) == (2, 11),
            "excludes_lt": True,
            "pp30_system_mode": data["twin_mode"] == 1 if "twin_mode" in data else None,
        },
    }
    if setup is None and all(frame.get(p) is not None for p in (900, 904, 905)):
        frame.failed["905:0"] = "conflict"
    for key in frame.times:
        pid, sub = address(key)
        applicable = True
        if pid in TWIN.values() or pid in (124, 125, 130, 132):
            applicable = sub < (count or 0) and (
                pid == 137 or frame.get(137, sub) not in (None, 7)
            )
        elif pid in EXTENSION.values():
            applicable = sub < (total or 0)
        elif pid in TWIN_CONFIG.values():
            applicable = bool(count)
        elif pid == 271:
            applicable = bool(setup and setup[1] and data["master"])
        if not applicable:
            frame.values.pop(key, None)
            frame.failed.pop(key, None)
            frame.skipped.add(key)
    if data["operation"] == "unclear":
        overview["operation"] = "unconfirmed"
    data["overview"] = "internal_master" if data["master"] else "unconfirmed"
    return Reading(data, tuple(twins), tuple(extensions), overview, frame,
                   {"twins": count, "extensions": total,
                    "channels": sorted(known) if setup and data["master"]
                    else None})
