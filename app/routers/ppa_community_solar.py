from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List

from app.services.ppa_community_solar import compute_community_solar

router = APIRouter()

class CommunitySolarRequest(BaseModel):
    analysis_years: int = Field(25, ge=1)
    discount_rate: float = Field(0.07, ge=-0.99)

    capex: float = Field(..., ge=0.0)
    fixed_om: float = Field(0.0, ge=0.0)
    var_om_per_kwh: float = Field(0.0, ge=0.0)
    om_escalation: float = Field(0.0)

    energy_year1_kwh: float = Field(..., ge=0.0)
    degradation: float = Field(0.005, ge=0.0, le=0.2)

    # Subscriber revenue modeling: weighted average price per kWh
    subscriber_price_y1: float = Field(..., ge=0.0)
    subscriber_price_escalation: float = Field(0.0)
    subscribed_fraction: float = Field(0.95, ge=0.0, le=1.0)

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    macrs_class_years: int = Field(5)
    itc_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True

    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)

class CommunitySolarResponse(BaseModel):
    npv: float
    irr: float | None
    cash_flows_equity: List[float]

@router.post("/community-solar/compute", response_model=CommunitySolarResponse)
def compute(req: CommunitySolarRequest):
    result = compute_community_solar(req)
    return CommunitySolarResponse(**result)
