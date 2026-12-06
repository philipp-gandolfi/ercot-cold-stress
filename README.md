# ercot-cold-stress

[![tests](https://github.com/philipp-gandolfi/ercot-cold-stress/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/ercot-cold-stress/actions/workflows/tests.yml)

**An energy advantage measured over a year says nothing about the coldest morning. ercot-cold-stress looks at ERCOT hour by hour during a cold spell: peak load against the weeks before, the lowest margin between capacity and load, and the hours below a floor you set, read beside what the February 2021 inquiry found.**

Independent open-source project. Not affiliated with or endorsed by ERCOT, FERC, NERC or Grid Status. Download through the gridstatus library; check its terms and ERCOT's.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime · gridstatus for downloads

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/ercot-cold-stress?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `ercot-cold demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/ercot-cold-stress
cd ercot-cold-stress
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
ercot-cold demo
```

## What you will see

```text
MODEL data: invented hourly load and capacity; not ERCOT figures.
Cold spell of 3 days: peak load 71,550 MW
Peak of the 14 days before: 53,000 MW (+35.0%)
Lowest margin, capacity minus load: -3,150 MW
Hours below your margin floor: 24
Read it beside FERC-NERC, February 2021 Cold Weather Outages in Texas and the South Central United States:
- Generating units lost output or failed to start; the inquiry identified equipment freezing and fuel problems among the causes.
- Power losses at natural gas facilities contributed to the decline in gas production.
- The inquiry recommended stronger cold-weather preparedness and better coordination between the gas and electricity systems.
```

## The problem

Texas produces a large share of US oil and gas, yet in February 2021 power and gas supply failed together in the cold. Annual abundance cannot show whether energy arrives at a given place and hour. Reliability has to be read hour by hour, against the conditions that broke it before.

## What it does

- `ercot-cold fetch --start 2026-01-01 --end 2026-01-31` downloads hourly ERCOT load with gridstatus (`pip install '.[fetch]'`).
- `ercot-cold spell hours.csv --start ... --end ... --margin-floor-mw 3000` compares the spell's peak load with the peak of the 14 days before. If you add a `capacity_mw` column from a source you trust, it also reports the lowest margin and the hours below your floor; the tool does not invent capacity or a floor.
- Every report ends with three findings of the FERC-NERC inquiry into February 2021: units lost output or failed to start, with equipment freezing and fuel problems among the causes; power losses at gas facilities cut gas production; the inquiry called for cold-weather preparedness and gas-electric coordination.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The demo runs on invented hours, not ERCOT data. The fetch step uses gridstatus and has not run in this repository's CI. Load alone cannot show why supply fell short; outages by unit and fuel need other sources. The 2021 findings describe that event, not how the system would perform today.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/ercot-cold-stress`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
