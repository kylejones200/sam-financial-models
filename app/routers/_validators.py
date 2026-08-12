"""Request validation shared by every model endpoint.

These checks used to be absent, so a request naming a revenue mode it supplied no
data for, or an unsupported MACRS class, produced a 200 response built on zero
revenue or zero depreciation. They are now 422s.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, model_validator

from app.services.common import resolve_revenue_mode
from app.services.finance_core import MACRS_CLASSES

RevenueMode = Literal["simple", "tou", "hourly"]
MacrsClass = Literal[3, 5, 7, 10, 15, 20]


class RevenueModeValidatorMixin(BaseModel):
    """Rejects a revenue_mode whose supporting arrays are missing or malformed."""

    @model_validator(mode="after")
    def _validate_revenue_mode(self):
        try:
            resolve_revenue_mode(self)
        except ValueError as exc:
            raise ValueError(str(exc)) from exc
        return self


class IncentiveValidatorMixin(BaseModel):
    """ITC and PTC are mutually exclusive for the same facility under US tax law."""

    @model_validator(mode="after")
    def _validate_incentives(self):
        itc = getattr(self, "itc_fraction", 0.0) or 0.0
        ptc = getattr(self, "ptc_per_kwh", 0.0) or 0.0
        ptc_years = getattr(self, "ptc_years", 0) or 0
        if itc > 0 and ptc > 0 and ptc_years > 0:
            raise ValueError(
                "itc_fraction and ptc_per_kwh cannot both be claimed for the same "
                "facility; set one of them to 0"
            )
        return self


class DebtValidatorMixin(BaseModel):
    """Debt sizing needs a term, whichever sizing basis is chosen."""

    @model_validator(mode="after")
    def _validate_debt(self):
        term = getattr(self, "debt_term", 0) or 0
        if getattr(self, "size_debt_to_dscr", False) and term <= 0:
            raise ValueError("size_debt_to_dscr requires debt_term > 0")
        if getattr(self, "debt_sculpt", False) and term <= 0:
            raise ValueError("debt_sculpt requires debt_term > 0")
        if (getattr(self, "debt_fraction", 0.0) or 0.0) > 0 and term <= 0 and not getattr(
            self, "size_debt_to_dscr", False
        ):
            raise ValueError("debt_fraction > 0 requires debt_term > 0")
        return self


# Every model re-declares the same economic inputs. Their meaning is defined once
# here so the OpenAPI schema, the /docs page and docs/api-reference.md all agree,
# and so a field cannot mean one thing in one model and something else in the next.
COMMON_FIELD_DESCRIPTIONS = {
    # Analysis
    "analysis_years": "Analysis horizon in years; cash flow arrays are indexed 0..analysis_years",
    "discount_rate": "Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction)",
    # Capital cost
    "capex": "Total installed cost in year-1 dollars ($)",
    "sales_tax_rate": "Sales/use tax as a fraction of capex; added to the assessed and depreciable basis",
    "construction_months": "Construction duration in months, used to accrue IDC on a linear draw",
    "construction_interest_rate": "Annual interest rate applied to the drawn construction balance",
    # Operating cost
    "fixed_om": "Annual fixed O&M in year-1 dollars ($/year)",
    "var_om_per_kwh": "Variable O&M ($/kWh of generation)",
    "om_escalation": "Annual escalation applied to fixed O&M, property tax and insurance (fraction)",
    "property_tax_rate": "Annual property tax as a fraction of capex plus sales tax",
    "insurance_rate": "Annual insurance as a fraction of capex plus sales tax",
    "land_lease_y1": "Land lease payment in year 1 ($)",
    "land_lease_escalation": "Annual escalation for the land lease (fraction)",
    # Generation and revenue
    "energy_year1_kwh": "Net generation delivered in year 1 (kWh)",
    "degradation": "Annual fractional decline in generation",
    "ppa_price_y1": "Contract price in year 1 ($/kWh)",
    "ppa_escalation": "Annual fractional escalation of the contract price",
    "price_y1": "Market price in year 1 ($/kWh)",
    "price_escalation": "Annual fractional escalation of the market price",
    "revenue_mode": "simple (single price), tou (priced buckets) or hourly (8760 shapes). "
    "tou and hourly require their arrays; an incomplete request is rejected.",
    "tou_prices_y1": "Year-1 price for each time-of-use bucket ($/kWh)",
    "tou_shares": "Fraction of annual generation in each bucket; must sum to 1.0",
    "tou_escalation": "Annual escalation applied to every TOU bucket price (fraction)",
    "hourly_prices_y1": "8760 hourly prices for year 1 ($/kWh)",
    "hourly_energy_kwh_y1": "8760 hourly generation values for year 1 (kWh)",
    "hourly_escalation": "Annual escalation applied to the hourly price shape (fraction)",
    # Debt
    "debt_fraction": "Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set",
    "debt_rate": "Annual debt interest rate (fraction)",
    "debt_term": "Debt tenor in years",
    "debt_sculpt": "Shape debt service to the CFADS profile instead of level amortisation",
    "size_debt_to_dscr": "Size debt to the present value of CFADS/target_dscr instead of debt_fraction. "
    "Without this, target_dscr does not constrain the debt amount.",
    "target_dscr": "Target debt service coverage ratio for sizing and sculpting",
    "upfront_fee_rate": "Upfront financing fee as a fraction of the debt amount, funded by equity at close",
    "dsra_months": "Debt service reserve funded at COD, in months of first-year debt service; released at the end of the debt term",
    # Tax
    "tax_rate": "Federal income tax rate (fraction)",
    "state_tax_rate": "State income tax rate (fraction)",
    "state_tax_deductible_from_federal": "Deduct state tax from federal taxable income",
    "macrs_class_years": "MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention.",
    "bonus_depreciation_fraction": "Fraction of the depreciable basis taken as bonus depreciation in year 1; "
    "the remainder follows MACRS. Moves deductions forward without creating them.",
    "nol_carryforward": "Carry losses forward to shelter later income. Taxes are never negative either way.",
    "nol_limit_fraction": "Maximum fraction of taxable income a carried loss may shelter in one year",
    "credit_carryforward": "Carry unused tax credits forward against later federal liability",
    # Incentives
    "itc_fraction": "Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC.",
    "itc_basis_reduction_fraction": "Fraction of the ITC that reduces the depreciable basis (0.5 under current law)",
    "itc_timing_year0": "Realise the ITC at close (year 0) rather than in year 1",
    "itc_alloc_te_fraction": "Share of the ITC allocated to tax equity",
    "ptc_per_kwh": "Production tax credit ($/kWh). Mutually exclusive with the ITC.",
    "ptc_years": "Number of years the PTC is claimed",
    # Partnership
    "tax_equity_investment": "Dollars contributed by tax equity at close",
    "cash_share_preflip_te": "Tax equity share of distributable cash before the flip",
    "cash_share_postflip_te": "Tax equity share of distributable cash after the flip",
    "taxable_share_preflip_te": "Tax equity share of taxable income and loss before the flip",
    "taxable_share_postflip_te": "Tax equity share of taxable income and loss after the flip",
    "target_irr_te": "Tax equity IRR that triggers the flip",
    "max_flip_year": "Latest year the flip may occur if the target IRR is never met",
    "deficit_restoration_te": "Tax equity deficit restoration obligation ($): how far its capital account "
    "may go negative before loss allocations are suspended",
    "deficit_restoration_sponsor": "Sponsor deficit restoration obligation ($)",
    # Outputs
    "npv": "Net present value of the equity cash flow at discount_rate ($)",
    "irr": "Equity internal rate of return (fraction); null when the cash flow never changes sign",
    "lcoe": "Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure",
    "cash_flows_equity": "After-tax equity cash flow by year, index 0 = close",
    "cash_flows_project": "Unlevered project cash flow: excludes debt service and the interest tax shield",
    "energy_kwh": "Generation by year (kWh)",
    "ppa_price": "Effective price by year ($/kWh); a generation-weighted average in tou and hourly modes",
    "depreciation": "Depreciation deduction by year ($)",
    "interest": "Debt interest by year ($)",
    "taxes": "Total tax (federal plus state) by year; never negative",
    "debt_service": "Total debt service (interest plus principal) by year ($)",
    "dscr": "CFADS divided by debt service, by year; null in years with no debt service",
    "debt_amount": "Debt principal drawn at close ($)",
    "payback_years": "Years until cumulative equity cash flow turns non-negative; null if never",
    "discounted_payback_years": "As payback_years, discounting cash flows at discount_rate",
    # Partnership flip outputs
    "flip_year": "Last year of the pre-flip sharing ratios; allocations switch the following year",
    "irr_tax_equity": "Tax equity IRR over the full horizon (fraction)",
    "irr_sponsor": "Sponsor IRR over the full horizon (fraction)",
    "npv_tax_equity": "Tax equity NPV at discount_rate ($)",
    "npv_sponsor": "Sponsor NPV at discount_rate ($)",
    "cash_flows_tax_equity": "Tax equity cash flow by year, including distributions, tax effects and credits",
    "cash_flows_sponsor": "Sponsor cash flow by year, including distributions, tax effects and credits",
    "payback_years_tax_equity": "Years until cumulative tax equity cash flow turns non-negative; null if never",
    "payback_years_sponsor": "Years until cumulative sponsor cash flow turns non-negative; null if never",
    # Sale-leaseback
    "lease_payment_y1": "Lease payment in year 1 ($)",
    "lease_escalation": "Annual fractional escalation of the lease payment",
    "lease_term": "Lease tenor in years; payments stop after this year",
    "irr_lessor": "Lessor IRR over the full horizon (fraction)",
    "irr_lessee": "Lessee IRR (fraction); null when the cash flow never changes sign, which "
    "happens whenever the sale proceeds cover the build cost",
    "npv_lessor": "Lessor NPV at discount_rate ($)",
    "npv_lessee": "Lessee NPV at discount_rate ($)",
    "cash_flows_lessor": "Lessor cash flow: sale price out, after-tax lease receipts, depreciation shield, ITC and residual",
    "cash_flows_lessee": "Lessee cash flow: build cost, sale proceeds net of tax on gain, then after-tax operating cash",
    "payback_years_lessor": "Years until cumulative lessor cash flow turns non-negative; null if never",
    "payback_years_lessee": "Years until cumulative lessee cash flow turns non-negative; null if never",
    # Community solar
    "subscriber_price_y1": "Weighted average subscriber rate in year 1 ($/kWh)",
    "subscriber_price_escalation": "Annual fractional escalation of the subscriber rate",
    "subscribed_fraction": "Fraction of generation under subscription; the remainder earns unsubscribed_price_y1",
    "unsubscribed_price_escalation": "Annual fractional escalation of the unsubscribed rate",
    # Solver
    "solve_message": "Human-readable outcome of the PPA price search",
    # Behind the meter
    "export_rate_escalation": "Annual fractional escalation of the export compensation rate",
    "load_escalation": "Annual fractional growth in site consumption",
    "upfront_rebate": "Rebate received at close ($), reducing the net cost",
    "loan_rate": "Annual consumer loan interest rate (fraction)",
    "loan_term": "Consumer loan tenor in years",
    "loan_amount": "Loan principal drawn at close ($)",
    "loan_payment": "Level loan payment by year ($)",
    "cash_flows": "After-tax cash flow to the system owner by year, index 0 = purchase",
    "self_consumed_kwh": "Generation consumed on site by year, displacing retail purchases",
    "exported_kwh": "Generation exported by year, compensated at the export rate",
    "bill_savings": "Avoided electricity cost by year ($): self-consumption at the retail "
    "rate plus exports at the export rate",
    "operating_cost": "O&M and any equipment replacement by year ($)",
    "host_payment": "What the host pays the developer by year ($)",
    "npv_developer": "Developer NPV at discount_rate ($)",
    "irr_developer": "Developer IRR (fraction)",
    "npv_host": "Host NPV at discount_rate ($): bill savings less payments to the developer",
    "irr_host": "Host IRR (fraction); usually null, since a host contributes no capital "
    "and its cash flow never turns negative",
    "payback_years_developer": "Years until cumulative developer cash flow turns non-negative",
    "payback_years_host": "Years until cumulative host cash flow turns non-negative",
    "cash_flows_developer": "Developer cash flow by year ($)",
    "cash_flows_host": "Host cash flow by year ($): savings less payments, taxed if host_is_taxable",
    "taxes_developer": "Developer total tax by year ($); never negative",
    # Capacity, ancillary and subscription revenue
    "capacity_payment_escalation": "Annual fractional escalation of the capacity payment",
    "capacity_revenue": "Capacity payments by year ($); paid for availability, so they do "
    "not degrade with the array",
    "ancillary_revenue": "Ancillary service revenue by year ($), summed across markets",
    "annual_fixed_payment_escalation": "Annual fractional escalation of the fixed subscriber charge",
    "lcoe_lessee": "The lessee's cost per kWh: build cost net of sale proceeds, O&M and "
    "lease payments over delivered generation",
}


def describe(model_cls):
    """Attach the shared description to any field that does not define its own.

    Applied as a decorator on each request and response model. Field-specific
    descriptions declared inline always win.
    """
    for name, field in model_cls.model_fields.items():
        if not field.description and name in COMMON_FIELD_DESCRIPTIONS:
            field.description = COMMON_FIELD_DESCRIPTIONS[name]
    model_cls.model_rebuild(force=True)
    return model_cls


__all__ = [
    "COMMON_FIELD_DESCRIPTIONS",
    "MACRS_CLASSES",
    "MacrsClass",
    "RevenueMode",
    "RevenueModeValidatorMixin",
    "IncentiveValidatorMixin",
    "DebtValidatorMixin",
    "describe",
]
