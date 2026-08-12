from __future__ import annotations
from typing import Dict

from app.services.common import (
TaxAccount,
ancillary_revenue,
apply_curtailment,
capacity_revenue,
build_depreciation,
build_energy_and_revenue,
build_operating_costs,
dscr_series,
itc_and_depreciable_basis,
)
from app.services.finance_core import (
payback_period,
amortization_schedule,
debt_sculpt_schedule,
size_debt_from_dscr,
compute_idc,
npv,
irr,
lcoe_pv,
)


def compute_merchant(req) -> Dict:
    n = req.analysis_years

    energy, price, revenue = build_energy_and_revenue(
        req, n, price_field="price_y1", escalation_field="price_escalation"
    )
    apply_curtailment(req, n, energy, revenue)

    # A merchant plant stacks energy, capacity and ancillary revenue.
    capacity = capacity_revenue(req, n)
    ancillary = ancillary_revenue(req, n)
    for y in range(1, n + 1):
        revenue[y] += capacity[y] + ancillary[y]

    fixed_om, var_om = build_operating_costs(req, n, energy)

    itc_total, dep_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, dep_basis)

    # Construction spend
    sales_tax = req.capex * req.sales_tax_rate
    base_capex_spend = req.capex + sales_tax
    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
    total_capex_spend = base_capex_spend + idc

    # PTC credits
    ptc = [0.0] * (n + 1)
    for y in range(1, min(getattr(req, 'ptc_years', 0), n) + 1):
        ptc[y] = getattr(req, 'ptc_per_kwh', 0.0) * energy[y]

    # Unlevered book drives CFADS, which debt is sized and sculpted against.
    unlevered = TaxAccount(req)
    ebitda = [0.0] * (n + 1)
    cfads = [0.0] * (n + 1)
    for y in range(1, n + 1):
        ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
        cfads[y] = ebitda[y] - unlevered.annual_tax(ebitda[y] - depreciation[y], ptc[y])

    if getattr(req, 'size_debt_to_dscr', False):
        debt_amt = size_debt_from_dscr(cfads, req.debt_rate, req.debt_term, n, req.target_dscr)
    else:
        debt_amt = total_capex_spend * req.debt_fraction

    if getattr(req, 'debt_sculpt', False) and req.debt_term > 0 and req.debt_rate >= 0:
        debt_sched = debt_sculpt_schedule(debt_amt, req.debt_rate, req.debt_term, n, cfads, req.target_dscr)
    else:
        debt_sched = amortization_schedule(debt_amt, req.debt_rate, req.debt_term, n)

    interest = debt_sched["interest"]
    debt_payment = debt_sched["payment"]
    upfront_fee = debt_amt * getattr(req, 'upfront_fee_rate', 0.0)
    first_year_ds = debt_payment[1] if req.debt_term >= 1 else 0.0
    dsra = (getattr(req, 'dsra_months', 0) / 12.0) * first_year_ds if getattr(req, 'dsra_months', 0) > 0 else 0.0

    equity_cf = [0.0] * (n + 1)
    equity_cf[0] = -(total_capex_spend - debt_amt + upfront_fee + dsra)
    if req.itc_fraction > 0 and req.itc_timing_year0:
        equity_cf[0] += itc_total

    taxes = [0.0] * (n + 1)
    levered = TaxAccount(req)
    for y in range(1, n + 1):
        taxes[y] = levered.annual_tax(ebitda[y] - depreciation[y] - interest[y], ptc[y])
        equity_cf[y] = ebitda[y] - taxes[y] - debt_payment[y]

    if itc_total > 0 and not req.itc_timing_year0:
        equity_cf[1] += itc_total

    # Release DSRA at end of debt term
    if dsra > 0:
        release_year = min(req.debt_term, n)
        equity_cf[release_year] += dsra

    # Unlevered LCOE on the same basis as the single-owner model: capital spend
    # net of ITC plus operating cost and unlevered tax, over delivered generation.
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
    "energy_kwh": energy,
    "capacity_revenue": capacity,
    "ancillary_revenue": ancillary,
    "taxes": taxes,
    "debt_service": debt_payment,
    "dscr": dscr_series(cfads, debt_payment),
    "debt_amount": debt_amt,
    }
