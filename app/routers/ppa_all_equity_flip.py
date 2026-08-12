from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional

from app.routers._validators import (
    describe,
    IncentiveValidatorMixin,
    MacrsClass,
    RevenueMode,
    RevenueModeValidatorMixin,
)

from app.services.ppa_all_equity_flip import compute_ppa_all_equity_flip

router = APIRouter()

@describe
class AllEquityFlipRequest(RevenueModeValidatorMixin, IncentiveValidatorMixin):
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

    ppa_price_y1: float = Field(..., ge=0.0)
    ppa_escalation: float = Field(0.0)

    # Revenue detail
    revenue_mode: RevenueMode = Field("simple", description="Revenue model: simple|tou|hourly")
    tou_prices_y1: List[float] | None = None
    tou_shares: List[float] | None = None
    tou_escalation: float = 0.0
    hourly_prices_y1: List[float] | None = None # length 8760
    hourly_energy_kwh_y1: List[float] | None = None # length 8760
    hourly_escalation: float = 0.0

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    macrs_class_years: MacrsClass = Field(5)
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.3, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True
    itc_alloc_te_fraction: float = Field(0.99, ge=0.0, le=1.0)

    ptc_per_kwh: float = Field(0.0, ge=0.0)
    ptc_years: int = Field(0, ge=0)

    # Construction IDC (optional)
    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)

    tax_equity_investment: float = Field(..., ge=0.0)
    cash_share_preflip_te: float = Field(0.99, ge=0.0, le=1.0)
    taxable_share_preflip_te: float = Field(0.99, ge=0.0, le=1.0)
    cash_share_postflip_te: float = Field(0.05, ge=0.0, le=1.0)
    taxable_share_postflip_te: float = Field(0.05, ge=0.0, le=1.0)

    deficit_restoration_te: float = Field(
    0.0, ge=0.0,
    description="Tax equity deficit restoration obligation ($): how far its capital "
    "account may go negative before loss allocations are suspended",
    )
    deficit_restoration_sponsor: float = Field(0.0, ge=0.0)

    target_irr_te: float = Field(0.07, ge=-0.99)
    max_flip_year: int = Field(15, ge=1)

@describe
class AllEquityFlipResponse(BaseModel):
    flip_year: int
    lcoe: float
    irr_tax_equity: Optional[float]
    irr_sponsor: Optional[float]
    npv_tax_equity: float
    npv_sponsor: float
    cash_flows_tax_equity: List[float]
    cash_flows_sponsor: List[float]
    payback_years_tax_equity: Optional[float]
    payback_years_sponsor: Optional[float]

@router.post("/all-equity-flip/compute", response_model=AllEquityFlipResponse)
def compute(req: AllEquityFlipRequest):
    result = compute_ppa_all_equity_flip(req)
    return AllEquityFlipResponse(**result)
