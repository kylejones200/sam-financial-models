import { useState } from 'react'
import type { ResidentialRequest } from '../types'
import { BillSavingsFields } from './BillSavingsFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: ResidentialRequest = {
  analysis_years: 25,
  discount_rate: 0.05,
  capex: 20_000,
  fixed_om: 200,
  om_escalation: 0.02,
  energy_year1_kwh: 12_000,
  degradation: 0.005,
  retail_rate_y1: 0.16,
  retail_rate_escalation: 0.025,
  self_consumption_fraction: 0.65,
  export_rate_y1: 0.05,
  itc_fraction: 0.3,
  annual_tax_capacity: 3_000,
  itc_claim_years: 10,
  loan_fraction: 0,
  loan_rate: 0.06,
  loan_term: 0,
}

interface Props {
  onSubmit: (body: ResidentialRequest) => void
  loading: boolean
}

export function ResidentialForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<ResidentialRequest>(DEFAULTS)
  const update = (key: keyof ResidentialRequest, value: unknown) =>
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
            <input type="number" min={0} step={500} value={form.capex}
              onChange={(e) => update('capex', +e.target.value)} />
          </div>
          <div>
            <label>Annual O&M ($)</label>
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
        <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">Credit & financing</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>ITC fraction (25D)</label>
            <input type="number" min={0} max={1} step={0.01} value={form.itc_fraction}
              onChange={(e) => update('itc_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Annual tax owed ($)</label>
            <input type="number" min={0} step={500} value={form.annual_tax_capacity}
              onChange={(e) => update('annual_tax_capacity', +e.target.value)} />
          </div>
          <div>
            <label>Years to claim credit</label>
            <input type="number" min={1} value={form.itc_claim_years}
              onChange={(e) => update('itc_claim_years', +e.target.value)} />
          </div>
          <div>
            <label>Loan fraction</label>
            <input type="number" min={0} max={1} step={0.05} value={form.loan_fraction}
              onChange={(e) => update('loan_fraction', +e.target.value)} />
          </div>
          <div>
            <label>Loan rate (fraction)</label>
            <input type="number" min={0} step={0.005} value={form.loan_rate}
              onChange={(e) => update('loan_rate', +e.target.value)} />
          </div>
          <div>
            <label>Loan term (years)</label>
            <input type="number" min={0} value={form.loan_term}
              onChange={(e) => update('loan_term', +e.target.value)} />
          </div>
        </div>
        <p className="text-muted text-sm mt-3 mb-0">
          The residential credit is non-refundable: it offsets tax you actually owe and
          no more, carrying the rest forward. Set the annual tax figure honestly —
          leaving it high assumes the whole credit lands in year 1.
        </p>
      </div>

      <AdvancedFields form={form} update={update} groups={['btm']} />

      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">
          {loading ? 'Computing…' : 'Compute'}
        </button>
      </div>
    </form>
  )
}
