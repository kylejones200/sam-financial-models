"""Series builders shared by every financial model.

The revenue-mode dispatch, O&M escalation and depreciation-basis logic used to be
copy-pasted into all six services, which meant six copies of the same defects.
They live here once.

Every builder raises ``ValueError`` on an inconsistent request rather than
quietly producing zeros -- a model that returns a confident NPV computed from no
revenue is worse than one that refuses to run.
"""
from __future__ import annotations

from typing import List, Sequence, Tuple

from app.services.finance_core import macrs_schedule

REVENUE_MODES = ("simple", "tou", "hourly")
HOURS_PER_YEAR = 8760


def series_with_degradation(y1: float, degradation: float, n: int) -> List[float]:
    """Year-1 value degrading geometrically. Index 0 is the year-0 slot and stays 0."""
    return [0.0] + [y1 * ((1 - degradation) ** (y - 1)) for y in range(1, n + 1)]


def series_with_escalation(y1: float, escalation: float, n: int) -> List[float]:
    """Year-1 value escalating geometrically. Index 0 is the year-0 slot and stays 0."""
    return [0.0] + [y1 * ((1 + escalation) ** (y - 1)) for y in range(1, n + 1)]


def resolve_revenue_mode(req) -> str:
    """Validate ``revenue_mode`` and the arrays it depends on.

    Raises ValueError for an unknown mode, or for tou/hourly without usable data.
    Previously either case fell through every branch and left energy and revenue
    at zero for the whole horizon.
    """
    mode = getattr(req, "revenue_mode", "simple") or "simple"
    if mode not in REVENUE_MODES:
        raise ValueError(f"revenue_mode must be one of {REVENUE_MODES}, got {mode!r}")

    if mode == "hourly":
        prices = getattr(req, "hourly_prices_y1", None)
        energy = getattr(req, "hourly_energy_kwh_y1", None)
        if not prices or not energy:
            raise ValueError(
                "revenue_mode='hourly' requires hourly_prices_y1 and hourly_energy_kwh_y1"
            )
        if len(prices) != HOURS_PER_YEAR or len(energy) != HOURS_PER_YEAR:
            raise ValueError(
                f"hourly_prices_y1 and hourly_energy_kwh_y1 must each have {HOURS_PER_YEAR} "
                f"entries, got {len(prices)} and {len(energy)}"
            )

    if mode == "tou":
        prices = getattr(req, "tou_prices_y1", None)
        shares = getattr(req, "tou_shares", None)
        if not prices or not shares:
            raise ValueError("revenue_mode='tou' requires tou_prices_y1 and tou_shares")
        if len(prices) != len(shares):
            raise ValueError(
                f"tou_prices_y1 and tou_shares must be the same length, got "
                f"{len(prices)} and {len(shares)}"
            )
        if abs(sum(shares) - 1.0) > 1e-6:
            raise ValueError(f"tou_shares must sum to 1.0, got {sum(shares)}")

    return mode


def build_energy_and_revenue(
    req,
    n: int,
    price_field: str = "ppa_price_y1",
    escalation_field: str = "ppa_escalation",
) -> Tuple[List[float], List[float], List[float]]:
    """Return (energy, effective price, revenue), each indexed 1..n with a year-0 slot.

    ``price_field``/``escalation_field`` differ by model -- merchant quotes a market
    price rather than a contract price.
    """
    mode = resolve_revenue_mode(req)
    energy = [0.0] * (n + 1)
    price = [0.0] * (n + 1)
    revenue = [0.0] * (n + 1)

    if mode == "hourly":
        # Both sums are shape-invariant, so they are computed once rather than
        # once per year: revenue_y = deg_y * esc_y * sum(energy_i * price_i).
        hourly_energy = req.hourly_energy_kwh_y1
        hourly_prices = req.hourly_prices_y1
        annual_energy_y1 = sum(hourly_energy)
        annual_revenue_y1 = sum(e * p for e, p in zip(hourly_energy, hourly_prices))
        escalation = getattr(req, "hourly_escalation", 0.0)
        for y in range(1, n + 1):
            degradation_factor = (1 - req.degradation) ** (y - 1)
            price_factor = (1 + escalation) ** (y - 1)
            energy[y] = annual_energy_y1 * degradation_factor
            revenue[y] = annual_revenue_y1 * degradation_factor * price_factor
            price[y] = (revenue[y] / energy[y]) if energy[y] > 0 else 0.0
        return energy, price, revenue

    if mode == "tou":
        escalation = getattr(req, "tou_escalation", 0.0)
        blended_y1 = sum(p * s for p, s in zip(req.tou_prices_y1, req.tou_shares))
        energy = series_with_degradation(req.energy_year1_kwh, req.degradation, n)
        price = series_with_escalation(blended_y1, escalation, n)
        for y in range(1, n + 1):
            revenue[y] = energy[y] * price[y]
        return energy, price, revenue

    energy = series_with_degradation(req.energy_year1_kwh, req.degradation, n)
    price = series_with_escalation(getattr(req, price_field), getattr(req, escalation_field), n)
    for y in range(1, n + 1):
        revenue[y] = energy[y] * price[y]
    return energy, price, revenue


