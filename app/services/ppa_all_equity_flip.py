from __future__ import annotations
from typing import Dict, List, Tuple

from app.services.common import (
CapitalAccount,
build_depreciation,
build_energy_and_revenue,
build_operating_costs,
itc_and_depreciable_basis,
)
from app.services.finance_core import irr, compute_idc, lcoe_pv, payback_period, npv as _npv


def compute_ppa_all_equity_flip(req) -> Dict:
    n = req.analysis_years

    energy, _price, revenue = build_energy_and_revenue(req, n)
    fixed_om, var_om = build_operating_costs(req, n, energy)

    itc_total, dep_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, dep_basis)

    sales_tax = req.capex * req.sales_tax_rate
    base_capex_spend = req.capex + sales_tax
    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
    total_capex_spend = base_capex_spend + idc
    sponsor_equity = total_capex_spend - req.tax_equity_investment

    # EBITDA is the whole of distributable cash: no debt, and no entity-level tax
    # in a partnership.
    ebitda = [0.0] * (n + 1)
    for y in range(1, n + 1):
        ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]

    # PTC series (allocated like taxable share)
    ptc = [0.0] * (n + 1)
    for y in range(1, min(req.ptc_years, n) + 1):
        ptc[y] = req.ptc_per_kwh * energy[y]

    def evaluate_with_flip(flip_year: int) -> Tuple[List[float], List[float]]:
        te_cf = [0.0] * (n + 1)
        sp_cf = [0.0] * (n + 1)

        # Year 0 equity contributions
        te_cf[0] = -req.tax_equity_investment
        sp_cf[0] = -sponsor_equity

        # Loss allocations are capped at each partner's capital account; with no
        # partnership debt, that is just contributed capital plus retained income.
        te_account = CapitalAccount(
            req.tax_equity_investment, getattr(req, 'deficit_restoration_te', 0.0)
        )
        sp_account = CapitalAccount(
            max(0.0, sponsor_equity), getattr(req, 'deficit_restoration_sponsor', 0.0)
        )

        # ITC timing and allocation; the basis reduction also reduces the claiming
        # partner's capital account.
        if req.itc_fraction > 0:
            alloc_te = req.itc_alloc_te_fraction
            itc_te = itc_total * alloc_te
            itc_sp = itc_total * (1 - alloc_te)
            if req.itc_timing_year0:
                te_cf[0] += itc_te
                sp_cf[0] += itc_sp
            else:
                te_cf[1] += itc_te
                sp_cf[1] += itc_sp
            te_account.distribute(req.itc_basis_reduction_fraction * itc_te)
            sp_account.distribute(req.itc_basis_reduction_fraction * itc_sp)

        for y in range(1, n + 1):
            preflip = y <= flip_year
            cash_share_te = req.cash_share_preflip_te if preflip else req.cash_share_postflip_te
            tax_share_te = req.taxable_share_preflip_te if preflip else req.taxable_share_postflip_te
            cash_share_sp = 1.0 - cash_share_te
            tax_share_sp = 1.0 - tax_share_te

            taxable_income = ebitda[y] - depreciation[y]
            te_recognised = te_account.allocate(tax_share_te * taxable_income)
            sp_recognised = sp_account.allocate(tax_share_sp * taxable_income)
            te_cf[y] += -te_recognised * req.tax_rate
            sp_cf[y] += -sp_recognised * req.tax_rate

            # Cash allocations
            te_distribution = ebitda[y] * cash_share_te
            sp_distribution = ebitda[y] * cash_share_sp
            te_cf[y] += te_distribution
            sp_cf[y] += sp_distribution
            te_account.distribute(te_distribution)
            sp_account.distribute(sp_distribution)

            # Credits are capped by each partner's own tax liability, not by the
            # capital account.
            if ptc[y] != 0.0:
                te_cf[y] += ptc[y] * tax_share_te
                sp_cf[y] += ptc[y] * tax_share_sp

        return te_cf, sp_cf

    best_flip = req.max_flip_year
    te_cf_best, sp_cf_best = evaluate_with_flip(best_flip)

    for y in range(1, req.max_flip_year + 1):
        te_cf_trial, sp_cf_trial = evaluate_with_flip(y)
        te_irr_partial = irr(te_cf_trial[: y + 1])
        if te_irr_partial is not None and te_irr_partial >= req.target_irr_te:
            best_flip = y
            te_cf_best, sp_cf_best = te_cf_trial, sp_cf_trial
            break

    irr_te = irr(te_cf_best)
    irr_sp = irr(sp_cf_best)

    # Partnership-level LCOE: total project cost over generation, before the
    # partners split it. Taxes are excluded because a partnership pays none --
    # they land on the partners, not the project.
    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_capex_spend - itc_total
    for y in range(1, n + 1):
        lcoe_costs[y] = fixed_om[y] + var_om[y]

    return {
    "flip_year": best_flip,
    "lcoe": lcoe_pv(lcoe_costs, energy, req.discount_rate),
    "payback_years_tax_equity": payback_period(te_cf_best),
    "payback_years_sponsor": payback_period(sp_cf_best),
    "irr_tax_equity": irr_te,
    "irr_sponsor": irr_sp,
    "npv_tax_equity": _npv(req.discount_rate, te_cf_best),
    "npv_sponsor": _npv(req.discount_rate, sp_cf_best),
    "cash_flows_tax_equity": te_cf_best,
    "cash_flows_sponsor": sp_cf_best,
    }
