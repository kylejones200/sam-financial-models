import { useState } from 'react'
import type { LeveragedFlipRequest } from '../types'
import { RevenueModeFields } from './RevenueModeFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: LeveragedFlipRequest = {
  analysis_years: 25,
  discount_rate: 0.07,
  capex: 2_500_000,
  sales_tax_rate: 0,
  fixed_om: 25_000,
  var_om_per_kwh: 0,
  om_escalation: 0,
  property_tax_rate: 0,
  insurance_rate: 0,
  land_lease_y1: 0,
  land_lease_escalation: 0,
  energy_year1_kwh: 3_500_000,
  degradation: 0.005,
  ppa_price_y1: 0.05,
  ppa_escalation: 0,
  revenue_mode: 'simple',
  debt_fraction: 0.5,
  debt_rate: 0.06,
  debt_term: 18,
  debt_sculpt: false,
  target_dscr: 1.3,
  construction_months: 0,
  construction_interest_rate: 0,
  upfront_fee_rate: 0,
  dsra_months: 0,
  tax_rate: 0.21,
  macrs_class_years: 5,
  itc_fraction: 0.3,
  itc_basis_reduction_fraction: 0.5,
  itc_alloc_te_fraction: 0.99,
  ptc_per_kwh: 0,
  ptc_years: 0,
  tax_equity_investment: 800_000,
  cash_share_preflip_te: 0.99,
  taxable_share_preflip_te: 0.99,
  cash_share_postflip_te: 0.05,
  taxable_share_postflip_te: 0.05,
  target_irr_te: 0.07,
  max_flip_year: 15,
}

interface Props {
  onSubmit: (body: LeveragedFlipRequest) => void
  loading: boolean
}

export function LeveragedFlipForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<LeveragedFlipRequest>(DEFAULTS)

  const update = (key: keyof LeveragedFlipRequest, value: unknown) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit(form)
      }}
    >
      <div className="form-section">
        <h3>Analysis</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Analysis years</label>
            <input type="number" min={1} value={form.analysis_years} onChange={(e) => update('analysis_years', +e.target.value)} />
          </div>
          <div>
            <label>Discount rate (fraction)</label>
            <input type="number" step={0.01} value={form.discount_rate} onChange={(e) => update('discount_rate', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Project costs</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Capex ($)</label>
            <input type="number" min={0} step={1000} value={form.capex} onChange={(e) => update('capex', +e.target.value)} />
          </div>
          <div>
            <label>Fixed O&M Y1 ($)</label>
            <input type="number" min={0} value={form.fixed_om} onChange={(e) => update('fixed_om', +e.target.value)} />
          </div>
          <div>
            <label>Var O&M ($/kWh)</label>
            <input type="number" min={0} step={0.001} value={form.var_om_per_kwh} onChange={(e) => update('var_om_per_kwh', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Energy & PPA</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Energy year 1 (kWh)</label>
            <input type="number" min={0} value={form.energy_year1_kwh} onChange={(e) => update('energy_year1_kwh', +e.target.value)} />
          </div>
          <div>
            <label>Degradation (fraction)</label>
            <input type="number" step={0.001} value={form.degradation} onChange={(e) => update('degradation', +e.target.value)} />
          </div>
          <div>
            <label>PPA price Y1 ($/kWh)</label>
            <input type="number" min={0} step={0.001} value={form.ppa_price_y1} onChange={(e) => update('ppa_price_y1', +e.target.value)} />
          </div>
          <div>
            <label>PPA escalation (fraction)</label>
            <input type="number" step={0.01} value={form.ppa_escalation} onChange={(e) => update('ppa_escalation', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Debt</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Debt fraction</label>
            <input type="number" min={0} max={0.95} step={0.05} value={form.debt_fraction} onChange={(e) => update('debt_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Debt rate (fraction)</label>
            <input type="number" min={0} step={0.01} value={form.debt_rate} onChange={(e) => update('debt_rate', +e.target.value)} />
          </div>
          <div>
            <label>Debt term (years)</label>
            <input type="number" min={0} value={form.debt_term} onChange={(e) => update('debt_term', +e.target.value)} />
          </div>
          <div>
            <label>Target DSCR</label>
            <input type="number" min={1} step={0.1} value={form.target_dscr} onChange={(e) => update('target_dscr', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Taxes & incentives</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Tax rate (fraction)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.tax_rate} onChange={(e) => update('tax_rate', +e.target.value)} />
          </div>
          <div>
            <label>MACRS years (5/7/15)</label>
            <select value={form.macrs_class_years} onChange={(e) => update('macrs_class_years', +e.target.value)}>
              {[3, 5, 7, 10, 15, 20].map((c) => (
                <option key={c} value={c}>{c}-year</option>
              ))}
            </select>
          </div>
          <div>
            <label>ITC fraction</label>
            <input type="number" min={0} max={1} step={0.01} value={form.itc_fraction} onChange={(e) => update('itc_fraction', +e.target.value)} />
          </div>
          <div>
            <label>ITC alloc to tax equity (fraction)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.itc_alloc_te_fraction} onChange={(e) => update('itc_alloc_te_fraction', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Partnership / tax equity</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Tax equity investment ($)</label>
            <input type="number" min={0} step={1000} value={form.tax_equity_investment} onChange={(e) => update('tax_equity_investment', +e.target.value)} />
          </div>
          <div>
            <label>Cash share pre-flip (TE)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.cash_share_preflip_te} onChange={(e) => update('cash_share_preflip_te', +e.target.value)} />
          </div>
          <div>
            <label>Taxable share pre-flip (TE)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.taxable_share_preflip_te} onChange={(e) => update('taxable_share_preflip_te', +e.target.value)} />
          </div>
          <div>
            <label>Cash share post-flip (TE)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.cash_share_postflip_te} onChange={(e) => update('cash_share_postflip_te', +e.target.value)} />
          </div>
          <div>
            <label>Taxable share post-flip (TE)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.taxable_share_postflip_te} onChange={(e) => update('taxable_share_postflip_te', +e.target.value)} />
          </div>
          <div>
            <label>Target IRR tax equity (fraction)</label>
            <input type="number" step={0.01} value={form.target_irr_te} onChange={(e) => update('target_irr_te', +e.target.value)} />
          </div>
          <div>
            <label>Max flip year</label>
            <input type="number" min={1} value={form.max_flip_year} onChange={(e) => update('max_flip_year', +e.target.value)} />
          </div>
        </div>
      </div>
      <RevenueModeFields form={form} update={update} />
      <AdvancedFields form={form} update={update} groups={['costs', 'debt', 'tax', 'incentives', 'partnership']} />
      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">{loading ? 'Computing…' : 'Compute'}</button>
      </div>
    </form>
  )
}
