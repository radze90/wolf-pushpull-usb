"""Gerätesitzung mit Profilprüfung und bestätigten Schreibzugriffen."""

import struct
import sys
import time
from datetime import datetime, timezone

from .profile import CODES, PROFILE
from .protocol import exchange, metadata, sample
from .settings import CONFIG, FORMAT, SETTINGS, address, category
from .values import decode_setting, four_bytes


class Session:
    """Verwalte Laufnummern, Geräteprofil und geprüfte Schreibzugriffe."""

    def __init__(self, dev, info):
        self.dev = dev
        self.serial = info.get("serial_number") or ""
        self.seq = 0

    def next_id(self) -> int:
        if self.seq:
            time.sleep(0.08)
        self.seq = self.seq % 255 + 1
        return self.seq

    def get(self, param, sub=0):
        data = exchange(self.dev, param, self.next_id(), sub_id=sub)
        return four_bytes(param, data)

    def setting(self, key):
        return self.get(*address(key))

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

    def read_config(self) -> dict:
        started = datetime.now(timezone.utc).isoformat()
        self.validate_profile()
        version = [sample(self, 6000, i)["value"] for i in range(2)]
        values = {}
        for index, (key, (pid, sub)) in enumerate(SETTINGS.items()):
            if index % 100 == 0:
                print(
                    f"Lese Konfiguration {index}/{len(SETTINGS)}",
                    file=sys.stderr,
                    flush=True,
                )
            try:
                entry = sample(self, pid, sub)
            except (OSError, ValueError) as exc:
                entry = {"error": str(exc)}
            name, dtype, _, access, unit = PROFILE[pid]
            values[key] = dict(
                entry,
                name=name,
                datatype=dtype,
                unit=unit,
                category=category(key),
                access_code=access,
            )
        return dict(
            format=FORMAT,
            device="24a8:0000 PP2x",
            serial=self.serial,
            version=version,
            started=started,
            created=datetime.now(timezone.utc).isoformat(),
            settings=values,
            missing=[k for k, v in values.items() if "error" in v],
        )

    def write_once(self, key: str, old: bytes, target: bytes) -> None:
        if (
            key not in CONFIG
            or len(target) != 4
            or not decode_setting(key, target)[1]
        ):
            raise ValueError("Kein zulässiger Konfigurationswert")
        if target != four_bytes(address(key)[0], target):
            raise ValueError("Unzulässige Restbytes im Zielwert")
        if self.setting(key) != old:
            raise ValueError(
                f"{key} wurde zwischenzeitlich geändert. Abbruch."
            )
        param, sub = address(key)
        seq = self.next_id()
        packet = struct.pack("<BBBHHH4s52x", 0, seq, 7, param, sub, 1, target)
        print(f"Schreibversuch {key}", flush=True)
        if self.dev.write(packet) != len(packet):
            raise OSError("Übertragung unvollständig. Zustand prüfen.")
        ack = bytes(self.dev.read(65, 2000))
        if len(ack) == 65 and ack[0] == 0:
            ack = ack[1:]
        matched = len(ack) == 64 and struct.unpack_from("<BBHHH", ack) == (
            seq,
            7,
            param,
            sub,
            1,
        )
        time.sleep(0.5)
        actual = self.setting(key)
        print(f"{key} zurückgelesen: {actual.hex()}")
        if not matched or actual != target:
            raise ValueError(f"{key}: Antwort unklar. Keine Wiederholung.")
