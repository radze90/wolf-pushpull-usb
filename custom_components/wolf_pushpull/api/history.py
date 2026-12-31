"""Auswertung der zeitversetzten Leserunden ohne Annahme einer Timerskala."""

from datetime import datetime, timezone
from statistics import median

from .plant import required


def utc(stamp):
    return datetime.fromtimestamp(stamp, timezone.utc).isoformat(timespec="seconds")


def summary(rows):
    """Seit der letzten Ausgangsmessung. Leselücken nie überbrücken."""
    rates = {"253:0": [], "260:0": []}
    markers = []
    previous = None
    samples = complete = gaps = 0
    rows = list(rows)
    last = max((i for i, row in enumerate(rows)
                if row.get("note") == "baseline"), default=0)
    for row in rows[last:]:
        if "note" in row:
            if row["note"] == "baseline":
                markers.clear()
                samples = complete = gaps = 0
                previous = None
                for series in rates.values():
                    series.clear()
            markers.append({"utc": utc(row["started"]), "marker": row["note"]})
            if row["note"] == "finish":
                break
            continue
        if "error" in row:
            gaps += 1
            previous = None
            continue
        samples += 1
        if (not row["failed"] and not row.get("missing")
                and required() <= row["values"].keys()):
            complete += 1
        if previous is not None:
            for key, series in rates.items():
                if key in previous["failed"] or key in row["failed"]:
                    continue
                before = previous["values"].get(key)
                after = row["values"].get(key)
                if before and after and before > after > 0:
                    dt = row["times"][key] - previous["times"][key]
                    if 0 < dt <= 60:
                        series.append((before - after) / dt)
        previous = row
    return {
        "samples": samples, "complete": complete, "gaps": gaps,
        "markers": markers,
        "timers": {
            key: {
                "intervals": len(series),
                "median_raw_per_second": round(median(series), 3) if series else None,
            }
            for key, series in rates.items()
        },
    }
