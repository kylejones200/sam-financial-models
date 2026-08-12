import { useState } from 'react'

/**
 * Revenue mode controls shared by every model that supports simple/tou/hourly.
 *
 * These inputs existed in the API but had no UI, so the tou and hourly modes were
 * unreachable from the app. The API rejects a mode whose arrays are missing or
 * malformed, so this component validates the same rules inline rather than
 * letting the user submit a request that is guaranteed to 422.
 */

interface RevenueShape {
  revenue_mode?: 'simple' | 'tou' | 'hourly'
  tou_prices_y1?: number[] | null
  tou_shares?: number[] | null
  tou_escalation?: number
  hourly_prices_y1?: number[] | null
  hourly_energy_kwh_y1?: number[] | null
  hourly_escalation?: number
}

interface Props<T extends RevenueShape> {
  form: T
  update: (key: keyof T, value: unknown) => void
}

const HOURS_PER_YEAR = 8760

function parseSeries(text: string): number[] {
  return text
    .split(/[\s,]+/)
    .filter((token) => token.length > 0)
    .map(Number)
    .filter((value) => !Number.isNaN(value))
}

export function RevenueModeFields<T extends RevenueShape>({ form, update }: Props<T>) {
  const mode = form.revenue_mode ?? 'simple'
  const [priceText, setPriceText] = useState('')
  const [energyText, setEnergyText] = useState('')

  const prices = form.tou_prices_y1 ?? []
  const shares = form.tou_shares ?? []
  const shareTotal = shares.reduce((sum, s) => sum + s, 0)

  const setBucket = (index: number, field: 'price' | 'share', value: number) => {
    const nextPrices = [...prices]
    const nextShares = [...shares]
    if (field === 'price') nextPrices[index] = value
    else nextShares[index] = value
    update('tou_prices_y1' as keyof T, nextPrices)
    update('tou_shares' as keyof T, nextShares)
  }

  const addBucket = () => {
    update('tou_prices_y1' as keyof T, [...prices, 0.05])
    update('tou_shares' as keyof T, [...shares, 0])
  }

  const removeBucket = (index: number) => {
    update('tou_prices_y1' as keyof T, prices.filter((_, i) => i !== index))
    update('tou_shares' as keyof T, shares.filter((_, i) => i !== index))
  }

  const applyHourly = (which: 'price' | 'energy', text: string) => {
    const values = parseSeries(text)
    if (which === 'price') {
      setPriceText(text)
      update('hourly_prices_y1' as keyof T, values.length ? values : null)
    } else {
      setEnergyText(text)
      update('hourly_energy_kwh_y1' as keyof T, values.length ? values : null)
    }
  }

  const hourlyCount = (values: number[] | null | undefined) => values?.length ?? 0

  return (
    <div className="form-section">
      <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">Revenue shape</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
        <div>
          <label>Revenue mode</label>
          <select
            value={mode}
            onChange={(e) => update('revenue_mode' as keyof T, e.target.value)}
          >
            <option value="simple">Simple (single price)</option>
            <option value="tou">Time of use (buckets)</option>
            <option value="hourly">Hourly (8760)</option>
          </select>
        </div>
        {mode === 'tou' && (
          <div>
            <label>TOU escalation (fraction)</label>
            <input
              type="number"
              step={0.01}
              value={form.tou_escalation ?? 0}
              onChange={(e) => update('tou_escalation' as keyof T, +e.target.value)}
            />
          </div>
        )}
        {mode === 'hourly' && (
          <div>
            <label>Hourly escalation (fraction)</label>
            <input
              type="number"
              step={0.01}
              value={form.hourly_escalation ?? 0}
              onChange={(e) => update('hourly_escalation' as keyof T, +e.target.value)}
            />
          </div>
        )}
      </div>

      {mode === 'tou' && (
        <div className="mt-4">
          {prices.length === 0 && (
            <p className="text-muted text-sm">
              Add at least one bucket. Shares must sum to 1.0.
            </p>
          )}
          {prices.map((price, i) => (
            <div key={i} className="flex gap-4 items-end mb-2">
              <div className="flex-1">
                <label>Bucket {i + 1} price ($/kWh)</label>
                <input
                  type="number"
                  min={0}
                  step={0.001}
                  value={price}
                  onChange={(e) => setBucket(i, 'price', +e.target.value)}
                />
              </div>
              <div className="flex-1">
                <label>Share of generation</label>
                <input
                  type="number"
                  min={0}
                  max={1}
                  step={0.01}
                  value={shares[i] ?? 0}
                  onChange={(e) => setBucket(i, 'share', +e.target.value)}
                />
              </div>
              <button type="button" onClick={() => removeBucket(i)}>
                Remove
              </button>
            </div>
          ))}
          <div className="flex gap-4 items-center mt-2">
            <button type="button" onClick={addBucket}>
              Add bucket
            </button>
            {prices.length > 0 && (
              <span className={Math.abs(shareTotal - 1) > 1e-6 ? 'text-red-500' : 'text-muted'}>
                Shares total {shareTotal.toFixed(4)}
                {Math.abs(shareTotal - 1) > 1e-6 ? ' — must be 1.0' : ' ✓'}
              </span>
            )}
          </div>
        </div>
      )}

      {mode === 'hourly' && (
        <div className="mt-4 grid grid-cols-1 gap-4">
          <p className="text-muted text-sm m-0">
            Paste {HOURS_PER_YEAR} values per field, separated by commas, spaces or
            newlines. Both are required.
          </p>
          <div>
            <label>
              Hourly prices Y1 ($/kWh) — {hourlyCount(form.hourly_prices_y1)} of {HOURS_PER_YEAR}
              {hourlyCount(form.hourly_prices_y1) === HOURS_PER_YEAR ? ' ✓' : ''}
            </label>
            <textarea
              rows={4}
              value={priceText}
              onChange={(e) => applyHourly('price', e.target.value)}
            />
          </div>
          <div>
            <label>
              Hourly energy Y1 (kWh) — {hourlyCount(form.hourly_energy_kwh_y1)} of {HOURS_PER_YEAR}
              {hourlyCount(form.hourly_energy_kwh_y1) === HOURS_PER_YEAR ? ' ✓' : ''}
            </label>
            <textarea
              rows={4}
              value={energyText}
              onChange={(e) => applyHourly('energy', e.target.value)}
            />
          </div>
        </div>
      )}
    </div>
  )
}
