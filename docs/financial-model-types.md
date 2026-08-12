# Financial Model Types

This API implements nine ownership structures: six front-of-meter and three
behind-the-meter. SAM itself covers more; the table separates what you can call
here from what you cannot.

## Front of meter

| Structure | Endpoint | Who the cash flows belong to |
|---|---|---|
| Single Owner | `POST /ppa/single-owner/compute` | One taxable owner; equity and unlevered project views |
| Single Owner (solve) | `POST /ppa/single-owner/solve-ppa` | As above, solving for the PPA price that hits a target IRR |
| Merchant | `POST /ppa/merchant/compute` | One taxable owner selling at a market price |
| Leveraged Partnership Flip | `POST /ppa/leveraged-flip/compute` | Tax equity and sponsor, with project debt |
| All-Equity Partnership Flip | `POST /ppa/all-equity-flip/compute` | Tax equity and sponsor, no debt |
| Sale-Leaseback | `POST /ppa/sale-leaseback/compute` | Lessor and lessee |
| Community Solar | `POST /ppa/community-solar/compute` | One owner, subscriber revenue |

## Behind the meter

These earn by displacing retail purchases rather than selling energy, which
changes what a kWh is worth and whether the benefit is taxed.

| Structure | Endpoint | Who the cash flows belong to |
|---|---|---|
| Residential | `POST /btm/residential/compute` | A household; no depreciation, untaxed savings, non-refundable ITC |
| Commercial | `POST /btm/commercial/compute` | A taxable business; depreciation applies and savings are taxable |
| Third-Party Ownership | `POST /btm/third-party/compute` | Developer and host, under a lease or a PPA |

## Solving for price

`POST /solve` takes any of the nine models and returns the price that hits a
target return — PPA price, market price, subscriber rate or retail rate,
depending on the model. Always check `converged`.

All models are annual and denominated in nominal dollars.

## Not implemented

These are part of SAM but **not supported by this API**. Calling for them is not
possible; there is no field to set.

- **Shared savings agreements.** Not implemented.
- **Sub-annual cash flow resolution.** Not implemented; hourly *prices* are
  supported as a revenue shape but are integrated to an annual total.
- **Depreciation recapture** is not modelled.
- **ITC transferability and direct pay** (IRA §6418 / §6417) are not modelled.
- **Investor tax capacity** is not tested front-of-meter. Partnership loss
  allocations are capped by capital accounts, but nothing checks whether a partner
  has outside income to use a deduction. The residential model is the exception:
  `annual_tax_capacity` caps the non-refundable ITC.

## Choosing between them

Use **single owner** when one taxable entity holds everything. It is the simplest
model and the only one that reports both a levered equity view and an unlevered
project view of the same project.

Use a **partnership flip** when a tax equity investor is monetising credits and
depreciation the sponsor cannot use. Choose leveraged or all-equity by whether
project debt sits inside the partnership. Both cap loss allocations at each
partner's capital account, so a partner cannot absorb more loss than its
investment (plus its share of partnership debt, plus any deficit restoration
obligation) supports.

Use **sale-leaseback** when the tax benefits move with legal ownership rather
than through a partnership: the lessor buys the asset, claims the ITC and
depreciation, and leases it back.

Use **merchant** when there is no contract price, only a market curve. It is the
only model that stacks capacity and ancillary service revenue alongside energy.

Behind the meter, the choice is mostly about who can use the tax benefits.
**Residential** and **commercial** assume the host owns the system;
**third-party ownership** exists precisely because many hosts cannot use a credit
or do not want the capital cost, so the developer takes both.
