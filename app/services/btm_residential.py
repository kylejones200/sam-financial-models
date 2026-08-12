"""Host-owned residential system.

A household is not a project company, and modelling it as one gets three things
wrong at once:

* **No depreciation.** A roof array on a private residence is personal property.
  There is no MACRS, no bonus, no basis reduction.
* **Bill savings are not taxable income.** Not buying electricity is not earning
  money. Nothing on the revenue side is taxed.
* **The ITC is non-refundable** (IRC §25D). It offsets tax owed and no more, with
  the balance carried forward. Treating it as cash at close flatters any
  household whose liability is smaller than the credit.
"""
from __future__ import annotations

from typing import Dict

from app.services.btm_common import (
    NonRefundableCredit,
    build_bill_savings,
    levelized_cost_of_energy,
    loan_schedule,
)
from app.services.common import series_with_escalation
from app.services.finance_core import irr, npv, payback_period


def compute_btm_residential(req) -> Dict:
    n = req.analysis_years

    generation, self_consumed, exported, bill_savings = build_bill_savings(req, n)

    # Operating cost: no property tax or land lease on a private residence.
    operating_cost = [0.0] * (n + 1)
    om = series_with_escalation(req.fixed_om, req.om_escalation, n)
    for y in range(1, n + 1):
        operating_cost[y] = om[y] + req.var_om_per_kwh * generation[y]

    # Inverter or battery replacement, a real cost over a 25-year residential horizon.
    if req.replacement_cost > 0 and 1 <= req.replacement_year <= n:
        operating_cost[req.replacement_year] += req.replacement_cost

    total_cost = req.capex * (1 + req.sales_tax_rate)

    # The credit is claimed against the household's own tax capacity.
    itc_amount = total_cost * req.itc_fraction
    credit = NonRefundableCredit(
        itc_amount, req.annual_tax_capacity, req.credit_carryforward
    )

    loan_amount = total_cost * req.loan_fraction
    loan = loan_schedule(loan_amount, req.loan_rate, req.loan_term, n)
    loan_payment = loan["payment"]

    cash_flows = [0.0] * (n + 1)
    itc_realised = [0.0] * (n + 1)

    # Year 0: cash down payment, less any upfront rebate.
    cash_flows[0] = -(total_cost - loan_amount) + req.upfront_rebate

    for y in range(1, n + 1):
        realised = credit.claim() if y <= req.itc_claim_years else 0.0
        itc_realised[y] = realised
        cash_flows[y] = bill_savings[y] - operating_cost[y] - loan_payment[y] + realised

    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_cost - req.upfront_rebate
    for y in range(1, n + 1):
        # Loan payments are excluded: the discount rate already prices financing.
        lcoe_costs[y] = operating_cost[y] - itc_realised[y]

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
        "loan_payment": loan_payment,
        "itc_realised": itc_realised,
        "itc_unused": credit.balance,
        "loan_amount": loan_amount,
    }
