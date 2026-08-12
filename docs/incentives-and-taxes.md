# Incentives and Taxes

## Investment Tax Credit (ITC)

`itc_fraction` of eligible cost, claimed at close (`itc_timing_year0: true`) or in
year 1. Claiming it reduces the depreciable basis by
`itc_basis_reduction_fraction` of the credit — 0.5 under current law.

In the flips, `itc_alloc_te_fraction` splits the credit between tax equity and
sponsor, and the same basis reduction is charged against the claiming partner's
capital account.

In sale-leaseback the lessor claims it, on the sale price rather than build cost.

## Production Tax Credit (PTC)

`ptc_per_kwh` on generation for `ptc_years`. It offsets federal tax liability
rather than arriving as cash; unused credit carries forward when
`credit_carryforward` is set.

**ITC and PTC cannot both be claimed for the same facility.** Requesting both is
a 422 rather than a result that double-counts.

## Production-based incentive (PBI)

`pbi_per_kwh` for the first `pbi_years`, escalating at `pbi_escalation`. Unlike
the PTC this is taxable revenue, not a credit. Single-owner only.

## Depreciation

MACRS over 3, 5, 7, 10, 15 or 20 years — 200% declining balance through the
10-year class, 150% for 15 and 20, half-year convention throughout. Each schedule
recovers exactly 100% of basis.

`bonus_depreciation_fraction` takes part of the basis in year 1 and runs MACRS on
the rest. It accelerates deductions; it does not increase them.

Depreciation beyond `analysis_years` is truncated — set a horizon at least as long
as the class life to recover the full basis.

## Losses and carryforwards

Taxable income is EBITDA less depreciation less interest. When it is negative:

- **Taxes are floored at zero.** No model books a refund.
- With `nol_carryforward` (default), the loss is carried and shelters up to
  `nol_limit_fraction` (default 80%) of a later year's income.
- Without it, the loss is simply unused.

State tax is computed first and deducted from federal income when
`state_tax_deductible_from_federal` is set.

## What is not modelled

- **Investor tax capacity.** The model assumes a partner can use an allocated
  deduction or credit against its own liability. Capital accounts cap *loss
  allocations*, but nothing tests outside income.
- **Depreciation recapture** is not modelled.
- **ITC transferability and direct pay** (IRA §6418 / §6417) are not modelled.
- **State rebates and grants** — there is no field for them.
