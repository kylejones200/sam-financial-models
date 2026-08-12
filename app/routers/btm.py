from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

from app.routers._validators import (
    IncentiveValidatorMixin,
    MacrsClass,
    describe,
)
from app.services.btm_commercial import compute_btm_commercial
from app.services.btm_residential import compute_btm_residential
from app.services.btm_third_party import compute_btm_third_party

router = APIRouter()


class _BTMBase(BaseModel):
    """Inputs every behind-the-meter model shares."""

    analysis_years: int = Field(25, ge=1)
    discount_rate: float = Field(0.07, ge=-0.99)

    capex: float = Field(..., ge=0.0)
    sales_tax_rate: float = Field(0.0, ge=0.0, le=1.0)
    fixed_om: float = Field(0.0, ge=0.0)
    var_om_per_kwh: float = Field(0.0, ge=0.0)
    om_escalation: float = Field(0.0)
    replacement_cost: float = Field(
    0.0, ge=0.0, description="Inverter or battery replacement cost ($), incurred once"
    )
    replacement_year: int = Field(
    0, ge=0, description="Year the replacement cost falls; 0 disables it"
    )

    energy_year1_kwh: float = Field(..., ge=0.0)
    degradation: float = Field(0.005, ge=0.0, le=0.2)

    # Bill savings drivers
    retail_rate_y1: float = Field(
    ..., ge=0.0, description="Retail rate displaced by self-consumption in year 1 ($/kWh)"
    )
    retail_rate_escalation: float = Field(
    0.025, description="Annual escalation of the retail rate (fraction)"
    )
    self_consumption_fraction: float = Field(
    0.7, ge=0.0, le=1.0,
    description="Share of generation consumed on site; the remainder is exported",
    )
    export_rate_y1: float = Field(
    0.0, ge=0.0,
    description="Compensation for exported generation ($/kWh). Equal to the retail "
    "rate under full net metering, lower under net billing, 0 where export is uncompensated.",
    )
    export_rate_escalation: float = Field(0.0)
    annual_load_kwh_y1: float = Field(
    0.0, ge=0.0,
    description="Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap.",
    )
    load_escalation: float = Field(0.0)


@describe
class ResidentialRequest(_BTMBase):
    """Host-owned residential. No depreciation; bill savings are not taxable."""

    upfront_rebate: float = Field(0.0, ge=0.0, description="Upfront rebate received at close ($)")

    itc_fraction: float = Field(
    0.30, ge=0.0, le=1.0, description="Residential clean energy credit (IRC 25D) as a fraction of cost"
    )
    annual_tax_capacity: float = Field(
    1e9, ge=0.0,
    description="Federal tax the household owes each year. The residential ITC is "
    "non-refundable, so this caps how much of it can be realised annually. The "
    "default is effectively unlimited; set a real figure for a realistic result.",
    )
    itc_claim_years: int = Field(
    10, ge=1, description="Years over which the carried-forward credit may still be claimed"
    )
    credit_carryforward: bool = Field(True)

    loan_fraction: float = Field(0.0, ge=0.0, le=1.0, description="Share of cost financed by a consumer loan")
    loan_rate: float = Field(0.06, ge=0.0)
    loan_term: int = Field(0, ge=0)


@describe
class ResidentialResponse(BaseModel):
    npv: float
    irr: Optional[float]
    lcoe: float = Field(..., description="Cost per kWh generated; compare against the retail rate")
    payback_years: Optional[float]
    discounted_payback_years: Optional[float]
    cash_flows: List[float]
    energy_kwh: List[float]
    self_consumed_kwh: List[float]
    exported_kwh: List[float]
    bill_savings: List[float]
    operating_cost: List[float]
    loan_payment: List[float]
    itc_realised: List[float] = Field(
    ..., description="Credit actually claimed each year, limited by annual_tax_capacity"
    )
    itc_unused: float = Field(
    ..., description="Credit still unclaimed at the end of itc_claim_years ($)"
    )
    loan_amount: float


@describe
class CommercialRequest(_BTMBase, IncentiveValidatorMixin):
    """Host-owned commercial. Bill savings are taxable; depreciation applies."""

    property_tax_rate: float = Field(0.0, ge=0.0, le=0.1)
    insurance_rate: float = Field(0.0, ge=0.0, le=0.1)
    upfront_rebate: float = Field(0.0, ge=0.0)

    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    state_tax_rate: float = Field(0.0, ge=0.0, le=0.2)
    state_tax_deductible_from_federal: bool = Field(True)
    macrs_class_years: MacrsClass = Field(5)
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.30, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True
    ptc_per_kwh: float = Field(0.0, ge=0.0)
    ptc_years: int = Field(0, ge=0)
    nol_carryforward: bool = Field(True)
    nol_limit_fraction: float = Field(0.8, ge=0.0, le=1.0)
    credit_carryforward: bool = Field(True)

    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)
    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)
    size_debt_to_dscr: bool = Field(False)
    target_dscr: float = Field(1.3, ge=1.0)


