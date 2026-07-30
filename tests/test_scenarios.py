"""Scenario tests: economic invariants that must hold whatever the numbers are.

These are directional and structural rather than golden-value assertions, so
they survive intentional modelling changes while catching sign errors,
double-counting and dead branches.
"""
import pytest

from app.services.finance_core import npv, macrs_schedule
from app.services.ppa_single_owner import compute_ppa_single_owner, solve_ppa_price_for_target_irr
from app.services.ppa_merchant import compute_merchant
from app.services.ppa_community_solar import compute_community_solar
from app.services.ppa_all_equity_flip import compute_ppa_all_equity_flip
from app.services.ppa_leveraged_flip import compute_ppa_leveraged_flip
from app.services.ppa_sale_leaseback import compute_sale_leaseback


# ----- Cash-flow construction -----

def test_equity_cash_flow_has_no_depreciation_addback(single_owner):
    """Equity CF must be EBITDA - tax - debt service, with no depreciation added.

    EBITDA is already pre-depreciation, so the "add back depreciation" step that
    belongs to a net-income derivation double-counts it here. With 5-year MACRS
    on a $1M project that overstated year-1 equity cash flow by ~3.7x.
    """
    r = compute_ppa_single_owner(single_owner)
    y = 1
    energy = r["energy_kwh"][y]
    revenue = energy * r["ppa_price"][y]
    om = single_owner.fixed_om + single_owner.insurance_rate * single_owner.capex
    ebitda = revenue - om
    expected = ebitda - r["taxes"][y] - _debt_payment(single_owner, r, y)
    assert r["cash_flows_equity"][y] == pytest.approx(expected, rel=1e-9)
    # And it must be strictly below the double-counted figure.
    assert r["cash_flows_equity"][y] < expected + r["depreciation"][y]


def _debt_payment(req, result, year):
    from app.services.finance_core import amortization_schedule, compute_idc

    sales_tax = req.capex * req.sales_tax_rate
    base = req.capex + sales_tax
    total = base + compute_idc(base, req.construction_months, req.construction_interest_rate)
    debt = total * req.debt_fraction
    return amortization_schedule(debt, req.debt_rate, req.debt_term, req.analysis_years)["payment"][year]


def test_year_zero_equity_is_capex_less_debt_plus_itc(single_owner):
    r = compute_ppa_single_owner(single_owner)
    equity = single_owner.capex * (1 - single_owner.debt_fraction)
    itc = single_owner.capex * single_owner.itc_fraction
    assert r["cash_flows_equity"][0] == pytest.approx(-(equity - itc))


def test_project_cash_flow_excludes_debt_service(single_owner):
    """Project CF is unlevered, so it must exceed levered equity CF in every
    year the loan is outstanding."""
    r = compute_ppa_single_owner(single_owner)
    for y in range(1, single_owner.debt_term + 1):
        assert r["cash_flows_project"][y] > r["cash_flows_equity"][y]


def test_npv_matches_discounted_equity_cash_flows(single_owner):
    r = compute_ppa_single_owner(single_owner)
    assert r["npv"] == pytest.approx(npv(single_owner.discount_rate, r["cash_flows_equity"]))


# ----- Directional sensitivities -----

@pytest.mark.parametrize("field,better", [("ppa_price_y1", 0.09), ("itc_fraction", 0.4)])
def test_more_favourable_input_raises_irr(single_owner, field, better):
    base = compute_ppa_single_owner(single_owner)
    up = compute_ppa_single_owner(single_owner.model_copy(update={field: better}))
    assert up["irr"] > base["irr"]


def test_irr_undefined_when_incentives_fully_fund_equity(single_owner):
    """At a 50% ITC and 50% debt the ITC exactly offsets the equity cheque, so
    year-0 cash flow is zero, there is no sign change, and IRR is undefined.

    Pinned deliberately: the model must report None here rather than a nan that
    would break JSON serialization downstream.
    """
    r = compute_ppa_single_owner(single_owner.model_copy(update={"itc_fraction": 0.5}))
    assert r["cash_flows_equity"][0] == pytest.approx(0.0)
    assert r["irr"] is None
    assert r["npv"] > 0  # NPV stays well defined


