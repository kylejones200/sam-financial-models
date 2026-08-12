"""Host-owned commercial system.

Unlike a residence, a commercial host is a taxable business, which flips two of
the residential simplifications:

* **Bill savings are taxable.** Electricity is a deductible operating expense, so
  not paying for it raises taxable income by exactly the amount saved. Treating
  BTM savings as tax-free is the single largest error available in this model.
* **Depreciation applies.** The system is business property: MACRS, bonus
  depreciation, and the ITC basis reduction all behave as they do front-of-meter.

The ITC is the business credit (IRC §48E) rather than the residential one, so it
runs through the ordinary tax book with credit carryforward.
"""
from __future__ import annotations

from typing import Dict

from app.services.btm_common import build_bill_savings, levelized_cost_of_energy
from app.services.common import (
    TaxAccount,
    build_depreciation,
    dscr_series,
    itc_and_depreciable_basis,
    series_with_escalation,
)
from app.services.finance_core import (
    amortization_schedule,
    compute_idc,
    irr,
    npv,
    payback_period,
    size_debt_from_dscr,
)


def compute_btm_commercial(req) -> Dict:
    n = req.analysis_years

    generation, self_consumed, exported, bill_savings = build_bill_savings(req, n)

    sales_tax = req.capex * req.sales_tax_rate
    assessed_base = req.capex + sales_tax
    property_and_insurance_y1 = assessed_base * (req.property_tax_rate + req.insurance_rate)

    operating_cost = [0.0] * (n + 1)
    om = series_with_escalation(req.fixed_om, req.om_escalation, n)
    prop_ins = series_with_escalation(property_and_insurance_y1, req.om_escalation, n)
    for y in range(1, n + 1):
        operating_cost[y] = om[y] + prop_ins[y] + req.var_om_per_kwh * generation[y]

    if req.replacement_cost > 0 and 1 <= req.replacement_year <= n:
        operating_cost[req.replacement_year] += req.replacement_cost

    ptc = [0.0] * (n + 1)
    for y in range(1, min(getattr(req, "ptc_years", 0), n) + 1):
        ptc[y] = getattr(req, "ptc_per_kwh", 0.0) * generation[y]

    itc_value, depreciable_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, depreciable_basis)

    idc = compute_idc(assessed_base, req.construction_months, req.construction_interest_rate)
    total_capex_spend = assessed_base + idc

    # Savings behave exactly like revenue for tax purposes.
    ebitda = [0.0] * (n + 1)
    unlevered_taxes = [0.0] * (n + 1)
    cfads = [0.0] * (n + 1)
    unlevered = TaxAccount(req)
    for y in range(1, n + 1):
        ebitda[y] = bill_savings[y] - operating_cost[y]
        unlevered_taxes[y] = unlevered.annual_tax(ebitda[y] - depreciation[y], ptc[y])
        cfads[y] = ebitda[y] - unlevered_taxes[y]

    if req.size_debt_to_dscr:
        debt_amount = size_debt_from_dscr(
            cfads, req.debt_rate, req.debt_term, n, req.target_dscr
        )
    else:
        debt_amount = total_capex_spend * req.debt_fraction

    debt = amortization_schedule(debt_amount, req.debt_rate, req.debt_term, n)
    interest = debt["interest"]
    debt_payment = debt["payment"]

    taxes = [0.0] * (n + 1)
    cash_flows = [0.0] * (n + 1)
    cash_flows[0] = -(total_capex_spend - debt_amount) + req.upfront_rebate
    if req.itc_timing_year0 and itc_value > 0:
        cash_flows[0] += itc_value

    levered = TaxAccount(req)
    for y in range(1, n + 1):
        credits = ptc[y] + (itc_value if (y == 1 and not req.itc_timing_year0) else 0.0)
        taxes[y] = levered.annual_tax(ebitda[y] - depreciation[y] - interest[y], credits)
        cash_flows[y] = ebitda[y] - taxes[y] - debt_payment[y]

    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_capex_spend - req.upfront_rebate - (
        itc_value if req.itc_timing_year0 else 0.0
    )
    for y in range(1, n + 1):
        lcoe_costs[y] = operating_cost[y]

    return {
        "npv": npv(req.discount_rate, cash_flows),
        "irr": irr(cash_flows),
        "lcoe": levelized_cost_of_energy(lcoe_costs, generation, req.discount_rate),
        "payback_years": payback_period(cash_flows),
        "discounted_payback_years": payback_period(cash_flows, req.discount_rate),
        "cash_flows": cash_flows,
        "energy_kwh": generation,
        "self_consumed_kwh": self_consumed,
        "exported_kwh": exported,
        "bill_savings": bill_savings,
        "operating_cost": operating_cost,
        "depreciation": depreciation,
        "interest": interest,
        "taxes": taxes,
        "debt_service": debt_payment,
        "dscr": dscr_series(cfads, debt_payment),
        "debt_amount": debt_amount,
    }
