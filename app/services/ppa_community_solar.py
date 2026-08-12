from __future__ import annotations
from typing import Dict

from app.services.common import (
TaxAccount,
build_depreciation,
build_operating_costs,
dscr_series,
itc_and_depreciable_basis,
series_with_degradation,
series_with_escalation,
)
from app.services.finance_core import (
amortization_schedule, compute_idc, npv, irr, lcoe_pv, payback_period,
)


def compute_community_solar(req) -> Dict:
    n = req.analysis_years

    energy = series_with_degradation(req.energy_year1_kwh, req.degradation, n)
    price = series_with_escalation(req.subscriber_price_y1, req.subscriber_price_escalation, n)

    # Only subscribed output earns the subscriber rate; unsubscribed output earns
    # the (optional) wholesale rate. O&M is incurred on all output either way.
    subscribed_energy = [0.0] * (n + 1)
    revenue = [0.0] * (n + 1)
    unsubscribed_price = series_with_escalation(
        getattr(req, 'unsubscribed_price_y1', 0.0),
        getattr(req, 'unsubscribed_price_escalation', 0.0),
        n,
    )
    for y in range(1, n + 1):
        subscribed_energy[y] = energy[y] * req.subscribed_fraction
        revenue[y] = (
            subscribed_energy[y] * price[y]
            + (energy[y] - subscribed_energy[y]) * unsubscribed_price[y]
        )

    # Subscribers commonly pay an upfront fee plus a fixed annual charge on top of
    # (or instead of) the per-kWh rate.
    subscribers = getattr(req, 'subscriber_count', 0)
    annual_fixed = series_with_escalation(
        subscribers * getattr(req, 'annual_fixed_payment_per_subscriber', 0.0),
        getattr(req, 'annual_fixed_payment_escalation', 0.0),
        n,
    )
    for y in range(1, n + 1):
        revenue[y] += annual_fixed[y]
    upfront_subscriber_payment = subscribers * getattr(req, 'upfront_payment_per_subscriber', 0.0)

    fixed_om, var_om = build_operating_costs(req, n, energy)

    itc_total, dep_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, dep_basis)

    sales_tax = req.capex * req.sales_tax_rate
    base_capex_spend = req.capex + sales_tax
    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
    total_capex_spend = base_capex_spend + idc

    debt_amt = total_capex_spend * req.debt_fraction
    debt_sched = amortization_schedule(debt_amt, req.debt_rate, req.debt_term, n)
    interest = debt_sched["interest"]
    debt_payment = debt_sched["payment"]

    equity_cf = [0.0] * (n + 1)
    equity_cf[0] = -(total_capex_spend - debt_amt) + upfront_subscriber_payment
    if req.itc_fraction > 0 and req.itc_timing_year0:
        equity_cf[0] += itc_total

    # This model used to compute `tax = taxable_income * tax_rate` with no floor,
    # so a loss year produced an immediate refund that the other five models
    # correctly deferred. It now shares their tax book.
    taxes = [0.0] * (n + 1)
    ebitda = [0.0] * (n + 1)
    cfads = [0.0] * (n + 1)
    unlevered = TaxAccount(req)
    levered = TaxAccount(req)
    for y in range(1, n + 1):
        ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
        cfads[y] = ebitda[y] - unlevered.annual_tax(ebitda[y] - depreciation[y])
        taxes[y] = levered.annual_tax(ebitda[y] - depreciation[y] - interest[y])
        equity_cf[y] = ebitda[y] - taxes[y] - debt_payment[y]

    if itc_total > 0 and not req.itc_timing_year0:
        equity_cf[1] += itc_total

    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_capex_spend - (itc_total if req.itc_timing_year0 else 0.0)
    for y in range(1, n + 1):
        lcoe_costs[y] = fixed_om[y] + var_om[y]
    if itc_total > 0 and not req.itc_timing_year0:
        lcoe_costs[1] -= itc_total

    return {
    "npv": npv(req.discount_rate, equity_cf),
    "lcoe": lcoe_pv(lcoe_costs, energy, req.discount_rate),
    "payback_years": payback_period(equity_cf),
    "discounted_payback_years": payback_period(equity_cf, req.discount_rate),
    "irr": irr(equity_cf),
    "cash_flows_equity": equity_cf,
    "taxes": taxes,
    "debt_service": debt_payment,
    "dscr": dscr_series(cfads, debt_payment),
    "debt_amount": debt_amt,
    }
