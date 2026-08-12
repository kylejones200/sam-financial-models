// Generated from the FastAPI schema by scripts/generate_api_docs.py.
// Do not edit by hand -- run `uv run python scripts/generate_api_docs.py`.

export interface SingleOwnerRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost ($) */
  capex: number
  /** Sales/use tax as fraction of capex */
  sales_tax_rate?: number
  /** Annual fixed O&M ($/year) in year 1 */
  fixed_om?: number
  /** Variable O&M ($/kWh) */
  var_om_per_kwh?: number
  /** Annual escalation for O&M (fraction) */
  om_escalation?: number
  /** Annual property tax as fraction of capex */
  property_tax_rate?: number
  /** Annual insurance as fraction of capex */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional degradation */
  degradation?: number
  /** $ / kWh in year 1 */
  ppa_price_y1: number
  /** Annual fractional escalation of PPA price */
  ppa_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. */
  curtailment_fraction?: number
  /** Share of curtailed energy the offtaker pays for anyway */
  curtailment_compensation_fraction?: number
  /** Contracted capacity (kW) */
  capacity_kw?: number
  /** Capacity payment ($/kW-year); paid for availability, not output */
  capacity_payment_per_kw_year?: number
  /** Annual fractional escalation of the capacity payment */
  capacity_payment_escalation?: number
  /** Years capacity payments are received; 0 means the full horizon */
  capacity_payment_years?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
  /** Enable DSCR-based debt sculpting */
  debt_sculpt?: boolean
  /** Size debt to the PV of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. */
  size_debt_to_dscr?: boolean
  /** Target DSCR for sizing and sculpting */
  target_dscr?: number
  /** Construction duration in months for IDC calculation */
  construction_months?: number
  /** Annual interest rate for IDC */
  construction_interest_rate?: number
  /** Upfront financing fee as % of debt */
  upfront_fee_rate?: number
  /** Debt service reserve account funding at COD in months of debt service */
  dsra_months?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life in years */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Production-based incentive ($/kWh), applied to energy in first pbi_years */
  pbi_per_kwh?: number
  /** Number of years to apply PBI (0 = none) */
  pbi_years?: number
  /** Annual escalation for PBI (fraction) */
  pbi_escalation?: number
  /** Terminal salvage value ($) in final analysis year */
  salvage_value?: number
}

export interface SingleOwnerResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Unlevered after-tax LCOE ($/kWh); independent of capital structure */
  lcoe: number
  /** After-tax equity cash flow by year, index 0 = close */
  cash_flows_equity: number[]
  /** Unlevered project cash flow: excludes debt service and the interest tax shield */
  cash_flows_project: number[]
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Effective price by year ($/kWh); a generation-weighted average in tou and hourly modes */
  ppa_price: number[]
  /** Depreciation deduction by year ($) */
  depreciation: number[]
  /** Debt interest by year ($) */
  interest: number[]
  /** Levered total tax (federal + state), never negative */
  taxes: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS / debt service per year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
  /** Capacity payments by year ($); paid for availability, so they do not degrade with the array */
  capacity_revenue: number[]
  /** Years to recover the equity investment; null if never recovered */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
}

