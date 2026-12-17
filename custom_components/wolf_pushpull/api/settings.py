"""Gültige Einstellungen, Wertebereiche und Sicherungsumfang."""

from .profile import PROFILE

BUS = "600:0"


FORMAT = "wolf-pp2x-config-v3"


# Schreibfreigaben aus ParaCfg*.xml der WOLF-Inbetriebnahmesoftware.
# Die Sicherungsdatei darf weder Adressen noch Grenzwerte vorgeben.
CONFIG = {
    "104:0": (
        "FWL-PushPull-30 (TwinUnit) Betriebsmodus",
        {0: "Automatikbetrieb", 1: "Systembetrieb"},
        (0, 1, 1),
        "",
    ),
    "105:0": (
        "FWL-PushPull-30 (TwinUnit) Sensor-Funktion",
        {0: "Abluftbetrieb", 1: "Intensivlüftung"},
        (0, 1, 1),
        "",
    ),
    "106:0": (
        "FWL-PushPull-30 (TwinUnit) Taster-Funktion",
        {0: "Abluftbetrieb", 1: "Intensivlüftung"},
        (0, 1, 1),
        "",
    ),
    "121:0": (
        "FWL-PushPull-30 (TwinUnit) Taster Einschaltverzögerung",
        {},
        (0, 360, 30),
        " Sekunden",
    ),
    "129:0": (
        "FWL-PushPull-30 (TwinUnit) Rel. Feuchte Grenzwert min. (RL)",
        {},
        (35, 45, 1),
        " %",
    ),
    "129:1": (
        "FWL-PushPull-30 (TwinUnit) Rel. Feuchte Grenzwert max. (IL)",
        {},
        (50, 85, 1),
        " %",
    ),
    "133:0": (
        "FWL-PushPull-30 (TwinUnit) Dauer Taster-Funktion",
        {},
        (0, 90, 5),
        " Minuten",
    ),
    "140:0": (
        "Anzahl Geräte FWL-PushPull-45",
        {
            0: "1 Gerätepaar FWL-PushPull-45",
            1: "2 Gerätepaare FWL-PushPull-45",
            2: "3 Gerätepaare FWL-PushPull-45",
            3: "3 Geräte FWL-PushPull-45  (ungerader Betrieb)",
            4: "5 Geräte FWL-PushPull-45  (ungerader Betrieb)",
        },
        (0, 4, 1),
        "",
    ),
    "152:0": (
        "Lüftungsstufe Aus",
        {0: "Aus gesperrt", 1: "Aus möglich"},
        (0, 1, 1),
        "",
    ),
    "153:0": ("Dauer Lüftungsstufe", {}, (5, 90, 5), " Minuten"),
    "350:0": ("Filterstandzeit Gerätefilter", {}, (1, 12, 1), " Monat(e)"),
    "400:0": (
        "FWL-PushPull RLS-K Funktion 230VAC Eingang",
        {
            0: "Einschlaf-Funktion",
            1: "Stoßlüftung",
            2: "Sicherheitsfunktion",
            3: "Zuluft-Funktion für Abluftventilator",
        },
        (0, 3, 1),
        "",
    ),
    "401:0": ("Dauer Nachtruhe", {}, (15, 120, 5), " Minuten"),
    "403:0": (
        "Zuluft-Funktion für Abluftventilator Nachlaufzeit",
        {
            0: "Keine Nachlaufzeit",
            6: "6 min. Nachlaufzeit",
            15: "15 min. Nachlaufzeit",
        },
        (0, 15, 1),
        "",
    ),
    "450:0": ("Leuchtstärke LED-Anzeige", {}, (2, 5, 1), ""),
    "451:0": ("Leuchtstärke LED Standby", {}, (0, 2, 1), ""),
    "452:0": ("Zeit LED auto. Standby", {}, (1, 6, 1), " min"),
    "600:0": (
        "Modbus Kommunikation",
        {0: "deaktiviert", 1: "aktiviert"},
        (0, 1, 1),
        "",
    ),
    "601:0": ("Modbus Adresse", {}, (10, 50, 1), ""),
    "602:0": (
        "Modbus Baudrate",
        {0: "9600 Baud", 1: "19200 Baud"},
        (0, 1, 1),
        "",
    ),
    "901:0": ("Relative Feuchte Grenzwert min (FL)", {}, (35, 50, 1), " %"),
    "901:1": ("Relative Feuchte Grenzwert max (IL)", {}, (55, 85, 1), " %"),
    "902:0": ("CO2 Grenzwert min", {}, (500, 900, 10), " ppm"),
    "902:1": ("CO2 Grenzwert max", {}, (1000, 1500, 10), " ppm"),
    "903:0": ("VOC Grenzwert min", {}, (500, 900, 10), " ppm"),
    "903:1": ("VOC Grenzwert max", {}, (1000, 1500, 10), " ppm"),
    "905:0": (
        "Konfiguration Sensoren",
        {
            0: "Keine Sensoren",
            1: "1x Sensor intern, Kein externer Sensor",
            2: "1x Sensor intern, 1x externer Sensor",
            3: "1x Sensor intern, 2x externer Sensor",
            4: "1x Sensor intern, 3x externer Sensor",
            5: "Kein interner Sensor, 1x externer Sensor",
            6: "Kein interner Sensor, 2x externer Sensor",
            7: "kein interner Sensor, 3x externer Sensor",
        },
        (0, 7, 1),
        "",
    ),
    "1200:0": ("EnOcean-Funk", {0: "nein", 1: "ja"}, (0, 1, 1), ""),
    "1201:0": (
        "Anzahl Leistungsteile",
        {
            0: "Keine weiteren LTs/RLS",
            1: "LT/RLS",
            2: "2 LTs",
            3: "3 LTs",
            4: "Slave Nr. 1",
            5: "Slave Nr. 2",
            6: "Slave Nr. 3",
        },
        (0, 4, 1),
        "",
    ),
    "1202:0": (
        "Anzahl FWL-PushPull-30 (TwinUnit)",
        {
            0: "Kein FWL-PushPull-30 (TwinUnit)",
            1: "1 Gerät FWL-PushPull-30 (TwinUnit)",
            2: "2 Geräte FWL-PushPull-30 (TwinUnit)",
            3: "3 Geräte FWL-PushPull-30 (TwinUnit)",
        },
        (0, 3, 1),
        "",
    ),
}


CURVES = {*range(109, 117), *range(160, 192), *range(410, 442)}


EXTRA_CONFIG = {
    100,
    103,
    117,
    122,
    141,
    156,
    204,
    205,
    206,
    278,
    280,
    290,
    402,
    820,
    821,
    900,
    904,
    *range(1507, 1512),
    1528,
    1536,
}


# 0xAA markiert Schreibrechte im Geräteprofil. Die beiden Funk-Master-IDs
# gehören zum Vergleich, bleiben aber beim Wiederherstellen gesperrt.
SETTINGS = {
    f"{pid}:{sub}": (pid, sub)
    for pid, (_, _, count, access, _) in PROFILE.items()
    if access & 0xAA or pid in (1528, 1536)
    for sub in range(count)
    if f"{pid}:{sub}" in CONFIG or pid in CURVES or pid in EXTRA_CONFIG
}


def address(key: str) -> tuple[int, int]:
    return tuple(map(int, key.split(":")))


def category(key: str) -> str:
    if key in CONFIG:
        return "IBS"
    return "Kennlinie" if SETTINGS[key][0] in CURVES else "Erweitert"
