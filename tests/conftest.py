"""Shared scenario fixtures.

Every model is exercised through its pydantic request model rather than a bare
namespace, so the tests also cover field defaults and validation.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.ppa_single_owner import PPASingleOwnerRequest, PPASingleOwnerSolveRequest
from app.routers.ppa_merchant import MerchantRequest
from app.routers.ppa_community_solar import CommunitySolarRequest
from app.routers.ppa_all_equity_flip import AllEquityFlipRequest
from app.routers.ppa_leveraged_flip import LeveragedFlipRequest
from app.routers.ppa_sale_leaseback import SaleLeasebackRequest

# A 1 MW-ish reference project used across every scenario test.
CAPEX = 1_000_000.0
ENERGY_Y1 = 2_000_000.0
PPA_Y1 = 0.06

# 8760 flat hourly shapes that integrate to ENERGY_Y1 at PPA_Y1.
HOURLY_ENERGY = [ENERGY_Y1 / 8760] * 8760
HOURLY_PRICES = [PPA_Y1] * 8760


def _base():
    return dict(
        analysis_years=25,
        discount_rate=0.07,
        capex=CAPEX,
        fixed_om=10_000.0,
        om_escalation=0.02,
        insurance_rate=0.005,
        energy_year1_kwh=ENERGY_Y1,
        degradation=0.005,
        ppa_escalation=0.02,
        tax_rate=0.21,
        macrs_class_years=5,
        itc_fraction=0.30,
    )


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def single_owner():
    return PPASingleOwnerRequest(
        **_base(),
        ppa_price_y1=PPA_Y1,
        debt_fraction=0.5,
        debt_rate=0.05,
        debt_term=18,
    )


@pytest.fixture
def single_owner_solve():
    return PPASingleOwnerSolveRequest(
        **_base(),
        target_irr=0.10,
        debt_fraction=0.5,
        debt_rate=0.05,
        debt_term=18,
    )


@pytest.fixture
def merchant():
    return MerchantRequest(
        **_base(),
        price_y1=PPA_Y1,
        price_escalation=0.02,
        debt_fraction=0.5,
        debt_rate=0.05,
        debt_term=18,
    )


@pytest.fixture
def community_solar():
    base = _base()
    base.pop("ppa_escalation")
    base.pop("insurance_rate")
    return CommunitySolarRequest(
        **base,
        subscriber_price_y1=PPA_Y1,
        subscriber_price_escalation=0.02,
        subscribed_fraction=0.9,
    )


@pytest.fixture
def all_equity_flip():
    return AllEquityFlipRequest(
        **_base(),
        ppa_price_y1=PPA_Y1,
        tax_equity_investment=400_000.0,
    )


@pytest.fixture
def leveraged_flip():
    return LeveragedFlipRequest(
        **_base(),
        ppa_price_y1=PPA_Y1,
        tax_equity_investment=400_000.0,
        debt_fraction=0.4,
        debt_rate=0.05,
        debt_term=18,
    )


@pytest.fixture
def sale_leaseback():
    return SaleLeasebackRequest(
        **_base(),
        ppa_price_y1=PPA_Y1,
        sale_price=1_100_000.0,
        lease_payment_y1=90_000.0,
        lease_escalation=0.02,
        lease_term=20,
    )