export interface SingleOwnerSolveRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost ($) */
  capex: number
  /** Sales/use tax as fraction of capex */
  sales_tax_rate?: number
  /** Annual fixed O&M ($/year) in year 1 */
  fixed_om?: number
  /** Variable O&M ($/kWh) */
  var_om_per_kwh?: number
  /** Annual escalation for O&M (fraction) */
  om_escalation?: number
  /** Annual property tax as fraction of capex */
  property_tax_rate?: number
  /** Annual insurance as fraction of capex */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional degradation */
  degradation?: number
  /** Initial guess or ignored */
  ppa_price_y1?: number | null
  /** Annual fractional escalation of PPA price */
  ppa_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. */
  curtailment_fraction?: number
  /** Share of curtailed energy the offtaker pays for anyway */
  curtailment_compensation_fraction?: number
  /** Contracted capacity (kW) */
  capacity_kw?: number
  /** Capacity payment ($/kW-year); paid for availability, not output */
  capacity_payment_per_kw_year?: number
  /** Annual fractional escalation of the capacity payment */
  capacity_payment_escalation?: number
  /** Years capacity payments are received; 0 means the full horizon */
  capacity_payment_years?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
  /** Enable DSCR-based debt sculpting */
  debt_sculpt?: boolean
  /** Size debt to the PV of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. */
  size_debt_to_dscr?: boolean
  /** Target DSCR for sizing and sculpting */
  target_dscr?: number
  /** Construction duration in months for IDC calculation */
  construction_months?: number
  /** Annual interest rate for IDC */
  construction_interest_rate?: number
  /** Upfront financing fee as % of debt */
  upfront_fee_rate?: number
  /** Debt service reserve account funding at COD in months of debt service */
  dsra_months?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life in years */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Production-based incentive ($/kWh), applied to energy in first pbi_years */
  pbi_per_kwh?: number
  /** Number of years to apply PBI (0 = none) */
  pbi_years?: number
  /** Annual escalation for PBI (fraction) */
  pbi_escalation?: number
  /** Terminal salvage value ($) in final analysis year */
  salvage_value?: number
  /** Target equity IRR (fraction) to solve for */
  target_irr: number
  /** Lower bound for PPA price search ($/kWh) */
  ppa_price_y1_min?: number
  /** Upper bound for PPA price search ($/kWh) */
  ppa_price_y1_max?: number
}

export interface SingleOwnerSolveResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Unlevered after-tax LCOE ($/kWh); independent of capital structure */
  lcoe: number
  /** After-tax equity cash flow by year, index 0 = close */
  cash_flows_equity: number[]
  /** Unlevered project cash flow: excludes debt service and the interest tax shield */
  cash_flows_project: number[]
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Effective price by year ($/kWh); a generation-weighted average in tou and hourly modes */
  ppa_price: number[]
  /** Depreciation deduction by year ($) */
  depreciation: number[]
  /** Debt interest by year ($) */
  interest: number[]
  /** Levered total tax (federal + state), never negative */
  taxes: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS / debt service per year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
  /** Capacity payments by year ($); paid for availability, so they do not degrade with the array */
  capacity_revenue: number[]
  /** Years to recover the equity investment; null if never recovered */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
  /** PPA price ($/kWh) the solver returned */
  ppa_price_y1_solved: number
  /** False when target_irr is unreachable within the search bounds; ppa_price_y1_solved is then only the closest price sampled, not a solution */
  converged: boolean
  /** Equity IRR actually produced by ppa_price_y1_solved */
  achieved_irr: number | null
  /** Human-readable outcome of the PPA price search */
  solve_message: string
}

export interface CommunitySolarRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for the land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Weighted average subscriber rate in year 1 ($/kWh) */
  subscriber_price_y1: number
  /** Annual fractional escalation of the subscriber rate */
  subscriber_price_escalation?: number
  /** Fraction of generation under subscription; the remainder earns unsubscribed_price_y1 */
  subscribed_fraction?: number
  /** $/kWh earned on unsubscribed output (e.g. wholesale) */
  unsubscribed_price_y1?: number
  /** Annual fractional escalation of the unsubscribed rate */
  unsubscribed_price_escalation?: number
  /** Number of subscribers */
  subscriber_count?: number
  /** One-off payment each subscriber makes at close ($) */
  upfront_payment_per_subscriber?: number
  /** Fixed annual charge per subscriber ($), on top of the per-kWh rate */
  annual_fixed_payment_per_subscriber?: number
  /** Annual fractional escalation of the fixed subscriber charge */
  annual_fixed_payment_escalation?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
}

export interface CommunitySolarResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure */
  lcoe: number
  /** After-tax equity cash flow by year, index 0 = close */
  cash_flows_equity: number[]
  /** Total tax (federal plus state) by year; never negative */
  taxes: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS divided by debt service, by year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
  /** Years until cumulative equity cash flow turns non-negative; null if never */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
}

