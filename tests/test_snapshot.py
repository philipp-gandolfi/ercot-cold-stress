"""The published EIA-930 extract: the spell analysis and the notebook run on it."""

from datetime import date
from pathlib import Path

import pytest

from ercot_cold.analysis import analyze, read_hours
from ercot_cold.cli import render

ROOT = Path(__file__).parents[1]
EXTRACT = ROOT / "data/ercot_eia930_2021-01-31_2021-02-21.csv"
needs = pytest.mark.skipif(not EXTRACT.exists(), reason="extract not present")


@needs
def test_spell_on_the_public_extract() -> None:
    text = render(analyze(read_hours(EXTRACT), date(2021, 2, 14), date(2021, 2, 19), None))
    assert text == (ROOT / "results/spell_2021-02-14_to_19.txt").read_text().strip()


@needs
def test_notebook_runs() -> None:
    nbformat = pytest.importorskip("nbformat")
    nbclient = pytest.importorskip("nbclient")
    nb = nbformat.read(ROOT / "notebooks/february_2021.ipynb", as_version=4)
    nbclient.NotebookClient(
        nb,
        timeout=120,
        kernel_name="python3",
        resources={"metadata": {"path": str(ROOT / "notebooks")}},
    ).execute()
    out = "\n".join(
        o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", [])
    )
    assert "528 hours" in out and "2021-02-15" in out and "FERC-NERC" in out
