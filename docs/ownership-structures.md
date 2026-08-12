# Ownership Structures

Ownership decides who receives cash, who receives tax benefits, and — critically —
who is *able to use* them.

## Single Owner

One taxable entity holds everything: all revenue, all deductions, all credits.
The simplest structure and the only one here that returns LCOE or can solve for a
contract price.

## Partnership Flip

A tax equity investor contributes capital and takes a large share of taxable
income, loss and credits until it reaches `target_irr_te`, after which
allocations flip toward the sponsor. `cash_share_*` and `taxable_share_*` are set
separately, because cash and tax rarely follow the same ratio.

The model searches for the earliest year at which tax equity's lookback IRR meets
the target, capped at `max_flip_year`.

**Loss allocations are capped at each partner's capital account.** That account is
contributed capital, plus the partner's share of partnership debt, plus any
deficit restoration obligation, less distributions and the ITC basis reduction.
Losses beyond it are suspended and released against later income. This is what
stops the model reporting tax benefits an investor could not actually claim — and
it is why the leveraged flip supports larger allocations than the all-equity one,
since partnership debt lifts both partners' accounts.

Choose **leveraged** or **all-equity** by whether project debt sits inside the
partnership.

## Sale-Leaseback

The developer builds the asset and sells it to a lessor at `sale_price`, then
leases it back for `lease_term`. The lessor owns the asset, so it claims the ITC
and depreciation on the sale price and books after-tax lease income plus any
`residual_value` at the end of the lease.

The lessee's gain on sale is taxable, and its lease payments are deductible
against operating income. Set `tax_lessee: false` for a pre-tax cash view.

Expect `irr_lessee` to be `null` whenever the sale proceeds cover the build cost:
the lessee is cash-positive from year 0, so no IRR exists. Read `npv_lessee`
instead.

## Community Solar

One owner sells to subscribers at `subscriber_price_y1` on the
`subscribed_fraction` of output, with the remainder earning
`unsubscribed_price_y1`. Upfront and annual fixed subscriber payments are not
implemented.

## Behind the meter

A BTM system earns by not buying electricity. Self-consumed generation is worth
the full retail rate; exported generation earns whatever the tariff pays, which
under net billing is materially less. That split is usually the largest single
driver of a BTM result.

**Residential** — the household owns the system. There is no depreciation
(personal property), bill savings are not taxable income, and the ITC is
non-refundable: it offsets tax owed and no more, with the balance carried
forward. Set `annual_tax_capacity` to the household's actual federal liability,
or the model will assume the credit is fully usable in year 1.

**Commercial** — the business owns the system. Depreciation applies, and bill
savings *are* taxable: electricity is a deductible expense, so not paying for it
raises taxable income by the amount saved.

**Third-party ownership** — the developer owns the system, claims the ITC and
depreciation, and charges the host either a fixed lease or a per-kWh PPA. Under a
lease the host carries production risk; under a PPA the developer does. Both
parties' cash flows are returned, because a structure can be good for one and bad
for the other.
