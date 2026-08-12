# Financial Metrics

Every metric below is returned by at least one endpoint. Nothing on this page is
aspirational — see [API Reference](api-reference.md) for exactly which model
returns which field.

## Net Present Value (NPV)

Present value of the cash flow stream at `discount_rate`, with year 0 undiscounted:

```
NPV = Σ  CF_y / (1 + r)^y     for y = 0..analysis_years
```

Single-owner, merchant and community solar report equity NPV as `npv`. The two
flips report `npv_tax_equity` and `npv_sponsor`; sale-leaseback reports
`npv_lessor` and `npv_lessee`.

## Internal Rate of Return (IRR)

The rate at which NPV is zero, solved on the same stream.

**IRR is `null` when the cash flow never changes sign.** This is not an error. A
sale-leaseback lessee whose sale proceeds exceed the build cost is cash-positive
from year 0 onward, and no rate sets that stream to zero. A structure whose
incentives fully fund the equity does the same. Read `null` as "undefined here",
and use NPV or payback instead.

## Levelized Cost of Energy (LCOE)

Present value of costs over present value of generation:

```
LCOE = Σ (cost_y / (1+r)^y)  /  Σ (kWh_y / (1+r)^y)
```

The cost stream is capital spend net of ITC, plus operating cost, plus tax.

**LCOE here is unlevered and does not move with `debt_fraction`.** The taxes in
the numerator come from a tax book that takes no interest deduction, and debt
service is excluded entirely — the discount rate already carries the cost of
capital. Financing a project more aggressively changes its equity return, not its
cost of energy.

Returned by the single-owner model only.

## Debt Service Coverage Ratio (DSCR)

```
DSCR_y = CFADS_y / debt service_y
```

CFADS is unlevered after-tax operating cash flow. `dscr` is `null` in years with
no debt service, which is why it is typed as a nullable list.

**`target_dscr` only constrains the model when you ask it to.** By default
`debt_fraction` sizes the debt and `target_dscr` is inert. Set
`size_debt_to_dscr: true` to size debt to the present value of CFADS/target DSCR;
add `debt_sculpt: true` to hold the ratio flat across the whole debt term.

Returned by single-owner, merchant, community solar, the leveraged flip and BTM
commercial and third-party ownership.

## Payback Period

Years until cumulative cash flow first turns non-negative, with the recovery year
interpolated on the assumption that its cash arrives evenly.

`payback_years` is undiscounted; `discounted_payback_years` discounts at
`discount_rate` first and is always the longer of the two. Both are `null` when
the stream never recovers — never read that as zero.

The flips report `payback_years_tax_equity` and `payback_years_sponsor`;
sale-leaseback reports the lessor and lessee separately.

## Solving for a price

`POST /solve` inverts the question: instead of "what return does this price give",
it answers "what price gives this return". It works on any of the nine models,
bisecting that model's price lever against its headline IRR.

Three outcomes, all reported honestly in `converged` and `solve_message`:

* **Converged** — `price_solved` achieves `target`.
* **Out of range** — no price between `price_min` and `price_max` reaches the
  target. `price_solved` is the closest sampled, and `converged` is false.
* **Discontinuous** — the metric steps across the target without passing through
  it. This is normal for the partnership flips: `flip_year` is an integer, so the
  sponsor's return jumps as the price crosses the threshold that buys tax equity
  its return a year earlier.

## Reading them together

No single number decides a project. A structure can show a strong equity IRR
purely because it is heavily levered, while its DSCR sits below what a lender
would accept. Check NPV positive, LCOE against the achievable contract price,
DSCR against the lender's covenant, and payback against the horizon you care
about — then look at whether the ITC or PTC assumption driving the return is one
the project can actually claim.
