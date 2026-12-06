"""Hourly load during a cold spell compared with the weeks before it."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

FINDINGS_2021 = [
    "Generating units lost output or failed to start; the inquiry identified equipment "
    "freezing and fuel problems among the causes.",
    "Power losses at natural gas facilities contributed to the decline in gas production.",
    "The inquiry recommended stronger cold-weather preparedness and better coordination "
    "between the gas and electricity systems.",
]
SOURCE_2021 = (
    "FERC-NERC, February 2021 Cold Weather Outages in Texas and the South Central United States"
)


@dataclass(frozen=True)
class Hour:
    time: datetime
    load_mw: float
    capacity_mw: float | None


def read_hours(path: Path) -> list[Hour]:
    out = []
    with path.open(newline="") as handle:
        for r in csv.DictReader(handle):
            cap = r.get("capacity_mw")
            out.append(
                Hour(
                    time=datetime.fromisoformat(r["time"]),
                    load_mw=float(r["load_mw"]),
                    capacity_mw=float(cap) if cap not in (None, "") else None,
                )
            )
    return sorted(out, key=lambda h: h.time)


@dataclass(frozen=True)
class Spell:
    days: int
    peak_load: float
    baseline_peak: float | None
    min_margin: float | None
    hours_below: int | None


def analyze(hours: list[Hour], start: date, end: date, margin_floor_mw: float | None) -> Spell:
    """Peak load in the spell against the peak of the 14 days before; the lowest margin
    (capacity minus load) and the hours below a floor you set, if capacity is given."""
    spell = [h for h in hours if start <= h.time.date() <= end]
    if not spell:
        raise ValueError("no hours in the spell")
    before = [h for h in hours if start - timedelta(days=14) <= h.time.date() < start]
    margins = [h.capacity_mw - h.load_mw for h in spell if h.capacity_mw is not None]
    below = None
    if margins and margin_floor_mw is not None:
        below = sum(m < margin_floor_mw for m in margins)
    return Spell(
        days=(end - start).days + 1,
        peak_load=max(h.load_mw for h in spell),
        baseline_peak=max((h.load_mw for h in before), default=None),
        min_margin=min(margins) if margins else None,
        hours_below=below,
    )


def fetch(start: date, end: date, destination: Path) -> Path:  # pragma: no cover - network
    """Hourly ERCOT load via gridstatus (pip install '.[fetch]'). Capacity is not included."""
    import gridstatus

    df = gridstatus.Ercot().get_load(start.isoformat(), end=(end + timedelta(days=1)).isoformat())
    time_col = "Interval Start" if "Interval Start" in df.columns else "Time"
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"ercot_load_{start}_{end}.csv"
    with path.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["time", "load_mw", "capacity_mw"])
        for t, load in zip(df[time_col], df["Load"], strict=True):
            w.writerow([t.isoformat(), load, ""])
    return path
