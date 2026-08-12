/**
 * Bill savings inputs shared by every behind-the-meter model.
 *
 * The split between self-consumed and exported generation is the largest single
 * driver of a BTM result, so it gets its own section rather than being buried in
 * advanced inputs. The live estimate underneath makes the consequence visible
 * before the user submits.
 */

interface BillSavingsShape {
  energy_year1_kwh?: number
  retail_rate_y1?: number
  retail_rate_escalation?: number
  self_consumption_fraction?: number
  export_rate_y1?: number
  export_rate_escalation?: number
  annual_load_kwh_y1?: number
  load_escalation?: number
}

interface Props<T extends BillSavingsShape> {
  form: T
  update: (key: keyof T, value: unknown) => void
}

export function BillSavingsFields<T extends BillSavingsShape>({ form, update }: Props<T>) {
  const generation = form.energy_year1_kwh ?? 0
  const share = form.self_consumption_fraction ?? 0
  const load = form.annual_load_kwh_y1 ?? 0
  const retail = form.retail_rate_y1 ?? 0
  const exportRate = form.export_rate_y1 ?? 0

  // Mirrors build_bill_savings: a system cannot displace more than the host uses.
  const selfConsumed = load > 0 ? Math.min(generation * share, load) : generation * share
  const exported = generation - selfConsumed
  const savings = selfConsumed * retail + exported * exportRate

  return (
    <div className="form-section">
      <h3 className="m-0 mb-4 text-base text-muted uppercase tracking-wider">Bill savings</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-4">
        <div>
          <label>Generation Y1 (kWh)</label>
          <input
            type="number"
            min={0}
            value={form.energy_year1_kwh ?? 0}
            onChange={(e) => update('energy_year1_kwh' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Retail rate Y1 ($/kWh)</label>
          <input
            type="number"
            min={0}
            step={0.001}
            value={form.retail_rate_y1 ?? 0}
            onChange={(e) => update('retail_rate_y1' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Retail escalation (fraction)</label>
          <input
            type="number"
            step={0.005}
            value={form.retail_rate_escalation ?? 0}
            onChange={(e) => update('retail_rate_escalation' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Self-consumed share</label>
          <input
            type="number"
            min={0}
            max={1}
            step={0.05}
            value={form.self_consumption_fraction ?? 0}
            onChange={(e) => update('self_consumption_fraction' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Export rate Y1 ($/kWh)</label>
          <input
            type="number"
            min={0}
            step={0.001}
            value={form.export_rate_y1 ?? 0}
            onChange={(e) => update('export_rate_y1' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Export escalation (fraction)</label>
          <input
            type="number"
            step={0.005}
            value={form.export_rate_escalation ?? 0}
            onChange={(e) => update('export_rate_escalation' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Site load Y1 (kWh, 0 = no cap)</label>
          <input
            type="number"
            min={0}
            value={form.annual_load_kwh_y1 ?? 0}
            onChange={(e) => update('annual_load_kwh_y1' as keyof T, +e.target.value)}
          />
        </div>
        <div>
          <label>Load growth (fraction)</label>
          <input
            type="number"
            step={0.005}
            value={form.load_escalation ?? 0}
            onChange={(e) => update('load_escalation' as keyof T, +e.target.value)}
          />
        </div>
      </div>

      <p className="text-muted text-sm mt-3 mb-0">
        Year 1: {Math.round(selfConsumed).toLocaleString()} kWh self-consumed at the
        retail rate, {Math.round(exported).toLocaleString()} kWh exported at the export
        rate — <strong>${Math.round(savings).toLocaleString()}</strong> saved.
        {exportRate < retail && exported > 0 && (
          <> Exports earn less than they displace, so the self-consumed share matters.</>
        )}
      </p>
    </div>
  )
}
