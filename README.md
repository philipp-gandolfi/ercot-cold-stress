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

- `ercot-cold fetch-eia930 --start 2021-01-31 --end 2021-02-21` reads EIA's public six-month EIA-930 file (no key) and keeps ERCOT's hours: demand, the day-ahead demand forecast, net generation and generation by fuel. The extract and its source note are in [`data/`](data/); the workflow **snapshot public data** rebuilds them.
- The notebook [`notebooks/february_2021.ipynb`](notebooks/february_2021.ipynb) shows the spell day by day: forecast and demand peaks, the largest gap between them, and average gas, coal, nuclear and wind output. A test executes it on every run.
- `ercot-cold spell hours.csv --start ... --end ...` compares the spell's peak load with the peak of the 14 days before. With a `capacity_mw` column from a source you trust it also reports the lowest margin and the hours below a floor you set; the tool invents neither.
- Every report ends with three findings of the FERC-NERC inquiry into February 2021, as the inquiry stated them. The repository adds no cause of its own.

## Result on the public extract

`ercot-cold spell data/ercot_eia930_2021-01-31_2021-02-21.csv --start 2021-02-14 --end 2021-02-19` prints:

```text
Cold spell of 6 days: peak load 69,215 MW
Peak of the 14 days before: 63,716 MW (+8.6%)
Read it beside FERC-NERC, February 2021 Cold Weather Outages in Texas and the South Central United States:
- Generating units lost output or failed to start; the inquiry identified equipment freezing and fuel problems among the causes.
- Power losses at natural gas facilities contributed to the decline in gas production.
- The inquiry recommended stronger cold-weather preparedness and better coordination between the gas and electricity systems.
```

Hours are UTC. Demand here is load served; during load shedding it understates what customers would have used.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

EIA-930 has no reserve or capacity series, so reserves are not shown; ERCOT's own reports hold them. Served demand cannot say how much load was shed or why. Values are as published by EIA and may be revised. The gridstatus path (`ercot-cold fetch`, extra `fetch`) is optional and not used for the published extract. The MODEL demo hours are invented.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/ercot-cold-stress`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
