"""Firmwarekatalog, Datentypabgleich und Diagnoseexport."""

import json
import sys
from datetime import datetime, timezone

from .groups import PARAMETERS
from .profile import CODES, PROFILE, TYPE_NAMES
from .protocol import metadata, sample
from .settings import CONFIG, address
from .values import diagnostic_entry


def catalog(session, args):
    labels = dict(PARAMETERS)
    for key, spec in CONFIG.items():
        labels.setdefault(address(key)[0], spec[0])
    labels.update(
        {
            135: "TwinUnit Feuchte",
            137: "TwinUnit Status",
            204: "Automatik",
            281: "Feuchte intern",
            282: "Temperatur intern",
            300: "Fehler",
            6000: "Versionsdaten",
        }
    )
    rows = []
    for pid, group, access, dtype, size in metadata(
        session, (51, 52, 56, 57, 58)
    ):
        rows.append(
            dict(
                id=pid,
                group=group,
                access_code=access,
                type_code=dtype,
                datatype=TYPE_NAMES[dtype]
                if dtype < len(TYPE_NAMES)
                else f"Code {dtype}",
                count=size,
                profile_label=labels.get(
                    pid, PROFILE[pid][0] if pid in PROFILE else ""
                ),
            )
        )
    rows.sort(key=lambda row: row["id"])
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        print(f"{len(rows)} Parameter | Zugriff als Rohcode")
        print("   ID Gruppe Zugriff Typ      Anzahl  Bezeichnung")
        for r in rows:
            label = r["profile_label"] or "–"
            print(
                f"{r['id']:5} {r['group']:6} {r['access_code']:7} "
                f"{r['datatype']:9} {r['count']:5}  {label}"
            )


def show_types(session):
    rows = metadata(session, (51, 57))
    print(f"WOLF meldet {len(rows)} Parameter.")
    table = {}
    for pid, dtype in rows:
        if pid in PROFILE:
            if pid in table:
                raise ValueError(f"Doppelte Parameter-ID {pid} in Tabelle")
            table[pid] = dtype
    different = 0
    for pid, (_, typ, _, _, _) in sorted(PROFILE.items()):
        dtype = table.get(pid)
        if dtype is None:
            print(f"{pid:5} fehlt in Tabelle")
            continue
        name = (
            TYPE_NAMES[dtype] if dtype < len(TYPE_NAMES) else f"Code {dtype}"
        )
        note = ""
        if dtype != CODES[typ]:
            note = f" (Profil: {typ})"
            different += 1
        print(f"{pid:5} {name}{note}")
    missing = len(PROFILE) - len(table)
    print(f"{len(table)} IDs, {different} Typabweichungen, {missing} fehlen.")
    return bool(different or missing)


def dump_device(session):
    session.validate_profile()
    rows, failed = {}, []
    report = dict(
        format="wolf-pp2x-dump-v1",
        created=datetime.now(timezone.utc).isoformat(),
        serial=session.serial,
        parameters=rows,
        failed=failed,
        note="Feste Parameterplätze ohne Katalogtabellen.",
    )
    for pid, (_, _, count, access, _) in PROFILE.items():
        if 50 <= pid <= 59 or 62 <= pid <= 65:
            continue
        for sub in range(count):
            key = f"{pid}:{sub}"
            try:
                entry = sample(session, pid, sub)
            except (ValueError, OSError) as exc:
                entry = {"error": str(exc)}
                failed.append(key)
            rows[key] = dict(diagnostic_entry(key, entry), access_code=access)
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    print(
        f"{len(rows) - len(failed)}/{len(rows)} gelesen. Fehlend: {failed}",
        file=sys.stderr,
    )
    return bool(failed)