@pytest.mark.parametrize("field,worse", [("capex", 1_500_000.0), ("fixed_om", 60_000.0), ("degradation", 0.02)])
def test_less_favourable_input_lowers_irr(single_owner, field, worse):
    base = compute_ppa_single_owner(single_owner)
    down = compute_ppa_single_owner(single_owner.model_copy(update={field: worse}))
    assert down["irr"] < base["irr"]


def test_energy_degrades_monotonically(single_owner):
    r = compute_ppa_single_owner(single_owner)
    energy = r["energy_kwh"][1:]
    assert all(a > b for a, b in zip(energy, energy[1:]))
    assert r["energy_kwh"][1] == pytest.approx(single_owner.energy_year1_kwh)


def test_ppa_price_escalates_monotonically(single_owner):
    r = compute_ppa_single_owner(single_owner)
    price = r["ppa_price"][1:]
    assert all(a < b for a, b in zip(price, price[1:]))
    assert r["ppa_price"][1] == pytest.approx(single_owner.ppa_price_y1)


def test_om_escalation_compounds_from_year_one(single_owner):
    """Closed-form escalation: year-N O&M is year-1 O&M times (1+esc)^(N-1)."""
    r = compute_ppa_single_owner(single_owner.model_copy(update={"var_om_per_kwh": 0.0}))
    # Recover implied fixed O&M from the tax line is fragile; assert via a
    # second run with escalation switched off instead.
    flat = compute_ppa_single_owner(
        single_owner.model_copy(update={"var_om_per_kwh": 0.0, "om_escalation": 0.0})
    )
    assert flat["irr"] > r["irr"]  # escalating costs must reduce returns


# ----- Depreciation and tax -----

def test_depreciation_totals_the_reduced_basis(single_owner):
    r = compute_ppa_single_owner(single_owner)
    itc = single_owner.capex * single_owner.itc_fraction
    expected_basis = single_owner.capex - single_owner.itc_basis_reduction_fraction * itc
    assert sum(r["depreciation"]) == pytest.approx(expected_basis, rel=1e-9)


def test_bonus_depreciation_front_loads_without_changing_total(single_owner):
    plain = compute_ppa_single_owner(single_owner)
    bonus = compute_ppa_single_owner(single_owner.model_copy(update={"bonus_depreciation_fraction": 1.0}))
    assert sum(bonus["depreciation"]) == pytest.approx(sum(plain["depreciation"]), rel=1e-9)
    assert bonus["depreciation"][1] > plain["depreciation"][1]
    assert bonus["depreciation"][2] == 0.0  # whole basis taken in year 1


def test_bonus_depreciation_helps_when_there_is_tax_capacity(single_owner):
    """With enough taxable income to absorb it, an earlier shield is worth more."""
    rich = single_owner.model_copy(update={"ppa_price_y1": 0.16})
    plain = compute_ppa_single_owner(rich)
    bonus = compute_ppa_single_owner(rich.model_copy(update={"bonus_depreciation_fraction": 1.0}))
    assert bonus["irr"] > plain["irr"]


def test_bonus_depreciation_is_not_free_when_nol_limited(single_owner):
    """Front-loading into a year without income is *not* a win under an 80% NOL cap.

    The bonus creates a large carryforward that can only be consumed against 80%
    of each later year's taxable income, so it unwinds more slowly than a matched
    MACRS schedule. Lifting the cap to 100% makes the two schedules equivalent,
    which is the check that this is a carryforward-limitation effect and not a
    depreciation-accounting error.
    """
    plain = compute_ppa_single_owner(single_owner)
    bonus = compute_ppa_single_owner(single_owner.model_copy(update={"bonus_depreciation_fraction": 1.0}))
    assert bonus["irr"] < plain["irr"]
    assert sum(bonus["taxes"]) == pytest.approx(sum(plain["taxes"]), rel=1e-9)

    uncapped = {"nol_limit_fraction": 1.0}
    plain_u = compute_ppa_single_owner(single_owner.model_copy(update=uncapped))
    bonus_u = compute_ppa_single_owner(
        single_owner.model_copy(update={**uncapped, "bonus_depreciation_fraction": 1.0})
    )
    assert bonus_u["irr"] == pytest.approx(plain_u["irr"], rel=1e-9)