def apply_curtailment(req, n: int, energy: List[float], revenue: List[float]) -> None:
    """Reduce delivered generation by the curtailed share, in place.

    Curtailed energy is not delivered, so it earns no energy revenue and no PTC.
    Where an offtaker pays for curtailed output anyway -- a common PPA term --
    `curtailment_compensation_fraction` restores that share of the lost revenue.
    Both `energy` and `revenue` are updated so downstream variable O&M, PTC and
    LCOE all see the same delivered quantity.
    """
    curtailment = getattr(req, "curtailment_fraction", 0.0)
    if curtailment <= 0:
        return
    compensation = getattr(req, "curtailment_compensation_fraction", 0.0)
    for y in range(1, n + 1):
        lost_revenue = revenue[y] * curtailment
        energy[y] *= 1 - curtailment
        revenue[y] = revenue[y] - lost_revenue + lost_revenue * compensation


def capacity_revenue(req, n: int) -> List[float]:
    """Payments for available capacity, independent of generation.

    Quoted per kW-year on the contracted capacity, which is why it does not
    degrade with the array: the obligation is to be available, not to produce.
    """
    payment = getattr(req, "capacity_payment_per_kw_year", 0.0)
    capacity_kw = getattr(req, "capacity_kw", 0.0)
    if payment <= 0 or capacity_kw <= 0:
        return [0.0] * (n + 1)
    escalation = getattr(req, "capacity_payment_escalation", 0.0)
    years = getattr(req, "capacity_payment_years", 0) or n
    series = [0.0] * (n + 1)
    for y in range(1, min(years, n) + 1):
        series[y] = capacity_kw * payment * ((1 + escalation) ** (y - 1))
    return series


def ancillary_revenue(req, n: int) -> List[float]:
    """Revenue from ancillary service markets.

    SAM models up to four simultaneously (regulation up/down, spinning reserve,
    and so on), each with its own price and committed quantity, so they are taken
    as parallel lists rather than a single blended figure.
    """
    prices = getattr(req, "ancillary_prices_y1", None) or []
    quantities = getattr(req, "ancillary_quantities_kw", None) or []
    escalations = getattr(req, "ancillary_escalations", None) or []
    series = [0.0] * (n + 1)
    for index, (price, quantity) in enumerate(zip(prices, quantities)):
        escalation = escalations[index] if index < len(escalations) else 0.0
        for y in range(1, n + 1):
            series[y] += quantity * price * ((1 + escalation) ** (y - 1))
    return series


