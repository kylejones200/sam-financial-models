from __future__ import annotations
from typing import Dict

from app.services.common import (
TaxAccount,
build_depreciation,
build_energy_and_revenue,
build_operating_costs,
series_with_escalation,
)
from app.services.finance_core import npv, irr, compute_idc, lcoe_pv, payback_period


def compute_sale_leaseback(req) -> Dict:
    n = req.analysis_years

    lease_payment = series_with_escalation(req.lease_payment_y1, req.lease_escalation, n)
    energy, ppa_price, revenue = build_energy_and_revenue(req, n)
    fixed_om, var_om = build_operating_costs(req, n, energy)

    # The lessor owns the asset, so ITC and depreciation attach to the sale price.
    itc_total = req.sale_price * req.itc_fraction
    dep_basis = req.sale_price - req.itc_basis_reduction_fraction * itc_total
    depreciation = build_depreciation(req, n, dep_basis)

    cf_lessor = [0.0] * (n + 1)
    cf_lessee = [0.0] * (n + 1)

    # Year 0: project built then sold to lessor
    sales_tax = req.capex * req.sales_tax_rate
    base_capex_spend = req.capex + sales_tax
    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
    total_spend_lessee = base_capex_spend + idc

    # The lessee's gain on sale (proceeds over cost) is taxable; it used to be
    # booked tax-free, which flattered the lessee whenever sale_price > capex.
    gain_on_sale = max(0.0, req.sale_price - total_spend_lessee)
    tax_on_gain = gain_on_sale * req.tax_rate if req.tax_lessee else 0.0
    cf_lessee[0] = -total_spend_lessee + req.sale_price - tax_on_gain

    cf_lessor[0] = -req.sale_price
    if req.itc_fraction > 0 and req.itc_timing_year0:
        cf_lessor[0] += itc_total

    # The lessee is an operating company: lease payments and O&M are deductible
    # against PPA revenue. Set tax_lessee=False to see the pre-tax cash picture.
    lessee_tax = TaxAccount(req)
    for y in range(1, n + 1):
        lease_y = lease_payment[y] if y <= req.lease_term else 0.0
        ebitda_lessee = revenue[y] - fixed_om[y] - var_om[y] - lease_y
        # The lessee holds no depreciable basis -- the lessor owns the asset.
        tax_y = lessee_tax.annual_tax(ebitda_lessee) if req.tax_lessee else 0.0
        cf_lessee[y] = ebitda_lessee - tax_y

        # Lessor CF: after-tax lease receipts plus the depreciation tax shield.
        tax_shield = depreciation[y] * req.tax_rate
        cf_lessor[y] = lease_y * (1.0 - req.tax_rate) + tax_shield

    # ITC in year 1 if not year 0
    if itc_total > 0 and not req.itc_timing_year0:
        cf_lessor[1] += itc_total

    # Residual value realised by the lessor at the end of the lease. Book basis is
    # fully depreciated by then, so the whole amount is taxable gain. Omitting this
    # understated the lessor's return -- its cash flow fell to exactly zero once
    # the lease and the MACRS schedule both ran out.
    residual = getattr(req, 'residual_value', 0.0)
    if residual > 0:
        residual_year = min(req.lease_term, n)
        remaining_basis = max(0.0, dep_basis - sum(depreciation[: residual_year + 1]))
        taxable_gain = max(0.0, residual - remaining_basis)
        cf_lessor[residual_year] += residual - taxable_gain * req.tax_rate
        if req.residual_paid_by_lessee:
            cf_lessee[residual_year] -= residual

    # The lessee's cost of energy: what it pays to keep the plant running, over
    # what the plant delivers. Lease payments are the dominant term.
    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_spend_lessee - req.sale_price
    for y in range(1, n + 1):
        lease_y = lease_payment[y] if y <= req.lease_term else 0.0
        lcoe_costs[y] = fixed_om[y] + var_om[y] + lease_y

    return {
    "lcoe_lessee": lcoe_pv(lcoe_costs, energy, req.discount_rate),
    "irr_lessor": irr(cf_lessor),
    "payback_years_lessor": payback_period(cf_lessor),
    "payback_years_lessee": payback_period(cf_lessee),
    "irr_lessee": irr(cf_lessee),
    "npv_lessor": npv(req.discount_rate, cf_lessor),
    "npv_lessee": npv(req.discount_rate, cf_lessee),
    "cash_flows_lessor": cf_lessor,
    "cash_flows_lessee": cf_lessee,
    }
