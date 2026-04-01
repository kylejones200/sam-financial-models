from __future__ import annotations
from typing import Dict, List

from app.services.finance_core import macrs_schedule, npv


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


def compute_sale_leaseback(req) -> Dict:
    n = req.analysis_years

    # Series
    lease_payment = _series_with_escalation(req.lease_payment_y1, req.lease_escalation, n)

    # Revenue modes
    energy = [0.0] * (n + 1)
    ppa_price = [0.0] * (n + 1)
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
                    ppa_price[y] = (r_tot / e_tot) if e_tot > 0 else 0.0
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
                                    ppa_price[y] = avg_price
                                    revenue[y] = energy[y] * avg_price
                            else:
                                mode = 'simple'
                                if mode == 'simple':
                                    energy = _series_with_degradation(req.energy_year1_kwh, req.degradation, n)
                                    ppa_price = _series_with_escalation(req.ppa_price_y1, req.ppa_escalation, n)
                                    for y in range(1, n + 1):
                                        revenue[y] = energy[y] * ppa_price[y]
                                        fixed_om = [0.0] * (n + 1)
                                        var_om = [0.0] * (n + 1)
                                        # Sales tax and property/insurance and land lease included in lessee O&M
                                        sales_tax = req.capex * req.sales_tax_rate
                                        assessed_base = req.capex + sales_tax
                                        prop_ins_base_y1 = assessed_base * (req.property_tax_rate + req.insurance_rate)
                                        for y in range(1, n + 1):
                                            revenue[y] = energy[y] * ppa_price[y]
                                            base_fixed = req.fixed_om * ((1 + req.om_escalation) ** (y - 1))
                                            prop_ins_y = prop_ins_base_y1 * ((1 + req.om_escalation) ** (y - 1))
                                            land_lease_y = req.land_lease_y1 * ((1 + req.land_lease_escalation) ** (y - 1)) if hasattr(req, 'land_lease_y1') else 0.0
                                            fixed_om[y] = base_fixed + prop_ins_y + land_lease_y
                                            var_om[y] = req.var_om_per_kwh * energy[y]

                                            # Lessor depreciation and ITC on sale price basis
                                            itc_total = req.sale_price * req.itc_fraction
                                            dep_basis = req.sale_price - req.itc_basis_reduction_fraction * itc_total
                                            depreciation = macrs_schedule(req.macrs_class_years, n, dep_basis)

                                            # Cash flows
                                            cf_lessor = [0.0] * (n + 1)
                                            cf_lessee = [0.0] * (n + 1)

                                            # Year 0: project built then sold to lessor
                                            # Include IDC into lessee spend
                                            from app.services.finance_core import compute_idc as _compute_idc
                                            base_capex_spend = req.capex + sales_tax
                                            idc = _compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
                                            total_spend_lessee = base_capex_spend + idc
                                            # Lessee: spends total capex, receives sale proceeds
                                            cf_lessee[0] = -total_spend_lessee + req.sale_price
                                            # Lessor: pays sale price; receives ITC if timing year 0
                                            cf_lessor[0] = -req.sale_price
                                            if req.itc_fraction > 0 and req.itc_timing_year0:
                                                cf_lessor[0] += itc_total

                                                for y in range(1, n + 1):
                                                    # Lessee operating CF: PPA revenue - O&M - lease (only during lease term)
                                                    lease_y = lease_payment[y] if y <= req.lease_term else 0.0
                                                    ebitda_lessee = revenue[y] - fixed_om[y] - var_om[y] - lease_y
                                                    # Assume lessee taxes at project level ignored here (pass-through often neutral); keep cash basis
                                                    cf_lessee[y] = ebitda_lessee

                                                    # Lessor CF: lease receipts + tax shield from depreciation (and ITC if year 1 timing)
                                                    tax_shield = -(-depreciation[y] * req.tax_rate) # depreciation reduces taxes => positive shield = dep * tax_rate
                                                    cf_lessor[y] = (lease_y) + tax_shield

                                                    # ITC in year 1 if not year 0
                                                    if itc_total > 0 and not req.itc_timing_year0:
                                                        cf_lessor[1] += itc_total

                                                        from app.services.finance_core import irr as _irr

                                                        return {
                                                        "irr_lessor": _irr(cf_lessor),
                                                        "irr_lessee": _irr(cf_lessee),
                                                        "npv_lessor": npv(req.discount_rate, cf_lessor),
                                                        "npv_lessee": npv(req.discount_rate, cf_lessee),
                                                        "cash_flows_lessor": cf_lessor,
                                                        "cash_flows_lessee": cf_lessee,
                                                        }
