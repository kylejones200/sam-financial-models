import { useState } from 'react'

/**
 * Inputs the API accepted but the UI never exposed: incentive timing, tax
 * carryforwards, bonus depreciation, DSCR-based debt sizing, construction
 * financing, and the single-owner PBI and salvage fields.
 *
 * Collapsed by default so the common path stays short. Each group renders only
 * when the model actually has those fields.
 */

interface AdvancedShape {
  state_tax_rate?: number
  state_tax_deductible_from_federal?: boolean
  bonus_depreciation_fraction?: number
  nol_carryforward?: boolean
  nol_limit_fraction?: number
  credit_carryforward?: boolean
  itc_timing_year0?: boolean
  itc_basis_reduction_fraction?: number
  ptc_per_kwh?: number
  ptc_years?: number
  pbi_per_kwh?: number
  pbi_years?: number
  pbi_escalation?: number
  salvage_value?: number
  deficit_restoration_te?: number
  deficit_restoration_sponsor?: number
  residual_value?: number
  residual_paid_by_lessee?: boolean
  tax_lessee?: boolean
  replacement_cost?: number
  replacement_year?: number
  annual_tax_capacity?: number
  itc_claim_years?: number
  curtailment_fraction?: number
  curtailment_compensation_fraction?: number
  capacity_kw?: number
  capacity_payment_per_kw_year?: number
  capacity_payment_escalation?: number
  capacity_payment_years?: number
  ancillary_prices_y1?: number[] | null
  ancillary_quantities_kw?: number[] | null
  ancillary_escalations?: number[] | null
  subscriber_count?: number
  upfront_payment_per_subscriber?: number
  annual_fixed_payment_per_subscriber?: number
  annual_fixed_payment_escalation?: number
  unsubscribed_price_y1?: number
  unsubscribed_price_escalation?: number
  size_debt_to_dscr?: boolean
  debt_sculpt?: boolean
  target_dscr?: number
  construction_months?: number
  construction_interest_rate?: number
  upfront_fee_rate?: number
  dsra_months?: number
  sales_tax_rate?: number
  property_tax_rate?: number
  insurance_rate?: number
  land_lease_y1?: number
  land_lease_escalation?: number
  om_escalation?: number
}

interface Props<T extends AdvancedShape> {
  form: T
  update: (key: keyof T, value: unknown) => void
  /** Field groups to render; omit a group the model does not support. */
  groups?: Group[]
}

type Group =
  | 'costs' | 'debt' | 'tax' | 'incentives' | 'terminal'
  | 'partnership' | 'leaseback' | 'subscription' | 'curtailment' | 'ancillary' | 'btm'

const ALL_GROUPS: Group[] = ['costs', 'debt', 'tax', 'incentives', 'terminal']