def build_operating_costs(req, n: int, energy: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Return (fixed O&M incl. property tax, insurance and land lease, variable O&M).

    Property tax and insurance are assessed on capex plus sales tax and escalate with
    O&M; land lease carries its own escalator. There is deliberately no single
    inflation rate -- SAM escalates each component separately.
    """
    fixed = [0.0] * (n + 1)
    variable = [0.0] * (n + 1)

    sales_tax = req.capex * getattr(req, "sales_tax_rate", 0.0)
    assessed_base = req.capex + sales_tax
    property_and_insurance_y1 = assessed_base * (
        getattr(req, "property_tax_rate", 0.0) + getattr(req, "insurance_rate", 0.0)
    )
    land_lease_y1 = getattr(req, "land_lease_y1", 0.0)
    land_lease_escalation = getattr(req, "land_lease_escalation", 0.0)

    for y in range(1, n + 1):
        om_factor = (1 + req.om_escalation) ** (y - 1)
        fixed[y] = (
            req.fixed_om * om_factor
            + property_and_insurance_y1 * om_factor
            + land_lease_y1 * ((1 + land_lease_escalation) ** (y - 1))
        )
        variable[y] = req.var_om_per_kwh * energy[y]

    return fixed, variable


def build_depreciation(req, n: int, depreciable_basis: float) -> List[float]:
    """MACRS schedule with any bonus depreciation taken in year 1 on the same basis.

    Every model routes through here so bonus depreciation cannot be supported in
    one model and silently ignored in the next.
    """
    bonus_fraction = getattr(req, "bonus_depreciation_fraction", 0.0)
    bonus = depreciable_basis * bonus_fraction
    schedule = macrs_schedule(req.macrs_class_years, n, max(0.0, depreciable_basis - bonus))
    if n >= 1:
        schedule[1] += bonus
    return schedule


def itc_and_depreciable_basis(req, itc_basis: float) -> Tuple[float, float]:
    """Return (ITC dollars, depreciable basis after ITC basis reduction).

    ``itc_basis`` is the eligible cost the credit is claimed on; the depreciable
    basis is capex plus sales tax less the basis reduction (50% of the ITC under
    current law, configurable).
    """
    itc_value = itc_basis * req.itc_fraction
    assessed_base = req.capex + getattr(req, "sales_tax_rate", 0.0) * req.capex
    depreciable_basis = assessed_base - req.itc_basis_reduction_fraction * itc_value
    return itc_value, depreciable_basis


class TaxAccount:
    """Federal/state taxable income with NOL and credit carryforwards.

    Shared so that a model cannot accidentally book a negative tax (an immediate
    refund of a loss) while its siblings correctly defer it.
    """

    def __init__(self, req):
        self.federal_rate = req.tax_rate
        self.state_rate = getattr(req, "state_tax_rate", 0.0)
        self.state_deductible = getattr(req, "state_tax_deductible_from_federal", True)
        self.nol_enabled = getattr(req, "nol_carryforward", True)
        self.nol_limit = getattr(req, "nol_limit_fraction", 0.8)
        self.credit_carryforward = getattr(req, "credit_carryforward", True)
        self.federal_nol = 0.0
        self.state_nol = 0.0
        self.credit_balance = 0.0

    def _apply_nol(self, taxable: float, balance: float) -> Tuple[float, float]:
        if not self.nol_enabled:
            # Losses are neither carried forward nor refunded; tax floors at zero.
            return max(0.0, taxable), balance
        if taxable < 0:
            return 0.0, balance + (-taxable)
        used = min(taxable * self.nol_limit, balance)
        return taxable - used, balance - used

    def annual_tax(self, taxable_income: float, credits: float = 0.0) -> float:
        """Total tax for one year, never negative, after NOL and tax credits."""
        state_taxable, self.state_nol = self._apply_nol(taxable_income, self.state_nol)
        state_tax = max(0.0, state_taxable) * self.state_rate

        federal_taxable = taxable_income - (state_tax if self.state_deductible else 0.0)
        federal_taxable, self.federal_nol = self._apply_nol(federal_taxable, self.federal_nol)
        federal_tax_gross = max(0.0, federal_taxable) * self.federal_rate

        available = credits + self.credit_balance
        used = min(federal_tax_gross, available)
        self.credit_balance = (available - used) if self.credit_carryforward else 0.0

        return (federal_tax_gross - used) + state_tax


class CapitalAccount:
    """A partner's capital account, used to cap tax-loss allocations.

    A partner may only absorb losses down to a zero capital account (plus any
    deficit restoration obligation). Excess losses are suspended and released
    against later income. Without this, a flip model hands both partners
    unlimited tax benefits and reports IRRs that no tax equity investor could
    actually realise.
    """

    def __init__(self, contribution: float, deficit_restoration: float = 0.0):
        self.balance = contribution
        self.floor = -abs(deficit_restoration)
        self.suspended_loss = 0.0

    def allocate(self, taxable_income: float) -> float:
        """Return the income (or loss) the partner may actually recognise this year."""
        if taxable_income >= 0:
            # Income first restores any suspended loss, which then becomes deductible.
            released = min(self.suspended_loss, taxable_income)
            self.suspended_loss -= released
            self.balance += taxable_income
            return taxable_income - released

        allowable = min(0.0, self.floor - self.balance)
        recognised = max(taxable_income, allowable)
        # Both are negative; the shortfall is a positive amount of suspended loss.
        self.suspended_loss += recognised - taxable_income
        self.balance += recognised
        return recognised

    def distribute(self, cash: float) -> None:
        self.balance -= cash


def dscr_series(cfads: Sequence[float], debt_payment: Sequence[float]) -> List[float | None]:
    """Debt service coverage ratio per year; None in years with no debt service."""
    return [
        (cfads[y] / debt_payment[y]) if debt_payment[y] > 0 else None
        for y in range(len(debt_payment))
    ]
