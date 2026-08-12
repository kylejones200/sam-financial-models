"""Regression tests for the accuracy audit.

Each test names the defect it pins. They are grouped by finding rather than by
module so a failure points straight at what regressed.
"""
import pytest

from app.routers.ppa_community_solar import CommunitySolarRequest
from app.routers.ppa_all_equity_flip import AllEquityFlipRequest
from app.routers.ppa_leveraged_flip import LeveragedFlipRequest
from app.routers.ppa_merchant import MerchantRequest
from app.routers.ppa_sale_leaseback import SaleLeasebackRequest
from app.routers.ppa_single_owner import PPASingleOwnerRequest
from app.services.common import CapitalAccount, TaxAccount
from app.services.finance_core import size_debt_from_dscr
from app.services.ppa_all_equity_flip import compute_ppa_all_equity_flip
from app.services.ppa_community_solar import compute_community_solar
from app.services.ppa_leveraged_flip import compute_ppa_leveraged_flip
from app.services.ppa_merchant import compute_merchant
from app.services.ppa_sale_leaseback import compute_sale_leaseback
from app.services.ppa_single_owner import compute_ppa_single_owner, solve_ppa_price_for_target_irr


# ----- Finding 3: community solar booked negative taxes -----

def test_community_solar_never_books_a_negative_tax(community_solar):
    """`tax = taxable_income * rate` with no floor refunded losses immediately.

    MACRS year 1 puts taxable income well below zero, so the model handed back a
    cash benefit its five siblings correctly deferred.
    """
    result = compute_community_solar(community_solar)
    assert all(t >= 0.0 for t in result["taxes"])


def test_community_solar_cash_flow_never_exceeds_ebitda_in_a_loss_year(community_solar):
    """A year with no tax due must distribute EBITDA, not more than EBITDA."""
    result = compute_community_solar(community_solar)
    energy_y1 = community_solar.energy_year1_kwh
    revenue_y1 = energy_y1 * community_solar.subscribed_fraction * community_solar.subscriber_price_y1
    ebitda_y1 = revenue_y1 - community_solar.fixed_om - community_solar.var_om_per_kwh * energy_y1
    assert result["cash_flows_equity"][1] <= ebitda_y1 + 1e-6


def test_community_solar_defers_the_loss_instead_of_discarding_it(community_solar):
    """The sheltered year should reappear as a lower tax bill later, not vanish."""
    with_nol = compute_community_solar(community_solar)
    without_nol = compute_community_solar(
        community_solar.model_copy(update={"nol_carryforward": False})
    )
    assert sum(with_nol["taxes"]) < sum(without_nol["taxes"])


# ----- Finding 4: LCOE and project cash flow moved with capital structure -----

def _single_owner(**overrides):
    base = dict(
        analysis_years=25,
        capex=1_000_000.0,
        fixed_om=10_000.0,
        energy_year1_kwh=2_000_000.0,
        ppa_price_y1=0.06,
        tax_rate=0.21,
        itc_fraction=0.30,
    )
    base.update(overrides)
    return PPASingleOwnerRequest(**base)


@pytest.mark.parametrize("debt_fraction", [0.0, 0.3, 0.6, 0.9])
def test_lcoe_is_invariant_to_capital_structure(debt_fraction):
    """LCOE is an unlevered measure: the discount rate already carries the cost of
    capital. Reusing the levered tax line let the interest shield cut LCOE by 4%."""
    unlevered = compute_ppa_single_owner(_single_owner(debt_fraction=0.0))
    levered = compute_ppa_single_owner(
        _single_owner(debt_fraction=debt_fraction, debt_rate=0.06, debt_term=18)
    )
    assert levered["lcoe"] == pytest.approx(unlevered["lcoe"], rel=1e-12)


@pytest.mark.parametrize("debt_fraction", [0.3, 0.6, 0.9])
def test_project_cash_flow_is_invariant_to_capital_structure(debt_fraction):
    unlevered = compute_ppa_single_owner(_single_owner(debt_fraction=0.0))
    levered = compute_ppa_single_owner(
        _single_owner(debt_fraction=debt_fraction, debt_rate=0.06, debt_term=18)
    )
    for y in range(1, 26):
        assert levered["cash_flows_project"][y] == pytest.approx(
            unlevered["cash_flows_project"][y], rel=1e-12
        ), f"year {y}"


