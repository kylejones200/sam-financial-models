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


def payback_period(cashflows: List[float], discount_rate: float = 0.0) -> float | None:
    """Years until cumulative cash flow first turns non-negative, interpolated.

    Pass a discount_rate to get discounted payback. Returns None when the stream
    never recovers -- callers must not read that as "pays back in year 0".

    The fractional part assumes the recovery year's cash arrives evenly, which is
    the usual convention for an annual model.
    """
    if not cashflows:
        return None
    cumulative = 0.0
    for year, cash in enumerate(cashflows):
        discounted = cash / ((1 + discount_rate) ** year)
        previous = cumulative
        cumulative += discounted
        if cumulative >= 0:
            if year == 0:
                return 0.0
            if discounted == 0:
                return float(year)
            return (year - 1) + (-previous / discounted)
    return None


def lcoe_pv(costs: List[float], energy: List[float], discount_rate: float) -> float:
    # Levelized cost = PV(costs) / PV(energy). Costs should be net of incentives and taxes as modeled.
    pv_costs = sum(costs[i] / ((1 + discount_rate) ** i) for i in range(len(costs)))
    pv_energy = sum(energy[i] / ((1 + discount_rate) ** i) for i in range(len(energy)))
    return pv_costs / pv_energy if pv_energy > 0 else float("inf")

# ----- MACRS depreciation -----

# IRS Pub. 946 Table A-1. The 3/5/7/10-year classes use 200% declining balance;
# the 15- and 20-year classes use 150% DB. All use the half-year convention and
# each table sums to 1.0.
_MACRS_TABLES: Dict[int, List[float]] = {
3: [0.3333, 0.4445, 0.1481, 0.0741],
5: [0.20, 0.32, 0.192, 0.1152, 0.1152, 0.0576],
7: [0.1429, 0.2449, 0.1749, 0.1249, 0.0893, 0.0892, 0.0893, 0.0446],
10: [0.10, 0.18, 0.144, 0.1152, 0.0922, 0.0737, 0.0655, 0.0655, 0.0656, 0.0655,
0.0328],
15: [0.05, 0.095, 0.0855, 0.077, 0.0693, 0.0623, 0.059, 0.059, 0.0591, 0.059,
0.0591, 0.059, 0.0591, 0.059, 0.0591, 0.0295],
20: [0.0375, 0.07219, 0.06677, 0.06177, 0.05713, 0.05285, 0.04888, 0.04522,
0.04462, 0.04461, 0.04462, 0.04461, 0.04462, 0.04461, 0.04462, 0.04461,
0.04462, 0.04461, 0.04462, 0.04461, 0.02231],
}

MACRS_CLASSES = tuple(sorted(_MACRS_TABLES))


def macrs_schedule(class_years: int, analysis_years: int, depreciable_basis: float) -> List[float]:
    """MACRS deductions indexed 1..analysis_years, with a year-0 slot of 0.

    Raises on an unsupported class life. Returning zeros instead would silently
    strip every dollar of depreciation out of the model.
    """
    table = _MACRS_TABLES.get(class_years)
    if table is None:
        raise ValueError(
            f"macrs_class_years must be one of {MACRS_CLASSES}, got {class_years}"
        )
    sched = [0.0] * (analysis_years + 1) # include year 0 as 0 depreciation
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

# ----- DSCR-based debt sizing -----

def size_debt_from_dscr(cfads: List[float], rate: float, term_years: int, total_years: int,
target_dscr: float) -> float:
    """Largest principal serviceable at ``target_dscr`` from the CFADS profile.

    Debt capacity is the present value, at the debt rate, of the affordable annual
    debt service (CFADS / DSCR) over the debt term. Use this when the target DSCR
    is the binding constraint; ``debt_fraction`` sizes to a share of cost instead.
    Years of negative CFADS contribute nothing rather than reducing capacity.
    """
    if term_years <= 0 or target_dscr <= 0:
        return 0.0
    capacity = 0.0
    for y in range(1, min(term_years, total_years) + 1):
        affordable = max(0.0, cfads[y] / target_dscr)
        capacity += affordable / ((1 + rate) ** y)
    return capacity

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
    Pair with size_debt_from_dscr to get a principal that actually hits the target; the
    models expose that as `size_debt_to_dscr`.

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
