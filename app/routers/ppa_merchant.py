from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List

from app.routers._validators import (
    describe,
    DebtValidatorMixin,
    IncentiveValidatorMixin,
    MacrsClass,
    RevenueMode,
    RevenueModeValidatorMixin,
)

from app.services.ppa_merchant import compute_merchant

router = APIRouter()

@describe
class MerchantRequest(
    RevenueModeValidatorMixin, IncentiveValidatorMixin, DebtValidatorMixin
):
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

    price_y1: float = Field(..., ge=0.0, description="Market price $/kWh in year 1")
    price_escalation: float = Field(0.0)

    # Revenue detail
    revenue_mode: RevenueMode = Field("simple", description="Revenue model: simple|tou|hourly")
    tou_prices_y1: List[float] | None = None
    tou_shares: List[float] | None = None # must sum to 1 if provided
    tou_escalation: float = 0.0
    hourly_prices_y1: List[float] | None = None # length 8760
    hourly_energy_kwh_y1: List[float] | None = None # length 8760
    hourly_escalation: float = 0.0


    # Curtailment and capacity revenue
    curtailment_fraction: float = Field(
    0.0, ge=0.0, le=1.0,
    description="Share of generation curtailed and therefore not delivered. Reduces "
    "energy revenue, variable O&M and PTC alike.",
    )
    curtailment_compensation_fraction: float = Field(
    0.0, ge=0.0, le=1.0,
    description="Share of curtailed energy the offtaker pays for anyway",
    )
    capacity_kw: float = Field(0.0, ge=0.0, description="Contracted capacity (kW)")
    capacity_payment_per_kw_year: float = Field(
    0.0, ge=0.0, description="Capacity payment ($/kW-year); paid for availability, not output"
    )
    capacity_payment_escalation: float = Field(0.0)
    capacity_payment_years: int = Field(
    0, ge=0, description="Years capacity payments are received; 0 means the full horizon"
    )

    # Ancillary service markets (SAM models up to four)
    ancillary_prices_y1: List[float] | None = Field(
    None, description="Year-1 price for each ancillary market ($/kW-year)"
    )
    ancillary_quantities_kw: List[float] | None = Field(
    None, description="Capacity committed to each ancillary market (kW)"
    )
    ancillary_escalations: List[float] | None = Field(
    None, description="Annual escalation for each ancillary market (fraction)"
    )

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    state_tax_rate: float = Field(0.0, ge=0.0, le=0.2)
    state_tax_deductible_from_federal: bool = Field(True)
    macrs_class_years: MacrsClass = Field(5)
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True
    credit_carryforward: bool = Field(True)
    nol_carryforward: bool = Field(True)
    nol_limit_fraction: float = Field(0.8, ge=0.0, le=1.0)

    ptc_per_kwh: float = Field(0.0, ge=0.0)
    ptc_years: int = Field(0, ge=0)

    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)
    debt_sculpt: bool = Field(False)
    size_debt_to_dscr: bool = Field(
    False,
    description="Size debt to the PV of CFADS/target_dscr instead of debt_fraction",
    )
    target_dscr: float = Field(1.3, ge=1.0)
    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)
    upfront_fee_rate: float = Field(0.0, ge=0.0, le=0.1)
    dsra_months: int = Field(0, ge=0)

@describe
class MerchantResponse(BaseModel):
    npv: float
    irr: float | None
    lcoe: float
    cash_flows_equity: List[float]
    taxes: List[float]
    debt_service: List[float]
    dscr: List[float | None]
    debt_amount: float
    energy_kwh: List[float]
    capacity_revenue: List[float]
    ancillary_revenue: List[float]
    payback_years: float | None
    discounted_payback_years: float | None

@router.post("/merchant/compute", response_model=MerchantResponse)
def compute(req: MerchantRequest):
    result = compute_merchant(req)
    return MerchantResponse(**result)