export interface MerchantRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for the land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Market price $/kWh in year 1 */
  price_y1: number
  /** Annual fractional escalation of the market price */
  price_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. */
  curtailment_fraction?: number
  /** Share of curtailed energy the offtaker pays for anyway */
  curtailment_compensation_fraction?: number
  /** Contracted capacity (kW) */
  capacity_kw?: number
  /** Capacity payment ($/kW-year); paid for availability, not output */
  capacity_payment_per_kw_year?: number
  /** Annual fractional escalation of the capacity payment */
  capacity_payment_escalation?: number
  /** Years capacity payments are received; 0 means the full horizon */
  capacity_payment_years?: number
  /** Year-1 price for each ancillary market ($/kW-year) */
  ancillary_prices_y1?: number[] | null
  /** Capacity committed to each ancillary market (kW) */
  ancillary_quantities_kw?: number[] | null
  /** Annual escalation for each ancillary market (fraction) */
  ancillary_escalations?: number[] | null
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
  /** Shape debt service to the CFADS profile instead of level amortisation */
  debt_sculpt?: boolean
  /** Size debt to the PV of CFADS/target_dscr instead of debt_fraction */
  size_debt_to_dscr?: boolean
  /** Target debt service coverage ratio for sizing and sculpting */
  target_dscr?: number
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Upfront financing fee as a fraction of the debt amount, funded by equity at close */
  upfront_fee_rate?: number
  /** Debt service reserve funded at COD, in months of first-year debt service; released at the end of the debt term */
  dsra_months?: number
}

export interface MerchantResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure */
  lcoe: number
  /** After-tax equity cash flow by year, index 0 = close */
  cash_flows_equity: number[]
  /** Total tax (federal plus state) by year; never negative */
  taxes: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS divided by debt service, by year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Capacity payments by year ($); paid for availability, so they do not degrade with the array */
  capacity_revenue: number[]
  /** Ancillary service revenue by year ($), summed across markets */
  ancillary_revenue: number[]
  /** Years until cumulative equity cash flow turns non-negative; null if never */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
}

export interface LeveragedFlipRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for the land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Contract price in year 1 ($/kWh) */
  ppa_price_y1: number
  /** Annual fractional escalation of the contract price */
  ppa_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
  /** Shape debt service to the CFADS profile instead of level amortisation */
  debt_sculpt?: boolean
  /** Size debt to the PV of CFADS/target_dscr instead of debt_fraction */
  size_debt_to_dscr?: boolean
  /** Target debt service coverage ratio for sizing and sculpting */
  target_dscr?: number
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Upfront financing fee as a fraction of the debt amount, funded by equity at close */
  upfront_fee_rate?: number
  /** Debt service reserve funded at COD, in months of first-year debt service; released at the end of the debt term */
  dsra_months?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Share of the ITC allocated to tax equity */
  itc_alloc_te_fraction?: number
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Dollars invested by tax equity at close */
  tax_equity_investment: number
  /** Tax equity share of distributable cash before the flip */
  cash_share_preflip_te?: number
  /** Tax equity share of taxable income and loss before the flip */
  taxable_share_preflip_te?: number
  /** Tax equity share of distributable cash after the flip */
  cash_share_postflip_te?: number
  /** Tax equity share of taxable income and loss after the flip */
  taxable_share_postflip_te?: number
  /** Tax equity deficit restoration obligation ($): how far its capital account may go negative before loss allocations are suspended */
  deficit_restoration_te?: number
  /** Sponsor deficit restoration obligation ($) */
  deficit_restoration_sponsor?: number
  /** Tax equity IRR that triggers the flip */
  target_irr_te?: number
  /** Latest year the flip may occur if the target IRR is never met */
  max_flip_year?: number
}

export interface LeveragedFlipResponse {
  /** Last year of the pre-flip sharing ratios; allocations switch the following year */
  flip_year: number
  /** Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure */
  lcoe: number
  /** Tax equity IRR over the full horizon (fraction) */
  irr_tax_equity: number | null
  /** Sponsor IRR over the full horizon (fraction) */
  irr_sponsor: number | null
  /** Tax equity NPV at discount_rate ($) */
  npv_tax_equity: number
  /** Sponsor NPV at discount_rate ($) */
  npv_sponsor: number
  /** Tax equity cash flow by year, including distributions, tax effects and credits */
  cash_flows_tax_equity: number[]
  /** Sponsor cash flow by year, including distributions, tax effects and credits */
  cash_flows_sponsor: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS divided by debt service, by year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
  /** Years until cumulative tax equity cash flow turns non-negative; null if never */
  payback_years_tax_equity: number | null
  /** Years until cumulative sponsor cash flow turns non-negative; null if never */
  payback_years_sponsor: number | null
}

