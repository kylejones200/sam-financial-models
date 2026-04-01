from __future__ import annotations
import math
from types import SimpleNamespace
from typing import List, Dict, Any

from app.services.finance_core import (
npv,
irr,
lcoe_pv,
macrs_schedule,
amortization_schedule,
debt_sculpt_schedule,
compute_idc,
)


def compute_ppa_single_owner(req) -> Dict:
    n = req.analysis_years

    # Arrays include year 0 at index 0
    energy = [0.0] * (n + 1)
    ppa_price = [0.0] * (n + 1)
    revenue = [0.0] * (n + 1)
    fixed_om = [0.0] * (n + 1)
    var_om = [0.0] * (n + 1)
    depreciation = [0.0] * (n + 1)
    interest = [0.0] * (n + 1)
    taxes = [0.0] * (n + 1)

    # Revenue modeling modes
    mode = getattr(req, 'revenue_mode', 'simple')
    if mode == 'hourly' and getattr(req, 'hourly_prices_y1', None) and getattr(req, 'hourly_energy_kwh_y1', None):
        # Build annual energy and revenue from hourly shapes
        import math
        hp = req.hourly_prices_y1
        he = req.hourly_energy_kwh_y1
        if len(hp) != 8760 or len(he) != 8760:
            # Fallback to simple if invalid lengths
            mode = 'simple'
        else:
            for y in range(1, n + 1):
                deg_factor = (1 - req.degradation) ** (y - 1)
                price_factor = (1 + getattr(req, 'hourly_escalation', 0.0)) ** (y - 1)
                # sum of degraded energy
                total_energy = 0.0
                total_revenue = 0.0
                for i in range(8760):
                    e_i = he[i] * deg_factor
                    p_i = hp[i] * price_factor
                    total_energy += e_i
                    total_revenue += e_i * p_i
                    energy[y] = total_energy
                    revenue[y] = total_revenue
                    # derive an average price for reporting
                    ppa_price[y] = (total_revenue / total_energy) if total_energy > 0 else 0.0
                    if mode == 'tou' and getattr(req, 'tou_prices_y1', None) and getattr(req, 'tou_shares', None):
                        prices = req.tou_prices_y1
                        shares = req.tou_shares
                        if len(prices) != len(shares) or abs(sum(shares) - 1.0) > 1e-6:
                            # invalid TOU configuration, fall back
                            mode = 'simple'
                        else:
                            for y in range(1, n + 1):
                                # escalate each TOU bucket price
                                esc_factor = (1 + getattr(req, 'tou_escalation', 0.0)) ** (y - 1)
                                avg_price = sum((prices[i] * esc_factor) * shares[i] for i in range(len(prices)))
                                if y == 1:
                                    energy[y] = req.energy_year1_kwh
                                else:
                                    energy[y] = energy[y - 1] * (1 - req.degradation)
                                    ppa_price[y] = avg_price
                                    revenue[y] = energy[y] * avg_price
                                    if mode == 'simple':
                                        e = req.energy_year1_kwh
                                        p = req.ppa_price_y1
                                        for y in range(1, n + 1):
                                            if y == 1:
                                                energy[y] = e
                                                ppa_price[y] = p
                                            else:
                                                energy[y] = energy[y - 1] * (1 - req.degradation)
                                                ppa_price[y] = ppa_price[y - 1] * (1 + req.ppa_escalation)
                                                revenue[y] = energy[y] * ppa_price[y]

                                                # Production-based incentive (PBI) and salvage value (from NREL SAM template)
                                                pbi_per_kwh = getattr(req, 'pbi_per_kwh', 0.0)
                                                pbi_years = getattr(req, 'pbi_years', 0)
                                                pbi_esc = getattr(req, 'pbi_escalation', 0.0)
                                                if pbi_per_kwh > 0 and pbi_years > 0:
                                                    for y in range(1, min(n + 1, pbi_years + 1)):
                                                        revenue[y] += energy[y] * pbi_per_kwh * ((1 + pbi_esc) ** (y - 1))
                                                        salvage = getattr(req, 'salvage_value', 0.0)
                                                        if salvage > 0 and n >= 1:
                                                            revenue[n] += salvage

                                                            # O&M series
                                                            f_om = req.fixed_om
                                                            # Additional cost drivers
                                                            sales_tax = req.capex * req.sales_tax_rate
                                                            assessed_base = req.capex + sales_tax
                                                            prop_ins_base_y1 = assessed_base * (req.property_tax_rate + req.insurance_rate)
                                                            land_lease_y1 = getattr(req, 'land_lease_y1', 0.0)
                                                            for y in range(1, n + 1):
                                                                # Closed-form escalation for each component to avoid state carryover bugs
                                                                base_fixed = f_om * ((1 + req.om_escalation) ** (y - 1))
                                                                prop_ins_y = prop_ins_base_y1 * ((1 + req.om_escalation) ** (y - 1))
                                                                land_lease_y = land_lease_y1 * ((1 + req.land_lease_escalation) ** (y - 1))
                                                                fixed_om[y] = base_fixed + prop_ins_y + land_lease_y
                                                                var_om[y] = req.var_om_per_kwh * energy[y]

                                                                # Incentives and depreciation basis
                                                                itc_value = req.capex * req.itc_fraction # ITC on equipment cost (excludes sales tax by default)
                                                                depreciable_basis = assessed_base - req.itc_basis_reduction_fraction * itc_value
                                                                # Apply bonus depreciation: year 1 bonus, remainder MACRS on remaining basis
                                                                bonus = depreciable_basis * getattr(req, 'bonus_depreciation_fraction', 0.0)
                                                                remaining_basis = max(0.0, depreciable_basis - bonus)
                                                                depreciation = macrs_schedule(req.macrs_class_years, n, remaining_basis)
                                                                if n >= 1:
                                                                    depreciation[1] += bonus

                                                                    # Debt schedule and construction IDC/fees/reserves
                                                                    base_capex_spend = req.capex + sales_tax
                                                                    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
                                                                    total_capex_spend = base_capex_spend + idc
                                                                    debt_amt = total_capex_spend * req.debt_fraction

                                                                    # Build preliminary EBITDA and taxes (approximate without interest) for CFADS
                                                                    prelim_ebitda = [0.0] * (n + 1)
                                                                    prelim_tax = [0.0] * (n + 1)
                                                                    for y in range(1, n + 1):
                                                                        prelim_ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
                                                                        ebt_no_int = prelim_ebitda[y] - depreciation[y]
                                                                        prelim_tax[y] = max(0.0, ebt_no_int * req.tax_rate) # no negative tax benefit in CFADS approximation
                                                                        cfads = [0.0] * (n + 1)
                                                                        for y in range(1, n + 1):
                                                                            cfads[y] = prelim_ebitda[y] - prelim_tax[y]

                                                                            if getattr(req, 'debt_sculpt', False) and req.debt_term > 0 and req.debt_rate >= 0:
                                                                                debt_sched = debt_sculpt_schedule(debt_amt, req.debt_rate, req.debt_term, n, cfads, req.target_dscr)
                                                                            else:
                                                                                debt_sched = amortization_schedule(debt_amt, req.debt_rate, req.debt_term, n)
                                                                                interest = debt_sched["interest"]
                                                                                debt_payment = debt_sched["payment"]

                                                                                # Fees and reserves at COD
                                                                                upfront_fee = debt_amt * getattr(req, 'upfront_fee_rate', 0.0)
                                                                                first_year_ds = debt_payment[1] if req.debt_term >= 1 else 0.0
                                                                                dsra = (getattr(req, 'dsra_months', 0) / 12.0) * first_year_ds if getattr(req, 'dsra_months', 0) > 0 else 0.0

                                                                                # PTC tax credit (applied against federal tax; carryforward optional)
                                                                                ptc = [0.0] * (n + 1)
                                                                                for y in range(1, min(req.ptc_years, n) + 1):
                                                                                    ptc[y] = req.ptc_per_kwh * energy[y]

                                                                                    # Taxes and cash flows
                                                                                    project_cf = [0.0] * (n + 1)
                                                                                    equity_cf = [0.0] * (n + 1)

                                                                                    # Year 0 cash flows
                                                                                    equity_invest = total_capex_spend - debt_amt + upfront_fee + dsra
                                                                                    equity_cf[0] = -equity_invest
                                                                                    project_cf[0] = -total_capex_spend
                                                                                    if req.itc_timing_year0 and itc_value > 0:
                                                                                        equity_cf[0] += itc_value # treat ITC as immediate inflow to equity
                                                                                        project_cf[0] += itc_value # net cost reduction for LCOE consistency

                                                                                        # Tax carryforwards
                                                                                        nol_fed = 0.0 if getattr(req, 'nol_carryforward', True) else None
                                                                                        nol_state = 0.0 if getattr(req, 'nol_carryforward', True) else None
                                                                                        ptc_cf = 0.0 if getattr(req, 'credit_carryforward', True) else None

                                                                                        for y in range(1, n + 1):
                                                                                            ebitda = revenue[y] - fixed_om[y] - var_om[y]
                                                                                            ebit = ebitda - depreciation[y]
                                                                                            base_taxable = ebit - interest[y]

                                                                                            # State tax first with NOL
                                                                                            state_taxable = base_taxable
                                                                                            state_tax = 0.0
                                                                                            if getattr(req, 'nol_carryforward', True):
                                                                                                if state_taxable < 0:
                                                                                                    nol_state = (nol_state or 0.0) + (-state_taxable)
                                                                                                    state_taxable = 0.0
                                                                                                else:
                                                                                                    use_nol = min(state_taxable * getattr(req, 'nol_limit_fraction', 0.8), (nol_state or 0.0))
                                                                                                    state_taxable -= use_nol
                                                                                                    nol_state = (nol_state or 0.0) - use_nol
                                                                                                    state_tax = max(0.0, state_taxable) * getattr(req, 'state_tax_rate', 0.0)

                                                                                                    # Federal taxable after deducting state tax if deductible
                                                                                                    fed_taxable = base_taxable - (state_tax if getattr(req, 'state_tax_deductible_from_federal', True) else 0.0)
                                                                                                    if getattr(req, 'nol_carryforward', True):
                                                                                                        if fed_taxable < 0:
                                                                                                            nol_fed = (nol_fed or 0.0) + (-fed_taxable)
                                                                                                            fed_taxable = 0.0
                                                                                                        else:
                                                                                                            use_nol_fed = min(fed_taxable * getattr(req, 'nol_limit_fraction', 0.8), (nol_fed or 0.0))
                                                                                                            fed_taxable -= use_nol_fed
                                                                                                            nol_fed = (nol_fed or 0.0) - use_nol_fed
                                                                                                            fed_tax_gross = max(0.0, fed_taxable) * req.tax_rate

                                                                                                            # Apply PTC to federal tax liability
                                                                                                            ptc_available = ptc[y] + (ptc_cf or 0.0 if ptc_cf is not None else 0.0)
                                                                                                            ptc_used = min(fed_tax_gross, ptc_available)
                                                                                                            fed_tax = fed_tax_gross - ptc_used
                                                                                                            if getattr(req, 'credit_carryforward', True):
                                                                                                                ptc_cf = ptc_available - ptc_used

                                                                                                                total_tax = fed_tax + state_tax
                                                                                                                taxes[y] = total_tax

                                                                                                                # Cash flows: add back depreciation; PTC handled via tax credit, not direct CF
                                                                                                                equity_cf[y] = ebitda - total_tax - debt_payment[y] + depreciation[y]
                                                                                                                project_cf[y] = ebitda - total_tax + depreciation[y]

                                                                                                                # Release DSRA at end of debt term
                                                                                                                if dsra > 0:
                                                                                                                    release_year = min(req.debt_term, n)
                                                                                                                    equity_cf[release_year] += dsra
                                                                                                                    project_cf[release_year] += dsra

                                                                                                                    # If ITC realized in year 1 instead
                                                                                                                    if not req.itc_timing_year0 and itc_value > 0:
                                                                                                                        equity_cf[1] += itc_value
                                                                                                                        project_cf[1] += itc_value

                                                                                                                        # Metrics
                                                                                                                        npv_val = npv(req.discount_rate, equity_cf)
                                                                                                                        irr_val = irr(equity_cf)
                                                                                                                        lcoe_val = lcoe_pv(project_cf, energy, req.discount_rate)

                                                                                                                        return {
                                                                                                                        "npv": npv_val,
                                                                                                                        "irr": irr_val,
                                                                                                                        "lcoe": lcoe_val,
                                                                                                                        "cash_flows_equity": equity_cf,
                                                                                                                        "cash_flows_project": project_cf,
                                                                                                                        "energy_kwh": energy,
                                                                                                                        "ppa_price": ppa_price,
                                                                                                                        "depreciation": depreciation,
                                                                                                                        "interest": interest,
                                                                                                                        "taxes": taxes,
                                                                                                                        }


