import { useState } from 'react'
import type { CommercialRequest } from '../types'
import { BillSavingsFields } from './BillSavingsFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: CommercialRequest = {
  analysis_years: 25,
  discount_rate: 0.07,
  capex: 500_000,
  fixed_om: 4_000,
  om_escalation: 0.02,
  energy_year1_kwh: 400_000,
  degradation: 0.005,
  retail_rate_y1: 0.12,
  retail_rate_escalation: 0.025,
  self_consumption_fraction: 0.8,
  export_rate_y1: 0.04,
  tax_rate: 0.21,
  macrs_class_years: 5,
  itc_fraction: 0.3,
  itc_basis_reduction_fraction: 0.5,
  debt_fraction: 0,
  debt_rate: 0.06,
  debt_term: 0,
}

interface Props {
  onSubmit: (body: CommercialRequest) => void
  loading: boolean
}

export function CommercialForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<CommercialRequest>(DEFAULTS)
  const update = (key: keyof CommercialRequest, value: unknown) =>
    setForm((prev) => ({ ...prev, [key]: value }))

  return (
    <form onSubmit={(e) => { e.preventDefault(); onSubmit(form) }}>
      <div className="form-section">
        <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">System & analysis</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Analysis years</label>
            <input type="number" min={1} value={form.analysis_years}
              onChange={(e) => update('analysis_years', +e.target.value)} />
          </div>
          <div>
            <label>Discount rate (fraction)</label>
            <input type="number" step={0.01} value={form.discount_rate}
              onChange={(e) => update('discount_rate', +e.target.value)} />
          </div>
          <div>
            <label>System cost ($)</label>
            <input type="number" min={0} step={10000} value={form.capex}
              onChange={(e) => update('capex', +e.target.value)} />
          </div>
          <div>
            <label>Fixed O&M Y1 ($)</label>
            <input type="number" min={0} value={form.fixed_om}
              onChange={(e) => update('fixed_om', +e.target.value)} />
          </div>
          <div>
            <label>Degradation (fraction)</label>
            <input type="number" step={0.001} value={form.degradation}
              onChange={(e) => update('degradation', +e.target.value)} />
          </div>
        </div>
      </div>

      <BillSavingsFields form={form} update={update} />

      <div className="form-section">
        <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">Tax & debt</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Tax rate (fraction)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.tax_rate}
              onChange={(e) => update('tax_rate', +e.target.value)} />
          </div>
          <div>
            <label>MACRS class life</label>
            <select value={form.macrs_class_years}
              onChange={(e) => update('macrs_class_years', +e.target.value)}>
              {[3, 5, 7, 10, 15, 20].map((c) => (
                <option key={c} value={c}>{c}-year</option>
              ))}
            </select>
          </div>
          <div>
            <label>ITC fraction (48E)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.itc_fraction}
              onChange={(e) => update('itc_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Debt fraction</label>
            <input type="number" min={0} max={1} step={0.05} value={form.debt_fraction}
              onChange={(e) => update('debt_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Debt rate (fraction)</label>
            <input type="number" min={0} step={0.005} value={form.debt_rate}
              onChange={(e) => update('debt_rate', +e.target.value)} />
          </div>
          <div>
            <label>Debt term (years)</label>
            <input type="number" min={0} value={form.debt_term}
              onChange={(e) => update('debt_term', +e.target.value)} />
          </div>
        </div>
        <p className="text-muted text-sm mt-3 mb-0">
          Bill savings are taxable here: electricity is a deductible expense, so not
          paying for it raises taxable income.
        </p>
      </div>

      <AdvancedFields form={form} update={update} groups={['btm', 'tax', 'incentives', 'debt']} />

      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">
          {loading ? 'Computing…' : 'Compute'}
        </button>
      </div>
    </form>
  )
}