@describe
class CommercialResponse(BaseModel):
    npv: float
    irr: Optional[float]
    lcoe: float
    payback_years: Optional[float]
    discounted_payback_years: Optional[float]
    cash_flows: List[float]
    energy_kwh: List[float]
    self_consumed_kwh: List[float]
    exported_kwh: List[float]
    bill_savings: List[float] = Field(
    ..., description="Avoided electricity cost ($); taxable, since it reduces a deductible expense"
    )
    operating_cost: List[float]
    depreciation: List[float]
    interest: List[float]
    taxes: List[float]
    debt_service: List[float]
    dscr: List[Optional[float]]
    debt_amount: float


@describe
class ThirdPartyRequest(_BTMBase, IncentiveValidatorMixin):
    """Developer owns and claims the tax benefits; the host pays a lease or PPA."""

    host_payment_mode: Literal["lease", "ppa"] = Field(
    "ppa", description="lease = fixed annual payment; ppa = per-kWh on actual generation"
    )
    lease_payment_y1: float = Field(0.0, ge=0.0)
    lease_escalation: float = Field(0.0)
    ppa_price_y1: float = Field(0.0, ge=0.0, description="Host price per kWh in year 1")
    ppa_escalation: float = Field(0.0)
    contract_term: int = Field(20, ge=1, description="Years the host pays the developer")
    buyout_value: float = Field(
    0.0, ge=0.0, description="Host buyout of the system at the end of the contract ($)"
    )
    host_is_taxable: bool = Field(
    False, description="True for a commercial host, whose net benefit is taxable income"
    )

    insurance_rate: float = Field(0.0, ge=0.0, le=0.1)
    tax_rate: float = Field(0.21, ge=0.0, le=1.0)
    state_tax_rate: float = Field(0.0, ge=0.0, le=0.2)
    state_tax_deductible_from_federal: bool = Field(True)
    macrs_class_years: MacrsClass = Field(5)
    bonus_depreciation_fraction: float = Field(0.0, ge=0.0, le=1.0)
    itc_fraction: float = Field(0.30, ge=0.0, le=1.0)
    itc_basis_reduction_fraction: float = Field(0.5, ge=0.0, le=1.0)
    itc_timing_year0: bool = True
    ptc_per_kwh: float = Field(0.0, ge=0.0)
    ptc_years: int = Field(0, ge=0)
    nol_carryforward: bool = Field(True)
    nol_limit_fraction: float = Field(0.8, ge=0.0, le=1.0)
    credit_carryforward: bool = Field(True)

    construction_months: int = Field(0, ge=0)
    construction_interest_rate: float = Field(0.0, ge=0.0)
    debt_fraction: float = Field(0.0, ge=0.0, le=1.0)
    debt_rate: float = Field(0.0, ge=0.0)
    debt_term: int = Field(0, ge=0)


@describe
class ThirdPartyResponse(BaseModel):
    npv_developer: float
    irr_developer: Optional[float]
    npv_host: float
    irr_host: Optional[float]
    host_lcoe: float = Field(
    ..., description="What the host effectively pays per kWh; compare against its retail rate"
    )
    payback_years_developer: Optional[float]
    payback_years_host: Optional[float]
    cash_flows_developer: List[float]
    cash_flows_host: List[float]
    energy_kwh: List[float]
    self_consumed_kwh: List[float]
    exported_kwh: List[float]
    bill_savings: List[float]
    host_payment: List[float]
    depreciation: List[float]
    interest: List[float]
    taxes_developer: List[float]
    debt_service: List[float]
    dscr: List[Optional[float]]
    debt_amount: float


@router.post("/residential/compute", response_model=ResidentialResponse)
def residential(req: ResidentialRequest):
    return ResidentialResponse(**compute_btm_residential(req))


@router.post("/commercial/compute", response_model=CommercialResponse)
def commercial(req: CommercialRequest):
    return CommercialResponse(**compute_btm_commercial(req))


@router.post("/third-party/compute", response_model=ThirdPartyResponse)
def third_party(req: ThirdPartyRequest):
    return ThirdPartyResponse(**compute_btm_third_party(req))
