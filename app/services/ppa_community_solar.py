from __future__ import annotations
from typing import Dict, List

from app.services.finance_core import macrs_schedule, amortization_schedule, npv, irr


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


def compute_community_solar(req) -> Dict:
    n = req.analysis_years

    energy = _series_with_degradation(req.energy_year1_kwh, req.degradation, n)
    price = _series_with_escalation(req.subscriber_price_y1, req.subscriber_price_escalation, n)

    subscribed_energy = [0.0] * (n + 1)
    for y in range(1, n + 1):
        subscribed_energy[y] = energy[y] * req.subscribed_fraction

        revenue = [0.0] * (n + 1)
        fixed_om = [0.0] * (n + 1)
        var_om = [0.0] * (n + 1)
        for y in range(1, n + 1):
            revenue[y] = subscribed_energy[y] * price[y]
            fixed_om[y] = req.fixed_om if y == 1 else fixed_om[y - 1] * (1 + req.om_escalation)
            var_om[y] = req.var_om_per_kwh * energy[y]

            itc_total = req.capex * req.itc_fraction
            dep_basis = req.capex - req.itc_basis_reduction_fraction * itc_total
            depreciation = macrs_schedule(req.macrs_class_years, n, dep_basis)

            debt_amt = req.capex * req.debt_fraction
            debt_sched = amortization_schedule(debt_amt, req.debt_rate, req.debt_term, n)
            interest = debt_sched["interest"]
            debt_payment = debt_sched["payment"]

            equity_cf = [0.0] * (n + 1)
            equity_cf[0] = -(req.capex - debt_amt)
            if req.itc_fraction > 0 and req.itc_timing_year0:
                equity_cf[0] += itc_total

                for y in range(1, n + 1):
                    ebitda = revenue[y] - fixed_om[y] - var_om[y]
                    taxable_income = ebitda - depreciation[y] - interest[y]
                    tax = taxable_income * req.tax_rate
                    equity_cf[y] = ebitda - tax - debt_payment[y] + depreciation[y]

                    if itc_total > 0 and not req.itc_timing_year0:
                        equity_cf[1] += itc_total

                        return {
                        "npv": npv(req.discount_rate, equity_cf),
                        "irr": irr(equity_cf),
                        "cash_flows_equity": equity_cf,
                        }