def solve_ppa_price_for_target_irr(
base_req: Any,
target_irr: float,
ppa_min: float = 1e-6,
ppa_max: float = 2.0,
max_iter: int = 80,
tol_irr: float = 1e-6,
) -> Dict:
    """
    Find PPA price (year 1 $/kWh) that achieves target_irr (fraction).
    Uses bisection on equity IRR; only valid for revenue_mode='simple'.
    IRR may not be monotonic in PPA (e.g. tax/leverage), so we first
    sample to find a bracket where f(lo) and f(hi) have opposite signs.
    """
    data = base_req.model_dump() if hasattr(base_req, "model_dump") else dict(base_req)

    def _irr_at_ppa(ppa_y1: float) -> float | None:
        d = {**data, "ppa_price_y1": ppa_y1}
        req = SimpleNamespace(**d)
        res = compute_ppa_single_owner(req)
        return res.get("irr")

    def f(ppa: float) -> float:
        irr_val = _irr_at_ppa(ppa)
        return (irr_val if irr_val is not None else -1.0) - target_irr

    # Find bracket: f(lo)*f(hi) < 0 (IRR crosses target between lo and hi)
    # Log-spaced samples to catch crossings at both low and high PPA (IRR can be non-monotonic)
    low = max(ppa_min, 1e-9)
    high = max(ppa_max, low * 1.01)
    log_lo = math.log(low)
    log_hi = math.log(high + 1e-12)
    candidates = [math.exp(log_lo + (log_hi - log_lo) * i / 10) for i in range(11)]
    lo, hi = ppa_min, ppa_max
    found = False
    for i in range(len(candidates) - 1):
        a, b = candidates[i], candidates[i + 1]
        fa, fb = f(a), f(b)
        if fa * fb <= 0:
            lo, hi = a, b
            v_lo = fa + target_irr
            v_hi = fb + target_irr
            found = True
            break
    if not found:
        mid = (ppa_min + ppa_max) / 2.0
        d = {**data, "ppa_price_y1": mid}
        result = compute_ppa_single_owner(SimpleNamespace(**d))
        result["ppa_price_y1_solved"] = mid
        return result

    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        irr_mid = _irr_at_ppa(mid)
        v_mid = irr_mid if irr_mid is not None else (v_lo + v_hi) / 2.0
        if abs(v_mid - target_irr) < tol_irr:
            d = {**data, "ppa_price_y1": mid}
            result = compute_ppa_single_owner(SimpleNamespace(**d))
            result["ppa_price_y1_solved"] = mid
            return result
        f_mid = v_mid - target_irr
        if f(lo) * f_mid <= 0:
            hi, v_hi = mid, v_mid
        else:
            lo, v_lo = mid, v_mid
    mid = (lo + hi) / 2.0
    d = {**data, "ppa_price_y1": mid}
    result = compute_ppa_single_owner(SimpleNamespace(**d))
    result["ppa_price_y1_solved"] = mid
    return result
