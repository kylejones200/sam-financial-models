# SAM Financial Models API (FastAPI)

This FastAPI app implements core financial equations used in NREL SAM to evaluate renewable energy project cash flows and metrics.

Features:
- Core engine: NPV, IRR, LCOE, CRF, MACRS depreciation (5/7/15-year), ITC/PTC, debt amortization, taxes.
- PPA Single Owner endpoint with configurable inputs (capex, opex, PPA price/escalation, energy, degradation, taxes, incentives, debt).
- Extensible structure to add BTM (residential/commercial) and other PPA structures.

## Quickstart

1. Install [UV](https://docs.astral.sh/uv/) (Python package manager).
2. From the project root, sync the environment and run the server:
```bash
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
```
 Or use the script (same as above):
```bash
./run.sh
```
3. Open docs at http://127.0.0.1:9000/docs

Dependencies are in `pyproject.toml` and locked in `uv.lock`. To regenerate the lock file after changing dependencies: `uv lock`. For pip-only setups you can export: `uv export --no-hashes -o requirements.txt`.

## Documentation (Read the Docs)

Documentation lives in `docs/` and is built with [MkDocs](https://www.mkdocs.org/). It is suitable for [Read the Docs](https://readthedocs.org/).

- **Build locally:** `uv sync --extra dev` then `uv run mkdocs serve` — open http://127.0.0.1:8000
- **Read the Docs:** Add the repo in Read the Docs; it will use `.readthedocs.yaml` and `mkdocs.yml`

Pages: Overview, Financial Model Types, Cash Flow Structure, Financial Metrics, Ownership Structures, Incentives and Taxes, Modeling Assumptions, Example Workflows.

## React frontend

- From project root: `cd frontend && npm install && npm run dev`
- Open http://localhost:5173 (ensure the API is running on port 9000, e.g. `./run.sh`)

## API Overview

- GET `/health` → health check
- POST `/ppa/single-owner/compute` → compute cash flows and metrics for PPA Single Owner
- POST `/ppa/single-owner/solve-ppa` → **solution mode**: specify `target_irr`, get the PPA price ($/kWh) that achieves it (simple revenue mode only)
- POST `/ppa/...` → other models: leveraged-flip, all-equity-flip, sale-leaseback, merchant, community-solar

## Notes and assumptions (aligned with NREL SAM webinars)

- **Model structure**: Annual cash flows from project (and partner) perspective; suitable for pre-feasibility and quick evaluation.
- **Year 0**: Initial investment, incentives (ITC), construction financing; **years 1+**: revenue, O&M, taxes, debt.
- **Costs**: Input in year-1 dollars; O&M, property/insurance, land lease use per-component escalation (no single “inflation” rate).
- **Revenue**: SAM does not apply general inflation to revenue; use **PPA escalation** (or TOU/hourly escalation) to grow revenue.
- **Metrics**: NPV, IRR, LCOE; consider as a set (e.g. NPV > 0, reasonable PPA, reasonable IRR and debt size).
- MACRS: 5, 7, 15-year (200% DB, half-year); ITC basis reduction configurable; PTC and tax carryforwards as noted in code.

## NREL SAM template (2011 xlsm) conversion

Features from the [NREL SAM PPA financial model template](https://sam.nrel.gov/) that are now in code:

- **Production-based incentive (PBI)** — Single-owner request accepts `pbi_per_kwh` ($/kWh), `pbi_years`, and `pbi_escalation`; added to revenue for the first `pbi_years` years.
- **Salvage value** — Single-owner request accepts `salvage_value` ($) added to revenue in the final analysis year.

## Not yet implemented (from SAM deck)

- **Capacity payments** and **curtailment payments** for PPA revenue.
- **Merchant**: explicit ancillary service markets (up to 4) and capacity revenue streams.
- **Community solar**: upfront and annual fixed subscriber payments (in addition to generation-based).
- **BTM**: Residential, commercial, third-party ownership (behind-the-meter) and bill savings.

See inline docstrings for details.
