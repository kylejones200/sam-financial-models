import { useState } from 'react'
import type { MerchantRequest } from '../types'
import { RevenueModeFields } from './RevenueModeFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: MerchantRequest = {
  analysis_years: 25,
  discount_rate: 0.07,
  capex: 2_000_000,
  sales_tax_rate: 0,
  fixed_om: 20_000,
  var_om_per_kwh: 0,
  om_escalation: 0,
  property_tax_rate: 0,
  insurance_rate: 0,
  land_lease_y1: 0,
  land_lease_escalation: 0,
  energy_year1_kwh: 3_000_000,
  degradation: 0.005,
  price_y1: 0.04,
  price_escalation: 0,
  revenue_mode: 'simple',
  tax_rate: 0.21,
  state_tax_rate: 0,
  macrs_class_years: 5,
  bonus_depreciation_fraction: 0,
  itc_fraction: 0,
  itc_basis_reduction_fraction: 0.5,
  debt_fraction: 0.5,
  debt_rate: 0.06,
  debt_term: 18,
  debt_sculpt: false,
  target_dscr: 1.3,
  construction_months: 0,
  construction_interest_rate: 0,
  upfront_fee_rate: 0,
  dsra_months: 0,
}

interface Props {
  onSubmit: (body: MerchantRequest) => void
  loading: boolean
}

export function MerchantForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<MerchantRequest>(DEFAULTS)

  const update = (key: keyof MerchantRequest, value: unknown) => {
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
            <label>Sales tax rate (fraction)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.sales_tax_rate} onChange={(e) => update('sales_tax_rate', +e.target.value)} />
          </div>
          <div>
            <label>Fixed O&M Y1 ($)</label>
            <input type="number" min={0} value={form.fixed_om} onChange={(e) => update('fixed_om', +e.target.value)} />
          </div>
          <div>
            <label>Var O&M ($/kWh)</label>
            <input type="number" min={0} step={0.001} value={form.var_om_per_kwh} onChange={(e) => update('var_om_per_kwh', +e.target.value)} />
          </div>
          <div>
            <label>Property tax rate (fraction)</label>
            <input type="number" min={0} max={0.1} step={0.01} value={form.property_tax_rate} onChange={(e) => update('property_tax_rate', +e.target.value)} />
          </div>
          <div>
            <label>Insurance rate (fraction)</label>
            <input type="number" min={0} max={0.1} step={0.01} value={form.insurance_rate} onChange={(e) => update('insurance_rate', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Energy & market price</h3>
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
            <label>Market price Y1 ($/kWh)</label>
            <input type="number" min={0} step={0.001} value={form.price_y1} onChange={(e) => update('price_y1', +e.target.value)} />
          </div>
          <div>
            <label>Price escalation (fraction)</label>
            <input type="number" step={0.01} value={form.price_escalation} onChange={(e) => update('price_escalation', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Debt</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Debt fraction</label>
            <input type="number" min={0} max={1} step={0.05} value={form.debt_fraction} onChange={(e) => update('debt_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Debt rate (fraction)</label>
            <input type="number" min={0} step={0.01} value={form.debt_rate} onChange={(e) => update('debt_rate', +e.target.value)} />
          </div>
          <div>
            <label>Debt term (years)</label>
            <input type="number" min={0} value={form.debt_term} onChange={(e) => update('debt_term', +e.target.value)} />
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
            <label>State tax rate (fraction)</label>
            <input type="number" min={0} max={0.2} step={0.01} value={form.state_tax_rate} onChange={(e) => update('state_tax_rate', +e.target.value)} />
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
        </div>
      </div>
      <RevenueModeFields form={form} update={update} />
      <AdvancedFields form={form} update={update} groups={['costs', 'debt', 'tax', 'incentives', 'curtailment', 'ancillary']} />
      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">{loading ? 'Computing…' : 'Compute'}</button>
      </div>
    </form>
  )
}