def test_equity_irr_still_responds_to_leverage():
    """The invariance above must not have flattened the levered side too."""
    unlevered = compute_ppa_single_owner(_single_owner(debt_fraction=0.0))
    levered = compute_ppa_single_owner(
        _single_owner(debt_fraction=0.6, debt_rate=0.06, debt_term=18)
    )
    assert levered["irr"] > unlevered["irr"]


def test_reported_taxes_still_carry_the_interest_shield():
    """Equity cash flow must keep deducting interest even though LCOE does not."""
    unlevered = compute_ppa_single_owner(_single_owner(debt_fraction=0.0))
    levered = compute_ppa_single_owner(
        _single_owner(debt_fraction=0.6, debt_rate=0.06, debt_term=18)
    )
    assert sum(levered["taxes"]) < sum(unlevered["taxes"])


# ----- Finding 5: solve-ppa returned a midpoint dressed up as a solution -----

def test_solver_flags_an_unreachable_target(single_owner_solve):
    """A 5000% IRR is out of reach at any price up to the $2/kWh bound. The old
    code returned the midpoint of the range with no indication it had failed."""
    result = solve_ppa_price_for_target_irr(single_owner_solve, target_irr=50.0)
    assert result["converged"] is False
    assert "not attainable" in result["solve_message"]
    assert result["achieved_irr"] != pytest.approx(50.0, abs=1e-3)


def test_solver_reports_convergence_on_a_reachable_target(single_owner_solve):
    result = solve_ppa_price_for_target_irr(single_owner_solve, target_irr=0.10)
    assert result["converged"] is True
    assert result["achieved_irr"] == pytest.approx(0.10, abs=1e-5)


def test_unreachable_target_is_visible_through_the_api(client, single_owner_solve):
    body = single_owner_solve.model_dump()
    body["target_irr"] = 50.0
    payload = client.post("/ppa/single-owner/solve-ppa", json=body).json()
    assert payload["converged"] is False
    assert payload["achieved_irr"] < 50.0


# ----- Finding 6: flips granted unlimited tax benefits -----

def test_capital_account_suspends_losses_beyond_its_balance():
    account = CapitalAccount(contribution=100.0)
    assert account.allocate(-40.0) == pytest.approx(-40.0)
    assert account.allocate(-90.0) == pytest.approx(-60.0)  # only 60 of basis left
    assert account.suspended_loss == pytest.approx(30.0)


def test_capital_account_releases_suspended_losses_against_later_income():
    account = CapitalAccount(contribution=10.0)
    account.allocate(-50.0)
    assert account.suspended_loss == pytest.approx(40.0)
    # Income first absorbs the suspended loss, so nothing is recognised yet.
    assert account.allocate(30.0) == pytest.approx(0.0)
    assert account.suspended_loss == pytest.approx(10.0)


def test_deficit_restoration_widens_loss_capacity():
    account = CapitalAccount(contribution=10.0, deficit_restoration=25.0)
    assert account.allocate(-50.0) == pytest.approx(-35.0)


def _binding_flip(cls, **overrides):
    """A structure whose year-1 loss exceeds tax equity's capital account.

    100% bonus depreciation on a $1M plant throws off roughly $850k of deduction
    against a $400k tax equity account, so the cap has to bite.
    """
    base = dict(
        capex=1_000_000.0,
        energy_year1_kwh=2_000_000.0,
        ppa_price_y1=0.06,
        fixed_om=10_000.0,
        tax_equity_investment=400_000.0,
        itc_fraction=0.30,
        bonus_depreciation_fraction=1.0,
    )
    base.update(overrides)
    return cls(**base)


