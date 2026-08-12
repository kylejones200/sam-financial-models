# Cash Flow Structure

Every model builds annual arrays indexed `0..analysis_years`. Index 0 is
financial close; operations run from index 1. Any series you get back has that
same shape, so `cash_flows_equity[5]` is year 5.

## Year 0

| Component | Effect |
|---|---|
| Capex plus sales tax | Cash out |
| Construction interest (IDC) | Capitalised into total spend |
| Debt draw | Cash in, reducing the equity cheque |
| Upfront financing fee | Cash out, funded by equity |
| DSRA funding | Cash out, released at the end of the debt term |
| ITC | Cash in, when `itc_timing_year0` is true |

## Revenue

Revenue is generation times price. Generation starts at `energy_year1_kwh` and
declines by `degradation` each year. Price depends on `revenue_mode`:

- `simple` — one price escalating at `ppa_escalation` (or `price_escalation` for merchant)
- `tou` — priced buckets weighted by `tou_shares`, which must sum to 1.0
- `hourly` — two 8760-length arrays, integrated to an annual total

`tou` and `hourly` require their arrays. A request naming a mode without them is
rejected with a 422, never modelled as zero revenue.

Added on top, where the model supports them: production-based incentive for the
first `pbi_years`, and `salvage_value` in the final year. **Note that SAM applies
no general inflation to revenue** — growth comes from the price escalator alone.

## Operating expenses

Fixed O&M, property tax and insurance escalate at `om_escalation`; land lease has
its own escalator; variable O&M scales with generation. Property tax and
insurance are assessed on capex plus sales tax. There is deliberately no single
inflation rate — each component escalates on its own.

## Depreciation

MACRS on capex plus sales tax, less the ITC basis reduction (half the credit
under current law). `bonus_depreciation_fraction` takes part of that basis in
year 1 and runs MACRS on the remainder — it moves deductions forward without
creating them, so total depreciation is unchanged.

Class lives: 3, 5, 7, 10, 15 and 20 years. The 3/5/7/10-year tables are 200%
declining balance, 15 and 20 are 150%, all half-year convention. Each recovers
exactly 100% of basis. An unsupported class life is a 422, not a silent zero.

## Taxes

Taxable income is EBITDA less depreciation less interest. State tax is computed
first and (optionally) deducted from federal income. Losses produce **no refund**
— they are carried forward under `nol_carryforward` and shelter up to
`nol_limit_fraction` of a later year's income. Tax credits then reduce the
federal liability, with the unused balance carried forward.

**Taxes are never negative in any model.**

## Two tax books

The single-owner and merchant models keep two:

- **Levered** — deducts interest. Drives `taxes`, `cash_flows_equity` and `irr`.
- **Unlevered** — deducts no interest. Drives CFADS (and therefore debt sizing and
  sculpting), `cash_flows_project`, and `lcoe`.

That separation is why LCOE and project cash flow do not move when you change
`debt_fraction`, while equity IRR does.

## Partnership allocations

In the flips the partnership pays no entity-level tax. Cash is distributed by
`cash_share_*_te` and taxable income allocated by `taxable_share_*_te`, switching
after `flip_year`.

Loss allocations are capped at each partner's **capital account**: contributed
capital, plus that partner's share of partnership debt, plus any deficit
restoration obligation, less distributions and the ITC basis reduction. Losses
beyond that are suspended and released against later income. Tax credits are not
capital-account limited — they are capped by each partner's own tax liability,
which sits outside this model.
