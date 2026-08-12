from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List

from app.routers._validators import (
    describe,
    DebtValidatorMixin,
    IncentiveValidatorMixin,
    MacrsClass,
)

from app.services.ppa_community_solar import compute_community_solar

router = APIRouter()

@describe
class CommunitySolarRequest(IncentiveValidatorMixin, DebtValidatorMixin):
    analysis_years: int = Field(25, ge=1)
    discount_rate: float = Field(0.07, ge=-0.99)

    capex: float = Field(..., ge=0.0)
    sales_tax_rate: float = Field(0.0, ge=0.0, le=1.0)
    fixed_om: float = Field(0.0, ge=0.0)
    var_om_per_kwh: float = Field(0.0, ge=0.0)
    om_escalation: float = Field(0.0)
    property_tax_rate: float = Field(0.0, ge=0.0, le=0.1)
    insurance_rate: float = Field(0.0, ge=0.0, le=0.1)
    land_lease_y1: float = Field(0.0, ge=0.0)
    land_lease_escalation: float = Field(0.0)

    energy_year1_kwh: float = Field(..., ge=0.0)
    degradation: float = Field(0.005, ge=0.0, le=0.2)

    # Subscriber revenue modeling: weighted average price per kWh
    subscriber_price_y1: float = Field(..., ge=0.0)
    subscriber_price_escalation: float = Field(0.0)
    subscribed_fraction: float = Field(0.95, ge=0.0, le=1.0)
    unsubscribed_price_y1: float = Field(
    0.0, ge=0.0, description="$/kWh earned on unsubscribed output (e.g. wholesale)"
    )
    unsubscribed_price_escalation: float = Field(0.0)

    subscriber_count: int = Field(0, ge=0, description="Number of subscribers")
    upfront_payment_per_subscriber: float = Field(
    0.0, ge=0.0, description="One-off payment each subscriber makes at close ($)"
    )
    annual_fixed_payment_per_subscriber: float = Field(
    0.0, ge=0.0, description="Fixed annual charge per subscriber ($), on top of the per-kWh rate"
    )
    annual_fixed_payment_escalation: float = Field(0.0)

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    state_tax_rate: float = Field(0.0, ge=0.0, le=0.2)
    state_tax_deductible_from_federal: bool = Field(True)
    macrs_class_years: MacrsClass = Field(5)
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True
    nol_carryforward: bool = Field(True)
    nol_limit_fraction: float = Field(0.8, ge=0.0, le=1.0)

    # Construction IDC (optional)
    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)

    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)

@describe
class CommunitySolarResponse(BaseModel):
    npv: float
    irr: float | None
    lcoe: float
    cash_flows_equity: List[float]
    taxes: List[float]
    debt_service: List[float]
    dscr: List[float | None]
    debt_amount: float
    payback_years: float | None
    discounted_payback_years: float | None

@router.post("/community-solar/compute", response_model=CommunitySolarResponse)
def compute(req: CommunitySolarRequest):
    result = compute_community_solar(req)
    return CommunitySolarResponse(**result)
