import { useState } from 'react'
import type { SaleLeasebackRequest } from '../types'
import { RevenueModeFields } from './RevenueModeFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: SaleLeasebackRequest = {
  analysis_years: 25,
  discount_rate: 0.07,
  capex: 2_000_000,
  sales_tax_rate: 0,
  sale_price: 2_100_000,
  fixed_om: 20_000,
  var_om_per_kwh: 0,
  om_escalation: 0,
  property_tax_rate: 0,
  insurance_rate: 0,
  land_lease_y1: 0,
  land_lease_escalation: 0,
  energy_year1_kwh: 3_000_000,
  degradation: 0.005,
  ppa_price_y1: 0.055,
  ppa_escalation: 0,
  revenue_mode: 'simple',
  lease_payment_y1: 180_000,
  lease_escalation: 0,
  lease_term: 15,
  tax_rate: 0.21,
  macrs_class_years: 5,
  itc_fraction: 0.3,
  itc_basis_reduction_fraction: 0.5,
  construction_months: 0,
  construction_interest_rate: 0,
}

interface Props {
  onSubmit: (body: SaleLeasebackRequest) => void
  loading: boolean
}

export function SaleLeasebackForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<SaleLeasebackRequest>(DEFAULTS)

  const update = (key: keyof SaleLeasebackRequest, value: unknown) => {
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
        <h3>Project build & sale</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Capex ($)</label>
            <input type="number" min={0} step={1000} value={form.capex} onChange={(e) => update('capex', +e.target.value)} />
          </div>
          <div>
            <label>Sale price to lessor at COD ($)</label>
            <input type="number" min={0} step={1000} value={form.sale_price} onChange={(e) => update('sale_price', +e.target.value)} />
          </div>
          <div>
            <label>Sales tax rate (fraction)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.sales_tax_rate} onChange={(e) => update('sales_tax_rate', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Operations</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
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
        <h3>Lease terms</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Lease payment Y1 ($)</label>
            <input type="number" min={0} step={1000} value={form.lease_payment_y1} onChange={(e) => update('lease_payment_y1', +e.target.value)} />
          </div>
          <div>
            <label>Lease escalation (fraction)</label>
            <input type="number" step={0.01} value={form.lease_escalation} onChange={(e) => update('lease_escalation', +e.target.value)} />
          </div>
          <div>
            <label>Lease term (years)</label>
            <input type="number" min={1} value={form.lease_term} onChange={(e) => update('lease_term', +e.target.value)} />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Taxes & incentives (lessor)</h3>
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
        </div>
      </div>
      <RevenueModeFields form={form} update={update} />
      <AdvancedFields form={form} update={update} groups={['costs', 'tax', 'incentives', 'leaseback']} />
      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">{loading ? 'Computing…' : 'Compute'}</button>
      </div>
    </form>
  )
}
