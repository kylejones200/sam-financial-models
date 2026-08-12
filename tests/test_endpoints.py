"""API-level tests: every route must return 200 with a JSON-serializable body.

Both single-owner routes previously returned 500 -- the compute path because the
service returned None, and solve-ppa because its body sat after an unconditional
raise.
"""
import pytest

ROUTES = [
    "/ppa/single-owner/compute",
    "/ppa/single-owner/solve-ppa",
    "/ppa/merchant/compute",
    "/ppa/community-solar/compute",
    "/ppa/all-equity-flip/compute",
    "/ppa/leveraged-flip/compute",
    "/ppa/sale-leaseback/compute",
]

FIXTURE_FOR_ROUTE = {
    "/ppa/single-owner/compute": "single_owner",
    "/ppa/single-owner/solve-ppa": "single_owner_solve",
    "/ppa/merchant/compute": "merchant",
    "/ppa/community-solar/compute": "community_solar",
    "/ppa/all-equity-flip/compute": "all_equity_flip",
    "/ppa/leveraged-flip/compute": "leveraged_flip",
    "/ppa/sale-leaseback/compute": "sale_leaseback",
}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_root_lists_every_route(client):
    listed = " ".join(client.get("/").json()["endpoints"])
    for route in ROUTES:
        assert route.split(" ")[0] in listed


def test_openapi_schema_builds(client):
    schema = client.get("/openapi.json").json()
    for route in ROUTES:
        assert route in schema["paths"]


@pytest.mark.parametrize("route", ROUTES)
def test_route_returns_200(client, route, request):
    body = request.getfixturevalue(FIXTURE_FOR_ROUTE[route]).model_dump()
    resp = client.post(route, json=body)
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload
    # Response must be fully JSON-serializable -- nan from a non-converging IRR
    # used to raise inside the encoder and surface as a 500.
    assert "nan" not in resp.text.lower()


@pytest.mark.parametrize("route", ROUTES)
def test_route_rejects_missing_required_fields(client, route):
    assert client.post(route, json={}).status_code == 422


@pytest.mark.parametrize("route", ROUTES)
def test_route_rejects_negative_capex(client, route, request):
    body = request.getfixturevalue(FIXTURE_FOR_ROUTE[route]).model_dump()
    body["capex"] = -1.0
    assert client.post(route, json=body).status_code == 422


def test_solve_ppa_rejects_non_simple_revenue_modes(client, single_owner_solve):
    """A well-formed tou/hourly request is still refused -- the solver only bisects
    on ppa_price_y1, which those modes do not use."""
    from tests.conftest import HOURLY_PRICES, HOURLY_ENERGY

    extras = {
        "tou": {"tou_prices_y1": [0.05, 0.09], "tou_shares": [0.6, 0.4]},
        "hourly": {"hourly_prices_y1": HOURLY_PRICES, "hourly_energy_kwh_y1": HOURLY_ENERGY},
    }
    for mode, extra in extras.items():
        body = single_owner_solve.model_dump()
        body["revenue_mode"] = mode
        body.update(extra)
        resp = client.post("/ppa/single-owner/solve-ppa", json=body)
        assert resp.status_code == 400, mode
        assert "revenue_mode='simple'" in resp.json()["detail"]


def test_incomplete_revenue_mode_is_a_422(client, single_owner):
    """revenue_mode naming arrays it does not supply must never reach the model."""
    for mode in ["tou", "hourly"]:
        body = single_owner.model_dump()
        body["revenue_mode"] = mode
        resp = client.post("/ppa/single-owner/compute", json=body)
        assert resp.status_code == 422, mode


def test_unsupported_macrs_class_is_a_422(client, single_owner):
    body = single_owner.model_dump()
    body["macrs_class_years"] = 9
    assert client.post("/ppa/single-owner/compute", json=body).status_code == 422


def test_solve_ppa_returns_the_solved_price(client, single_owner_solve):
    body = single_owner_solve.model_dump()
    body["target_irr"] = 0.10
    payload = client.post("/ppa/single-owner/solve-ppa", json=body).json()
    assert payload["ppa_price_y1_solved"] > 0
    assert payload["irr"] == pytest.approx(0.10, abs=1e-4)


@pytest.mark.parametrize("mode", ["simple", "tou", "hourly"])
def test_single_owner_compute_accepts_every_revenue_mode(client, single_owner, mode):
    from tests.conftest import HOURLY_PRICES, HOURLY_ENERGY

    body = single_owner.model_dump()
    body["revenue_mode"] = mode
    if mode == "tou":
        body.update(tou_prices_y1=[0.05, 0.09], tou_shares=[0.6, 0.4])
    if mode == "hourly":
        body.update(hourly_prices_y1=HOURLY_PRICES, hourly_energy_kwh_y1=HOURLY_ENERGY)
    resp = client.post("/ppa/single-owner/compute", json=body)
    assert resp.status_code == 200, resp.text
    assert resp.json()["irr"] is not None


def test_cash_flow_series_lengths_match_horizon(client, single_owner):
    body = single_owner.model_dump()
    body["analysis_years"] = 12
    payload = client.post("/ppa/single-owner/compute", json=body).json()
    for key in ["cash_flows_equity", "cash_flows_project", "energy_kwh", "ppa_price",
                "depreciation", "interest", "taxes"]:
        assert len(payload[key]) == 13, key


def test_favicon_served(client):
    resp = client.get("/favicon.ico")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "image/svg+xml"
