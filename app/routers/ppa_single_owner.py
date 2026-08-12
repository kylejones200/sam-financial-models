from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from app.routers._validators import (
    describe,
    DebtValidatorMixin,
    IncentiveValidatorMixin,
    MacrsClass,
    RevenueMode,
    RevenueModeValidatorMixin,
)

from app.services.ppa_single_owner import compute_ppa_single_owner, solve_ppa_price_for_target_irr

router = APIRouter()

@describe
class PPASingleOwnerRequest(
    RevenueModeValidatorMixin, IncentiveValidatorMixin, DebtValidatorMixin
):
    analysis_years: int = Field(25, ge=1)
    discount_rate: float = Field(0.07, ge=-0.99)

    capex: float = Field(..., ge=0.0, description="Total installed cost ($)")
    sales_tax_rate: float = Field(0.0, ge=0.0, le=1.0, description="Sales/use tax as fraction of capex")
    fixed_om: float = Field(0.0, ge=0.0, description="Annual fixed O&M ($/year) in year 1")
    var_om_per_kwh: float = Field(0.0, ge=0.0, description="Variable O&M ($/kWh)")
    om_escalation: float = Field(0.0, description="Annual escalation for O&M (fraction)")
    property_tax_rate: float = Field(0.0, ge=0.0, le=0.1, description="Annual property tax as fraction of capex")
    insurance_rate: float = Field(0.0, ge=0.0, le=0.1, description="Annual insurance as fraction of capex")
    land_lease_y1: float = Field(0.0, ge=0.0, description="Land lease payment in year 1 ($)")
    land_lease_escalation: float = Field(0.0, description="Annual escalation for land lease (fraction)")

    energy_year1_kwh: float = Field(..., ge=0.0)
    degradation: float = Field(0.005, ge=0.0, le=0.2, description="Annual fractional degradation")

    ppa_price_y1: float = Field(..., ge=0.0, description="$ / kWh in year 1")
    ppa_escalation: float = Field(0.0, description="Annual fractional escalation of PPA price")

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

    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)
    debt_sculpt: bool = Field(False, description="Enable DSCR-based debt sculpting")
    size_debt_to_dscr: bool = Field(
    False,
    description="Size debt to the PV of CFADS/target_dscr instead of debt_fraction. "
    "Without this, target_dscr does not constrain the debt amount.",
    )
    target_dscr: float = Field(1.3, ge=1.0, description="Target DSCR for sizing and sculpting")

    # Construction financing
    construction_months: int = Field(0, ge=0, description="Construction duration in months for IDC calculation")
    construction_interest_rate: float = Field(0.0, ge=0.0, description="Annual interest rate for IDC")

    # Fees and reserves
    upfront_fee_rate: float = Field(0.0, ge=0.0, le=0.1, description="Upfront financing fee as % of debt")
    dsra_months: int = Field(0, ge=0, description="Debt service reserve account funding at COD in months of debt service")

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    state_tax_rate: float = Field(0.0, ge=0.0, le=0.2)
    state_tax_deductible_from_federal: bool = Field(True)

    macrs_class_years: MacrsClass = Field(5, description="MACRS class life in years")
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True

    ptc_per_kwh: float = Field(0.0, ge=0.0)
    ptc_years: int = Field(0, ge=0)
    credit_carryforward: bool = Field(True)
    nol_carryforward: bool = Field(True)
    nol_limit_fraction: float = Field(0.8, ge=0.0, le=1.0)

    # From NREL SAM template: production-based incentive and terminal salvage
    pbi_per_kwh: float = Field(0.0, ge=0.0, description="Production-based incentive ($/kWh), applied to energy in first pbi_years")
    pbi_years: int = Field(0, ge=0, description="Number of years to apply PBI (0 = none)")
    pbi_escalation: float = Field(0.0, description="Annual escalation for PBI (fraction)")
    salvage_value: float = Field(0.0, ge=0.0, description="Terminal salvage value ($) in final analysis year")

@describe
class PPASingleOwnerResponse(BaseModel):
    npv: float
    irr: Optional[float]
    lcoe: float = Field(
    ..., description="Unlevered after-tax LCOE ($/kWh); independent of capital structure"
    )
    cash_flows_equity: List[float]
    cash_flows_project: List[float] = Field(
    ..., description="Unlevered project cash flow: excludes debt service and the interest tax shield"
    )
    energy_kwh: List[float]
    ppa_price: List[float]
    depreciation: List[float]
    interest: List[float]
    taxes: List[float] = Field(..., description="Levered total tax (federal + state), never negative")
    debt_service: List[float]
    dscr: List[Optional[float]] = Field(
    ..., description="CFADS / debt service per year; null in years with no debt service"
    )
    debt_amount: float
    capacity_revenue: List[float]
    payback_years: Optional[float] = Field(
    ..., description="Years to recover the equity investment; null if never recovered"
    )
    discounted_payback_years: Optional[float]


@describe
class PPASingleOwnerSolveRequest(PPASingleOwnerRequest):
    """Same as single-owner compute but with target_irr instead of ppa_price_y1; PPA price is solved."""
    ppa_price_y1: Optional[float] = Field(0.05, ge=0.0, description="Initial guess or ignored")
    target_irr: float = Field(..., ge=-0.99, description="Target equity IRR (fraction) to solve for")
    ppa_price_y1_min: float = Field(1e-6, ge=0.0, description="Lower bound for PPA price search ($/kWh)")
    ppa_price_y1_max: float = Field(2.0, ge=0.0, description="Upper bound for PPA price search ($/kWh)")


@describe
class PPASingleOwnerSolveResponse(PPASingleOwnerResponse):
    ppa_price_y1_solved: float = Field(..., description="PPA price ($/kWh) the solver returned")
    converged: bool = Field(
    ...,
    description="False when target_irr is unreachable within the search bounds; "
    "ppa_price_y1_solved is then only the closest price sampled, not a solution",
    )
    achieved_irr: Optional[float] = Field(
    ..., description="Equity IRR actually produced by ppa_price_y1_solved"
    )
    solve_message: str


@router.post("/single-owner/compute", response_model=PPASingleOwnerResponse)
def compute(req: PPASingleOwnerRequest):
    result = compute_ppa_single_owner(req)
    return PPASingleOwnerResponse(**result)


@router.post("/single-owner/solve-ppa", response_model=PPASingleOwnerSolveResponse)
def solve_ppa(req: PPASingleOwnerSolveRequest):
    """Solution mode: given target_irr, solve for the PPA price (year 1 $/kWh) that achieves it. Uses revenue_mode='simple'."""
    if getattr(req, "revenue_mode", "simple") != "simple":
        raise HTTPException(
        400,
        detail="solve-ppa is only supported for revenue_mode='simple'. Use compute with explicit ppa_price_y1 for tou/hourly.",
        )
    result = solve_ppa_price_for_target_irr(
    req,
    target_irr=req.target_irr,
    ppa_min=req.ppa_price_y1_min,
    ppa_max=req.ppa_price_y1_max,
    )
    return PPASingleOwnerSolveResponse(**result)