@pytest.mark.parametrize(
    "compute,cls,extra",
    [
        (compute_ppa_leveraged_flip, LeveragedFlipRequest, {"debt_fraction": 0.0, "debt_term": 0}),
        (compute_ppa_all_equity_flip, AllEquityFlipRequest, {}),
    ],
    ids=["leveraged", "all_equity"],
)
def test_flip_tax_benefits_are_capped_by_the_capital_account(compute, cls, extra):
    """Tax equity may only deduct losses down to a zero capital account.

    Uncapped, both partners absorbed unlimited losses and the model reported an
    IRR no investor could realise. A deficit restoration obligation buys real
    extra capacity, so it must raise the TE return -- and the gap between the two
    is the suspended loss the old code was handing out for free.
    """
    req = _binding_flip(cls, **extra)
    capped = compute(req)
    with_dro = compute(req.model_copy(update={"deficit_restoration_te": 800_000.0}))
    assert with_dro["irr_tax_equity"] > capped["irr_tax_equity"]
    assert with_dro["cash_flows_tax_equity"][1] > capped["cash_flows_tax_equity"][1]


@pytest.mark.parametrize(
    "compute,cls,extra",
    [
        (compute_ppa_leveraged_flip, LeveragedFlipRequest, {"debt_fraction": 0.0, "debt_term": 0}),
        (compute_ppa_all_equity_flip, AllEquityFlipRequest, {}),
    ],
    ids=["leveraged", "all_equity"],
)
def test_suspended_losses_are_deferred_not_destroyed(compute, cls, extra):
    """Capping year 1 must push the benefit into later years, not delete it."""
    req = _binding_flip(cls, **extra)
    capped = compute(req)
    with_dro = compute(req.model_copy(update={"deficit_restoration_te": 800_000.0}))
    # The DRO case takes its benefit up front, so its later years are worse off.
    assert sum(capped["cash_flows_tax_equity"][2:]) > sum(with_dro["cash_flows_tax_equity"][2:])


# ----- Finding 7: target_dscr did not constrain anything -----

def test_size_debt_from_dscr_matches_a_hand_computed_pv():
    cfads = [0.0] + [130.0] * 3
    # affordable service = 100/yr; PV at 10% over 3 years
    expected = sum(100.0 / (1.1 ** y) for y in range(1, 4))
    assert size_debt_from_dscr(cfads, 0.10, 3, 3, 1.3) == pytest.approx(expected)


def test_sizing_plus_sculpting_holds_the_target_dscr():
    """The combination is what makes target_dscr binding; sculpting alone only
    flattens DSCR at whatever level debt_fraction happened to imply."""
    result = compute_ppa_single_owner(
        _single_owner(
            debt_rate=0.05,
            debt_term=18,
            ppa_escalation=0.02,
            om_escalation=0.02,
            size_debt_to_dscr=True,
            debt_sculpt=True,
            target_dscr=1.35,
        )
    )
    covered = [d for d in result["dscr"][1:19]]
    assert min(covered) == pytest.approx(1.35, rel=1e-6)
    assert max(covered) == pytest.approx(1.35, rel=1e-6)


def test_dscr_is_none_where_there_is_no_debt_service():
    result = compute_ppa_single_owner(_single_owner(debt_fraction=0.0))
    assert all(d is None for d in result["dscr"])


# ----- Finding 8: sale-leaseback ignored residual value and lessee taxes -----

def _sale_leaseback(**overrides):
    base = dict(
        capex=1_000_000.0,
        sale_price=1_100_000.0,
        energy_year1_kwh=2_000_000.0,
        ppa_price_y1=0.06,
        fixed_om=10_000.0,
        lease_payment_y1=90_000.0,
        lease_term=15,
        itc_fraction=0.30,
    )
    base.update(overrides)
    return SaleLeasebackRequest(**base)


def test_residual_value_lifts_the_lessor_return():
    """The lessor's cash flow used to fall to exactly zero once the lease and the
    MACRS schedule ran out, as if the asset were worthless."""
    without = compute_sale_leaseback(_sale_leaseback())
    with_residual = compute_sale_leaseback(_sale_leaseback(residual_value=200_000.0))
    assert with_residual["irr_lessor"] > without["irr_lessor"]
    assert with_residual["cash_flows_lessor"][15] > without["cash_flows_lessor"][15]


