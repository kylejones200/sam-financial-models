# SAM Financial Models

A FastAPI service implementing NREL SAM-style financial models for renewable
energy projects: six front-of-meter ownership structures, annual cash flows, and
the standard project finance metrics.

```bash
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
```

Interactive API docs at <http://127.0.0.1:9000/docs>.

## Start here

* **[Overview](overview.md)** — what this service does and does not do
* **[API Reference](api-reference.md)** — every endpoint and field, generated from the code
* **[Example Workflows](example-workflows.md)** — runnable requests

## Reference

* [Financial Model Types](financial-model-types.md) — the six structures, and what is not implemented
* [Ownership Structures](ownership-structures.md) — who gets the cash and the tax benefits
* [Behind the Meter](behind-the-meter.md) — bill savings, taxability and the non-refundable credit
* [Cash Flow Structure](cash-flow-structure.md) — how each annual series is built
* [Financial Metrics](financial-metrics.md) — NPV, IRR, LCOE, DSCR, payback
* [Incentives and Taxes](incentives-and-taxes.md) — ITC, PTC, PBI, MACRS, carryforwards
* [Modeling Assumptions](modeling-assumptions.md) — read before quoting a number
