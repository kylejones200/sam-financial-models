from __future__ import annotations
import math
from types import SimpleNamespace
from typing import Dict, Any

from app.services.common import (
TaxAccount,
apply_curtailment,
capacity_revenue,
build_depreciation,
build_energy_and_revenue,
build_operating_costs,
dscr_series,
itc_and_depreciable_basis,
)
from app.services.finance_core import (
payback_period,
npv,
irr,
lcoe_pv,
amortization_schedule,
debt_sculpt_schedule,
size_debt_from_dscr,
compute_idc,
)


def compute_ppa_single_owner(req) -> Dict:
    n = req.analysis_years

    energy, ppa_price, revenue = build_energy_and_revenue(req, n)

    # Curtailment reduces delivered energy before any per-kWh revenue or credit
    # is computed, so it must be applied first.
    apply_curtailment(req, n, energy, revenue)

    # Capacity payments are for availability, not output, so they do not degrade.
    capacity = capacity_revenue(req, n)
    for y in range(1, n + 1):
        revenue[y] += capacity[y]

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

    fixed_om, var_om = build_operating_costs(req, n, energy)

    # Incentives and depreciation basis. ITC is claimed on equipment cost; the
    # depreciable basis is capex plus sales tax, less the ITC basis reduction.
    itc_value, depreciable_basis = itc_and_depreciable_basis(req, req.capex)
    depreciation = build_depreciation(req, n, depreciable_basis)

    # Construction spend and debt sizing
    sales_tax = req.capex * req.sales_tax_rate
    base_capex_spend = req.capex + sales_tax
    idc = compute_idc(base_capex_spend, req.construction_months, req.construction_interest_rate)
    total_capex_spend = base_capex_spend + idc

    # PTC tax credit (applied against federal tax; carryforward optional)
    ptc = [0.0] * (n + 1)
    for y in range(1, min(req.ptc_years, n) + 1):
        ptc[y] = req.ptc_per_kwh * energy[y]

    # The unlevered tax book deducts no interest. It drives CFADS (which must be
    # pre-financing, since debt is sized off it), project cash flow and LCOE.
    # Sharing one book with the levered calculation let capital structure move
    # outputs that are supposed to be independent of it.
    unlevered = TaxAccount(req)
    ebitda = [0.0] * (n + 1)
    unlevered_taxes = [0.0] * (n + 1)
    cfads = [0.0] * (n + 1)
    for y in range(1, n + 1):
        ebitda[y] = revenue[y] - fixed_om[y] - var_om[y]
        unlevered_taxes[y] = unlevered.annual_tax(ebitda[y] - depreciation[y], ptc[y])
        cfads[y] = ebitda[y] - unlevered_taxes[y]

    if getattr(req, 'size_debt_to_dscr', False):
        debt_amt = size_debt_from_dscr(cfads, req.debt_rate, req.debt_term, n, req.target_dscr)
    else:
        debt_amt = total_capex_spend * req.debt_fraction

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

    # Taxes and cash flows
    taxes = [0.0] * (n + 1)
    project_cf = [0.0] * (n + 1)
    equity_cf = [0.0] * (n + 1)

    # Year 0 cash flows
    equity_invest = total_capex_spend - debt_amt + upfront_fee + dsra
    equity_cf[0] = -equity_invest
    project_cf[0] = -total_capex_spend
    if req.itc_timing_year0 and itc_value > 0:
        equity_cf[0] += itc_value # treat ITC as immediate inflow to equity
        project_cf[0] += itc_value # net cost reduction for LCOE consistency

    # The levered book deducts interest and drives equity cash flow.
    levered = TaxAccount(req)

    for y in range(1, n + 1):
        taxes[y] = levered.annual_tax(ebitda[y] - depreciation[y] - interest[y], ptc[y])

        # Cash flows from EBITDA (already pre-depreciation, so no add-back).
        # Equivalent to net income + depreciation - principal; PTC is handled via
        # the tax credit above, not as a direct cash inflow.
        equity_cf[y] = ebitda[y] - taxes[y] - debt_payment[y]
        project_cf[y] = ebitda[y] - unlevered_taxes[y]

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

    # LCOE needs a *cost* stream, not the net project cash flow: capital spend
    # net of ITC, plus operating cost. Three things are deliberately excluded:
    #
    #   debt service      -- the discount rate already carries the cost of capital,
    #                        so LCOE does not move with debt_fraction
    #   the interest shield -- same reason
    #   income tax        -- it is a function of revenue, so including it would make
    #                        the "cost" of energy rise with the price charged, which
    #                        defeats the purpose of a cost benchmark
    #
    # The ITC stays in: it subsidises the capital, not the revenue.
    lcoe_costs = [0.0] * (n + 1)
    lcoe_costs[0] = total_capex_spend - (itc_value if req.itc_timing_year0 else 0.0)
    for y in range(1, n + 1):
        lcoe_costs[y] = fixed_om[y] + var_om[y]
    if itc_value > 0 and not req.itc_timing_year0:
        lcoe_costs[1] -= itc_value
    lcoe_val = lcoe_pv(lcoe_costs, energy, req.discount_rate)

    return {
    "npv": npv_val,
    "payback_years": payback_period(equity_cf),
    "discounted_payback_years": payback_period(equity_cf, req.discount_rate),
    "irr": irr_val,
    "lcoe": lcoe_val,
    "cash_flows_equity": equity_cf,
    "cash_flows_project": project_cf,
    "energy_kwh": energy,
    "capacity_revenue": capacity,
    "ppa_price": ppa_price,
    "depreciation": depreciation,
    "interest": interest,
    "taxes": taxes,
    "debt_service": debt_payment,
    "dscr": dscr_series(cfads, debt_payment),
    "debt_amount": debt_amt,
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

    The result always carries `converged` and `achieved_irr`. When no bracket
    exists in [ppa_min, ppa_max] the target is unreachable there, and the caller
    is told so rather than handed a midpoint dressed up as a solution.
    """
    data = base_req.model_dump() if hasattr(base_req, "model_dump") else dict(base_req)
    cache: Dict[float, float] = {}

    def _irr_at_ppa(ppa_y1: float) -> float:
        """Equity IRR at a given PPA price; a failed IRR is treated as -1.0 (worst case)."""
        if ppa_y1 not in cache:
            res = compute_ppa_single_owner(SimpleNamespace(**{**data, "ppa_price_y1": ppa_y1}))
            value = res.get("irr")
            cache[ppa_y1] = value if value is not None else -1.0
        return cache[ppa_y1]

    def _result_at(ppa_y1: float, converged: bool, message: str) -> Dict:
        result = compute_ppa_single_owner(SimpleNamespace(**{**data, "ppa_price_y1": ppa_y1}))
        result["ppa_price_y1_solved"] = ppa_y1
        result["achieved_irr"] = result.get("irr")
        result["converged"] = converged
        result["solve_message"] = message
        return result

    # Find a bracket where IRR crosses the target. Log-spaced samples catch
    # crossings at both low and high PPA, since IRR need not be monotonic.
    low = max(ppa_min, 1e-9)
    high = max(ppa_max, low * 1.01)
    log_lo = math.log(low)
    log_hi = math.log(high + 1e-12)
    candidates = [math.exp(log_lo + (log_hi - log_lo) * i / 10) for i in range(11)]

    lo = hi = None
    for a, b in zip(candidates, candidates[1:]):
        if (_irr_at_ppa(a) - target_irr) * (_irr_at_ppa(b) - target_irr) <= 0:
            lo, hi = a, b
            break

    if lo is None:
        best = min(candidates, key=lambda p: abs(_irr_at_ppa(p) - target_irr))
        return _result_at(
            best,
            False,
            f"target_irr={target_irr:.4g} is not attainable for any PPA price in "
            f"[{ppa_min:.6g}, {ppa_max:.6g}]; returning the closest price sampled "
            f"(IRR {_irr_at_ppa(best):.4g}).",
        )

    f_lo = _irr_at_ppa(lo) - target_irr
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        f_mid = _irr_at_ppa(mid) - target_irr
        if abs(f_mid) < tol_irr:
            return _result_at(mid, True, "converged")
        if f_lo * f_mid <= 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid

    mid = (lo + hi) / 2.0
    achieved = _irr_at_ppa(mid)
    return _result_at(
        mid,
        abs(achieved - target_irr) < tol_irr,
        f"bisection stopped after {max_iter} iterations at IRR {achieved:.6g}.",
    )
