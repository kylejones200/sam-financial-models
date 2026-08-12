import { useState } from 'react'
import type { CommunitySolarRequest } from '../types'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: CommunitySolarRequest = {
  analysis_years: 25,
  discount_rate: 0.07,
  capex: 1_200_000,
  fixed_om: 12_000,
  var_om_per_kwh: 0,
  om_escalation: 0,
  energy_year1_kwh: 1_800_000,
  degradation: 0.005,
  subscriber_price_y1: 0.08,
  subscriber_price_escalation: 0,
  subscribed_fraction: 0.95,
  tax_rate: 0.21,
  macrs_class_years: 5,
  itc_fraction: 0.3,
  itc_basis_reduction_fraction: 0.5,
  debt_fraction: 0.5,
  debt_rate: 0.06,
  debt_term: 15,
}

interface Props {
  onSubmit: (body: CommunitySolarRequest) => void
  loading: boolean
}

export function CommunitySolarForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<CommunitySolarRequest>(DEFAULTS)

  const update = (key: keyof CommunitySolarRequest, value: unknown) => {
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
            <input
              type="number"
              min={1}
              value={form.analysis_years}
              onChange={(e) => update('analysis_years', +e.target.value)}
            />
          </div>
          <div>
            <label>Discount rate (fraction)</label>
            <input
              type="number"
              step={0.01}
              value={form.discount_rate}
              onChange={(e) => update('discount_rate', +e.target.value)}
            />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Project</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Capex ($)</label>
            <input
              type="number"
              min={0}
              step={1000}
              value={form.capex}
              onChange={(e) => update('capex', +e.target.value)}
            />
          </div>
          <div>
            <label>Fixed O&M Y1 ($)</label>
            <input
              type="number"
              min={0}
              value={form.fixed_om}
              onChange={(e) => update('fixed_om', +e.target.value)}
            />
          </div>
          <div>
            <label>Energy year 1 (kWh)</label>
            <input
              type="number"
              min={0}
              value={form.energy_year1_kwh}
              onChange={(e) => update('energy_year1_kwh', +e.target.value)}
            />
          </div>
          <div>
            <label>Degradation (fraction)</label>
            <input
              type="number"
              step={0.001}
              value={form.degradation}
              onChange={(e) => update('degradation', +e.target.value)}
            />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Subscriber revenue</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Subscriber price Y1 ($/kWh)</label>
            <input
              type="number"
              min={0}
              step={0.001}
              value={form.subscriber_price_y1}
              onChange={(e) => update('subscriber_price_y1', +e.target.value)}
            />
          </div>
          <div>
            <label>Price escalation (fraction)</label>
            <input
              type="number"
              step={0.01}
              value={form.subscriber_price_escalation}
              onChange={(e) => update('subscriber_price_escalation', +e.target.value)}
            />
          </div>
          <div>
            <label>Subscribed fraction (0–1)</label>
            <input
              type="number"
              min={0}
              max={1}
              step={0.01}
              value={form.subscribed_fraction}
              onChange={(e) => update('subscribed_fraction', +e.target.value)}
            />
          </div>
        </div>
      </div>
      <div className="form-section">
        <h3>Taxes & debt</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Tax rate (fraction)</label>
            <input
              type="number"
              min={0}
              max={1}
              step={0.01}
              value={form.tax_rate}
              onChange={(e) => update('tax_rate', +e.target.value)}
            />
          </div>
          <div>
            <label>ITC fraction</label>
            <input
              type="number"
              min={0}
              max={1}
              step={0.01}
              value={form.itc_fraction}
              onChange={(e) => update('itc_fraction', +e.target.value)}
            />
          </div>
          <div>
            <label>Debt fraction</label>
            <input
              type="number"
              min={0}
              max={1}
              step={0.05}
              value={form.debt_fraction}
              onChange={(e) => update('debt_fraction', +e.target.value)}
            />
          </div>
          <div>
            <label>Debt rate (fraction)</label>
            <input
              type="number"
              min={0}
              step={0.01}
              value={form.debt_rate}
              onChange={(e) => update('debt_rate', +e.target.value)}
            />
          </div>
          <div>
            <label>Debt term (years)</label>
            <input
              type="number"
              min={0}
              value={form.debt_term}
              onChange={(e) => update('debt_term', +e.target.value)}
            />
          </div>
        </div>
      </div>
      <AdvancedFields form={form} update={update} groups={['costs', 'tax', 'incentives', 'subscription']} />
      <div className="mt-6">
        <button type="submit" disabled={loading} className="min-w-[140px]">
          {loading ? 'Computing…' : 'Compute'}
        </button>
      </div>
    </form>
  )
}
