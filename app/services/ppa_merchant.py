from __future__ import annotations
from typing import Dict, List

from app.services.finance_core import (
macrs_schedule,
amortization_schedule,
debt_sculpt_schedule,
compute_idc,
npv,
irr,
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


def compute_merchant(req) -> Dict:
    n = req.analysis_years

    # Revenue modeling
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
                                    price = _series_with_escalation(req.price_y1, req.price_escalation, n)
                                    for y in range(1, n + 1):
                                        revenue[y] = energy[y] * price[y]
                                        fixed_om = [0.0] * (n + 1)
                                        var_om = [0.0] * (n + 1)
                                        # Sales tax, property/insurance, land lease
                                        sales_tax = req.capex * req.sales_tax_rate
                                        assessed_base = req.capex + sales_tax
                                        prop_ins_base_y1 = assessed_base * (req.property_tax_rate + req.insurance_rate)
                                        for y in range(1, n + 1):
                                            base_fixed = req.fixed_om * ((1 + req.om_escalation) ** (y - 1))
                                            prop_ins_y = prop_ins_base_y1 * ((1 + req.om_escalation) ** (y - 1))
                                            land_lease_y = req.land_lease_y1 * ((1 + req.land_lease_escalation) ** (y - 1)) if hasattr(req, 'land_lease_y1') else 0.0
                                            fixed_om[y] = base_fixed + prop_ins_y + land_lease_y
                                            var_om[y] = req.var_om_per_kwh * energy[y]

                                            itc_total = req.capex * req.itc_fraction
                                            dep_basis = assessed_base - req.itc_basis_reduction_fraction * itc_total
                                            # Bonus depreciation
                                            bonus = dep_basis * getattr(req, 'bonus_depreciation_fraction', 0.0)
                                            remaining_basis = max(0.0, dep_basis - bonus)
                                            depreciation = macrs_schedule(req.macrs_class_years, n, remaining_basis)
                                            if n >= 1:
                                                depreciation[1] += bonus

                                                # Debt and sculpting with IDC and reserves/fees
                                                base_capex_spend = req.capex + sales_tax
                                                idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
                                                total_capex_spend = base_capex_spend + idc
                                                debt_amt = total_capex_spend * req.debt_fraction

                                                # CFADS approximation for sculpting: EBITDA less taxes without interest
                                                prelim_ebitda = [0.0] * (n + 1)
                                                prelim_tax = [0.0] * (n + 1)
                                                for y in range(1, n + 1):
                                                    prelim_ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
                                                    ebt_no_int = prelim_ebitda[y] - depreciation[y]
                                                    prelim_tax[y] = max(0.0, ebt_no_int * req.tax_rate)
                                                    cfads = [0.0] * (n + 1)
                                                    for y in range(1, n + 1):
                                                        cfads[y] = prelim_ebitda[y] - prelim_tax[y]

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

                                                                # PTC credits
                                                                ptc = [0.0] * (n + 1)
                                                                # Merchant request does not specify ptc fields; keep zero unless later added

                                                                # Carryforwards
                                                                nol_fed = 0.0 if getattr(req, 'nol_carryforward', True) else None
                                                                nol_state = 0.0 if getattr(req, 'nol_carryforward', True) else None
                                                                ptc_cf = 0.0 if getattr(req, 'credit_carryforward', True) else None

                                                                for y in range(1, n + 1):
                                                                    ebitda = revenue[y] - fixed_om[y] - var_om[y]
                                                                    ebit = ebitda - depreciation[y]
                                                                    base_taxable = ebit - interest[y]

                                                                    # State tax
                                                                    state_taxable = base_taxable
                                                                    if getattr(req, 'nol_carryforward', True):
                                                                        if state_taxable < 0:
                                                                            nol_state = (nol_state or 0.0) + (-state_taxable)
                                                                            state_taxable = 0.0
                                                                        else:
                                                                            use_nol = min(state_taxable * getattr(req, 'nol_limit_fraction', 0.8), (nol_state or 0.0))
                                                                            state_taxable -= use_nol
                                                                            nol_state = (nol_state or 0.0) - use_nol
                                                                            state_tax = max(0.0, state_taxable) * getattr(req, 'state_tax_rate', 0.0)

                                                                            # Federal tax with deductibility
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

                                                                                    # Apply PTC
                                                                                    ptc_available = ptc[y] + (ptc_cf or 0.0 if ptc_cf is not None else 0.0)
                                                                                    ptc_used = min(fed_tax_gross, ptc_available)
                                                                                    fed_tax = fed_tax_gross - ptc_used
                                                                                    if getattr(req, 'credit_carryforward', True):
                                                                                        ptc_cf = ptc_available - ptc_used

                                                                                        total_tax = fed_tax + state_tax

                                                                                        equity_cf[y] = ebitda - total_tax - debt_payment[y] + depreciation[y]

                                                                                        if itc_total > 0 and not req.itc_timing_year0:
                                                                                            equity_cf[1] += itc_total

                                                                                            # Release DSRA at end of debt term
                                                                                            if dsra > 0:
                                                                                                release_year = min(req.debt_term, n)
                                                                                                equity_cf[release_year] += dsra

                                                                                                return {
                                                                                                "npv": npv(req.discount_rate, equity_cf),
                                                                                                "irr": irr(equity_cf),
                                                                                                "cash_flows_equity": equity_cf,
                                                                                                }
