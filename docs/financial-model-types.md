# Financial Model Types

This API implements six front-of-meter structures. SAM itself covers more; the
table separates what you can call here from what you cannot.

## Implemented

| Structure | Endpoint | Who the cash flows belong to |
|---|---|---|
| Single Owner | `POST /ppa/single-owner/compute` | One taxable owner; equity and unlevered project views |
| Single Owner (solve) | `POST /ppa/single-owner/solve-ppa` | As above, solving for the PPA price that hits a target IRR |
| Merchant | `POST /ppa/merchant/compute` | One taxable owner selling at a market price |
| Leveraged Partnership Flip | `POST /ppa/leveraged-flip/compute` | Tax equity and sponsor, with project debt |
| All-Equity Partnership Flip | `POST /ppa/all-equity-flip/compute` | Tax equity and sponsor, no debt |
| Sale-Leaseback | `POST /ppa/sale-leaseback/compute` | Lessor and lessee |
| Community Solar | `POST /ppa/community-solar/compute` | One owner, subscriber revenue |

All are annual, front-of-meter, and denominated in nominal dollars.

## Not implemented

These are part of SAM but **not supported by this API**. Calling for them is not
possible; there is no field to set.

- **Residential and commercial behind-the-meter.** Not implemented: host-owned
  systems, third-party ownership, residential lease.
- **Retail bill savings** as a revenue source. Not implemented.
- **Shared savings agreements.** Not implemented.
- **Capacity payments and curtailment payments** as revenue streams. Not implemented.
- **Merchant ancillary service markets** (SAM models up to four). Not implemented.
- **Community solar upfront and annual fixed subscriber payments.** Only
  generation-based subscriber revenue, plus an optional wholesale rate on
  unsubscribed output, is implemented.

## Choosing between them

Use **single owner** when one taxable entity holds everything — it is the only
model that returns LCOE and the only one with a price solver.

Use a **partnership flip** when a tax equity investor is monetising credits and
depreciation the sponsor cannot use. Choose leveraged or all-equity by whether
project debt sits inside the partnership. Both cap loss allocations at each
partner's capital account, so a partner cannot absorb more loss than its
investment (plus its share of partnership debt, plus any deficit restoration
obligation) supports.

Use **sale-leaseback** when the tax benefits move with legal ownership rather
than through a partnership: the lessor buys the asset, claims the ITC and
depreciation, and leases it back.

Use **merchant** when there is no contract price, only a market curve.