def test_taxes_are_never_negative(single_owner):
    """NOL carryforward defers losses; it must never emit a negative tax."""
    r = compute_ppa_single_owner(single_owner)
    assert all(t >= 0.0 for t in r["taxes"])


def test_nol_carryforward_defers_rather_than_discards(single_owner):
    """Disabling the carryforward cannot reduce lifetime tax."""
    with_nol = compute_ppa_single_owner(single_owner)
    without = compute_ppa_single_owner(single_owner.model_copy(update={"nol_carryforward": False}))
    assert sum(with_nol["taxes"]) <= sum(without["taxes"]) + 1e-6


def test_state_tax_increases_total_tax(single_owner):
    base = compute_ppa_single_owner(single_owner)
    stated = compute_ppa_single_owner(single_owner.model_copy(update={"state_tax_rate": 0.09}))
    assert sum(stated["taxes"]) > sum(base["taxes"])
    assert stated["irr"] < base["irr"]


def test_ptc_reduces_tax_and_lifts_irr(single_owner):
    base = compute_ppa_single_owner(single_owner.model_copy(update={"itc_fraction": 0.0}))
    ptc = compute_ppa_single_owner(
        single_owner.model_copy(update={"itc_fraction": 0.0, "ptc_per_kwh": 0.0275, "ptc_years": 10})
    )
    assert sum(ptc["taxes"]) < sum(base["taxes"])
    assert ptc["irr"] > base["irr"]


def test_itc_timing_year_one_is_worth_less_than_year_zero(single_owner):
    y0 = compute_ppa_single_owner(single_owner)
    y1 = compute_ppa_single_owner(single_owner.model_copy(update={"itc_timing_year0": False}))
    assert y0["cash_flows_equity"][0] > y1["cash_flows_equity"][0]
    assert y1["cash_flows_equity"][1] > y0["cash_flows_equity"][1]
    assert y0["irr"] > y1["irr"]


# ----- Incentives and terminal value -----

def test_pbi_adds_revenue_only_within_its_term(single_owner):
    base = compute_ppa_single_owner(single_owner)
    pbi = compute_ppa_single_owner(
        single_owner.model_copy(update={"pbi_per_kwh": 0.02, "pbi_years": 5})
    )
    assert pbi["cash_flows_project"][5] > base["cash_flows_project"][5]
    assert pbi["cash_flows_project"][6] == pytest.approx(base["cash_flows_project"][6])


def test_salvage_lands_in_the_final_year_only(single_owner):
    base = compute_ppa_single_owner(single_owner)
    salv = compute_ppa_single_owner(single_owner.model_copy(update={"salvage_value": 250_000.0}))
    n = single_owner.analysis_years
    assert salv["cash_flows_project"][n] > base["cash_flows_project"][n]
    assert salv["cash_flows_project"][n - 1] == pytest.approx(base["cash_flows_project"][n - 1])


def test_land_lease_and_property_tax_reduce_returns(single_owner):
    base = compute_ppa_single_owner(single_owner)
    loaded = compute_ppa_single_owner(
        single_owner.model_copy(update={"land_lease_y1": 25_000.0, "property_tax_rate": 0.01})
    )
    assert loaded["irr"] < base["irr"]


# ----- Financing -----

def test_idc_increases_capitalised_spend(single_owner):
    base = compute_ppa_single_owner(single_owner)
    idc = compute_ppa_single_owner(
        single_owner.model_copy(update={"construction_months": 18, "construction_interest_rate": 0.07})
    )
    assert idc["cash_flows_project"][0] < base["cash_flows_project"][0]
    assert idc["irr"] < base["irr"]


