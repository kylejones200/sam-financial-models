import type {
  ResidentialResponse,
  CommercialResponse,
  ThirdPartyResponse,
  SingleOwnerResponse,
  CommunitySolarResponse,
  MerchantResponse,
  LeveragedFlipResponse,
  AllEquityFlipResponse,
  SaleLeasebackResponse,
} from '../types'
import { CashFlowChart } from './CashFlowChart'

interface SingleOwnerProps {
  data: SingleOwnerResponse
}

function formatNum(n: number): string {
  if (n >= 1e6) return (n / 1e6).toFixed(2) + 'M'
  if (n >= 1e3) return (n / 1e3).toFixed(1) + 'k'
  return n.toFixed(2)
}

function formatPct(n: number | null): string {
  if (n == null) return '—'
  return (n * 100).toFixed(2) + '%'
}

/** Payback is null when the stream never recovers. That is not zero. */
function formatYears(n: number | null | undefined): string {
  if (n == null) return 'never'
  return n.toFixed(1) + ' yr'
}

/** DSCR is null in years with no debt service. */
function minDscr(dscr: (number | null)[] | undefined): string {
  const covered = (dscr ?? []).filter((d): d is number => d != null)
  if (covered.length === 0) return '—'
  return Math.min(...covered).toFixed(2)
}

