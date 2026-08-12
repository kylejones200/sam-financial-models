# Behind the Meter

A front-of-meter project sells every kWh. A behind-the-meter system mostly
*avoids buying* them, and that difference changes three things that are easy to
get wrong.

## What a kWh is worth

Generation splits in two, and the halves are worth different amounts:

| | Worth | Why |
|---|---|---|
| **Self-consumed** | The full retail rate | It displaces a purchase the host would have made |
| **Exported** | `export_rate_y1` | Whatever the tariff pays: the retail rate under full net metering, less under net billing, nothing where export is uncompensated |

`self_consumption_fraction` sets the split, capped by `annual_load_kwh_y1` where
you supply it — a system cannot displace more electricity than the host uses.

**The export tariff is usually the largest single lever in a BTM case.** On the
same 500 kW commercial system, moving from full net metering to no export credit
takes NPV from roughly \$168k to \$10k. If you change one input to test a result,
change this one.

## Whether the benefit is taxed

| Host | Savings taxable? | Depreciation? |
|---|---|---|
| Residential | **No** — not buying electricity is not earning income | **No** — personal property |
| Commercial | **Yes** — electricity is a deductible expense, so not paying for it raises taxable income | **Yes** — MACRS and bonus apply |

Treating a commercial host's bill savings as tax-free is the largest error
available in a BTM model: it overstates the benefit by the tax rate, every year,
for the whole horizon.

## Whether the credit can actually be used

The residential ITC (IRC §25D) is **non-refundable**. It reduces a tax bill to
zero and no further, with the remainder carried forward.

`annual_tax_capacity` is the household's actual federal liability. It defaults to
effectively unlimited, which quietly assumes the whole credit lands in year 1 —
fine for a large earner, wrong for most households buying a large system. On a
\$20,000 array the difference between an unconstrained credit and a \$500/year
liability is roughly 145 basis points of IRR, and `itc_unused` tells you how much
of the credit expired unclaimed.

The commercial ITC (IRC §48E) is the ordinary business credit and runs through
the normal tax book with credit carryforward.

## Third-party ownership

The developer owns the system and takes the tax benefits; the host takes the bill
savings and pays for them. Two contracts:

* **`lease`** — a fixed annual payment regardless of production. The *host*
  carries production risk.
* **`ppa`** — a per-kWh price on actual generation. The *developer* carries it.

Both parties' cash flows come back, because a structure can be good for one and
bad for the other. Compare `host_lcoe` against the host's retail rate: below it,
the host is better off; above it, the host is paying more than the utility would
have charged.

Set `host_is_taxable` for a commercial host, whose net benefit is taxable income.

`irr_host` is usually `null`, and that is correct rather than an error: a host
contributes no capital, so its cash flow never turns negative and no rate sets it
to zero. Read `npv_host` instead.

## Equipment replacement

`replacement_cost` and `replacement_year` put an inverter or battery replacement
into the operating cost of a single year. Over a 25-year residential horizon this
is a real cost, and omitting it flatters the result.
