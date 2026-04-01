from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional

from app.services.ppa_sale_leaseback import compute_sale_leaseback

router = APIRouter()

class SaleLeasebackRequest(BaseModel):
    analysis_years: int = Field(25, ge=1)
    discount_rate: float = Field(0.07, ge=-0.99)

    # Project build and sale
    capex: float = Field(..., ge=0.0)
    sales_tax_rate: float = Field(0.0, ge=0.0, le=1.0)
    sale_price: float = Field(..., ge=0.0, description="Asset sale price to lessor at COD")

    # Operations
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
    revenue_mode: str = Field("simple", description="Revenue model: simple|tou|hourly")
    tou_prices_y1: List[float] | None = None
    tou_shares: List[float] | None = None # must sum to 1 if provided
    tou_escalation: float = 0.0
    hourly_prices_y1: List[float] | None = None # length 8760
    hourly_energy_kwh_y1: List[float] | None = None # length 8760
    hourly_escalation: float = 0.0

    # Lease terms
    lease_payment_y1: float = Field(..., ge=0.0)
    lease_escalation: float = Field(0.0)
    lease_term: int = Field(15, ge=1)

    # Taxes & incentives (lessor receives tax benefits)
    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    macrs_class_years: int = Field(5)
    itc_fraction: float = Field(0.3, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True

    # Construction IDC (optional)
    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)

class SaleLeasebackResponse(BaseModel):
    irr_lessor: Optional[float]
    irr_lessee: Optional[float]
    npv_lessor: float
    npv_lessee: float
    cash_flows_lessor: List[float]
    cash_flows_lessee: List[float]

@router.post("/sale-leaseback/compute", response_model=SaleLeasebackResponse)
def compute(req: SaleLeasebackRequest):
    result = compute_sale_leaseback(req)
    return SaleLeasebackResponse(**result)