export function ResultsSingleOwner({ data }: SingleOwnerProps) {
  const rows = data.cash_flows_equity.map((cf, i) => ({
    year: i,
    equity: cf,
    project: data.cash_flows_project[i] ?? null,
    energy: data.energy_kwh[i] ?? null,
  }))

  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>NPV ($)</label>
          <div className="value">{formatNum(data.npv)}</div>
        </div>
        <div className="metric-box">
          <label>IRR</label>
          <div className="value">{formatPct(data.irr)}</div>
        </div>
        <div className="metric-box">
          <label>LCOE ($/kWh)</label>
          <div className="value">{data.lcoe.toFixed(4)}</div>
        </div>
        <div className="metric-box">
          <label>Payback</label>
          <div className="value">{formatYears(data.payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Discounted payback</label>
          <div className="value">{formatYears(data.discounted_payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Min DSCR</label>
          <div className="value">{minDscr(data.dscr)}</div>
        </div>
        <div className="metric-box">
          <label>Debt drawn ($)</label>
          <div className="value">{formatNum(data.debt_amount)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={rows.map((r) => r.year)}
        series={[
          { label: 'Equity CF ($)', data: data.cash_flows_equity },
          { label: 'Project CF ($)', data: data.cash_flows_project },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Equity CF ($)</th>
            <th>Project CF ($)</th>
            <th>Energy (kWh)</th>
            <th>Tax ($)</th>
            <th>Debt service ($)</th>
            <th>DSCR</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 30).map((r) => (
            <tr key={r.year}>
              <td>{r.year}</td>
              <td>{formatNum(r.equity)}</td>
              <td>{r.project != null ? formatNum(r.project) : '—'}</td>
              <td>{r.energy != null ? formatNum(r.energy) : '—'}</td>
              <td>{formatNum(data.taxes[r.year] ?? 0)}</td>
              <td>{formatNum(data.debt_service[r.year] ?? 0)}</td>
              <td>{data.dscr[r.year] != null ? data.dscr[r.year]!.toFixed(2) : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 30 && (
        <p className="mt-2 text-muted text-[0.8125rem]">
          Showing years 0–29 of {rows.length}.
        </p>
      )}
    </div>
  )
}

interface CommunitySolarProps {
  data: CommunitySolarResponse
}

export function ResultsCommunitySolar({ data }: CommunitySolarProps) {
  const rows = data.cash_flows_equity.map((cf, i) => ({ year: i, equity: cf }))

  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>NPV ($)</label>
          <div className="value">{formatNum(data.npv)}</div>
        </div>
        <div className="metric-box">
          <label>IRR</label>
          <div className="value">{formatPct(data.irr)}</div>
        </div>
        <div className="metric-box">
          <label>Payback</label>
          <div className="value">{formatYears(data.payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Min DSCR</label>
          <div className="value">{minDscr(data.dscr)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={rows.map((r) => r.year)}
        series={[{ label: 'Equity CF ($)', data: data.cash_flows_equity }]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Equity CF ($)</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 30).map((r) => (
            <tr key={r.year}>
              <td>{r.year}</td>
              <td>{formatNum(r.equity)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 30 && (
        <p className="mt-2 text-muted text-[0.8125rem]">Showing years 0–29 of {rows.length}.</p>
      )}
    </div>
  )
}

export function ResultsMerchant({ data }: { data: MerchantResponse }) {
  const rows = data.cash_flows_equity.map((cf, i) => ({ year: i, equity: cf }))
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>NPV ($)</label>
          <div className="value">{formatNum(data.npv)}</div>
        </div>
        <div className="metric-box">
          <label>IRR</label>
          <div className="value">{formatPct(data.irr)}</div>
        </div>
        <div className="metric-box">
          <label>Payback</label>
          <div className="value">{formatYears(data.payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Min DSCR</label>
          <div className="value">{minDscr(data.dscr)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={rows.map((r) => r.year)}
        series={[{ label: 'Equity CF ($)', data: data.cash_flows_equity }]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Equity CF ($)</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 30).map((r) => (
            <tr key={r.year}>
              <td>{r.year}</td>
              <td>{formatNum(r.equity)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 30 && (
        <p className="mt-2 text-muted text-[0.8125rem]">Showing years 0–29 of {rows.length}.</p>
      )}
    </div>
  )
}

interface FlipResultsProps {
  data: LeveragedFlipResponse | AllEquityFlipResponse
}

export function ResultsLeveragedFlip({ data }: FlipResultsProps) {
  const rows = data.cash_flows_tax_equity.map((cf, i) => ({
    year: i,
    te: cf,
    sponsor: data.cash_flows_sponsor[i] ?? null,
  }))
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>Flip year</label>
          <div className="value">{data.flip_year}</div>
        </div>
        <div className="metric-box">
          <label>IRR Tax Equity</label>
          <div className="value">{formatPct(data.irr_tax_equity)}</div>
        </div>
        <div className="metric-box">
          <label>IRR Sponsor</label>
          <div className="value">{formatPct(data.irr_sponsor)}</div>
        </div>
        <div className="metric-box">
          <label>Payback TE</label>
          <div className="value">{formatYears(data.payback_years_tax_equity)}</div>
        </div>
        <div className="metric-box">
          <label>Payback Sponsor</label>
          <div className="value">{formatYears(data.payback_years_sponsor)}</div>
        </div>
        <div className="metric-box">
          <label>NPV Tax Equity ($)</label>
          <div className="value">{formatNum(data.npv_tax_equity)}</div>
        </div>
        <div className="metric-box">
          <label>NPV Sponsor ($)</label>
          <div className="value">{formatNum(data.npv_sponsor)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={rows.map((r) => r.year)}
        series={[
          { label: 'Tax Equity CF ($)', data: data.cash_flows_tax_equity },
          { label: 'Sponsor CF ($)', data: data.cash_flows_sponsor },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Tax Equity CF ($)</th>
            <th>Sponsor CF ($)</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 30).map((r) => (
            <tr key={r.year}>
              <td>{r.year}</td>
              <td>{formatNum(r.te)}</td>
              <td>{r.sponsor != null ? formatNum(r.sponsor) : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 30 && (
        <p className="mt-2 text-muted text-[0.8125rem]">Showing years 0–29 of {rows.length}.</p>
      )}
    </div>
  )
}

export function ResultsAllEquityFlip({ data }: FlipResultsProps) {
  return <ResultsLeveragedFlip data={data} />
}

export function ResultsSaleLeaseback({ data }: { data: SaleLeasebackResponse }) {
  const rows = data.cash_flows_lessor.map((cf, i) => ({
    year: i,
    lessor: cf,
    lessee: data.cash_flows_lessee[i] ?? null,
  }))
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>IRR Lessor</label>
          <div className="value">{formatPct(data.irr_lessor)}</div>
        </div>
        <div className="metric-box">
          <label>IRR Lessee</label>
          <div className="value">{formatPct(data.irr_lessee)}</div>
        </div>
        <div className="metric-box">
          <label>NPV Lessor ($)</label>
          <div className="value">{formatNum(data.npv_lessor)}</div>
        </div>
        <div className="metric-box">
          <label>NPV Lessee ($)</label>
          <div className="value">{formatNum(data.npv_lessee)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={rows.map((r) => r.year)}
        series={[
          { label: 'Lessor CF ($)', data: data.cash_flows_lessor },
          { label: 'Lessee CF ($)', data: data.cash_flows_lessee },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Lessor CF ($)</th>
            <th>Lessee CF ($)</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 30).map((r) => (
            <tr key={r.year}>
              <td>{r.year}</td>
              <td>{formatNum(r.lessor)}</td>
              <td>{r.lessee != null ? formatNum(r.lessee) : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 30 && (
        <p className="mt-2 text-muted text-[0.8125rem]">Showing years 0–29 of {rows.length}.</p>
      )}
    </div>
  )
}


// ----- Behind the meter -----

export function ResultsResidential({ data }: { data: ResidentialResponse }) {
  const unusedCredit = data.itc_unused > 0
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>NPV ($)</label>
          <div className="value">{formatNum(data.npv)}</div>
        </div>
        <div className="metric-box">
          <label>IRR</label>
          <div className="value">{formatPct(data.irr)}</div>
        </div>
        <div className="metric-box">
          <label>LCOE ($/kWh)</label>
          <div className="value">{data.lcoe.toFixed(4)}</div>
        </div>
        <div className="metric-box">
          <label>Payback</label>
          <div className="value">{formatYears(data.payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Y1 bill savings ($)</label>
          <div className="value">{formatNum(data.bill_savings[1] ?? 0)}</div>
        </div>
      </div>
      {unusedCredit && (
        <p className="text-muted text-sm mb-4">
          <strong>{formatNum(data.itc_unused)}</strong> of the tax credit expired
          unclaimed — the credit is non-refundable and this household does not owe
          enough tax to absorb it. Raise the annual tax figure or the claim window to
          see the difference.
        </p>
      )}
      <CashFlowChart
        labels={data.cash_flows.map((_, i) => i)}
        series={[
          { label: 'Cash flow ($)', data: data.cash_flows },
          { label: 'Bill savings ($)', data: data.bill_savings },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Cash flow ($)</th>
            <th>Bill savings ($)</th>
            <th>Self-consumed (kWh)</th>
            <th>Exported (kWh)</th>
            <th>Credit claimed ($)</th>
          </tr>
        </thead>
        <tbody>
          {data.cash_flows.slice(0, 30).map((cf, i) => (
            <tr key={i}>
              <td>{i}</td>
              <td>{formatNum(cf)}</td>
              <td>{formatNum(data.bill_savings[i] ?? 0)}</td>
              <td>{formatNum(data.self_consumed_kwh[i] ?? 0)}</td>
              <td>{formatNum(data.exported_kwh[i] ?? 0)}</td>
              <td>{formatNum(data.itc_realised[i] ?? 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function ResultsCommercial({ data }: { data: CommercialResponse }) {
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>NPV ($)</label>
          <div className="value">{formatNum(data.npv)}</div>
        </div>
        <div className="metric-box">
          <label>IRR</label>
          <div className="value">{formatPct(data.irr)}</div>
        </div>
        <div className="metric-box">
          <label>LCOE ($/kWh)</label>
          <div className="value">{data.lcoe.toFixed(4)}</div>
        </div>
        <div className="metric-box">
          <label>Payback</label>
          <div className="value">{formatYears(data.payback_years)}</div>
        </div>
        <div className="metric-box">
          <label>Min DSCR</label>
          <div className="value">{minDscr(data.dscr)}</div>
        </div>
      </div>
      <CashFlowChart
        labels={data.cash_flows.map((_, i) => i)}
        series={[
          { label: 'Cash flow ($)', data: data.cash_flows },
          { label: 'Bill savings ($)', data: data.bill_savings },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Cash flow ($)</th>
            <th>Bill savings ($)</th>
            <th>Depreciation ($)</th>
            <th>Tax ($)</th>
          </tr>
        </thead>
        <tbody>
          {data.cash_flows.slice(0, 30).map((cf, i) => (
            <tr key={i}>
              <td>{i}</td>
              <td>{formatNum(cf)}</td>
              <td>{formatNum(data.bill_savings[i] ?? 0)}</td>
              <td>{formatNum(data.depreciation[i] ?? 0)}</td>
              <td>{formatNum(data.taxes[i] ?? 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function ResultsThirdParty({ data }: { data: ThirdPartyResponse }) {
  return (
    <div className="results-card">
      <h3>Results</h3>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(140px,1fr))] gap-4 mb-6">
        <div className="metric-box">
          <label>Developer IRR</label>
          <div className="value">{formatPct(data.irr_developer)}</div>
        </div>
        <div className="metric-box">
          <label>Developer NPV ($)</label>
          <div className="value">{formatNum(data.npv_developer)}</div>
        </div>
        <div className="metric-box">
          <label>Host NPV ($)</label>
          <div className="value">{formatNum(data.npv_host)}</div>
        </div>
        <div className="metric-box">
          <label>Host LCOE ($/kWh)</label>
          <div className="value">{data.host_lcoe.toFixed(4)}</div>
        </div>
      </div>
      <p className="text-muted text-sm mb-4">
        Compare host LCOE against the retail rate: below it, the host is better off
        than buying from the utility. Host IRR is normally blank — a host contributes
        no capital, so its cash flow never turns negative and no IRR exists.
      </p>
      <CashFlowChart
        labels={data.cash_flows_developer.map((_, i) => i)}
        series={[
          { label: 'Developer CF ($)', data: data.cash_flows_developer },
          { label: 'Host CF ($)', data: data.cash_flows_host },
        ]}
      />
      <table className="results-table">
        <thead>
          <tr>
            <th>Year</th>
            <th>Developer CF ($)</th>
            <th>Host CF ($)</th>
            <th>Host payment ($)</th>
            <th>Bill savings ($)</th>
          </tr>
        </thead>
        <tbody>
          {data.cash_flows_developer.slice(0, 30).map((cf, i) => (
            <tr key={i}>
              <td>{i}</td>
              <td>{formatNum(cf)}</td>
              <td>{formatNum(data.cash_flows_host[i] ?? 0)}</td>
              <td>{formatNum(data.host_payment[i] ?? 0)}</td>
              <td>{formatNum(data.bill_savings[i] ?? 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
