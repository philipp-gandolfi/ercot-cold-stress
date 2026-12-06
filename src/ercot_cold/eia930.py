"""EIA-930 hourly balancing-authority data: keep ERCOT's rows for a period.

EIA publishes six-month CSV files without a key. They carry demand, the day-ahead demand
forecast and net generation by fuel for each balancing authority, hour by hour (UTC). They
carry no reserve or capacity series.
"""

from __future__ import annotations

import csv
import io
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path

URL = "https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_{year}_{half}.csv"
KEEP = {
    "Demand Forecast (MW)": "demand_forecast_mw",
    "Demand (MW)": "load_mw",
    "Net Generation (MW)": "net_generation_mw",
    "Total Interchange (MW)": "interchange_mw",
}
FUEL_PREFIX = "Net Generation (MW) from "


def _number(text: str) -> str:
    t = (text or "").replace(",", "").strip()
    return t if t not in {"", "NA"} else ""


def extract(text: str, start: date, end: date, ba: str = "ERCO") -> list[dict[str, str]]:
    """Rows for one balancing authority whose UTC hour ends on a day from start to end."""
    reader = csv.DictReader(io.StringIO(text))
    fields = reader.fieldnames or []
    fuels = [
        f
        for f in fields
        if f.startswith(FUEL_PREFIX) and "(Adjusted)" not in f and "(Imputed)" not in f
    ]
    out = []
    for r in reader:
        if r.get("Balancing Authority") != ba:
            continue
        utc = datetime.strptime(r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p")
        if not start <= utc.date() <= end:
            continue
        row = {"time": utc.replace(tzinfo=UTC).isoformat()}
        row.update({short: _number(r.get(long, "")) for long, short in KEEP.items()})
        for f in fuels:
            name = f[len(FUEL_PREFIX) :].lower().replace(" ", "_")
            row[f"gen_{name}_mw"] = _number(r.get(f, ""))
        out.append(row)
    return out


def write(rows: list[dict[str, str]], path: Path) -> None:
    with path.open("w", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def fetch(start: date, end: date, destination: Path) -> Path:  # pragma: no cover - network
    half = "Jan_Jun" if start.month <= 6 else "Jul_Dec"
    url = URL.format(year=start.year, half=half)
    request = urllib.request.Request(url, headers={"User-Agent": "ercot-cold-stress"})
    with urllib.request.urlopen(request, timeout=600) as response:
        text = response.read().decode("utf-8-sig")
    rows = extract(text, start, end)
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"ercot_eia930_{start}_{end}.csv"
    write(rows, path)
    stamp = datetime.now(UTC).strftime("%Y-%m-%d")
    (destination / f"ercot_eia930_{start}_{end}_SOURCE.txt").write_text(
        f"Retrieved {stamp} (UTC) from {url}\n"
        f"U.S. Energy Information Administration, Form EIA-930, balancing authority ERCO, "
        f"{len(rows)} hours, UTC hour ending {start} to {end}. Values as published (MW).\n"
    )
    return path
