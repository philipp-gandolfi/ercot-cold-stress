from datetime import date, datetime, timedelta

import pytest

from ercot_cold.analysis import Hour, analyze
from ercot_cold.cli import main


def hours(days: int, load: float, cap: float | None, start: datetime) -> list[Hour]:
    return [Hour(start + timedelta(hours=i), load, cap) for i in range(days * 24)]


def test_spell_against_baseline_and_margin() -> None:
    before = hours(14, 40_000, 60_000, datetime(2027, 1, 1))
    spell = hours(2, 55_000, 58_000, datetime(2027, 1, 15))
    s = analyze(before + spell, date(2027, 1, 15), date(2027, 1, 16), 5_000)
    assert s.peak_load == 55_000 and s.baseline_peak == 40_000
    assert s.min_margin == 3_000 and s.hours_below == 48 and s.days == 2


def test_without_capacity_no_margin() -> None:
    s = analyze(
        hours(1, 1.0, None, datetime(2027, 1, 15)), date(2027, 1, 15), date(2027, 1, 15), 10
    )
    assert s.min_margin is None and s.hours_below is None and s.baseline_peak is None


def test_empty_spell_rejected() -> None:
    with pytest.raises(ValueError):
        analyze([], date(2027, 1, 15), date(2027, 1, 15), None)


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "FERC-NERC" in capsys.readouterr().out
