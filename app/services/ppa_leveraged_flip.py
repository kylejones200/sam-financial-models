from __future__ import annotations
from typing import Dict, List, Tuple

from app.services.finance_core import (
irr,
macrs_schedule,
amortization_schedule,
debt_sculpt_schedule,
compute_idc,
)


def _series_with_degradation(y1: float, degr: float, n: int) -> List[float]:
    s = [0.0] * (n + 1)
    for y in range(1, n + 1):
        if y == 1:
            s[y] = y1
        else:
            s[y] = s[y - 1] * (1 - degr)
            return s


def _series_with_escalation(y1: float, esc: float, n: int) -> List[float]:
    s = [0.0] * (n + 1)
    for y in range(1, n + 1):
        if y == 1:
            s[y] = y1
        else:
            s[y] = s[y - 1] * (1 + esc)
            return s


def compute_ppa_leveraged_flip(req) -> Dict:
    n = req.analysis_years

    # Revenue modeling modes
    energy = [0.0] * (n + 1)
    revenue = [0.0] * (n + 1)
    mode = getattr(req, 'revenue_mode', 'simple')
    if mode == 'hourly' and getattr(req, 'hourly_prices_y1', None) and getattr(req, 'hourly_energy_kwh_y1', None):
        hp = req.hourly_prices_y1
        he = req.hourly_energy_kwh_y1
        if len(hp) == 8760 and len(he) == 8760:
            for y in range(1, n + 1):
                deg_factor = (1 - req.degradation) ** (y - 1)
                price_factor = (1 + getattr(req, 'hourly_escalation', 0.0)) ** (y - 1)
                e_tot = 0.0
                r_tot = 0.0
                for i in range(8760):
                    e_i = he[i] * deg_factor
                    p_i = hp[i] * price_factor
                    e_tot += e_i
                    r_tot += e_i * p_i
                    energy[y] = e_tot
                    revenue[y] = r_tot
                else:
                    mode = 'simple'
                    if mode == 'tou' and getattr(req, 'tou_prices_y1', None) and getattr(req, 'tou_shares', None):
                        prices = req.tou_prices_y1
                        shares = req.tou_shares
                        if len(prices) == len(shares) and abs(sum(shares) - 1.0) <= 1e-6:
                            for y in range(1, n + 1):
                                esc_factor = (1 + getattr(req, 'tou_escalation', 0.0)) ** (y - 1)
                                avg_price = sum((prices[i] * esc_factor) * shares[i] for i in range(len(prices)))
                                if y == 1:
                                    energy[y] = req.energy_year1_kwh
                                else:
                                    energy[y] = energy[y - 1] * (1 - req.degradation)
                                    revenue[y] = energy[y] * avg_price
                            else:
                                mode = 'simple'
                                if mode == 'simple':
                                    energy = _series_with_degradation(req.energy_year1_kwh, req.degradation, n)
                                    price = _series_with_escalation(req.ppa_price_y1, req.ppa_escalation, n)
                                    for y in range(1, n + 1):
                                        revenue[y] = energy[y] * price[y]

                                        # O&M
                                        fixed_om = [0.0] * (n + 1)
                                        var_om = [0.0] * (n + 1)
                                        sales_tax = req.capex * req.sales_tax_rate
                                        assessed_base = req.capex + sales_tax
                                        prop_ins_base_y1 = assessed_base * (req.property_tax_rate + req.insurance_rate)
                                        for y in range(1, n + 1):
                                            base_fixed = req.fixed_om * ((1 + req.om_escalation) ** (y - 1))
                                            prop_ins_y = prop_ins_base_y1 * ((1 + req.om_escalation) ** (y - 1))
                                            land_lease_y = req.land_lease_y1 * ((1 + req.land_lease_escalation) ** (y - 1)) if hasattr(req, 'land_lease_y1') else 0.0
                                            fixed_om[y] = base_fixed + prop_ins_y + land_lease_y
                                            var_om[y] = req.var_om_per_kwh * energy[y]

                                            # Incentives and depreciation (basis reduced by ITC fraction per input)
                                            itc_total = req.capex * req.itc_fraction
                                            dep_basis = assessed_base - req.itc_basis_reduction_fraction * itc_total
                                            depreciation = macrs_schedule(req.macrs_class_years, n, dep_basis)

                                            # Debt, IDC, fees/reserves
                                            base_capex_spend = req.capex + sales_tax
                                            idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
                                            total_capex_spend = base_capex_spend + idc
                                            debt_amt = total_capex_spend * req.debt_fraction

                                            # Partnership-level CFADS approximation uses EBITDA (pass-through taxes handled at partner level)
                                            ebitda = [0.0] * (n + 1)
                                            for y in range(1, n + 1):
                                                ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
                                                cfads = ebitda[:]

                                                if getattr(req, 'debt_sculpt', False) and req.debt_term > 0 and req.debt_rate >= 0:
                                                    debt_sched = debt_sculpt_schedule(debt_amt, req.debt_rate, req.debt_term, n, cfads, req.target_dscr)
                                                else:
                                                    debt_sched = amortization_schedule(debt_amt, req.debt_rate, req.debt_term, n)
                                                    interest = debt_sched["interest"]
                                                    debt_payment = debt_sched["payment"]
                                                    upfront_fee = debt_amt * getattr(req, 'upfront_fee_rate', 0.0)
                                                    first_year_ds = debt_payment[1] if req.debt_term >= 1 else 0.0
                                                    dsra = (getattr(req, 'dsra_months', 0) / 12.0) * first_year_ds if getattr(req, 'dsra_months', 0) > 0 else 0.0

                                                    # CAD (cash available for distribution) at partnership level = EBITDA - debt service
                                                    cad = [0.0] * (n + 1)
                                                    for y in range(1, n + 1):
                                                        cad[y] = ebitda[y] - debt_payment[y]

                                                        # PTC as a tax credit series (allocated like taxable share)
                                                        ptc = [0.0] * (n + 1)
                                                        for y in range(1, min(req.ptc_years, n) + 1):
                                                            ptc[y] = req.ptc_per_kwh * energy[y]

                                                            # Helper to compute partner cash flows given a flip year
                                                            def evaluate_with_flip(flip_year: int) -> Tuple[List[float], List[float]]:
                                                                te_cf = [0.0] * (n + 1)
                                                                sp_cf = [0.0] * (n + 1)

                                                                # Year 0 equity contributions
                                                                te_cf[0] = -req.tax_equity_investment
                                                                sponsor_equity = total_capex_spend - debt_amt - req.tax_equity_investment + upfront_fee + dsra
                                                                sp_cf[0] = -sponsor_equity

                                                                # ITC timing and allocation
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

                                                                        for y in range(1, n + 1):
                                                                            preflip = y <= flip_year
                                                                            cash_share_te = req.cash_share_preflip_te if preflip else req.cash_share_postflip_te
                                                                            tax_share_te = req.taxable_share_preflip_te if preflip else req.taxable_share_postflip_te
                                                                            cash_share_sp = 1.0 - cash_share_te
                                                                            tax_share_sp = 1.0 - tax_share_te

                                                                            # Allocate cash distributions
                                                                            te_cf[y] += cad[y] * cash_share_te
                                                                            sp_cf[y] += cad[y] * cash_share_sp

                                                                            # Compute partnership taxable income (pass-through)
                                                                            taxable_income = ebitda[y] - depreciation[y] - interest[y]

                                                                            # Tax impacts to partners (tax paid is negative CF; loss yields tax benefit positive)
                                                                            te_tax = -tax_share_te * taxable_income * req.tax_rate
                                                                            sp_tax = -tax_share_sp * taxable_income * req.tax_rate
                                                                            te_cf[y] += te_tax
                                                                            sp_cf[y] += sp_tax

                                                                            # Allocate PTC as tax credit (positive CF benefit)
                                                                            if ptc[y] != 0.0:
                                                                                te_cf[y] += ptc[y] * tax_share_te
                                                                                sp_cf[y] += ptc[y] * tax_share_sp

                                                                                # DSRA release at end of debt term allocated by cash share
                                                                                if dsra > 0 and y == min(req.debt_term, n):
                                                                                    te_cf[y] += dsra * cash_share_te
                                                                                    sp_cf[y] += dsra * cash_share_sp

                                                                                    return te_cf, sp_cf

                                                                                # Find earliest flip year meeting target IRR for TE
                                                                                best_flip = req.max_flip_year
                                                                                te_cf_best, sp_cf_best = evaluate_with_flip(best_flip)

                                                                                for y in range(1, req.max_flip_year + 1):
                                                                                    te_cf_trial, sp_cf_trial = evaluate_with_flip(y)
                                                                                    # TE lookback IRR up to year y
                                                                                    te_irr_partial = irr(te_cf_trial[: y + 1])
                                                                                    if te_irr_partial is not None and te_irr_partial >= req.target_irr_te:
                                                                                        best_flip = y
                                                                                        te_cf_best, sp_cf_best = te_cf_trial, sp_cf_trial
                                                                                        break

                                                                                    irr_te = irr(te_cf_best)
                                                                                    irr_sp = irr(sp_cf_best)

                                                                                    # For reporting we return the full-horizon IRRs and chosen flip year
                                                                                    # NPVs can be provided at the discount rate
                                                                                    # Note: We do not discount with numpy here; finance_core.npv uses numpy_financial
                                                                                    from app.services.finance_core import npv as _npv

                                                                                    return {
                                                                                    "flip_year": best_flip,
                                                                                    "irr_tax_equity": irr_te,
                                                                                    "irr_sponsor": irr_sp,
                                                                                    "npv_tax_equity": _npv(req.discount_rate, te_cf_best),
                                                                                    "npv_sponsor": _npv(req.discount_rate, sp_cf_best),
                                                                                    "cash_flows_tax_equity": te_cf_best,
                                                                                    "cash_flows_sponsor": sp_cf_best,
                                                                                    }