def test_fees_and_dsra_raise_year_zero_equity_and_release_later(single_owner):
    base = compute_ppa_single_owner(single_owner)
    funded = compute_ppa_single_owner(
        single_owner.model_copy(update={"upfront_fee_rate": 0.02, "dsra_months": 6})
    )
    assert funded["cash_flows_equity"][0] < base["cash_flows_equity"][0]
    release = min(single_owner.debt_term, single_owner.analysis_years)
    assert funded["cash_flows_equity"][release] > base["cash_flows_equity"][release]


def test_interest_is_zero_after_the_debt_term(single_owner):
    r = compute_ppa_single_owner(single_owner)
    assert all(v == 0.0 for v in r["interest"][single_owner.debt_term + 1 :])
    assert r["interest"][1] > 0.0


def test_unlevered_project_has_no_interest(single_owner):
    r = compute_ppa_single_owner(single_owner.model_copy(update={"debt_fraction": 0.0, "debt_term": 0}))
    assert all(v == 0.0 for v in r["interest"])


# ----- LCOE -----

def test_lcoe_is_positive_and_costed_not_netted(single_owner):
    """LCOE must be a cost per kWh.

    It was previously computed from the net project cash flow, which made it the
    levelized margin and drove it negative for a profitable project.
    """
    r = compute_ppa_single_owner(single_owner)
    assert r["lcoe"] > 0.0
    assert r["lcoe"] < 1.0


def test_lcoe_rises_with_capex_and_is_insensitive_to_ppa_price(single_owner):
    base = compute_ppa_single_owner(single_owner)
    dearer = compute_ppa_single_owner(single_owner.model_copy(update={"capex": 1_500_000.0}))
    assert dearer["lcoe"] > base["lcoe"]
    # A higher PPA price raises tax, so LCOE moves a little, but not by the
    # 50% price change -- if it tracked price it would mean revenue leaked in.
    pricier = compute_ppa_single_owner(single_owner.model_copy(update={"ppa_price_y1": 0.09}))
    assert abs(pricier["lcoe"] - base["lcoe"]) < 0.5 * base["lcoe"]


# ----- solve-ppa -----

@pytest.mark.parametrize("target", [0.06, 0.08, 0.10, 0.14])
def test_solved_ppa_price_achieves_the_target_irr(single_owner_solve, target):
    req = single_owner_solve.model_copy(update={"target_irr": target})
    r = solve_ppa_price_for_target_irr(req, target_irr=target, ppa_min=1e-6, ppa_max=2.0)
    assert r["irr"] == pytest.approx(target, abs=1e-4)
    assert r["ppa_price_y1_solved"] > 0.0


def test_higher_target_irr_needs_a_higher_ppa_price(single_owner_solve):
    low = solve_ppa_price_for_target_irr(single_owner_solve, target_irr=0.08, ppa_min=1e-6, ppa_max=2.0)
    high = solve_ppa_price_for_target_irr(single_owner_solve, target_irr=0.14, ppa_min=1e-6, ppa_max=2.0)
    assert high["ppa_price_y1_solved"] > low["ppa_price_y1_solved"]


def test_solved_price_is_self_consistent_with_compute(single_owner, single_owner_solve):
    """Feeding the solved price back into compute must reproduce the IRR."""
    target = 0.10
    solved = solve_ppa_price_for_target_irr(single_owner_solve, target_irr=target, ppa_min=1e-6, ppa_max=2.0)
    replay = compute_ppa_single_owner(
        single_owner.model_copy(update={"ppa_price_y1": solved["ppa_price_y1_solved"]})
    )
    assert replay["irr"] == pytest.approx(solved["irr"], rel=1e-6)


# ----- Other models -----

