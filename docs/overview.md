# Overview

This is a FastAPI service implementing the core financial equations that NREL's
System Advisor Model uses to turn energy production into project economics. It is
not SAM, and it does not simulate energy production — you supply generation, it
returns cash flows and metrics.

## What it does

Given capital cost, operating cost, a generation profile, financing terms, tax
treatment and incentives, each endpoint builds an annual cash flow table and
returns NPV, IRR, payback, and where applicable LCOE and DSCR — decomposed into
the underlying series so you can audit any year.

Six structures are supported, all front-of-meter and annual. See
[Financial Model Types](financial-model-types.md) for the list, and
[API Reference](api-reference.md) for every field.

## What it is for

- Pre-feasibility screening: is this project financeable at this price?
- Comparing ownership structures on identical project economics
- Solving for the contract price that clears a target return
- Sizing debt against a coverage covenant

## What it is not for

It is annual, deterministic, and simplified in ways that matter for a financial
close. Read [Modeling Assumptions](modeling-assumptions.md) before quoting a
number — particularly the list of what the model does not do.

## Design commitments

Two are worth stating up front, because they shape every result:

**The API refuses rather than guesses.** A revenue mode without its data, an
unsupported depreciation class, ITC and PTC claimed together — each is a `422`
naming the field. None of them produce a plausible-looking number built on a bad
assumption.

**Unlevered outputs stay unlevered.** `lcoe` and `cash_flows_project` come from a
tax book that takes no interest deduction, so they do not move when you change
`debt_fraction`. Equity returns do.
