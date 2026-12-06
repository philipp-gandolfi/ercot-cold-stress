"""Command line: ercot-cold demo | fetch | spell FILE."""

from __future__ import annotations

import argparse
from datetime import date
from importlib import resources
from pathlib import Path

from ercot_cold import __version__
from ercot_cold.analysis import FINDINGS_2021, SOURCE_2021, Spell, analyze, fetch, read_hours


def render(s: Spell) -> str:
    lines = [f"Cold spell of {s.days} days: peak load {s.peak_load:,.0f} MW"]
    if s.baseline_peak:
        lines.append(
            f"Peak of the 14 days before: {s.baseline_peak:,.0f} MW "
            f"({s.peak_load / s.baseline_peak - 1:+.1%})"
        )
    if s.min_margin is not None:
        lines.append(f"Lowest margin, capacity minus load: {s.min_margin:,.0f} MW")
    if s.hours_below is not None:
        lines.append(f"Hours below your margin floor: {s.hours_below}")
    lines.append(f"Read it beside {SOURCE_2021}:")
    lines += [f"- {f}" for f in FINDINGS_2021]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ercot-cold")
    parser.add_argument("--version", action="version", version=f"ercot-cold {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="analyze bundled MODEL hours")
    f = sub.add_parser("fetch", help="download ERCOT load with gridstatus")
    f.add_argument("--start", type=date.fromisoformat, required=True)
    f.add_argument("--end", type=date.fromisoformat, required=True)
    f.add_argument("--destination", type=Path, default=Path("fetched"))
    e = sub.add_parser("fetch-eia930", help="ERCOT hours from EIA-930 six-month files (no key)")
    e.add_argument("--start", type=date.fromisoformat, required=True)
    e.add_argument("--end", type=date.fromisoformat, required=True)
    e.add_argument("--destination", type=Path, default=Path("data"))
    s = sub.add_parser("spell", help="analyze a CSV of hours (time, load_mw, capacity_mw)")
    s.add_argument("path", type=Path)
    s.add_argument("--start", type=date.fromisoformat, required=True)
    s.add_argument("--end", type=date.fromisoformat, required=True)
    s.add_argument("--margin-floor-mw", type=float)
    args = parser.parse_args(argv)
    if args.command == "fetch":
        print(f"Wrote {fetch(args.start, args.end, args.destination)}")
        return 0
    if args.command == "fetch-eia930":
        from ercot_cold import eia930

        print(f"Wrote {eia930.fetch(args.start, args.end, args.destination)}")
        return 0
    if args.command == "spell":
        hours = read_hours(args.path)
        print(render(analyze(hours, args.start, args.end, args.margin_floor_mw)))
        return 0
    with resources.as_file(
        resources.files("ercot_cold").joinpath("examples/model_hours.csv")
    ) as path:
        hours = read_hours(path)
    print("MODEL data: invented hourly load and capacity; not ERCOT figures.")
    print(render(analyze(hours, date(2027, 1, 15), date(2027, 1, 17), 3000)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
