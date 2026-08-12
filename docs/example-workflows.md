# Example Workflows

Start the API first:

```bash
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
```

## Evaluate a single-owner project

```bash
curl -s -X POST http://127.0.0.1:9000/ppa/single-owner/compute \
  -H 'content-type: application/json' -d '{
    "analysis_years": 25,
    "discount_rate": 0.07,
    "capex": 1000000,
    "fixed_om": 10000,
    "om_escalation": 0.02,
    "insurance_rate": 0.005,
    "energy_year1_kwh": 2000000,
    "degradation": 0.005,
    "ppa_price_y1": 0.06,
    "ppa_escalation": 0.02,
    "tax_rate": 0.21,
    "macrs_class_years": 5,
    "itc_fraction": 0.30,
    "debt_fraction": 0.5,
    "debt_rate": 0.05,
    "debt_term": 18
  }' | python -m json.tool
```

Returns `npv`, `irr`, `lcoe`, `payback_years`, `dscr` and the full annual series.

## Solve for the contract price that hits a target return

Replace `ppa_price_y1` with `target_irr`:

```bash
curl -s -X POST http://127.0.0.1:9000/ppa/single-owner/solve-ppa \
  -H 'content-type: application/json' -d '{
    "capex": 1000000, "energy_year1_kwh": 2000000,
    "fixed_om": 10000, "itc_fraction": 0.30,
    "debt_fraction": 0.5, "debt_rate": 0.05, "debt_term": 18,
    "target_irr": 0.12
  }' | python -m json.tool
```

**Always check `converged`.** When it is `false` the target is unreachable
between `ppa_price_y1_min` and `ppa_price_y1_max`, and `ppa_price_y1_solved` is
only the closest price sampled — `achieved_irr` tells you how close.

## Size debt to a coverage covenant

Let the DSCR set the debt rather than a fixed gearing:

```json
{
  "capex": 1000000, "energy_year1_kwh": 2000000, "ppa_price_y1": 0.06,
  "ppa_escalation": 0.02, "fixed_om": 10000, "om_escalation": 0.02,
  "debt_rate": 0.05, "debt_term": 18,
  "size_debt_to_dscr": true, "debt_sculpt": true, "target_dscr": 1.35
}
```

`debt_amount` comes back sized to the covenant, and every year of `dscr` inside
the debt term sits at 1.35.

## Price against an hourly shape

```json
{
  "capex": 1000000, "energy_year1_kwh": 2000000, "ppa_price_y1": 0.06,
  "revenue_mode": "hourly",
  "hourly_prices_y1": [ "...8760 values..." ],
  "hourly_energy_kwh_y1": [ "...8760 values..." ],
  "hourly_escalation": 0.02
}
```

Both arrays are required and must be exactly 8760 long. `ppa_price` comes back as
the generation-weighted average price for each year.

## Compare two ownership structures

Post the same project economics to `/ppa/leveraged-flip/compute` and
`/ppa/all-equity-flip/compute` with identical `tax_equity_investment` and sharing
ratios, then compare `irr_sponsor`. The difference is what the leverage is worth
to the sponsor — and `dscr` on the leveraged result tells you whether a lender
would accept it.