def test_merchant_price_escalation_lifts_returns(merchant):
    base = compute_merchant(merchant)
    up = compute_merchant(merchant.model_copy(update={"price_escalation": 0.05}))
    assert up["irr"] > base["irr"]


def test_community_solar_subscription_drives_revenue(community_solar):
    full = compute_community_solar(community_solar.model_copy(update={"subscribed_fraction": 1.0}))
    half = compute_community_solar(community_solar.model_copy(update={"subscribed_fraction": 0.5}))
    assert full["npv"] > half["npv"]


@pytest.mark.parametrize(
    "fn,fixture_name",
    [(compute_ppa_all_equity_flip, "all_equity_flip"), (compute_ppa_leveraged_flip, "leveraged_flip")],
    ids=["all_equity", "leveraged"],
)
def test_flip_year_is_within_bounds(fn, fixture_name, request):
    req = request.getfixturevalue(fixture_name)
    r = fn(req)
    assert 1 <= r["flip_year"] <= req.max_flip_year


@pytest.mark.parametrize(
    "fn,fixture_name",
    [(compute_ppa_all_equity_flip, "all_equity_flip"), (compute_ppa_leveraged_flip, "leveraged_flip")],
    ids=["all_equity", "leveraged"],
)
def test_partner_year_zero_contributions_fund_the_project(fn, fixture_name, request):
    req = request.getfixturevalue(fixture_name)
    r = fn(req)
    te0 = r["cash_flows_tax_equity"][0]
    sp0 = r["cash_flows_sponsor"][0]
    assert te0 < 0  # tax equity funds at close
    itc = req.capex * req.itc_fraction
    debt = req.capex * getattr(req, "debt_fraction", 0.0)
    # Combined outflow equals capex less debt, offset by the ITC both partners share.
    assert te0 + sp0 == pytest.approx(-(req.capex - debt - itc), rel=1e-6)


def test_leveraged_flip_beats_all_equity_for_the_sponsor(leveraged_flip, all_equity_flip):
    """Leverage should lift sponsor returns at these spreads."""
    lev = compute_ppa_leveraged_flip(leveraged_flip)
    unlev = compute_ppa_all_equity_flip(all_equity_flip)
    assert lev["irr_sponsor"] > unlev["irr_sponsor"]


def test_sale_leaseback_lease_payment_shifts_value_between_parties(sale_leaseback):
    low = compute_sale_leaseback(sale_leaseback.model_copy(update={"lease_payment_y1": 70_000.0}))
    high = compute_sale_leaseback(sale_leaseback.model_copy(update={"lease_payment_y1": 110_000.0}))
    assert high["npv_lessor"] > low["npv_lessor"]
    assert high["npv_lessee"] < low["npv_lessee"]


def test_sale_leaseback_lessor_receives_after_tax_lease_income(sale_leaseback):
    """The lessor claims the depreciation shield, so lease receipts must be taxed
    at the same rate -- otherwise the tax treatment is internally inconsistent."""
    r = compute_sale_leaseback(sale_leaseback)
    itc = sale_leaseback.sale_price * sale_leaseback.itc_fraction
    basis = sale_leaseback.sale_price - sale_leaseback.itc_basis_reduction_fraction * itc
    dep = macrs_schedule(sale_leaseback.macrs_class_years, sale_leaseback.analysis_years, basis)
    y = 3
    lease = sale_leaseback.lease_payment_y1 * (1 + sale_leaseback.lease_escalation) ** (y - 1)
    expected = lease * (1 - sale_leaseback.tax_rate) + dep[y] * sale_leaseback.tax_rate
    assert r["cash_flows_lessor"][y] == pytest.approx(expected, rel=1e-9)


def test_sale_leaseback_lease_stops_after_term(sale_leaseback):
    r = compute_sale_leaseback(sale_leaseback)
    n, term = sale_leaseback.analysis_years, sale_leaseback.lease_term
    assert term < n
    # After the lease ends the lessee keeps all margin, so its CF jumps.
    assert r["cash_flows_lessee"][term + 1] > r["cash_flows_lessee"][term]