export interface AllEquityFlipRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for the land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Contract price in year 1 ($/kWh) */
  ppa_price_y1: number
  /** Annual fractional escalation of the contract price */
  ppa_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Share of the ITC allocated to tax equity */
  itc_alloc_te_fraction?: number
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Dollars contributed by tax equity at close */
  tax_equity_investment: number
  /** Tax equity share of distributable cash before the flip */
  cash_share_preflip_te?: number
  /** Tax equity share of taxable income and loss before the flip */
  taxable_share_preflip_te?: number
  /** Tax equity share of distributable cash after the flip */
  cash_share_postflip_te?: number
  /** Tax equity share of taxable income and loss after the flip */
  taxable_share_postflip_te?: number
  /** Tax equity deficit restoration obligation ($): how far its capital account may go negative before loss allocations are suspended */
  deficit_restoration_te?: number
  /** Sponsor deficit restoration obligation ($) */
  deficit_restoration_sponsor?: number
  /** Tax equity IRR that triggers the flip */
  target_irr_te?: number
  /** Latest year the flip may occur if the target IRR is never met */
  max_flip_year?: number
}

export interface AllEquityFlipResponse {
  /** Last year of the pre-flip sharing ratios; allocations switch the following year */
  flip_year: number
  /** Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure */
  lcoe: number
  /** Tax equity IRR over the full horizon (fraction) */
  irr_tax_equity: number | null
  /** Sponsor IRR over the full horizon (fraction) */
  irr_sponsor: number | null
  /** Tax equity NPV at discount_rate ($) */
  npv_tax_equity: number
  /** Sponsor NPV at discount_rate ($) */
  npv_sponsor: number
  /** Tax equity cash flow by year, including distributions, tax effects and credits */
  cash_flows_tax_equity: number[]
  /** Sponsor cash flow by year, including distributions, tax effects and credits */
  cash_flows_sponsor: number[]
  /** Years until cumulative tax equity cash flow turns non-negative; null if never */
  payback_years_tax_equity: number | null
  /** Years until cumulative sponsor cash flow turns non-negative; null if never */
  payback_years_sponsor: number | null
}

export interface SaleLeasebackRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Asset sale price to lessor at COD */
  sale_price: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Land lease payment in year 1 ($) */
  land_lease_y1?: number
  /** Annual escalation for the land lease (fraction) */
  land_lease_escalation?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Contract price in year 1 ($/kWh) */
  ppa_price_y1: number
  /** Annual fractional escalation of the contract price */
  ppa_escalation?: number
  /** Revenue model: simple|tou|hourly */
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  /** Year-1 price for each time-of-use bucket ($/kWh) */
  tou_prices_y1?: number[] | null
  /** Fraction of annual generation in each bucket; must sum to 1.0 */
  tou_shares?: number[] | null
  /** Annual escalation applied to every TOU bucket price (fraction) */
  tou_escalation?: number
  /** 8760 hourly prices for year 1 ($/kWh) */
  hourly_prices_y1?: number[] | null
  /** 8760 hourly generation values for year 1 (kWh) */
  hourly_energy_kwh_y1?: number[] | null
  /** Annual escalation applied to the hourly price shape (fraction) */
  hourly_escalation?: number
  /** Lease payment in year 1 ($) */
  lease_payment_y1: number
  /** Annual fractional escalation of the lease payment */
  lease_escalation?: number
  /** Lease tenor in years; payments stop after this year */
  lease_term?: number
  /** Asset value realised by the lessor at the end of the lease term ($) */
  residual_value?: number
  /** True if the lessee exercises a purchase option at residual_value */
  residual_paid_by_lessee?: boolean
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** Tax the lessee's operating income, deducting lease payments and O&M. Set False for a pre-tax lessee cash view. */
  tax_lessee?: boolean
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
}

