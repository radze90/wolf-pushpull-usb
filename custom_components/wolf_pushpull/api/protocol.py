"""USB-Leseanfragen, Antwortprüfung und Parametertabellen."""

import struct
import time

from .profile import CODES, PROFILE, WIRE
from .values import four_bytes, interpret, scalar


def exchange(dev, param, seq, sub_id=0, count=1):
    """Lies einen Parameter und verwerfe verspätete USB-Antworten."""
    text_request = (
        param in PROFILE and PROFILE[param][1] == "String" and count == 254
    )
    if (
        not text_request
        and count != 1
        and (param not in (51, 52, 56, 57, 58) or not 1 <= count <= 28)
    ):
        raise ValueError("Blockabfrage nur für Metadaten")
    # Nur der ausgehende Report benötigt die führende Report-ID 0.
    packet = struct.pack("<BBBHHH56x", 0, seq, 6, param, sub_id, count)
    requested = count
    sent = dev.write(packet)
    if sent != len(packet):
        raise OSError("Anfrage unvollständig")
    deadline = time.monotonic() + 2
    while True:
        remaining = int((deadline - time.monotonic()) * 1000)
        if remaining <= 0:
            raise TimeoutError(
                "Keine passende Antwort innerhalb von zwei Sekunden"
            )
        data = bytes(dev.read(65, remaining))
        if not data:
            raise TimeoutError("Keine Antwort innerhalb von zwei Sekunden")
        if len(data) == 65 and data[0] == 0:
            data = data[1:]
        if len(data) != 64:
            raise ValueError(f"Unerwartete Antwortlänge {len(data)}")
        run, code, number, sub, count = struct.unpack_from("<BBHHH", data)
        if run != seq:
            continue  # verspätete Antwort auf eine frühere Anfrage
        if (
            text_request
            and (code, number, sub) == (6, param, sub_id)
            and count <= 56
        ):
            end = 8 + count
            return data[8:end]
        if text_request:
            raise ValueError(
                f"Text {number}[{sub}]: Code {code}, Länge {count}"
            )
        if (code, number, sub, count) != (6, param, sub_id, requested):
            raise ValueError(
                f"Abweichende Antwort: Code={code}, ID={number}, "
                f"Sub-ID={sub}, Anzahl={count}"
            )
        return data[8:]


def metadata(session, columns):
    count = scalar(50, session.get(50))
    if not 1 <= count <= 4096:
        raise ValueError(f"Parameteranzahl {count} unplausibel. Abbruch.")
    rows = []
    for start in range(0, count, 28):
        length = min(28, count - start)
        blocks = []
        for pid in columns:
            raw = exchange(
                session.dev, pid, session.next_id(), sub_id=start, count=length
            )
            blocks.append(struct.unpack_from(f"<{length}H", raw))
        rows.extend(zip(*blocks))
    return rows


def string_bytes(session, pid, slot):
    # Das obere Byte wählt den Textplatz, das untere den Zeichenversatz.
    buf = bytearray()
    while len(buf) < 256:
        data = exchange(
            session.dev,
            pid,
            session.next_id(),
            sub_id=(slot << 8) | len(buf),
            count=254,
        )
        buf.extend(data)
        if not buf:
            return b""
        if len(buf) >= buf[0] + 1:
            end = 1 + buf[0]
            return bytes(buf[1:end])
        if len(data) < 56:
            break
    raise ValueError(f"Unvollständiger Text {pid}, Platz {slot}")


def sample(session, pid, sub):
    if PROFILE[pid][1] == "String":
        raw = string_bytes(session, pid, sub)
    else:
        report = exchange(session.dev, pid, session.next_id(), sub_id=sub)
        raw = report[: struct.calcsize("<" + WIRE[pid])]
    return {"raw": raw.hex(), "value": interpret(pid, raw)}


class Reader:
    """Serielle Abfragen und Profilprüfung für CLI und HA."""

    def __init__(self, dev, info):
        self.dev = dev
        self.serial = info.get("serial_number") or ""
        self.seq = 0

    def next_id(self) -> int:
        if getattr(self, "before_request", None):
            self.before_request()
        if self.seq:
            time.sleep(0.08)
        self.seq = self.seq % 255 + 1
        return self.seq

    def get(self, param, sub=0):
        data = exchange(self.dev, param, self.next_id(), sub_id=sub)
        return four_bytes(param, data)

    def validate_profile(self) -> None:
        """Prüfe ID, Zugriffsrechte, Datentyp und Anzahl vor der Sicherung."""
        table = metadata(self, (51, 56, 57, 58))
        expected = [
            (p, access, CODES[typ], n)
            for p, (_, typ, n, access, _) in PROFILE.items()
        ]
        if sorted(table) != sorted(expected):
            raise ValueError(
                "Gerätekatalog weicht vom Profil ab. types und catalog prüfen."
            )
        self._profile_rows = table

    def validate_write_block(self, pid):
        """Prüfe den Katalogblock des Schreibziels auch bei offener Verbindung."""
        rows = self._profile_rows
        index = next(i for i, row in enumerate(rows) if row[0] == pid)
        start = index // 28 * 28
        block = rows[start:start + 28]
        for column, param in enumerate((51, 56, 57, 58)):
            raw = exchange(self.dev, param, self.next_id(), start, len(block))
            if struct.unpack_from(f"<{len(block)}H", raw) != tuple(
                row[column] for row in block
            ):
                raise ValueError("Parameterprofil des Schreibziels geändert")
