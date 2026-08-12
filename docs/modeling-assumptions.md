# Modeling Assumptions

Read this before quoting a number from the API.

## Conventions

- **Annual resolution.** No monthly or hourly cash flows. Hourly *prices* are
  supported as a revenue shape, but they are integrated to an annual total.
- **Nominal dollars.** Costs are entered in year-1 dollars and escalated by their
  own escalators. There is no single inflation rate, and none is applied to revenue.
- **No general inflation on revenue.** Use `ppa_escalation`, `tou_escalation` or
  `hourly_escalation`.
- **Taxes are never negative.** A loss is carried forward, not refunded.
- **`lcoe` and `cash_flows_project` are unlevered** and do not move with
  `debt_fraction`. `cash_flows_equity`, `taxes` and `irr` are levered and do.
- **ITC and PTC are mutually exclusive** for a facility; requesting both is a 422.

## What the model does not do

These are simplifications, not bugs. They bound how far you should trust a result:

- **No tax-capacity test at the investor level.** Partnership loss allocations are
  capped by capital accounts, but the model cannot see whether a partner has
  enough outside income to use the deduction. Tax credits are likewise assumed
  usable when a federal liability exists.
- **DSCR sculpting does not itself size debt.** With `debt_fraction` sizing,
  sculpting flattens DSCR at whatever level the debt happens to imply. Only
  `size_debt_to_dscr` makes `target_dscr` binding.
- **IDC assumes a linear monthly draw** over `construction_months`.
- **The DSRA earns no interest** and is released in a single amount at the end of
  the debt term.
- **Financing fees are capitalised, not amortised** as a deduction.
- **No depreciation recapture**, and no ITC transferability or direct pay
  (IRA §6418 / §6417).
- **Sale-leaseback residual value is an input**, not a modelled market value, and
  is taxed as gain against the remaining book basis.
- **Salvage value is taxed as ordinary income** in the final year.

## Sensitivity

There is no sensitivity endpoint. Vary an input across calls and compare — the
models are cheap and deterministic. The inputs worth sweeping first are usually
`ppa_price_y1`, `capex`, `degradation`, `discount_rate` and `debt_fraction`.
