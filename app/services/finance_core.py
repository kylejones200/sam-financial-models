from __future__ import annotations
from typing import List, Dict
import math
import numpy_financial as npf

# ----- Core math -----

def npv(rate: float, cashflows: List[float]) -> float:
    return float(npf.npv(rate, cashflows))


def irr(cashflows: List[float]) -> float | None:
    # numpy_financial returns nan (rather than raising) when no sign change exists
    # or the solver fails to converge; nan is not JSON-serializable, so normalize to None.
    try:
        val = float(npf.irr(cashflows))
    except Exception:
        return None
    return val if math.isfinite(val) else None


def crf(rate: float, n: int) -> float:
    if n <= 0:
        return 0.0
    if rate == 0:
        return 1.0 / n
    return (rate * (1 + rate) ** n) / ((1 + rate) ** n - 1)


def lcoe_pv(costs: List[float], energy: List[float], discount_rate: float) -> float:
    # Levelized cost = PV(costs) / PV(energy). Costs should be net of incentives and taxes as modeled.
    pv_costs = sum(costs[i] / ((1 + discount_rate) ** i) for i in range(len(costs)))
    pv_energy = sum(energy[i] / ((1 + discount_rate) ** i) for i in range(len(energy)))
    return pv_costs / pv_energy if pv_energy > 0 else float("inf")

# ----- MACRS depreciation -----

_MACRS_TABLES: Dict[int, List[float]] = {
# Percentages under 200% DB, half-year convention
5: [0.20, 0.32, 0.192, 0.1152, 0.1152, 0.0576],
7: [0.1429, 0.2449, 0.1749, 0.1249, 0.0893, 0.0892, 0.0893, 0.0446],
15: [0.05, 0.095, 0.0855, 0.077, 0.0693, 0.0623, 0.059, 0.059, 0.0591, 0.059,
0.0591, 0.059, 0.0591, 0.059, 0.0591, 0.0295],
}


def macrs_schedule(class_years: int, analysis_years: int, depreciable_basis: float) -> List[float]:
    table = _MACRS_TABLES.get(class_years)
    sched = [0.0] * (analysis_years + 1) # include year 0 as 0 depreciation
    if table is None:
        return sched
    for i, pct in enumerate(table, start=1):
        if i > analysis_years:
            break
        sched[i] = depreciable_basis * pct
    return sched

# ----- Debt amortization -----

def amortization_schedule(principal: float, rate: float, term_years: int, total_years: int) -> Dict[str, List[float]]:
    interest = [0.0] * (total_years + 1)
    principal_pay = [0.0] * (total_years + 1)
    payment = [0.0] * (total_years + 1)

    if principal <= 0 or term_years <= 0:
        return {"interest": interest, "principal": principal_pay, "payment": payment}

    ann = principal * crf(rate, term_years)
    bal = principal
    for y in range(1, total_years + 1):
        if y <= term_years:
            interest[y] = bal * rate
            principal_pay[y] = max(0.0, ann - interest[y])
            if principal_pay[y] > bal:
                principal_pay[y] = bal
            payment[y] = interest[y] + principal_pay[y]
            bal -= principal_pay[y]
        else:
            interest[y] = 0.0
            principal_pay[y] = 0.0
            payment[y] = 0.0
    return {"interest": interest, "principal": principal_pay, "payment": payment}

# ----- DSCR sculpting (simplified) -----

def debt_sculpt_schedule(principal: float, rate: float, term_years: int, total_years: int,
cfads: List[float], target_dscr: float) -> Dict[str, List[float]]:
    """
    Create a debt service schedule shaped to the CFADS profile, using a scaling approach:
    1) Initial (unsized) debt service for years 1..term: ds_y = cfads[y] / target_dscr
    2) Scale all ds_y by factor k so that PV(ds_y) at rate equals principal (standard for fixed-rate loans)
    3) Derive interest and principal from ds_y with running balance; clamp last year if necessary.

    Note: because step 2 rescales to fit the given principal, the resulting DSCR is *flat*
    across the debt term but equals target_dscr only when the debt happens to be sized to it.
    For a fully sized sculpt, solve for the principal whose PV matches cfads/target_dscr.

    cfads must be length total_years+1 with year 0 unused.
    """
    interest = [0.0] * (total_years + 1)
    principal_pay = [0.0] * (total_years + 1)
    payment = [0.0] * (total_years + 1)

    if principal <= 0 or term_years <= 0:
        return {"interest": interest, "principal": principal_pay, "payment": payment}

    # Step 1: base payments tied to CFADS/DSCR
    base = [0.0] * (total_years + 1)
    for y in range(1, min(term_years, total_years) + 1):
        base[y] = max(0.0, cfads[y] / max(1e-9, target_dscr))

    # Step 2: scale to match PV to principal
    pv_base = sum(base[y] / ((1 + rate) ** y) for y in range(1, min(term_years, total_years) + 1))
    if pv_base <= 0:
        # Fallback to standard amortization
        return amortization_schedule(principal, rate, term_years, total_years)
    k = principal / pv_base
    for y in range(1, min(term_years, total_years) + 1):
        payment[y] = base[y] * k

    # Step 3: derive interest/principal and adjust last year to clear balance
    bal = principal
    for y in range(1, total_years + 1):
        if y <= term_years:
            interest[y] = bal * rate
            principal_pay[y] = max(0.0, payment[y] - interest[y])
            if principal_pay[y] > bal:
                principal_pay[y] = bal
            payment[y] = interest[y] + principal_pay[y]
            bal -= principal_pay[y]
        else:
            interest[y] = 0.0
            principal_pay[y] = 0.0
            payment[y] = 0.0

    # If small residual, clear in final term year
    if term_years > 0 and bal > 1e-6:
        y_final = min(term_years, total_years)
        addl = bal
        principal_pay[y_final] += addl
        payment[y_final] += addl
        bal = 0.0
    return {"interest": interest, "principal": principal_pay, "payment": payment}

# ----- Construction IDC (simplified) -----

def compute_idc(total_capex: float, construction_months: int, annual_rate: float) -> float:
    """
    Simple IDC assuming linear monthly draws over construction period and interest accrues on drawn balance.
    """
    if construction_months <= 0 or annual_rate <= 0 or total_capex <= 0:
        return 0.0
    m_rate = annual_rate / 12.0
    monthly_draw = total_capex / construction_months
    bal = 0.0
    idc = 0.0
    for m in range(construction_months):
        # draw at month start
        bal += monthly_draw
        idc += bal * m_rate
    return idc
