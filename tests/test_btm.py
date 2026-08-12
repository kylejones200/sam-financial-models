"""Behind-the-meter models.

BTM economics differ from front-of-meter in three ways that are easy to get
wrong and expensive to get wrong quietly: what the energy is worth, whether the
benefit is taxed, and whether a tax credit can actually be used. Each has a test
here.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.btm import CommercialRequest, ResidentialRequest, ThirdPartyRequest
from app.services.btm_commercial import compute_btm_commercial
from app.services.btm_common import NonRefundableCredit
from app.services.btm_residential import compute_btm_residential
from app.services.btm_third_party import compute_btm_third_party

RESIDENTIAL = dict(
    capex=20_000.0,
    energy_year1_kwh=12_000.0,
    retail_rate_y1=0.16,
    retail_rate_escalation=0.025,
    self_consumption_fraction=0.65,
    export_rate_y1=0.05,
    fixed_om=200.0,
    om_escalation=0.02,
)

COMMERCIAL = dict(
    capex=500_000.0,
    energy_year1_kwh=400_000.0,
    retail_rate_y1=0.12,
    retail_rate_escalation=0.025,
    self_consumption_fraction=0.8,
    export_rate_y1=0.04,
    fixed_om=4_000.0,
    om_escalation=0.02,
)


@pytest.fixture
def client():
    return TestClient(app)


# ----- Bill savings: what a kWh is actually worth -----

def test_self_consumed_energy_earns_the_retail_rate():
    req = ResidentialRequest(**{**RESIDENTIAL, "self_consumption_fraction": 1.0, "degradation": 0.0})
    result = compute_btm_residential(req)
    assert result["bill_savings"][1] == pytest.approx(12_000 * 0.16)
    assert result["exported_kwh"][1] == 0.0


def test_exported_energy_earns_only_the_export_rate():
    req = ResidentialRequest(**{**RESIDENTIAL, "self_consumption_fraction": 0.0, "degradation": 0.0})
    result = compute_btm_residential(req)
    assert result["bill_savings"][1] == pytest.approx(12_000 * 0.05)
    assert result["self_consumed_kwh"][1] == 0.0


def test_the_export_tariff_dominates_the_result():
    """Net metering versus net billing is the largest single lever in a BTM case."""
    full_net_metering = compute_btm_commercial(
        CommercialRequest(**{**COMMERCIAL, "export_rate_y1": 0.12})
    )
    no_export_credit = compute_btm_commercial(
        CommercialRequest(**{**COMMERCIAL, "export_rate_y1": 0.0})
    )
    assert full_net_metering["npv"] > no_export_credit["npv"]


def test_site_load_caps_self_consumption():
    """A system cannot displace more electricity than the host uses."""
    req = ResidentialRequest(
        **{**RESIDENTIAL, "self_consumption_fraction": 1.0, "annual_load_kwh_y1": 5_000.0,
           "degradation": 0.0}
    )
    result = compute_btm_residential(req)
    assert result["self_consumed_kwh"][1] == pytest.approx(5_000.0)
    assert result["exported_kwh"][1] == pytest.approx(7_000.0)


def test_generation_still_degrades():
    result = compute_btm_residential(ResidentialRequest(**RESIDENTIAL))
    energy = result["energy_kwh"]
    assert all(energy[y] < energy[y - 1] for y in range(2, 26))


# ----- Residential: no depreciation, untaxed savings, non-refundable credit -----

def test_residential_reports_no_depreciation():
    """A private residence holds no depreciable business property."""
    result = compute_btm_residential(ResidentialRequest(**RESIDENTIAL))
    assert "depreciation" not in result


def test_residential_savings_are_not_taxed():
    """Not buying electricity is not earning income."""
    req = ResidentialRequest(**{**RESIDENTIAL, "fixed_om": 0.0, "degradation": 0.0,
                                "itc_fraction": 0.0, "om_escalation": 0.0})
    result = compute_btm_residential(req)
    assert result["cash_flows"][1] == pytest.approx(result["bill_savings"][1])


def test_residential_itc_is_limited_by_tax_capacity():
    """IRC 25D is non-refundable: it offsets tax owed and no more.

    Booking it as cash at close overstates the return for any household whose
    liability is smaller than the credit.
    """
    unlimited = compute_btm_residential(
        ResidentialRequest(**RESIDENTIAL, itc_fraction=0.30, annual_tax_capacity=1e9)
    )
    constrained = compute_btm_residential(
        ResidentialRequest(**RESIDENTIAL, itc_fraction=0.30, annual_tax_capacity=500.0)
    )
    assert unlimited["itc_realised"][1] == pytest.approx(6_000.0)
    assert constrained["itc_realised"][1] == pytest.approx(500.0)
    assert constrained["itc_unused"] > 0
    assert constrained["irr"] < unlimited["irr"]


def test_residential_credit_carryforward_spreads_the_claim():
    result = compute_btm_residential(
        ResidentialRequest(**RESIDENTIAL, itc_fraction=0.30, annual_tax_capacity=2_000.0)
    )
    claimed = [c for c in result["itc_realised"] if c > 0]
    assert len(claimed) == 3
    assert sum(claimed) == pytest.approx(6_000.0)


def test_non_refundable_credit_stops_at_zero():
    credit = NonRefundableCredit(1_000.0, annual_tax_capacity=400.0)
    assert credit.claim() == pytest.approx(400.0)
    assert credit.claim() == pytest.approx(400.0)
    assert credit.claim() == pytest.approx(200.0)
    assert credit.claim() == 0.0


def test_residential_loan_reduces_the_upfront_cheque():
    cash = compute_btm_residential(ResidentialRequest(**RESIDENTIAL))
    financed = compute_btm_residential(
        ResidentialRequest(**RESIDENTIAL, loan_fraction=0.8, loan_rate=0.06, loan_term=15)
    )
    assert financed["cash_flows"][0] > cash["cash_flows"][0]
    assert financed["loan_payment"][1] > 0


def test_rebate_lands_at_close():
    without = compute_btm_residential(ResidentialRequest(**RESIDENTIAL))
    with_rebate = compute_btm_residential(ResidentialRequest(**RESIDENTIAL, upfront_rebate=2_000.0))
    assert with_rebate["cash_flows"][0] == pytest.approx(without["cash_flows"][0] + 2_000.0)


def test_replacement_cost_lands_in_its_year_only():
    result = compute_btm_residential(
        ResidentialRequest(**RESIDENTIAL, replacement_cost=3_000.0, replacement_year=12)
    )
    baseline = compute_btm_residential(ResidentialRequest(**RESIDENTIAL))
    assert result["operating_cost"][12] == pytest.approx(baseline["operating_cost"][12] + 3_000.0)
    assert result["operating_cost"][11] == pytest.approx(baseline["operating_cost"][11])


# ----- Commercial: taxable savings and depreciation -----

def test_commercial_savings_are_taxable():
    """Electricity is a deductible expense, so not paying for it raises taxable income.

    This is the largest available error in a BTM model: treating a commercial
    host's savings as tax-free overstates the benefit by the tax rate.
    """
    result = compute_btm_commercial(CommercialRequest(**COMMERCIAL))
    # Once depreciation runs out the host pays tax on the savings.
    assert result["taxes"][10] > 0
    assert all(t >= 0 for t in result["taxes"])


def test_commercial_depreciation_recovers_the_reduced_basis():
    req = CommercialRequest(**COMMERCIAL, itc_fraction=0.30, itc_basis_reduction_fraction=0.5)
    result = compute_btm_commercial(req)
    expected_basis = 500_000.0 - 0.5 * (500_000.0 * 0.30)
    assert sum(result["depreciation"]) == pytest.approx(expected_basis)


def test_commercial_bonus_depreciation_is_honoured():
    without = compute_btm_commercial(CommercialRequest(**COMMERCIAL))
    with_bonus = compute_btm_commercial(
        CommercialRequest(**COMMERCIAL, bonus_depreciation_fraction=1.0)
    )
    assert with_bonus["depreciation"][1] > without["depreciation"][1]
    assert sum(with_bonus["depreciation"]) == pytest.approx(sum(without["depreciation"]))


def test_commercial_lcoe_beats_the_retail_rate_when_npv_is_positive():
    """The two tests of a BTM investment must agree with each other."""
    result = compute_btm_commercial(CommercialRequest(**COMMERCIAL))
    if result["npv"] > 0:
        assert result["lcoe"] < COMMERCIAL["retail_rate_y1"]


def test_commercial_dscr_reported_only_where_there_is_debt():
    unlevered = compute_btm_commercial(CommercialRequest(**COMMERCIAL))
    assert all(d is None for d in unlevered["dscr"])
    levered = compute_btm_commercial(
        CommercialRequest(**COMMERCIAL, debt_fraction=0.4, debt_rate=0.06, debt_term=15)
    )
    assert any(d is not None for d in levered["dscr"])


# ----- Third-party ownership -----

THIRD_PARTY = dict(
    **COMMERCIAL,
    host_payment_mode="ppa",
    ppa_price_y1=0.09,
    ppa_escalation=0.02,
    contract_term=20,
)


def test_tpo_ppa_payments_track_generation():
    result = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY))
    assert result["host_payment"][1] == pytest.approx(result["energy_kwh"][1] * 0.09)


def test_tpo_lease_payments_do_not_track_generation():
    """Under a lease the host pays regardless of how much the system produces."""
    result = compute_btm_third_party(
        ThirdPartyRequest(**{**COMMERCIAL, "host_payment_mode": "lease",
                             "lease_payment_y1": 30_000.0, "lease_escalation": 0.0,
                             "contract_term": 20})
    )
    assert result["host_payment"][1] == pytest.approx(30_000.0)
    assert result["host_payment"][5] == pytest.approx(30_000.0)


def test_tpo_payments_stop_after_the_contract_term():
    result = compute_btm_third_party(ThirdPartyRequest(**{**THIRD_PARTY, "contract_term": 10}))
    assert result["host_payment"][10] > 0
    assert result["host_payment"][11] == 0.0


def test_tpo_host_keeps_the_savings_net_of_payments():
    result = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY))
    assert result["cash_flows_host"][1] == pytest.approx(
        result["bill_savings"][1] - result["host_payment"][1]
    )


def test_tpo_a_higher_price_moves_value_from_host_to_developer():
    cheap = compute_btm_third_party(ThirdPartyRequest(**{**THIRD_PARTY, "ppa_price_y1": 0.07}))
    dear = compute_btm_third_party(ThirdPartyRequest(**{**THIRD_PARTY, "ppa_price_y1": 0.11}))
    assert dear["npv_developer"] > cheap["npv_developer"]
    assert dear["npv_host"] < cheap["npv_host"]


def test_tpo_taxable_host_keeps_less():
    untaxed = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY, host_is_taxable=False))
    taxed = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY, host_is_taxable=True))
    assert taxed["npv_host"] < untaxed["npv_host"]


def test_tpo_developer_holds_the_tax_benefits():
    """The whole point of the structure: the developer depreciates, not the host."""
    result = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY))
    assert sum(result["depreciation"]) > 0
    assert result["host_lcoe"] > 0


def test_tpo_buyout_moves_cash_between_the_parties():
    result = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY, buyout_value=50_000.0))
    baseline = compute_btm_third_party(ThirdPartyRequest(**THIRD_PARTY))
    assert result["cash_flows_host"][20] < baseline["cash_flows_host"][20]
    assert result["cash_flows_developer"][20] > baseline["cash_flows_developer"][20]


# ----- Endpoints -----

@pytest.mark.parametrize(
    "route,body",
    [
        ("/btm/residential/compute", RESIDENTIAL),
        ("/btm/commercial/compute", COMMERCIAL),
        ("/btm/third-party/compute", THIRD_PARTY),
    ],
)
def test_btm_routes_return_200(client, route, body):
    assert client.post(route, json=body).status_code == 200


@pytest.mark.parametrize(
    "route", ["/btm/residential/compute", "/btm/commercial/compute", "/btm/third-party/compute"]
)
def test_btm_routes_require_a_retail_rate(client, route):
    """Bill savings are meaningless without the rate being displaced."""
    body = {k: v for k, v in COMMERCIAL.items() if k != "retail_rate_y1"}
    assert client.post(route, json=body).status_code == 422


def test_commercial_rejects_itc_and_ptc_together(client):
    body = {**COMMERCIAL, "itc_fraction": 0.3, "ptc_per_kwh": 0.0275, "ptc_years": 10}
    assert client.post("/btm/commercial/compute", json=body).status_code == 422