def test_residual_is_taxed_as_gain_against_a_depreciated_basis():
    result = compute_sale_leaseback(_sale_leaseback(residual_value=200_000.0))
    baseline = compute_sale_leaseback(_sale_leaseback())
    uplift = result["cash_flows_lessor"][15] - baseline["cash_flows_lessor"][15]
    assert uplift == pytest.approx(200_000.0 * (1 - 0.21))


def test_lessee_gain_on_sale_is_taxed():
    """Selling at 1.1M a plant that cost 1.0M is a 100k taxable gain."""
    taxed = compute_sale_leaseback(_sale_leaseback())
    untaxed = compute_sale_leaseback(_sale_leaseback(tax_lessee=False))
    assert taxed["cash_flows_lessee"][0] == pytest.approx(
        untaxed["cash_flows_lessee"][0] - 100_000.0 * 0.21
    )


def test_lessee_deducts_its_lease_payments():
    taxed = compute_sale_leaseback(_sale_leaseback())
    no_lease = compute_sale_leaseback(_sale_leaseback(lease_payment_y1=0.0))
    # A larger lease payment must cost the lessee less than the payment itself,
    # because it shelters income.
    delta = no_lease["cash_flows_lessee"][1] - taxed["cash_flows_lessee"][1]
    assert 0 < delta < 90_000.0


# ----- Finding 9: merchant PTC was dead code -----

def test_merchant_ptc_reduces_tax_and_lifts_return():
    base = dict(
        capex=1_000_000.0,
        energy_year1_kwh=2_000_000.0,
        price_y1=0.06,
        fixed_om=10_000.0,
        tax_rate=0.21,
    )
    without = compute_merchant(MerchantRequest(**base))
    with_ptc = compute_merchant(MerchantRequest(**base, ptc_per_kwh=0.0275, ptc_years=10))
    assert sum(with_ptc["taxes"]) < sum(without["taxes"])
    assert with_ptc["irr"] > without["irr"]


# ----- Finding 10: bonus depreciation existed in only two models -----

@pytest.mark.parametrize(
    "fixture_name,compute,irr_key",
    [
        ("single_owner", compute_ppa_single_owner, "irr"),
        ("merchant", compute_merchant, "irr"),
        ("community_solar", compute_community_solar, "irr"),
        ("all_equity_flip", compute_ppa_all_equity_flip, "irr_sponsor"),
        ("leveraged_flip", compute_ppa_leveraged_flip, "irr_sponsor"),
    ],
)
def test_bonus_depreciation_is_honoured_by_every_model(fixture_name, compute, irr_key, request):
    """Four of six models silently ignored the field, or never offered it."""
    req = request.getfixturevalue(fixture_name)
    without = compute(req)
    with_bonus = compute(req.model_copy(update={"bonus_depreciation_fraction": 1.0}))
    assert with_bonus[irr_key] != pytest.approx(without[irr_key])


def test_bonus_depreciation_does_not_change_total_depreciation(single_owner):
    """It moves deductions forward; it does not create them."""
    without = compute_ppa_single_owner(single_owner)
    with_bonus = compute_ppa_single_owner(
        single_owner.model_copy(update={"bonus_depreciation_fraction": 0.6})
    )
    assert sum(with_bonus["depreciation"]) == pytest.approx(sum(without["depreciation"]))
    assert with_bonus["depreciation"][1] > without["depreciation"][1]


# ----- Finding 11: ITC and PTC could be claimed together -----

def test_itc_and_ptc_together_are_rejected(client, single_owner):
    body = single_owner.model_dump()
    body.update({"itc_fraction": 0.3, "ptc_per_kwh": 0.0275, "ptc_years": 10})
    assert client.post("/ppa/single-owner/compute", json=body).status_code == 422


