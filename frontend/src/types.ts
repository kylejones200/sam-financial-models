// Single Owner
export interface SingleOwnerRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  sales_tax_rate?: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  ppa_price_y1: number
  ppa_escalation?: number
  revenue_mode?: string
  debt_fraction?: number
  debt_rate?: number
  debt_term?: number
  tax_rate?: number
  macrs_class_years?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  ptc_per_kwh?: number
  ptc_years?: number
}

export interface SingleOwnerResponse {
  npv: number
  irr: number | null
  lcoe: number
  cash_flows_equity: number[]
  cash_flows_project: number[]
  energy_kwh: number[]
  ppa_price: number[]
  depreciation: number[]
  interest: number[]
  taxes: number[]
}

// Community Solar
export interface CommunitySolarRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  subscriber_price_y1: number
  subscriber_price_escalation?: number
  subscribed_fraction?: number
  tax_rate?: number
  macrs_class_years?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  debt_fraction?: number
  debt_rate?: number
  debt_term?: number
}

export interface CommunitySolarResponse {
  npv: number
  irr: number | null
  cash_flows_equity: number[]
}

// Merchant
export interface MerchantRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  sales_tax_rate?: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  price_y1: number
  price_escalation?: number
  revenue_mode?: string
  tax_rate?: number
  state_tax_rate?: number
  macrs_class_years?: number
  bonus_depreciation_fraction?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  debt_fraction?: number
  debt_rate?: number
  debt_term?: number
  debt_sculpt?: boolean
  target_dscr?: number
  construction_months?: number
  construction_interest_rate?: number
  upfront_fee_rate?: number
  dsra_months?: number
}

export interface MerchantResponse {
  npv: number
  irr: number | null
  cash_flows_equity: number[]
}

// Leveraged Flip
export interface LeveragedFlipRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  sales_tax_rate?: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  ppa_price_y1: number
  ppa_escalation?: number
  revenue_mode?: string
  debt_fraction?: number
  debt_rate?: number
  debt_term?: number
  debt_sculpt?: boolean
  target_dscr?: number
  construction_months?: number
  construction_interest_rate?: number
  upfront_fee_rate?: number
  dsra_months?: number
  tax_rate?: number
  macrs_class_years?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  itc_alloc_te_fraction?: number
  ptc_per_kwh?: number
  ptc_years?: number
  tax_equity_investment: number
  cash_share_preflip_te?: number
  taxable_share_preflip_te?: number
  cash_share_postflip_te?: number
  taxable_share_postflip_te?: number
  target_irr_te?: number
  max_flip_year?: number
}

export interface LeveragedFlipResponse {
  flip_year: number
  irr_tax_equity: number | null
  irr_sponsor: number | null
  npv_tax_equity: number
  npv_sponsor: number
  cash_flows_tax_equity: number[]
  cash_flows_sponsor: number[]
}

// All Equity Flip
export interface AllEquityFlipRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  sales_tax_rate?: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  ppa_price_y1: number
  ppa_escalation?: number
  revenue_mode?: string
  tax_rate?: number
  macrs_class_years?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  itc_alloc_te_fraction?: number
  ptc_per_kwh?: number
  ptc_years?: number
  construction_months?: number
  construction_interest_rate?: number
  tax_equity_investment: number
  cash_share_preflip_te?: number
  taxable_share_preflip_te?: number
  cash_share_postflip_te?: number
  taxable_share_postflip_te?: number
  target_irr_te?: number
  max_flip_year?: number
}

export interface AllEquityFlipResponse {
  flip_year: number
  irr_tax_equity: number | null
  irr_sponsor: number | null
  npv_tax_equity: number
  npv_sponsor: number
  cash_flows_tax_equity: number[]
  cash_flows_sponsor: number[]
}

// Sale Leaseback
export interface SaleLeasebackRequest {
  analysis_years?: number
  discount_rate?: number
  capex: number
  sales_tax_rate?: number
  sale_price: number
  fixed_om?: number
  var_om_per_kwh?: number
  om_escalation?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  energy_year1_kwh: number
  degradation?: number
  ppa_price_y1: number
  ppa_escalation?: number
  revenue_mode?: string
  lease_payment_y1: number
  lease_escalation?: number
  lease_term?: number
  tax_rate?: number
  macrs_class_years?: number
  itc_fraction?: number
  itc_basis_reduction_fraction?: number
  construction_months?: number
  construction_interest_rate?: number
}

export interface SaleLeasebackResponse {
  irr_lessor: number | null
  irr_lessee: number | null
  npv_lessor: number
  npv_lessee: number
  cash_flows_lessor: number[]
  cash_flows_lessee: number[]
}

export type ModelId = 'single-owner' | 'community-solar' | 'merchant' | 'leveraged-flip' | 'all-equity-flip' | 'sale-leaseback'
