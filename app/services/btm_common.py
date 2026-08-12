"""Behind-the-meter revenue: avoided purchases rather than energy sales.

Front-of-meter models sell every kWh at a contract or market price. A BTM system
earns in two different currencies:

* **Self-consumed** generation displaces a retail purchase, so it is worth the
  full retail rate the host would otherwise have paid.
* **Exported** generation is compensated by the utility at whatever the tariff
  allows — the retail rate under full net metering, something lower under net
  billing, and nothing at all where export is uncompensated.

Those are separate rates escalating at separate speeds, which is why the split
matters more here than any other input.
"""
from __future__ import annotations

from typing import List, Sequence, Tuple

from app.services.common import series_with_degradation, series_with_escalation


def build_bill_savings(req, n: int) -> Tuple[List[float], List[float], List[float], List[float]]:
    """Return (generation, self-consumed kWh, exported kWh, bill savings $).

    Self-consumption is capped by site load: a system cannot displace more
    electricity than the host actually uses. Where `annual_load_kwh_y1` is 0 the
    cap is not applied, which lets a caller model the split directly with
    `self_consumption_fraction`.
    """
    generation = series_with_degradation(req.energy_year1_kwh, req.degradation, n)
    retail_rate = series_with_escalation(req.retail_rate_y1, req.retail_rate_escalation, n)
    export_rate = series_with_escalation(
        getattr(req, "export_rate_y1", 0.0), getattr(req, "export_rate_escalation", 0.0), n
    )
    load = series_with_escalation(
        getattr(req, "annual_load_kwh_y1", 0.0), getattr(req, "load_escalation", 0.0), n
    )

    self_consumed = [0.0] * (n + 1)
    exported = [0.0] * (n + 1)
    savings = [0.0] * (n + 1)

    for y in range(1, n + 1):
        on_site = generation[y] * req.self_consumption_fraction
        if load[y] > 0:
            on_site = min(on_site, load[y])
        self_consumed[y] = on_site
        exported[y] = generation[y] - on_site
        savings[y] = self_consumed[y] * retail_rate[y] + exported[y] * export_rate[y]

    return generation, self_consumed, exported, savings


def loan_schedule(principal: float, rate: float, term_years: int, total_years: int):
    """Level-payment consumer loan.

    Structurally the same as project debt, but a residential loan carries no
    DSCR test, no reserve and no fees, so it is kept separate rather than
    overloading the project debt path with flags that never apply.
    """
    from app.services.finance_core import amortization_schedule

    return amortization_schedule(principal, rate, term_years, total_years)


class NonRefundableCredit:
    """A personal tax credit that can only offset tax the taxpayer actually owes.

    The residential ITC (IRC §25D) is not refundable: it reduces a tax bill to
    zero and no further, with the remainder carried to later years. Modelling it
    as cash in year 0 overstates the return for any household whose liability is
    smaller than the credit -- which is most of them, for a large system.
    """

    def __init__(self, amount: float, annual_tax_capacity: float, carryforward: bool = True):
        self.balance = amount
        self.annual_capacity = max(0.0, annual_tax_capacity)
        self.carryforward = carryforward

    def claim(self) -> float:
        """Credit realised this year, in cash terms."""
        if self.balance <= 0:
            return 0.0
        used = min(self.balance, self.annual_capacity)
        self.balance -= used
        if not self.carryforward:
            self.balance = 0.0
        return used


def levelized_cost_of_energy(
    costs: Sequence[float], generation: Sequence[float], discount_rate: float
) -> float:
    """PV(costs) / PV(generation), the same definition used front-of-meter.

    For a BTM host this is the number to compare against the retail rate: if it
    lands below, self-generation is cheaper than buying.
    """
    pv_costs = sum(costs[i] / ((1 + discount_rate) ** i) for i in range(len(costs)))
    pv_generation = sum(
        generation[i] / ((1 + discount_rate) ** i) for i in range(len(generation))
    )
    return pv_costs / pv_generation if pv_generation > 0 else float("inf")