def test_either_incentive_alone_is_accepted(client, single_owner):
    for update in ({"itc_fraction": 0.3, "ptc_per_kwh": 0.0}, {"itc_fraction": 0.0, "ptc_per_kwh": 0.0275, "ptc_years": 10}):
        body = single_owner.model_dump()
        body.update(update)
        assert client.post("/ppa/single-owner/compute", json=body).status_code == 200


# ----- Shared tax book -----

def test_tax_account_never_returns_a_negative_tax():
    account = TaxAccount(_single_owner())
    assert account.annual_tax(-500_000.0) == 0.0


def test_tax_account_carries_the_loss_forward():
    account = TaxAccount(_single_owner())
    account.annual_tax(-100_000.0)
    # 80% of the next year's income can be sheltered by the carried loss.
    sheltered = account.annual_tax(100_000.0)
    assert sheltered == pytest.approx(100_000.0 * 0.2 * 0.21)


def test_hourly_mode_matches_the_equivalent_flat_shape_exactly(single_owner):
    """The hourly accumulator was rewritten to hoist two shape-invariant sums out
    of the year loop; the result must be bit-for-bit the same model."""
    from tests.conftest import HOURLY_ENERGY, HOURLY_PRICES

    flat = single_owner.model_copy(update={"ppa_escalation": 0.0})
    hourly = compute_ppa_single_owner(
        flat.model_copy(
            update={
                "revenue_mode": "hourly",
                "hourly_prices_y1": HOURLY_PRICES,
                "hourly_energy_kwh_y1": HOURLY_ENERGY,
            }
        )
    )
    simple = compute_ppa_single_owner(flat)
    assert hourly["irr"] == pytest.approx(simple["irr"], rel=1e-9)


# ----- Revenue streams added for SAM parity -----

def test_curtailment_removes_energy_and_revenue():
    """Curtailed output is not delivered, so it earns nothing and carries no PTC."""
    full = compute_ppa_single_owner(_single_owner())
    curtailed = compute_ppa_single_owner(_single_owner(curtailment_fraction=0.10))
    assert curtailed["energy_kwh"][1] == pytest.approx(full["energy_kwh"][1] * 0.9)
    assert curtailed["npv"] < full["npv"]


def test_curtailment_compensation_restores_the_revenue_but_not_the_energy():
    """A take-or-pay term pays for curtailed output; the kWh are still gone."""
    full = compute_ppa_single_owner(_single_owner())
    compensated = compute_ppa_single_owner(
        _single_owner(curtailment_fraction=0.10, curtailment_compensation_fraction=1.0)
    )
    assert compensated["npv"] == pytest.approx(full["npv"])
    assert compensated["energy_kwh"][1] == pytest.approx(full["energy_kwh"][1] * 0.9)
    # LCOE rises: the same cost is spread over fewer delivered kWh.
    assert compensated["lcoe"] > full["lcoe"]


def test_capacity_payments_do_not_degrade():
    """They pay for availability, not output, so degradation must not touch them."""
    result = compute_ppa_single_owner(
        _single_owner(capacity_kw=1000.0, capacity_payment_per_kw_year=50.0)
    )
    assert result["capacity_revenue"][1] == pytest.approx(50_000.0)
    assert result["capacity_revenue"][10] == pytest.approx(50_000.0)


def test_capacity_payments_stop_after_their_term():
    result = compute_ppa_single_owner(
        _single_owner(
            capacity_kw=1000.0, capacity_payment_per_kw_year=50.0, capacity_payment_years=10
        )
    )
    assert result["capacity_revenue"][10] > 0
    assert result["capacity_revenue"][11] == 0.0


def test_merchant_stacks_four_ancillary_markets():
    base = dict(capex=1_000_000.0, energy_year1_kwh=2_000_000.0, price_y1=0.05, fixed_om=10_000.0)
    result = compute_merchant(
        MerchantRequest(
            **base,
            ancillary_prices_y1=[20.0, 15.0, 10.0, 5.0],
            ancillary_quantities_kw=[500.0] * 4,
        )
    )
    assert result["ancillary_revenue"][1] == pytest.approx(500.0 * (20 + 15 + 10 + 5))


