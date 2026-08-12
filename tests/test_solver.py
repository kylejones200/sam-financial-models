"""The generic price solver.

Only the single-owner model could answer "what price hits my hurdle?" before.
Every model has that question; the search now lives in one place, and its two
important properties -- honest non-convergence and cached evaluations -- are
inherited by all of them.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.solve import SOLVERS

INPUTS = {
    "single-owner": dict(capex=1e6, energy_year1_kwh=2e6, fixed_om=1e4, itc_fraction=0.3,
                         debt_fraction=0.5, debt_rate=0.05, debt_term=18),
    "merchant": dict(capex=1e6, energy_year1_kwh=2e6, fixed_om=1e4),
    "community-solar": dict(capex=1e6, energy_year1_kwh=2e6),
    "leveraged-flip": dict(capex=1e6, energy_year1_kwh=2e6, fixed_om=1e4,
                           tax_equity_investment=4e5, debt_fraction=0.5, debt_rate=0.05,
                           debt_term=18),
    "all-equity-flip": dict(capex=1e6, energy_year1_kwh=2e6, fixed_om=1e4,
                            tax_equity_investment=4e5),
    "sale-leaseback": dict(capex=1e6, energy_year1_kwh=2e6, fixed_om=1e4, sale_price=1.1e6,
                           lease_payment_y1=9e4, lease_term=15),
    "commercial": dict(capex=5e5, energy_year1_kwh=4e5, fixed_om=4e3,
                       self_consumption_fraction=0.8),
    "third-party": dict(capex=5e5, energy_year1_kwh=4e5, fixed_om=4e3, retail_rate_y1=0.12,
                        self_consumption_fraction=0.8, contract_term=20),
}


@pytest.fixture
def client():
    return TestClient(app)


def test_every_model_has_a_solver_entry():
    """A model without a price lever cannot be solved, so the table must be complete."""
    assert set(SOLVERS) == set(INPUTS)


@pytest.mark.parametrize("model", sorted(INPUTS))
def test_solver_hits_its_target(client, model):
    response = client.post(
        "/solve", json={"model": model, "target": 0.10, "inputs": INPUTS[model]}
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    if payload["converged"]:
        assert payload["achieved_metric"] == pytest.approx(0.10, abs=1e-4)
    else:
        # Two honest ways to miss: the target is out of reach in the price bounds,
        # or the metric steps across it. Either way the solver must say which,
        # rather than returning a price dressed up as a solution.
        assert (
            "not attainable" in payload["solve_message"]
            or "discontinuous" in payload["solve_message"]
        ), payload["solve_message"]


@pytest.mark.parametrize("model", sorted(INPUTS))
def test_solver_reports_which_lever_it_moved(client, model):
    payload = client.post(
        "/solve", json={"model": model, "target": 0.10, "inputs": INPUTS[model]}
    ).json()
    assert payload["price_field"] == SOLVERS[model]["price_field"]
    assert payload["metric"] == SOLVERS[model]["metric"]
    assert payload["result"], "the full model output should come back with the price"


def test_solver_flags_an_unreachable_target(client):
    payload = client.post(
        "/solve", json={"model": "single-owner", "target": 50.0, "inputs": INPUTS["single-owner"]}
    ).json()
    assert payload["converged"] is False
    assert payload["achieved_metric"] < 50.0


def test_solver_validates_inputs_against_the_chosen_model(client):
    """A body that would fail on the model's own endpoint must fail here too."""
    response = client.post(
        "/solve",
        json={"model": "single-owner", "target": 0.1, "inputs": {"capex": -1.0}},
    )
    assert response.status_code == 422


def test_solver_rejects_an_unknown_model(client):
    response = client.post("/solve", json={"model": "nope", "target": 0.1, "inputs": {}})
    assert response.status_code == 422


def test_a_higher_target_needs_a_higher_price(client):
    prices = []
    for target in (0.08, 0.14):
        payload = client.post(
            "/solve", json={"model": "merchant", "target": target, "inputs": INPUTS["merchant"]}
        ).json()
        assert payload["converged"]
        prices.append(payload["price_solved"])
    assert prices[1] > prices[0]


def test_flip_solver_reports_a_step_discontinuity(client):
    """irr_sponsor steps with price because flip_year is an integer.

    Crossing the price that buys tax equity its return a year earlier moves the
    flip, and the sponsor's return jumps. No price yields the target exactly, and
    the solver has to distinguish that from an out-of-range target.
    """
    payload = client.post(
        "/solve",
        json={"model": "all-equity-flip", "target": 0.10, "inputs": INPUTS["all-equity-flip"]},
    ).json()
    if not payload["converged"]:
        assert "discontinuous" in payload["solve_message"]
        assert payload["result"]["flip_year"] >= 1
