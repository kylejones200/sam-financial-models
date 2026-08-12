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

## Third-Party Ownership

Behind-the-meter third-party ownership is **not implemented**. The structures on
this page are all front-of-meter.
