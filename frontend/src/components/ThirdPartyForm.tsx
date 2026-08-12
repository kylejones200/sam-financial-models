import { useState } from 'react'
import type { ThirdPartyRequest } from '../types'
import { BillSavingsFields } from './BillSavingsFields'
import { AdvancedFields } from './AdvancedFields'

const DEFAULTS: ThirdPartyRequest = {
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
  host_payment_mode: 'ppa',
  ppa_price_y1: 0.09,
  ppa_escalation: 0.02,
  lease_payment_y1: 0,
  lease_escalation: 0,
  contract_term: 20,
  buyout_value: 0,
  host_is_taxable: false,
  tax_rate: 0.21,
  macrs_class_years: 5,
  itc_fraction: 0.3,
  itc_basis_reduction_fraction: 0.5,
  debt_fraction: 0,
  debt_rate: 0.06,
  debt_term: 0,
}

interface Props {
  onSubmit: (body: ThirdPartyRequest) => void
  loading: boolean
}

export function ThirdPartyForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<ThirdPartyRequest>(DEFAULTS)
  const update = (key: keyof ThirdPartyRequest, value: unknown) =>
    setForm((prev) => ({ ...prev, [key]: value }))

  const isLease = form.host_payment_mode === 'lease'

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
        <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">Host contract</h3>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
          <div>
            <label>Payment mode</label>
            <select value={form.host_payment_mode}
              onChange={(e) => update('host_payment_mode', e.target.value)}>
              <option value="ppa">PPA (per kWh generated)</option>
              <option value="lease">Lease (fixed annual)</option>
            </select>
          </div>
          {isLease ? (
            <>
              <div>
                <label>Lease payment Y1 ($)</label>
                <input type="number" min={0} step={1000} value={form.lease_payment_y1}
                  onChange={(e) => update('lease_payment_y1', +e.target.value)} />
              </div>
              <div>
                <label>Lease escalation (fraction)</label>
                <input type="number" step={0.005} value={form.lease_escalation}
                  onChange={(e) => update('lease_escalation', +e.target.value)} />
              </div>
            </>
          ) : (
            <>
              <div>
                <label>Host PPA price Y1 ($/kWh)</label>
                <input type="number" min={0} step={0.001} value={form.ppa_price_y1}
                  onChange={(e) => update('ppa_price_y1', +e.target.value)} />
              </div>
              <div>
                <label>PPA escalation (fraction)</label>
                <input type="number" step={0.005} value={form.ppa_escalation}
                  onChange={(e) => update('ppa_escalation', +e.target.value)} />
              </div>
            </>
          )}
          <div>
            <label>Contract term (years)</label>
            <input type="number" min={1} value={form.contract_term}
              onChange={(e) => update('contract_term', +e.target.value)} />
          </div>
          <div>
            <label>Buyout at term end ($)</label>
            <input type="number" min={0} step={1000} value={form.buyout_value}
              onChange={(e) => update('buyout_value', +e.target.value)} />
          </div>
        </div>
        <div className="flex items-center gap-2 mt-3">
          <input id="host_is_taxable" type="checkbox" checked={Boolean(form.host_is_taxable)}
            onChange={(e) => update('host_is_taxable', e.target.checked)} />
          <label htmlFor="host_is_taxable" className="m-0">Host is a taxable business</label>
        </div>
        <p className="text-muted text-sm mt-3 mb-0">
          Under a lease the host carries production risk; under a PPA the developer does.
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
