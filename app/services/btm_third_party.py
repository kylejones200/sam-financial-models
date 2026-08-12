"""Third-party ownership: developer owns, host consumes.

The point of TPO is that the two parties are in different tax positions. The
developer can use depreciation and the ITC; the host often cannot, or does not
want the capital cost. So the model has to answer two separate questions:

* **Developer** — do the host payments justify building it?
* **Host** — is paying the developer cheaper than paying the utility?

A structure can be good for one and bad for the other, so both cash flows are
returned rather than a single blended number.

`host_payment_mode` selects between the two contracts SAM distinguishes:

* `lease` — a fixed annual payment, escalating, regardless of production. The
  host carries the production risk.
* `ppa` — a per-kWh price on what the system actually generates. The developer
  carries the production risk.
"""
from __future__ import annotations

from typing import Dict, List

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
)


def compute_btm_third_party(req) -> Dict:
    n = req.analysis_years

    generation, self_consumed, exported, bill_savings = build_bill_savings(req, n)

    host_payment: List[float] = [0.0] * (n + 1)
    if req.host_payment_mode == "lease":
        lease = series_with_escalation(req.lease_payment_y1, req.lease_escalation, n)
        for y in range(1, n + 1):
            host_payment[y] = lease[y] if y <= req.contract_term else 0.0
    else:
        price = series_with_escalation(req.ppa_price_y1, req.ppa_escalation, n)
        for y in range(1, n + 1):
            host_payment[y] = generation[y] * price[y] if y <= req.contract_term else 0.0

    # ----- Developer -----
    sales_tax = req.capex * req.sales_tax_rate
    assessed_base = req.capex + sales_tax
    operating_cost = [0.0] * (n + 1)
    om = series_with_escalation(req.fixed_om, req.om_escalation, n)
    insurance = series_with_escalation(assessed_base * req.insurance_rate, req.om_escalation, n)
    for y in range(1, n + 1):
        operating_cost[y] = om[y] + insurance[y] + req.var_om_per_kwh * generation[y]
    if req.replacement_cost > 0 and 1 <= req.replacement_year <= n:
        operating_cost[req.replacement_year] += req.replacement_cost

    ptc = [0.0] * (n + 1)
    for y in range(1, min(getattr(req, "ptc_years", 0), n) + 1):
        ptc[y] = getattr(req, "ptc_per_kwh", 0.0) * generation[y]

    itc_value, depreciable_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, depreciable_basis)

    idc = compute_idc(assessed_base, req.construction_months, req.construction_interest_rate)
    total_capex_spend = assessed_base + idc
    debt_amount = total_capex_spend * req.debt_fraction
    debt = amortization_schedule(debt_amount, req.debt_rate, req.debt_term, n)
    interest = debt["interest"]
    debt_payment = debt["payment"]

    ebitda = [0.0] * (n + 1)
    cfads = [0.0] * (n + 1)
    unlevered = TaxAccount(req)
    for y in range(1, n + 1):
        ebitda[y] = host_payment[y] - operating_cost[y]
        cfads[y] = ebitda[y] - unlevered.annual_tax(ebitda[y] - depreciation[y], ptc[y])

    developer_cf = [0.0] * (n + 1)
    developer_taxes = [0.0] * (n + 1)
    developer_cf[0] = -(total_capex_spend - debt_amount)
    if req.itc_timing_year0 and itc_value > 0:
        developer_cf[0] += itc_value

    levered = TaxAccount(req)
    for y in range(1, n + 1):
        credits = ptc[y] + (itc_value if (y == 1 and not req.itc_timing_year0) else 0.0)
        developer_taxes[y] = levered.annual_tax(
            ebitda[y] - depreciation[y] - interest[y], credits
        )
        developer_cf[y] = ebitda[y] - developer_taxes[y] - debt_payment[y]

    # Residual value to the developer if the host does not buy the system out.
    if req.buyout_value > 0:
        buyout_year = min(req.contract_term, n)
        developer_cf[buyout_year] += req.buyout_value * (1 - req.tax_rate)

    # ----- Host -----
    # The host contributes no capital; its position is savings less payments. A
    # commercial host is taxed on the net benefit, a residential one is not.
    host_cf = [0.0] * (n + 1)
    host_tax = TaxAccount(req)
    for y in range(1, n + 1):
        net_benefit = bill_savings[y] - host_payment[y]
        host_cf[y] = net_benefit
        if req.host_is_taxable:
            host_cf[y] -= host_tax.annual_tax(net_benefit)
    if req.buyout_value > 0:
        host_cf[min(req.contract_term, n)] -= req.buyout_value

    # What the host effectively pays per kWh, to compare against its retail rate.
    host_costs = [0.0] * (n + 1)
    for y in range(1, n + 1):
        host_costs[y] = host_payment[y]

    return {
        "npv_developer": npv(req.discount_rate, developer_cf),
        "irr_developer": irr(developer_cf),
        "npv_host": npv(req.discount_rate, host_cf),
        "irr_host": irr(host_cf),
        "host_lcoe": levelized_cost_of_energy(host_costs, generation, req.discount_rate),
        "payback_years_developer": payback_period(developer_cf),
        "payback_years_host": payback_period(host_cf),
        "cash_flows_developer": developer_cf,
        "cash_flows_host": host_cf,
        "energy_kwh": generation,
        "self_consumed_kwh": self_consumed,
        "exported_kwh": exported,
        "bill_savings": bill_savings,
        "host_payment": host_payment,
        "depreciation": depreciation,
        "interest": interest,
        "taxes_developer": developer_taxes,
        "debt_service": debt_payment,
        "dscr": dscr_series(cfads, debt_payment),
        "debt_amount": debt_amount,
    }