export interface SaleLeasebackResponse {
  /** The lessee's cost per kWh: build cost net of sale proceeds, O&M and lease payments over delivered generation */
  lcoe_lessee: number
  /** Lessor IRR over the full horizon (fraction) */
  irr_lessor: number | null
  /** Lessee IRR (fraction); null when the cash flow never changes sign, which happens whenever the sale proceeds cover the build cost */
  irr_lessee: number | null
  /** Lessor NPV at discount_rate ($) */
  npv_lessor: number
  /** Lessee NPV at discount_rate ($) */
  npv_lessee: number
  /** Lessor cash flow: sale price out, after-tax lease receipts, depreciation shield, ITC and residual */
  cash_flows_lessor: number[]
  /** Lessee cash flow: build cost, sale proceeds net of tax on gain, then after-tax operating cash */
  cash_flows_lessee: number[]
  /** Years until cumulative lessor cash flow turns non-negative; null if never */
  payback_years_lessor: number | null
  /** Years until cumulative lessee cash flow turns non-negative; null if never */
  payback_years_lessee: number | null
}

export interface ResidentialRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Inverter or battery replacement cost ($), incurred once */
  replacement_cost?: number
  /** Year the replacement cost falls; 0 disables it */
  replacement_year?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Retail rate displaced by self-consumption in year 1 ($/kWh) */
  retail_rate_y1: number
  /** Annual escalation of the retail rate (fraction) */
  retail_rate_escalation?: number
  /** Share of generation consumed on site; the remainder is exported */
  self_consumption_fraction?: number
  /** Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. */
  export_rate_y1?: number
  /** Annual fractional escalation of the export compensation rate */
  export_rate_escalation?: number
  /** Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. */
  annual_load_kwh_y1?: number
  /** Annual fractional growth in site consumption */
  load_escalation?: number
  /** Upfront rebate received at close ($) */
  upfront_rebate?: number
  /** Residential clean energy credit (IRC 25D) as a fraction of cost */
  itc_fraction?: number
  /** Federal tax the household owes each year. The residential ITC is non-refundable, so this caps how much of it can be realised annually. The default is effectively unlimited; set a real figure for a realistic result. */
  annual_tax_capacity?: number
  /** Years over which the carried-forward credit may still be claimed */
  itc_claim_years?: number
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Share of cost financed by a consumer loan */
  loan_fraction?: number
  /** Annual consumer loan interest rate (fraction) */
  loan_rate?: number
  /** Consumer loan tenor in years */
  loan_term?: number
}

export interface ResidentialResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Cost per kWh generated; compare against the retail rate */
  lcoe: number
  /** Years until cumulative equity cash flow turns non-negative; null if never */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
  /** After-tax cash flow to the system owner by year, index 0 = purchase */
  cash_flows: number[]
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Generation consumed on site by year, displacing retail purchases */
  self_consumed_kwh: number[]
  /** Generation exported by year, compensated at the export rate */
  exported_kwh: number[]
  /** Avoided electricity cost by year ($): self-consumption at the retail rate plus exports at the export rate */
  bill_savings: number[]
  /** O&M and any equipment replacement by year ($) */
  operating_cost: number[]
  /** Level loan payment by year ($) */
  loan_payment: number[]
  /** Credit actually claimed each year, limited by annual_tax_capacity */
  itc_realised: number[]
  /** Credit still unclaimed at the end of itc_claim_years ($) */
  itc_unused: number
  /** Loan principal drawn at close ($) */
  loan_amount: number
}

export interface CommercialRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Inverter or battery replacement cost ($), incurred once */
  replacement_cost?: number
  /** Year the replacement cost falls; 0 disables it */
  replacement_year?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Retail rate displaced by self-consumption in year 1 ($/kWh) */
  retail_rate_y1: number
  /** Annual escalation of the retail rate (fraction) */
  retail_rate_escalation?: number
  /** Share of generation consumed on site; the remainder is exported */
  self_consumption_fraction?: number
  /** Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. */
  export_rate_y1?: number
  /** Annual fractional escalation of the export compensation rate */
  export_rate_escalation?: number
  /** Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. */
  annual_load_kwh_y1?: number
  /** Annual fractional growth in site consumption */
  load_escalation?: number
  /** Annual property tax as a fraction of capex plus sales tax */
  property_tax_rate?: number
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Rebate received at close ($), reducing the net cost */
  upfront_rebate?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
  /** Size debt to the present value of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. */
  size_debt_to_dscr?: boolean
  /** Target debt service coverage ratio for sizing and sculpting */
  target_dscr?: number
}

