# SAM Financial Models API (FastAPI)

This FastAPI app implements core financial equations used in NREL SAM to evaluate renewable energy project cash flows and metrics.

**Nine ownership structures** — six front-of-meter, three behind-the-meter — plus a
generic price solver.

- **Core engine**: NPV, IRR, LCOE, DSCR, payback, CRF, MACRS (3/5/7/10/15/20-year), bonus depreciation, ITC/PTC/PBI, debt amortization and sculpting, capital accounts, NOL and credit carryforwards.
- **Front of meter**: single owner, merchant, leveraged and all-equity partnership flips, sale-leaseback, community solar.
- **Behind the meter**: residential, commercial, third-party ownership (lease or PPA) — priced off bill savings rather than energy sales.
- **`POST /solve`**: the price that hits a target return, for any model.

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

Pages: Overview, API Reference, Financial Model Types, Cash Flow Structure, Financial Metrics, Ownership Structures, Behind the Meter, Incentives and Taxes, Modeling Assumptions, Example Workflows.

## React frontend

- From project root: `cd frontend && npm install && npm run dev`
- Open http://localhost:5173 (ensure the API is running on port 9000, e.g. `./run.sh`)

## API Overview

- GET `/health` → health check
- POST `/ppa/single-owner/compute` → single owner cash flows and metrics
- POST `/ppa/single-owner/solve-ppa` → PPA price for a target IRR (simple revenue mode only)
- POST `/ppa/merchant/compute`, `/ppa/leveraged-flip/compute`, `/ppa/all-equity-flip/compute`, `/ppa/sale-leaseback/compute`, `/ppa/community-solar/compute`
- POST `/btm/residential/compute`, `/btm/commercial/compute`, `/btm/third-party/compute`
- POST `/solve` → the price that hits a target return, for any of the nine models

Full field-level reference: [`docs/api-reference.md`](docs/api-reference.md), generated from the models.

## Notes and assumptions (aligned with NREL SAM webinars)

- **Model structure**: Annual cash flows from project (and partner) perspective; suitable for pre-feasibility and quick evaluation.
- **Year 0**: Initial investment, incentives (ITC), construction financing; **years 1+**: revenue, O&M, taxes, debt.
- **Costs**: Input in year-1 dollars; O&M, property/insurance, land lease use per-component escalation (no single “inflation” rate).
- **Revenue**: SAM does not apply general inflation to revenue; use **PPA escalation** (or TOU/hourly escalation) to grow revenue.
- **Metrics**: NPV, IRR, LCOE, DSCR; consider as a set (e.g. NPV > 0, reasonable PPA, reasonable IRR and debt size).
- MACRS: 3, 5, 7, 10, 15 and 20-year, half-year convention (200% DB through the 10-year class, 150% DB for 15 and 20). ITC basis reduction configurable; PTC and tax carryforwards as noted in code.

### Conventions worth knowing before you read the numbers

- **`lcoe` and `cash_flows_project` are unlevered.** They are computed from a tax book that takes no interest deduction, so both are invariant to `debt_fraction`. `cash_flows_equity`, `taxes` and `irr` are levered and do move with capital structure.
- **Taxes are never negative.** A loss year produces no refund; it is carried forward under `nol_carryforward` (80% limit by default) and shelters later income.
- **Partnership flips cap tax losses at each partner's capital account.** Contributions plus each partner's share of partnership debt set the capacity; excess losses are suspended and released against later income. `deficit_restoration_te` / `deficit_restoration_sponsor` buy additional capacity. Without this a flip reports tax benefits no investor could actually realise.
- **`target_dscr` only binds when you ask it to.** `debt_fraction` sizes debt as a share of cost. Set `size_debt_to_dscr=true` to size to the PV of CFADS/target DSCR instead; combine with `debt_sculpt=true` to hold the target flat across the debt term.
- **ITC and PTC are mutually exclusive** for a facility; requesting both is a 422.
- **`revenue_mode` must come with its data.** `tou` requires `tou_prices_y1` and `tou_shares` (summing to 1); `hourly` requires two 8760-length arrays. An incomplete request is a 422 rather than a model silently built on zero revenue.
- **The solvers report `converged`.** When the target is unreachable within the price bounds, or the metric steps across it, `converged` is `false` and the returned price is only the closest sampled. `solve_message` says which.
- **LCOE excludes income tax** as well as debt service, so it moves with neither capital structure nor the price charged. The ITC stays in: it subsidises capital, not revenue.
- **Behind the meter, self-consumed generation is worth the retail rate and exports only the export rate.** A commercial host's bill savings are taxable (electricity is a deductible expense); a household's are not. The residential ITC is non-refundable — set `annual_tax_capacity` or the model assumes the whole credit lands in year 1.

## NREL SAM template (2011 xlsm) conversion

Features from the [NREL SAM PPA financial model template](https://sam.nrel.gov/) that are now in code:

- **Production-based incentive (PBI)** — Single-owner request accepts `pbi_per_kwh` ($/kWh), `pbi_years`, and `pbi_escalation`; added to revenue for the first `pbi_years` years.
- **Salvage value** — Single-owner request accepts `salvage_value` ($) added to revenue in the final analysis year.

## Not implemented

- **Shared savings agreements.**
- **Sub-annual cash-flow resolution.** All models are annual; hourly *prices* are supported as a revenue shape but integrate to an annual total.
- **Depreciation recapture**, and **ITC transferability / direct pay** (IRA §6418 / §6417).
- **Investor tax capacity front-of-meter.** Partnership losses are capped by capital accounts, but nothing tests whether a partner has outside income to use a deduction. BTM residential is the exception — `annual_tax_capacity` caps the non-refundable credit.

## Validation status

The suite proves the models are **self-consistent**. It does not prove they agree
with SAM — only a comparison against a real SAM run does that, and
`tests/test_sam_reference.py` skips until someone adds one. See
[`tests/reference/README.md`](tests/reference/README.md). Treat every number as
verified-against-itself until that fixture exists.

See inline docstrings for details.