export function AdvancedFields<T extends AdvancedShape>({
  form,
  update,
  groups = ALL_GROUPS,
}: Props<T>) {
  const [open, setOpen] = useState(false)

  const num = (key: keyof T, label: string, step = 0.01, min = 0, max?: number) => (
    <div>
      <label>{label}</label>
      <input
        type="number"
        min={min}
        max={max}
        step={step}
        value={(form[key] as number | undefined) ?? 0}
        onChange={(e) => update(key, +e.target.value)}
      />
    </div>
  )

  const marketLists = ['ancillary_prices_y1', 'ancillary_quantities_kw', 'ancillary_escalations'] as const

  const setMarket = (index: number, key: (typeof marketLists)[number], value: number) => {
    const next = [...((form[key as keyof T] as number[] | null | undefined) ?? [])]
    next[index] = value
    update(key as keyof T, next)
  }

  const addMarket = () => {
    marketLists.forEach((key) => {
      const current = (form[key as keyof T] as number[] | null | undefined) ?? []
      update(key as keyof T, [...current, 0])
    })
  }

  const removeMarket = (index: number) => {
    marketLists.forEach((key) => {
      const current = (form[key as keyof T] as number[] | null | undefined) ?? []
      update(key as keyof T, current.filter((_, i) => i !== index))
    })
  }

  const check = (key: keyof T, label: string) => (
    <div className="flex items-center gap-2">
      <input
        id={String(key)}
        type="checkbox"
        checked={Boolean(form[key])}
        onChange={(e) => update(key, e.target.checked)}
      />
      <label htmlFor={String(key)} className="m-0">{label}</label>
    </div>
  )

  return (
    <div className="form-section">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="mb-2"
      >
        {open ? '▾' : '▸'} Advanced inputs
      </button>

      {open && (
        <div className="flex flex-col gap-6">
          {groups.includes('costs') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Cost detail
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('om_escalation' as keyof T, 'O&M escalation (fraction)')}
                {num('sales_tax_rate' as keyof T, 'Sales tax rate (fraction)')}
                {num('property_tax_rate' as keyof T, 'Property tax rate (fraction)', 0.001, 0, 0.1)}
                {num('insurance_rate' as keyof T, 'Insurance rate (fraction)', 0.001, 0, 0.1)}
                {num('land_lease_y1' as keyof T, 'Land lease Y1 ($)', 1000)}
                {num('land_lease_escalation' as keyof T, 'Land lease escalation (fraction)')}
              </div>
            </div>
          )}

          {groups.includes('debt') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Debt sizing & construction
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('target_dscr' as keyof T, 'Target DSCR', 0.05, 1)}
                {num('construction_months' as keyof T, 'Construction months', 1)}
                {num('construction_interest_rate' as keyof T, 'Construction rate (fraction)')}
                {num('upfront_fee_rate' as keyof T, 'Upfront fee (fraction of debt)', 0.001, 0, 0.1)}
                {num('dsra_months' as keyof T, 'DSRA (months of debt service)', 1)}
              </div>
              <div className="flex flex-col gap-2 mt-3">
                {check('size_debt_to_dscr' as keyof T, 'Size debt to target DSCR (otherwise debt fraction sizes it)')}
                {check('debt_sculpt' as keyof T, 'Sculpt debt service to the CFADS profile')}
              </div>
            </div>
          )}

          {groups.includes('tax') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">Tax</h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('state_tax_rate' as keyof T, 'State tax rate (fraction)', 0.01, 0, 0.2)}
                {num('bonus_depreciation_fraction' as keyof T, 'Bonus depreciation (fraction)', 0.05, 0, 1)}
                {num('nol_limit_fraction' as keyof T, 'NOL shelter limit (fraction)', 0.05, 0, 1)}
              </div>
              <div className="flex flex-col gap-2 mt-3">
                {check('state_tax_deductible_from_federal' as keyof T, 'State tax deductible from federal')}
                {check('nol_carryforward' as keyof T, 'Carry losses forward')}
                {check('credit_carryforward' as keyof T, 'Carry unused credits forward')}
              </div>
            </div>
          )}

          {groups.includes('incentives') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Incentives
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('itc_basis_reduction_fraction' as keyof T, 'ITC basis reduction (fraction)', 0.05, 0, 1)}
                {num('ptc_per_kwh' as keyof T, 'PTC ($/kWh)', 0.001)}
                {num('ptc_years' as keyof T, 'PTC years', 1)}
              </div>
              <div className="mt-3">
                {check('itc_timing_year0' as keyof T, 'Realise ITC at close (year 0)')}
              </div>
              <p className="text-muted text-sm mt-2 mb-0">
                ITC and PTC cannot both be claimed for the same facility.
              </p>
            </div>
          )}

          {groups.includes('btm') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Equipment & upfront
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('replacement_cost' as keyof T, 'Inverter/battery replacement ($)', 500)}
                {num('replacement_year' as keyof T, 'Replacement year (0 = none)', 1)}
                {num('upfront_rebate' as keyof T, 'Upfront rebate ($)', 100)}
                {num('sales_tax_rate' as keyof T, 'Sales tax rate (fraction)')}
                {num('om_escalation' as keyof T, 'O&M escalation (fraction)')}
              </div>
              <p className="text-muted text-sm mt-2 mb-0">
                Over a 25-year horizon an inverter replacement is a real cost; omitting
                it flatters the result.
              </p>
            </div>
          )}

          {groups.includes('curtailment') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Curtailment & capacity
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('curtailment_fraction' as keyof T, 'Curtailed share of generation', 0.01, 0, 1)}
                {num('curtailment_compensation_fraction' as keyof T, 'Curtailed energy paid for (fraction)', 0.05, 0, 1)}
                {num('capacity_kw' as keyof T, 'Contracted capacity (kW)', 100)}
                {num('capacity_payment_per_kw_year' as keyof T, 'Capacity payment ($/kW-yr)', 1)}
                {num('capacity_payment_escalation' as keyof T, 'Capacity escalation (fraction)')}
                {num('capacity_payment_years' as keyof T, 'Capacity payment years (0 = all)', 1)}
              </div>
              <p className="text-muted text-sm mt-2 mb-0">
                Curtailed energy earns no revenue and no PTC unless the offtaker pays for
                it. Capacity payments are for availability, so they do not degrade.
              </p>
            </div>
          )}

          {groups.includes('ancillary') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Ancillary service markets
              </h4>
              {(form.ancillary_prices_y1 ?? []).map((price, i) => (
                <div key={i} className="flex gap-4 items-end mb-2">
                  <div className="flex-1">
                    <label>Market {i + 1} price ($/kW-yr)</label>
                    <input
                      type="number"
                      min={0}
                      step={1}
                      value={price}
                      onChange={(e) => setMarket(i, 'ancillary_prices_y1', +e.target.value)}
                    />
                  </div>
                  <div className="flex-1">
                    <label>Committed (kW)</label>
                    <input
                      type="number"
                      min={0}
                      step={100}
                      value={(form.ancillary_quantities_kw ?? [])[i] ?? 0}
                      onChange={(e) => setMarket(i, 'ancillary_quantities_kw', +e.target.value)}
                    />
                  </div>
                  <div className="flex-1">
                    <label>Escalation</label>
                    <input
                      type="number"
                      step={0.01}
                      value={(form.ancillary_escalations ?? [])[i] ?? 0}
                      onChange={(e) => setMarket(i, 'ancillary_escalations', +e.target.value)}
                    />
                  </div>
                  <button type="button" onClick={() => removeMarket(i)}>Remove</button>
                </div>
              ))}
              {(form.ancillary_prices_y1 ?? []).length < 4 && (
                <button type="button" onClick={addMarket}>Add market</button>
              )}
              <p className="text-muted text-sm mt-2 mb-0">Up to four markets, as in SAM.</p>
            </div>
          )}

          {groups.includes('partnership') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Capital accounts
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('deficit_restoration_te' as keyof T, 'Tax equity DRO ($)', 10000)}
                {num('deficit_restoration_sponsor' as keyof T, 'Sponsor DRO ($)', 10000)}
              </div>
              <p className="text-muted text-sm mt-2 mb-0">
                A deficit restoration obligation lets a partner absorb losses past a zero
                capital account. Without one, excess losses are suspended until later
                income restores the account.
              </p>
            </div>
          )}

          {groups.includes('leaseback') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Residual & lessee tax
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('residual_value' as keyof T, 'Residual value at lease end ($)', 10000)}
              </div>
              <div className="flex flex-col gap-2 mt-3">
                {check('residual_paid_by_lessee' as keyof T, 'Lessee exercises a purchase option at residual value')}
                {check('tax_lessee' as keyof T, 'Tax the lessee (deducts lease payments, taxes gain on sale)')}
              </div>
            </div>
          )}

          {groups.includes('subscription') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Unsubscribed output
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('unsubscribed_price_y1' as keyof T, 'Unsubscribed price Y1 ($/kWh)', 0.001)}
                {num('unsubscribed_price_escalation' as keyof T, 'Unsubscribed escalation (fraction)')}
                {num('subscriber_count' as keyof T, 'Subscriber count', 1)}
                {num('upfront_payment_per_subscriber' as keyof T, 'Upfront payment per subscriber ($)', 10)}
                {num('annual_fixed_payment_per_subscriber' as keyof T, 'Annual fixed payment per subscriber ($)', 10)}
                {num('annual_fixed_payment_escalation' as keyof T, 'Fixed payment escalation (fraction)')}
              </div>
            </div>
          )}

          {groups.includes('terminal') && (
            <div>
              <h4 className="m-0 mb-3 text-sm text-muted uppercase tracking-wider">
                Production incentive & salvage
              </h4>
              <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
                {num('pbi_per_kwh' as keyof T, 'PBI ($/kWh)', 0.001)}
                {num('pbi_years' as keyof T, 'PBI years', 1)}
                {num('pbi_escalation' as keyof T, 'PBI escalation (fraction)')}
                {num('salvage_value' as keyof T, 'Salvage value ($)', 1000)}
              </div>
              <p className="text-muted text-sm mt-2 mb-0">
                PBI is taxable revenue, unlike the PTC which offsets tax directly.
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