export interface CommercialResponse {
  /** Net present value of the equity cash flow at discount_rate ($) */
  npv: number
  /** Equity internal rate of return (fraction); null when the cash flow never changes sign */
  irr: number | null
  /** Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure */
  lcoe: number
  /** Years until cumulative equity cash flow turns non-negative; null if never */
  payback_years: number | null
  /** As payback_years, discounting cash flows at discount_rate */
  discounted_payback_years: number | null
  /** After-tax cash flow to the system owner by year, index 0 = purchase */
  cash_flows: number[]
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Generation consumed on site by year, displacing retail purchases */
  self_consumed_kwh: number[]
  /** Generation exported by year, compensated at the export rate */
  exported_kwh: number[]
  /** Avoided electricity cost ($); taxable, since it reduces a deductible expense */
  bill_savings: number[]
  /** O&M and any equipment replacement by year ($) */
  operating_cost: number[]
  /** Depreciation deduction by year ($) */
  depreciation: number[]
  /** Debt interest by year ($) */
  interest: number[]
  /** Total tax (federal plus state) by year; never negative */
  taxes: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS divided by debt service, by year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
}

export interface ThirdPartyRequest {
  /** Analysis horizon in years; cash flow arrays are indexed 0..analysis_years */
  analysis_years?: number
  /** Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) */
  discount_rate?: number
  /** Total installed cost in year-1 dollars ($) */
  capex: number
  /** Sales/use tax as a fraction of capex; added to the assessed and depreciable basis */
  sales_tax_rate?: number
  /** Annual fixed O&M in year-1 dollars ($/year) */
  fixed_om?: number
  /** Variable O&M ($/kWh of generation) */
  var_om_per_kwh?: number
  /** Annual escalation applied to fixed O&M, property tax and insurance (fraction) */
  om_escalation?: number
  /** Inverter or battery replacement cost ($), incurred once */
  replacement_cost?: number
  /** Year the replacement cost falls; 0 disables it */
  replacement_year?: number
  /** Net generation delivered in year 1 (kWh) */
  energy_year1_kwh: number
  /** Annual fractional decline in generation */
  degradation?: number
  /** Retail rate displaced by self-consumption in year 1 ($/kWh) */
  retail_rate_y1: number
  /** Annual escalation of the retail rate (fraction) */
  retail_rate_escalation?: number
  /** Share of generation consumed on site; the remainder is exported */
  self_consumption_fraction?: number
  /** Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. */
  export_rate_y1?: number
  /** Annual fractional escalation of the export compensation rate */
  export_rate_escalation?: number
  /** Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. */
  annual_load_kwh_y1?: number
  /** Annual fractional growth in site consumption */
  load_escalation?: number
  /** lease = fixed annual payment; ppa = per-kWh on actual generation */
  host_payment_mode?: 'lease' | 'ppa'
  /** Lease payment in year 1 ($) */
  lease_payment_y1?: number
  /** Annual fractional escalation of the lease payment */
  lease_escalation?: number
  /** Host price per kWh in year 1 */
  ppa_price_y1?: number
  /** Annual fractional escalation of the contract price */
  ppa_escalation?: number
  /** Years the host pays the developer */
  contract_term?: number
  /** Host buyout of the system at the end of the contract ($) */
  buyout_value?: number
  /** True for a commercial host, whose net benefit is taxable income */
  host_is_taxable?: boolean
  /** Annual insurance as a fraction of capex plus sales tax */
  insurance_rate?: number
  /** Federal income tax rate (fraction) */
  tax_rate?: number
  /** State income tax rate (fraction) */
  state_tax_rate?: number
  /** Deduct state tax from federal taxable income */
  state_tax_deductible_from_federal?: boolean
  /** MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. */
  macrs_class_years?: 3 | 5 | 7 | 10 | 15 | 20
  /** Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. */
  bonus_depreciation_fraction?: number
  /** Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. */
  itc_fraction?: number
  /** Fraction of the ITC that reduces the depreciable basis (0.5 under current law) */
  itc_basis_reduction_fraction?: number
  /** Realise the ITC at close (year 0) rather than in year 1 */
  itc_timing_year0?: boolean
  /** Production tax credit ($/kWh). Mutually exclusive with the ITC. */
  ptc_per_kwh?: number
  /** Number of years the PTC is claimed */
  ptc_years?: number
  /** Carry losses forward to shelter later income. Taxes are never negative either way. */
  nol_carryforward?: boolean
  /** Maximum fraction of taxable income a carried loss may shelter in one year */
  nol_limit_fraction?: number
  /** Carry unused tax credits forward against later federal liability */
  credit_carryforward?: boolean
  /** Construction duration in months, used to accrue IDC on a linear draw */
  construction_months?: number
  /** Annual interest rate applied to the drawn construction balance */
  construction_interest_rate?: number
  /** Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set */
  debt_fraction?: number
  /** Annual debt interest rate (fraction) */
  debt_rate?: number
  /** Debt tenor in years */
  debt_term?: number
}