def test_community_solar_fixed_subscriber_payments():
    base = dict(capex=1_000_000.0, energy_year1_kwh=2_000_000.0, subscriber_price_y1=0.06)
    without = compute_community_solar(CommunitySolarRequest(**base))
    with_fees = compute_community_solar(
        CommunitySolarRequest(
            **base,
            subscriber_count=200,
            upfront_payment_per_subscriber=500.0,
            annual_fixed_payment_per_subscriber=60.0,
        )
    )
    assert with_fees["cash_flows_equity"][0] == pytest.approx(
        without["cash_flows_equity"][0] + 100_000.0
    )
    assert with_fees["npv"] > without["npv"]


# ----- LCOE extended to every model -----

def test_single_owner_and_merchant_agree_on_lcoe():
    """Identical project economics, identical unlevered cost of energy.

    The two models compute LCOE independently; agreement to the last digit is
    what makes either number trustworthy.
    """
    shared = dict(capex=1_000_000.0, energy_year1_kwh=2_000_000.0, fixed_om=10_000.0)
    single = compute_ppa_single_owner(PPASingleOwnerRequest(**shared, ppa_price_y1=0.06))
    merchant = compute_merchant(MerchantRequest(**shared, price_y1=0.06))
    assert merchant["lcoe"] == pytest.approx(single["lcoe"], rel=1e-12)


@pytest.mark.parametrize("price", [0.02, 0.04, 0.08, 0.20])
def test_lcoe_does_not_depend_on_the_price_charged(price):
    """LCOE is a cost, not a margin.

    Income tax used to sit in the numerator. Tax is a function of revenue, so the
    "cost" of energy rose 65% as the price rose from 2c to 20c -- a cost benchmark
    that moves with the price is not a benchmark. Tax is now excluded; the ITC
    stays, because it subsidises capital rather than revenue.
    """
    shared = dict(capex=1_000_000.0, energy_year1_kwh=2_000_000.0, fixed_om=10_000.0)
    baseline = compute_ppa_single_owner(PPASingleOwnerRequest(**shared, ppa_price_y1=0.06))
    varied = compute_ppa_single_owner(PPASingleOwnerRequest(**shared, ppa_price_y1=price))
    assert varied["lcoe"] == pytest.approx(baseline["lcoe"], rel=1e-12)


@pytest.mark.parametrize(
    "route,body,key",
    [
        ("/ppa/single-owner/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, ppa_price_y1=0.06, fixed_om=1e4), "lcoe"),
        ("/ppa/merchant/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, price_y1=0.06, fixed_om=1e4), "lcoe"),
        ("/ppa/community-solar/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, subscriber_price_y1=0.06), "lcoe"),
        ("/ppa/leveraged-flip/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, ppa_price_y1=0.06, fixed_om=1e4,
              tax_equity_investment=4e5), "lcoe"),
        ("/ppa/all-equity-flip/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, ppa_price_y1=0.06, fixed_om=1e4,
              tax_equity_investment=4e5), "lcoe"),
        ("/ppa/sale-leaseback/compute",
         dict(capex=1e6, energy_year1_kwh=2e6, ppa_price_y1=0.06, fixed_om=1e4,
              sale_price=1.1e6, lease_payment_y1=9e4), "lcoe_lessee"),
        ("/btm/residential/compute",
         dict(capex=20_000.0, energy_year1_kwh=12_000.0, retail_rate_y1=0.16), "lcoe"),
        ("/btm/commercial/compute",
         dict(capex=5e5, energy_year1_kwh=4e5, retail_rate_y1=0.12), "lcoe"),
        ("/btm/third-party/compute",
         dict(capex=5e5, energy_year1_kwh=4e5, retail_rate_y1=0.12, ppa_price_y1=0.09), "host_lcoe"),
    ],
)
def test_every_model_reports_a_cost_of_energy(client, route, body, key):
    """LCOE was single-owner only; it is the number that makes models comparable."""
    payload = client.post(route, json=body).json()
    assert payload[key] > 0
    assert payload[key] < 10.0, "an implausible $/kWh usually means a divide-by-generation bug"
