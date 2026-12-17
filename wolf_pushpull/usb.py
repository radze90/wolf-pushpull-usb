"""Geräteauswahl und Zugriff über Linux hidraw oder HIDAPI."""

import os
import subprocess
import sys
from pathlib import Path

DEVICE_ID = "24a8:0000"


VENDORS = (0x1252, 0x24A8)


def linux_candidates():
    """Ermittle die Gerätenummer bei jeder Verbindung neu."""
    for entry in sorted(Path("/sys/class/hidraw").glob("hidraw[0-9]*")):
        try:
            target = entry.resolve(strict=True)
            lines = (entry / "device/uevent").read_text().splitlines()
            props = dict(line.split("=", 1) for line in lines if "=" in line)
            if props.get("HID_ID", "").upper() != "0003:000024A8:00000000":
                continue
            if props.get("HID_NAME", "").strip() not in (
                "HERMES electronic GmbH PP2x",
                "PP2x",
            ):
                continue
            major, minor = map(int, (entry / "dev").read_text().split(":"))
            yield dict(
                path="/dev/" + entry.name,
                serial_number=props.get("HID_UNIQ", ""),
                node=os.makedev(major, minor),
                target=target,
            )
        except FileNotFoundError:
            continue


class LinuxHID:
    """Exklusiver Zugriff auf eine geprüfte hidraw-Schnittstelle."""

    def __init__(self, info):
        import fcntl
        import stat

        self.fd = os.open(
            info["path"],
            os.O_RDWR | os.O_NONBLOCK | os.O_CLOEXEC | os.O_NOFOLLOW,
        )
        try:
            st = os.fstat(self.fd)
            if (
                not stat.S_ISCHR(st.st_mode)
                or st.st_rdev != info["node"]
                or list(linux_candidates()) != [info]
            ):
                raise OSError("HID-Zuordnung geändert. Bitte list ausführen.")
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise OSError(
                    "PP2x belegt. Zuerst monitor oder anderen Zugriff beenden."
                ) from exc
        except BaseException:
            self.close()
            raise

    def write(self, data):
        if len(data) != 65 or data[0] != 0:
            raise ValueError("Ungültiger PP2x-Report")
        return os.write(self.fd, data)

    def read(self, size, timeout_ms):
        import select

        poll = select.poll()
        poll.register(self.fd, select.POLLIN)
        events = poll.poll(timeout_ms)
        if not events:
            return b""
        if events[0][1] & (select.POLLERR | select.POLLHUP | select.POLLNVAL):
            raise OSError(
                "HIDRAW-Verbindung abgebrochen. USB und Treiber prüfen."
            )
        data = os.read(self.fd, size)
        if not data:
            raise OSError("HIDRAW-Gerät getrennt.")
        return data

    def close(self):
        os.close(self.fd)


def open_linux(vid, pid):
    if (vid, pid) != (0x24A8, 0):
        raise ValueError("Linux-HIDRAW unterstützt derzeit PP2x 24a8:0000.")
    devices = list(linux_candidates())
    if len(devices) != 1:
        raise ValueError(
            f"{len(devices)} PP2x-HIDRAW-Geräte. Erwartet genau eines. "
            "Bitte lsusb -t und /dev/hidraw* prüfen."
        )
    return LinuxHID(devices[0]), devices[0]


def open_hidapi(vid, pid):
    try:
        import hid
    except ImportError as err:
        raise ImportError(
            "hidapi fehlt oder konnte nicht geladen werden. "
            "Installation: python3 -m pip install hidapi"
        ) from err
    if not hasattr(hid, "device") or not hasattr(hid, "enumerate"):
        raise ImportError(
            "Das geladene Modul hid passt nicht zum Paket hidapi."
        )

    # HIDAPI interpretiert PID 0 als Wildcard. Immer selbst exakt vergleichen.
    devices = []
    for d in hid.enumerate(vid, pid):
        if (d.get("vendor_id"), d.get("product_id")) != (vid, pid):
            continue
        page, usage = d.get("usage_page"), d.get("usage")
        product = (d.get("product_string") or "").strip()
        if pid == 0:
            if (product, page, usage) != ("PP2x", 0xFF00, 1):
                continue
        elif page is None or page < 0xFF00:
            continue
        devices.append(d)
    if len(devices) != 1 or not devices[0].get("path"):
        raise ValueError(
            f"{len(devices)} passende Schnittstellen. "
            "Kein eindeutiger Gerätepfad, keine Anfrage gesendet."
        )
    dev = hid.device()
    dev.open_path(devices[0]["path"])
    return dev, devices[0]


def list_devices():
    if sys.platform.startswith("linux"):
        items = list(linux_candidates())
        for info in items:
            print("24a8:0000 PP2x HIDRAW", info["path"])
        if not items:
            print("Kein PP2x-HIDRAW-Gerät gefunden.")
    elif sys.platform == "darwin":
        data = subprocess.check_output(["hidutil", "list"], text=True)
        matches = [
            line
            for line in data.splitlines()
            if line.lower().startswith(("0x1252 ", "0x24a8 "))
        ]
        print("\n".join(matches) or "Kein WOLF-HID-Kandidat erkannt.")
    else:
        import hid

        for item in hid.enumerate():
            if item["vendor_id"] in VENDORS:
                print(
                    "%04x:%04x" % (item["vendor_id"], item["product_id"]),
                    item["product_string"],
                    item["usage_page"],
                )