export interface ThirdPartyResponse {
  /** Developer NPV at discount_rate ($) */
  npv_developer: number
  /** Developer IRR (fraction) */
  irr_developer: number | null
  /** Host NPV at discount_rate ($): bill savings less payments to the developer */
  npv_host: number
  /** Host IRR (fraction); usually null, since a host contributes no capital and its cash flow never turns negative */
  irr_host: number | null
  /** What the host effectively pays per kWh; compare against its retail rate */
  host_lcoe: number
  /** Years until cumulative developer cash flow turns non-negative */
  payback_years_developer: number | null
  /** Years until cumulative host cash flow turns non-negative */
  payback_years_host: number | null
  /** Developer cash flow by year ($) */
  cash_flows_developer: number[]
  /** Host cash flow by year ($): savings less payments, taxed if host_is_taxable */
  cash_flows_host: number[]
  /** Generation by year (kWh) */
  energy_kwh: number[]
  /** Generation consumed on site by year, displacing retail purchases */
  self_consumed_kwh: number[]
  /** Generation exported by year, compensated at the export rate */
  exported_kwh: number[]
  /** Avoided electricity cost by year ($): self-consumption at the retail rate plus exports at the export rate */
  bill_savings: number[]
  /** What the host pays the developer by year ($) */
  host_payment: number[]
  /** Depreciation deduction by year ($) */
  depreciation: number[]
  /** Debt interest by year ($) */
  interest: number[]
  /** Developer total tax by year ($); never negative */
  taxes_developer: number[]
  /** Total debt service (interest plus principal) by year ($) */
  debt_service: number[]
  /** CFADS divided by debt service, by year; null in years with no debt service */
  dscr: (number | null)[]
  /** Debt principal drawn at close ($) */
  debt_amount: number
}

export interface SolveRequest {
  /** Which model to solve */
  model: 'single-owner' | 'merchant' | 'community-solar' | 'leveraged-flip' | 'all-equity-flip' | 'sale-leaseback' | 'commercial' | 'third-party'
  /** Target return (fraction) for that model's headline IRR */
  target: number
  /** Lower bound of the price search */
  price_min?: number
  /** Upper bound of the price search */
  price_max?: number
  /** A valid request body for the chosen model; its price field is overwritten */
  inputs: unknown
}

export interface SolveResponse {
  /** The model that was solved */
  model: string
  /** The input field the solver varied */
  price_field: string
  /** Price the solver returned. Only a solution when converged is true. */
  price_solved: number
  /** The output the solver targeted */
  metric: string
  /** The value the solver aimed for */
  target: number
  /** What that output actually came to at price_solved */
  achieved_metric: number | null
  /** False when the target is unreachable within the search bounds */
  converged: boolean
  /** Why the search ended: converged, out of range, or a step discontinuity */
  solve_message: string
  /** Full model output at price_solved */
  result: unknown
}

export type ModelId =
  | 'single-owner'
  | 'community-solar'
  | 'merchant'
  | 'leveraged-flip'
  | 'all-equity-flip'
  | 'sale-leaseback'
  | 'residential'
  | 'commercial'
  | 'third-party'
