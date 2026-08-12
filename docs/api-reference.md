# API Reference

*Generated from the FastAPI schema by `scripts/generate_api_docs.py`. Do not edit
by hand -- run `uv run python scripts/generate_api_docs.py` after changing a model.*

Every endpoint takes a JSON body and returns JSON. Field constraints below are
enforced by the API: a request that violates one gets a `422` with the offending
field named, rather than a result computed from bad inputs.


## `POST /btm/commercial/compute`

### Request — `CommercialRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `replacement_cost` | float | `0.0` | ≥ 0.0 | Inverter or battery replacement cost ($), incurred once |
| `replacement_year` | int | `0` | ≥ 0.0 | Year the replacement cost falls; 0 disables it |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `retail_rate_y1` | float | **required** | ≥ 0.0 | Retail rate displaced by self-consumption in year 1 ($/kWh) |
| `retail_rate_escalation` | float | `0.025` |  | Annual escalation of the retail rate (fraction) |
| `self_consumption_fraction` | float | `0.7` | ≥ 0.0, ≤ 1.0 | Share of generation consumed on site; the remainder is exported |
| `export_rate_y1` | float | `0.0` | ≥ 0.0 | Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. |
| `export_rate_escalation` | float | `0.0` |  | Annual fractional escalation of the export compensation rate |
| `annual_load_kwh_y1` | float | `0.0` | ≥ 0.0 | Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. |
| `load_escalation` | float | `0.0` |  | Annual fractional growth in site consumption |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `upfront_rebate` | float | `0.0` | ≥ 0.0 | Rebate received at close ($), reducing the net cost |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |
| `size_debt_to_dscr` | bool | `False` |  | Size debt to the present value of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. |
| `target_dscr` | float | `1.3` | ≥ 1.0 | Target debt service coverage ratio for sizing and sculpting |

### Response — `CommercialResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure |
| `payback_years` | float? | **required** |  | Years until cumulative equity cash flow turns non-negative; null if never |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |
| `cash_flows` | list[float] | **required** |  | After-tax cash flow to the system owner by year, index 0 = purchase |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `self_consumed_kwh` | list[float] | **required** |  | Generation consumed on site by year, displacing retail purchases |
| `exported_kwh` | list[float] | **required** |  | Generation exported by year, compensated at the export rate |
| `bill_savings` | list[float] | **required** |  | Avoided electricity cost ($); taxable, since it reduces a deductible expense |
| `operating_cost` | list[float] | **required** |  | O&M and any equipment replacement by year ($) |
| `depreciation` | list[float] | **required** |  | Depreciation deduction by year ($) |
| `interest` | list[float] | **required** |  | Debt interest by year ($) |
| `taxes` | list[float] | **required** |  | Total tax (federal plus state) by year; never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS divided by debt service, by year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |

## `POST /btm/residential/compute`

### Request — `ResidentialRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `replacement_cost` | float | `0.0` | ≥ 0.0 | Inverter or battery replacement cost ($), incurred once |
| `replacement_year` | int | `0` | ≥ 0.0 | Year the replacement cost falls; 0 disables it |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `retail_rate_y1` | float | **required** | ≥ 0.0 | Retail rate displaced by self-consumption in year 1 ($/kWh) |
| `retail_rate_escalation` | float | `0.025` |  | Annual escalation of the retail rate (fraction) |
| `self_consumption_fraction` | float | `0.7` | ≥ 0.0, ≤ 1.0 | Share of generation consumed on site; the remainder is exported |
| `export_rate_y1` | float | `0.0` | ≥ 0.0 | Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. |
| `export_rate_escalation` | float | `0.0` |  | Annual fractional escalation of the export compensation rate |
| `annual_load_kwh_y1` | float | `0.0` | ≥ 0.0 | Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. |
| `load_escalation` | float | `0.0` |  | Annual fractional growth in site consumption |
| `upfront_rebate` | float | `0.0` | ≥ 0.0 | Upfront rebate received at close ($) |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Residential clean energy credit (IRC 25D) as a fraction of cost |
| `annual_tax_capacity` | float | `1000000000.0` | ≥ 0.0 | Federal tax the household owes each year. The residential ITC is non-refundable, so this caps how much of it can be realised annually. The default is effectively unlimited; set a real figure for a realistic result. |
| `itc_claim_years` | int | `10` | ≥ 1.0 | Years over which the carried-forward credit may still be claimed |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `loan_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of cost financed by a consumer loan |
| `loan_rate` | float | `0.06` | ≥ 0.0 | Annual consumer loan interest rate (fraction) |
| `loan_term` | int | `0` | ≥ 0.0 | Consumer loan tenor in years |

### Response — `ResidentialResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Cost per kWh generated; compare against the retail rate |
| `payback_years` | float? | **required** |  | Years until cumulative equity cash flow turns non-negative; null if never |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |
| `cash_flows` | list[float] | **required** |  | After-tax cash flow to the system owner by year, index 0 = purchase |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `self_consumed_kwh` | list[float] | **required** |  | Generation consumed on site by year, displacing retail purchases |
| `exported_kwh` | list[float] | **required** |  | Generation exported by year, compensated at the export rate |
| `bill_savings` | list[float] | **required** |  | Avoided electricity cost by year ($): self-consumption at the retail rate plus exports at the export rate |
| `operating_cost` | list[float] | **required** |  | O&M and any equipment replacement by year ($) |
| `loan_payment` | list[float] | **required** |  | Level loan payment by year ($) |
| `itc_realised` | list[float] | **required** |  | Credit actually claimed each year, limited by annual_tax_capacity |
| `itc_unused` | float | **required** |  | Credit still unclaimed at the end of itc_claim_years ($) |
| `loan_amount` | float | **required** |  | Loan principal drawn at close ($) |

## `POST /btm/third-party/compute`

### Request — `ThirdPartyRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `replacement_cost` | float | `0.0` | ≥ 0.0 | Inverter or battery replacement cost ($), incurred once |
| `replacement_year` | int | `0` | ≥ 0.0 | Year the replacement cost falls; 0 disables it |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `retail_rate_y1` | float | **required** | ≥ 0.0 | Retail rate displaced by self-consumption in year 1 ($/kWh) |
| `retail_rate_escalation` | float | `0.025` |  | Annual escalation of the retail rate (fraction) |
| `self_consumption_fraction` | float | `0.7` | ≥ 0.0, ≤ 1.0 | Share of generation consumed on site; the remainder is exported |
| `export_rate_y1` | float | `0.0` | ≥ 0.0 | Compensation for exported generation ($/kWh). Equal to the retail rate under full net metering, lower under net billing, 0 where export is uncompensated. |
| `export_rate_escalation` | float | `0.0` |  | Annual fractional escalation of the export compensation rate |
| `annual_load_kwh_y1` | float | `0.0` | ≥ 0.0 | Site consumption in year 1 (kWh); caps self-consumption. 0 disables the cap. |
| `load_escalation` | float | `0.0` |  | Annual fractional growth in site consumption |
| `host_payment_mode` | 'lease' | 'ppa' | `ppa` |  | lease = fixed annual payment; ppa = per-kWh on actual generation |
| `lease_payment_y1` | float | `0.0` | ≥ 0.0 | Lease payment in year 1 ($) |
| `lease_escalation` | float | `0.0` |  | Annual fractional escalation of the lease payment |
| `ppa_price_y1` | float | `0.0` | ≥ 0.0 | Host price per kWh in year 1 |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of the contract price |
| `contract_term` | int | `20` | ≥ 1.0 | Years the host pays the developer |
| `buyout_value` | float | `0.0` | ≥ 0.0 | Host buyout of the system at the end of the contract ($) |
| `host_is_taxable` | bool | `False` |  | True for a commercial host, whose net benefit is taxable income |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |

### Response — `ThirdPartyResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv_developer` | float | **required** |  | Developer NPV at discount_rate ($) |
| `irr_developer` | float? | **required** |  | Developer IRR (fraction) |
| `npv_host` | float | **required** |  | Host NPV at discount_rate ($): bill savings less payments to the developer |
| `irr_host` | float? | **required** |  | Host IRR (fraction); usually null, since a host contributes no capital and its cash flow never turns negative |
| `host_lcoe` | float | **required** |  | What the host effectively pays per kWh; compare against its retail rate |
| `payback_years_developer` | float? | **required** |  | Years until cumulative developer cash flow turns non-negative |
| `payback_years_host` | float? | **required** |  | Years until cumulative host cash flow turns non-negative |
| `cash_flows_developer` | list[float] | **required** |  | Developer cash flow by year ($) |
| `cash_flows_host` | list[float] | **required** |  | Host cash flow by year ($): savings less payments, taxed if host_is_taxable |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `self_consumed_kwh` | list[float] | **required** |  | Generation consumed on site by year, displacing retail purchases |
| `exported_kwh` | list[float] | **required** |  | Generation exported by year, compensated at the export rate |
| `bill_savings` | list[float] | **required** |  | Avoided electricity cost by year ($): self-consumption at the retail rate plus exports at the export rate |
| `host_payment` | list[float] | **required** |  | What the host pays the developer by year ($) |
| `depreciation` | list[float] | **required** |  | Depreciation deduction by year ($) |
| `interest` | list[float] | **required** |  | Debt interest by year ($) |
| `taxes_developer` | list[float] | **required** |  | Developer total tax by year ($); never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS divided by debt service, by year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |

## `POST /ppa/all-equity-flip/compute`

### Request — `AllEquityFlipRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for the land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `ppa_price_y1` | float | **required** | ≥ 0.0 | Contract price in year 1 ($/kWh) |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of the contract price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `itc_alloc_te_fraction` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Share of the ITC allocated to tax equity |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `tax_equity_investment` | float | **required** | ≥ 0.0 | Dollars contributed by tax equity at close |
| `cash_share_preflip_te` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Tax equity share of distributable cash before the flip |
| `taxable_share_preflip_te` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Tax equity share of taxable income and loss before the flip |
| `cash_share_postflip_te` | float | `0.05` | ≥ 0.0, ≤ 1.0 | Tax equity share of distributable cash after the flip |
| `taxable_share_postflip_te` | float | `0.05` | ≥ 0.0, ≤ 1.0 | Tax equity share of taxable income and loss after the flip |
| `deficit_restoration_te` | float | `0.0` | ≥ 0.0 | Tax equity deficit restoration obligation ($): how far its capital account may go negative before loss allocations are suspended |
| `deficit_restoration_sponsor` | float | `0.0` | ≥ 0.0 | Sponsor deficit restoration obligation ($) |
| `target_irr_te` | float | `0.07` | ≥ -0.99 | Tax equity IRR that triggers the flip |
| `max_flip_year` | int | `15` | ≥ 1.0 | Latest year the flip may occur if the target IRR is never met |

### Response — `AllEquityFlipResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `flip_year` | int | **required** |  | Last year of the pre-flip sharing ratios; allocations switch the following year |
| `lcoe` | float | **required** |  | Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure |
| `irr_tax_equity` | float? | **required** |  | Tax equity IRR over the full horizon (fraction) |
| `irr_sponsor` | float? | **required** |  | Sponsor IRR over the full horizon (fraction) |
| `npv_tax_equity` | float | **required** |  | Tax equity NPV at discount_rate ($) |
| `npv_sponsor` | float | **required** |  | Sponsor NPV at discount_rate ($) |
| `cash_flows_tax_equity` | list[float] | **required** |  | Tax equity cash flow by year, including distributions, tax effects and credits |
| `cash_flows_sponsor` | list[float] | **required** |  | Sponsor cash flow by year, including distributions, tax effects and credits |
| `payback_years_tax_equity` | float? | **required** |  | Years until cumulative tax equity cash flow turns non-negative; null if never |
| `payback_years_sponsor` | float? | **required** |  | Years until cumulative sponsor cash flow turns non-negative; null if never |

## `POST /ppa/community-solar/compute`

### Request — `CommunitySolarRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for the land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `subscriber_price_y1` | float | **required** | ≥ 0.0 | Weighted average subscriber rate in year 1 ($/kWh) |
| `subscriber_price_escalation` | float | `0.0` |  | Annual fractional escalation of the subscriber rate |
| `subscribed_fraction` | float | `0.95` | ≥ 0.0, ≤ 1.0 | Fraction of generation under subscription; the remainder earns unsubscribed_price_y1 |
| `unsubscribed_price_y1` | float | `0.0` | ≥ 0.0 | $/kWh earned on unsubscribed output (e.g. wholesale) |
| `unsubscribed_price_escalation` | float | `0.0` |  | Annual fractional escalation of the unsubscribed rate |
| `subscriber_count` | int | `0` | ≥ 0.0 | Number of subscribers |
| `upfront_payment_per_subscriber` | float | `0.0` | ≥ 0.0 | One-off payment each subscriber makes at close ($) |
| `annual_fixed_payment_per_subscriber` | float | `0.0` | ≥ 0.0 | Fixed annual charge per subscriber ($), on top of the per-kWh rate |
| `annual_fixed_payment_escalation` | float | `0.0` |  | Annual fractional escalation of the fixed subscriber charge |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |

### Response — `CommunitySolarResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure |
| `cash_flows_equity` | list[float] | **required** |  | After-tax equity cash flow by year, index 0 = close |
| `taxes` | list[float] | **required** |  | Total tax (federal plus state) by year; never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS divided by debt service, by year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |
| `payback_years` | float? | **required** |  | Years until cumulative equity cash flow turns non-negative; null if never |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |

## `POST /ppa/leveraged-flip/compute`

### Request — `LeveragedFlipRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for the land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `ppa_price_y1` | float | **required** | ≥ 0.0 | Contract price in year 1 ($/kWh) |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of the contract price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `debt_fraction` | float | `0.5` | ≥ 0.0, ≤ 0.95 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.06` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `18` | ≥ 0.0 | Debt tenor in years |
| `debt_sculpt` | bool | `False` |  | Shape debt service to the CFADS profile instead of level amortisation |
| `size_debt_to_dscr` | bool | `False` |  | Size debt to the PV of CFADS/target_dscr instead of debt_fraction |
| `target_dscr` | float | `1.3` | ≥ 1.0 | Target debt service coverage ratio for sizing and sculpting |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `upfront_fee_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Upfront financing fee as a fraction of the debt amount, funded by equity at close |
| `dsra_months` | int | `0` | ≥ 0.0 | Debt service reserve funded at COD, in months of first-year debt service; released at the end of the debt term |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `itc_alloc_te_fraction` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Share of the ITC allocated to tax equity |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `tax_equity_investment` | float | **required** | ≥ 0.0 | Dollars invested by tax equity at close |
| `cash_share_preflip_te` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Tax equity share of distributable cash before the flip |
| `taxable_share_preflip_te` | float | `0.99` | ≥ 0.0, ≤ 1.0 | Tax equity share of taxable income and loss before the flip |
| `cash_share_postflip_te` | float | `0.05` | ≥ 0.0, ≤ 1.0 | Tax equity share of distributable cash after the flip |
| `taxable_share_postflip_te` | float | `0.05` | ≥ 0.0, ≤ 1.0 | Tax equity share of taxable income and loss after the flip |
| `deficit_restoration_te` | float | `0.0` | ≥ 0.0 | Tax equity deficit restoration obligation ($): how far its capital account may go negative before loss allocations are suspended |
| `deficit_restoration_sponsor` | float | `0.0` | ≥ 0.0 | Sponsor deficit restoration obligation ($) |
| `target_irr_te` | float | `0.07` | ≥ -0.99 | Tax equity IRR that triggers the flip |
| `max_flip_year` | int | `15` | ≥ 1.0 | Latest year the flip may occur if the target IRR is never met |

### Response — `LeveragedFlipResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `flip_year` | int | **required** |  | Last year of the pre-flip sharing ratios; allocations switch the following year |
| `lcoe` | float | **required** |  | Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure |
| `irr_tax_equity` | float? | **required** |  | Tax equity IRR over the full horizon (fraction) |
| `irr_sponsor` | float? | **required** |  | Sponsor IRR over the full horizon (fraction) |
| `npv_tax_equity` | float | **required** |  | Tax equity NPV at discount_rate ($) |
| `npv_sponsor` | float | **required** |  | Sponsor NPV at discount_rate ($) |
| `cash_flows_tax_equity` | list[float] | **required** |  | Tax equity cash flow by year, including distributions, tax effects and credits |
| `cash_flows_sponsor` | list[float] | **required** |  | Sponsor cash flow by year, including distributions, tax effects and credits |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS divided by debt service, by year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |
| `payback_years_tax_equity` | float? | **required** |  | Years until cumulative tax equity cash flow turns non-negative; null if never |
| `payback_years_sponsor` | float? | **required** |  | Years until cumulative sponsor cash flow turns non-negative; null if never |

## `POST /ppa/merchant/compute`

### Request — `MerchantRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for the land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `price_y1` | float | **required** | ≥ 0.0 | Market price $/kWh in year 1 |
| `price_escalation` | float | `0.0` |  | Annual fractional escalation of the market price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `curtailment_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. |
| `curtailment_compensation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of curtailed energy the offtaker pays for anyway |
| `capacity_kw` | float | `0.0` | ≥ 0.0 | Contracted capacity (kW) |
| `capacity_payment_per_kw_year` | float | `0.0` | ≥ 0.0 | Capacity payment ($/kW-year); paid for availability, not output |
| `capacity_payment_escalation` | float | `0.0` |  | Annual fractional escalation of the capacity payment |
| `capacity_payment_years` | int | `0` | ≥ 0.0 | Years capacity payments are received; 0 means the full horizon |
| `ancillary_prices_y1` | list[float]? |  |  | Year-1 price for each ancillary market ($/kW-year) |
| `ancillary_quantities_kw` | list[float]? |  |  | Capacity committed to each ancillary market (kW) |
| `ancillary_escalations` | list[float]? |  |  | Annual escalation for each ancillary market (fraction) |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |
| `debt_sculpt` | bool | `False` |  | Shape debt service to the CFADS profile instead of level amortisation |
| `size_debt_to_dscr` | bool | `False` |  | Size debt to the PV of CFADS/target_dscr instead of debt_fraction |
| `target_dscr` | float | `1.3` | ≥ 1.0 | Target debt service coverage ratio for sizing and sculpting |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |
| `upfront_fee_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Upfront financing fee as a fraction of the debt amount, funded by equity at close |
| `dsra_months` | int | `0` | ≥ 0.0 | Debt service reserve funded at COD, in months of first-year debt service; released at the end of the debt term |

### Response — `MerchantResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Unlevered after-tax levelised cost of energy ($/kWh); independent of capital structure |
| `cash_flows_equity` | list[float] | **required** |  | After-tax equity cash flow by year, index 0 = close |
| `taxes` | list[float] | **required** |  | Total tax (federal plus state) by year; never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS divided by debt service, by year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `capacity_revenue` | list[float] | **required** |  | Capacity payments by year ($); paid for availability, so they do not degrade with the array |
| `ancillary_revenue` | list[float] | **required** |  | Ancillary service revenue by year ($), summed across markets |
| `payback_years` | float? | **required** |  | Years until cumulative equity cash flow turns non-negative; null if never |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |

## `POST /ppa/sale-leaseback/compute`

### Request — `SaleLeasebackRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost in year-1 dollars ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as a fraction of capex; added to the assessed and depreciable basis |
| `sale_price` | float | **required** | ≥ 0.0 | Asset sale price to lessor at COD |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M in year-1 dollars ($/year) |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh of generation) |
| `om_escalation` | float | `0.0` |  | Annual escalation applied to fixed O&M, property tax and insurance (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as a fraction of capex plus sales tax |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as a fraction of capex plus sales tax |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for the land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional decline in generation |
| `ppa_price_y1` | float | **required** | ≥ 0.0 | Contract price in year 1 ($/kWh) |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of the contract price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `lease_payment_y1` | float | **required** | ≥ 0.0 | Lease payment in year 1 ($) |
| `lease_escalation` | float | `0.0` |  | Annual fractional escalation of the lease payment |
| `lease_term` | int | `15` | ≥ 1.0 | Lease tenor in years; payments stop after this year |
| `residual_value` | float | `0.0` | ≥ 0.0 | Asset value realised by the lessor at the end of the lease term ($) |
| `residual_paid_by_lessee` | bool | `False` |  | True if the lessee exercises a purchase option at residual_value |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `tax_lessee` | bool | `True` |  | Tax the lessee's operating income, deducting lease payments and O&M. Set False for a pre-tax lessee cash view. |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life. 3/5/7/10-year use 200% declining balance, 15/20-year use 150%, all half-year convention. |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.3` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months, used to accrue IDC on a linear draw |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate applied to the drawn construction balance |

### Response — `SaleLeasebackResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `lcoe_lessee` | float | **required** |  | The lessee's cost per kWh: build cost net of sale proceeds, O&M and lease payments over delivered generation |
| `irr_lessor` | float? | **required** |  | Lessor IRR over the full horizon (fraction) |
| `irr_lessee` | float? | **required** |  | Lessee IRR (fraction); null when the cash flow never changes sign, which happens whenever the sale proceeds cover the build cost |
| `npv_lessor` | float | **required** |  | Lessor NPV at discount_rate ($) |
| `npv_lessee` | float | **required** |  | Lessee NPV at discount_rate ($) |
| `cash_flows_lessor` | list[float] | **required** |  | Lessor cash flow: sale price out, after-tax lease receipts, depreciation shield, ITC and residual |
| `cash_flows_lessee` | list[float] | **required** |  | Lessee cash flow: build cost, sale proceeds net of tax on gain, then after-tax operating cash |
| `payback_years_lessor` | float? | **required** |  | Years until cumulative lessor cash flow turns non-negative; null if never |
| `payback_years_lessee` | float? | **required** |  | Years until cumulative lessee cash flow turns non-negative; null if never |

## `POST /ppa/single-owner/compute`

### Request — `PPASingleOwnerRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as fraction of capex |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M ($/year) in year 1 |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh) |
| `om_escalation` | float | `0.0` |  | Annual escalation for O&M (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as fraction of capex |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as fraction of capex |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional degradation |
| `ppa_price_y1` | float | **required** | ≥ 0.0 | $ / kWh in year 1 |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of PPA price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `curtailment_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. |
| `curtailment_compensation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of curtailed energy the offtaker pays for anyway |
| `capacity_kw` | float | `0.0` | ≥ 0.0 | Contracted capacity (kW) |
| `capacity_payment_per_kw_year` | float | `0.0` | ≥ 0.0 | Capacity payment ($/kW-year); paid for availability, not output |
| `capacity_payment_escalation` | float | `0.0` |  | Annual fractional escalation of the capacity payment |
| `capacity_payment_years` | int | `0` | ≥ 0.0 | Years capacity payments are received; 0 means the full horizon |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |
| `debt_sculpt` | bool | `False` |  | Enable DSCR-based debt sculpting |
| `size_debt_to_dscr` | bool | `False` |  | Size debt to the PV of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. |
| `target_dscr` | float | `1.3` | ≥ 1.0 | Target DSCR for sizing and sculpting |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months for IDC calculation |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate for IDC |
| `upfront_fee_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Upfront financing fee as % of debt |
| `dsra_months` | int | `0` | ≥ 0.0 | Debt service reserve account funding at COD in months of debt service |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life in years |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `pbi_per_kwh` | float | `0.0` | ≥ 0.0 | Production-based incentive ($/kWh), applied to energy in first pbi_years |
| `pbi_years` | int | `0` | ≥ 0.0 | Number of years to apply PBI (0 = none) |
| `pbi_escalation` | float | `0.0` |  | Annual escalation for PBI (fraction) |
| `salvage_value` | float | `0.0` | ≥ 0.0 | Terminal salvage value ($) in final analysis year |

### Response — `PPASingleOwnerResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Unlevered after-tax LCOE ($/kWh); independent of capital structure |
| `cash_flows_equity` | list[float] | **required** |  | After-tax equity cash flow by year, index 0 = close |
| `cash_flows_project` | list[float] | **required** |  | Unlevered project cash flow: excludes debt service and the interest tax shield |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `ppa_price` | list[float] | **required** |  | Effective price by year ($/kWh); a generation-weighted average in tou and hourly modes |
| `depreciation` | list[float] | **required** |  | Depreciation deduction by year ($) |
| `interest` | list[float] | **required** |  | Debt interest by year ($) |
| `taxes` | list[float] | **required** |  | Levered total tax (federal + state), never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS / debt service per year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |
| `capacity_revenue` | list[float] | **required** |  | Capacity payments by year ($); paid for availability, so they do not degrade with the array |
| `payback_years` | float? | **required** |  | Years to recover the equity investment; null if never recovered |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |

## `POST /ppa/single-owner/solve-ppa`

Solution mode: given target_irr, solve for the PPA price (year 1 $/kWh) that achieves it. Uses revenue_mode='simple'.

### Request — `PPASingleOwnerSolveRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `analysis_years` | int | `25` | ≥ 1.0 | Analysis horizon in years; cash flow arrays are indexed 0..analysis_years |
| `discount_rate` | float | `0.07` | ≥ -0.99 | Nominal after-tax discount rate used for NPV, LCOE and discounted payback (fraction) |
| `capex` | float | **required** | ≥ 0.0 | Total installed cost ($) |
| `sales_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Sales/use tax as fraction of capex |
| `fixed_om` | float | `0.0` | ≥ 0.0 | Annual fixed O&M ($/year) in year 1 |
| `var_om_per_kwh` | float | `0.0` | ≥ 0.0 | Variable O&M ($/kWh) |
| `om_escalation` | float | `0.0` |  | Annual escalation for O&M (fraction) |
| `property_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual property tax as fraction of capex |
| `insurance_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Annual insurance as fraction of capex |
| `land_lease_y1` | float | `0.0` | ≥ 0.0 | Land lease payment in year 1 ($) |
| `land_lease_escalation` | float | `0.0` |  | Annual escalation for land lease (fraction) |
| `energy_year1_kwh` | float | **required** | ≥ 0.0 | Net generation delivered in year 1 (kWh) |
| `degradation` | float | `0.005` | ≥ 0.0, ≤ 0.2 | Annual fractional degradation |
| `ppa_price_y1` | float? | `0.05` |  | Initial guess or ignored |
| `ppa_escalation` | float | `0.0` |  | Annual fractional escalation of PPA price |
| `revenue_mode` | 'simple' | 'tou' | 'hourly' | `simple` |  | Revenue model: simple\|tou\|hourly |
| `tou_prices_y1` | list[float]? |  |  | Year-1 price for each time-of-use bucket ($/kWh) |
| `tou_shares` | list[float]? |  |  | Fraction of annual generation in each bucket; must sum to 1.0 |
| `tou_escalation` | float | `0.0` |  | Annual escalation applied to every TOU bucket price (fraction) |
| `hourly_prices_y1` | list[float]? |  |  | 8760 hourly prices for year 1 ($/kWh) |
| `hourly_energy_kwh_y1` | list[float]? |  |  | 8760 hourly generation values for year 1 (kWh) |
| `hourly_escalation` | float | `0.0` |  | Annual escalation applied to the hourly price shape (fraction) |
| `curtailment_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of generation curtailed and therefore not delivered. Reduces energy revenue, variable O&M and PTC alike. |
| `curtailment_compensation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Share of curtailed energy the offtaker pays for anyway |
| `capacity_kw` | float | `0.0` | ≥ 0.0 | Contracted capacity (kW) |
| `capacity_payment_per_kw_year` | float | `0.0` | ≥ 0.0 | Capacity payment ($/kW-year); paid for availability, not output |
| `capacity_payment_escalation` | float | `0.0` |  | Annual fractional escalation of the capacity payment |
| `capacity_payment_years` | int | `0` | ≥ 0.0 | Years capacity payments are received; 0 means the full horizon |
| `debt_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Debt as a fraction of total capitalised spend; ignored when size_debt_to_dscr is set |
| `debt_rate` | float | `0.0` | ≥ 0.0 | Annual debt interest rate (fraction) |
| `debt_term` | int | `0` | ≥ 0.0 | Debt tenor in years |
| `debt_sculpt` | bool | `False` |  | Enable DSCR-based debt sculpting |
| `size_debt_to_dscr` | bool | `False` |  | Size debt to the PV of CFADS/target_dscr instead of debt_fraction. Without this, target_dscr does not constrain the debt amount. |
| `target_dscr` | float | `1.3` | ≥ 1.0 | Target DSCR for sizing and sculpting |
| `construction_months` | int | `0` | ≥ 0.0 | Construction duration in months for IDC calculation |
| `construction_interest_rate` | float | `0.0` | ≥ 0.0 | Annual interest rate for IDC |
| `upfront_fee_rate` | float | `0.0` | ≥ 0.0, ≤ 0.1 | Upfront financing fee as % of debt |
| `dsra_months` | int | `0` | ≥ 0.0 | Debt service reserve account funding at COD in months of debt service |
| `tax_rate` | float | `0.21` | ≥ 0.0, ≤ 1.0 | Federal income tax rate (fraction) |
| `state_tax_rate` | float | `0.0` | ≥ 0.0, ≤ 0.2 | State income tax rate (fraction) |
| `state_tax_deductible_from_federal` | bool | `True` |  | Deduct state tax from federal taxable income |
| `macrs_class_years` | 3 | 5 | 7 | 10 | 15 | 20 | `5` |  | MACRS class life in years |
| `bonus_depreciation_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Fraction of the depreciable basis taken as bonus depreciation in year 1; the remainder follows MACRS. Moves deductions forward without creating them. |
| `itc_fraction` | float | `0.0` | ≥ 0.0, ≤ 1.0 | Investment tax credit as a fraction of eligible cost. Mutually exclusive with the PTC. |
| `itc_basis_reduction_fraction` | float | `0.5` | ≥ 0.0, ≤ 1.0 | Fraction of the ITC that reduces the depreciable basis (0.5 under current law) |
| `itc_timing_year0` | bool | `True` |  | Realise the ITC at close (year 0) rather than in year 1 |
| `ptc_per_kwh` | float | `0.0` | ≥ 0.0 | Production tax credit ($/kWh). Mutually exclusive with the ITC. |
| `ptc_years` | int | `0` | ≥ 0.0 | Number of years the PTC is claimed |
| `credit_carryforward` | bool | `True` |  | Carry unused tax credits forward against later federal liability |
| `nol_carryforward` | bool | `True` |  | Carry losses forward to shelter later income. Taxes are never negative either way. |
| `nol_limit_fraction` | float | `0.8` | ≥ 0.0, ≤ 1.0 | Maximum fraction of taxable income a carried loss may shelter in one year |
| `pbi_per_kwh` | float | `0.0` | ≥ 0.0 | Production-based incentive ($/kWh), applied to energy in first pbi_years |
| `pbi_years` | int | `0` | ≥ 0.0 | Number of years to apply PBI (0 = none) |
| `pbi_escalation` | float | `0.0` |  | Annual escalation for PBI (fraction) |
| `salvage_value` | float | `0.0` | ≥ 0.0 | Terminal salvage value ($) in final analysis year |
| `target_irr` | float | **required** | ≥ -0.99 | Target equity IRR (fraction) to solve for |
| `ppa_price_y1_min` | float | `1e-06` | ≥ 0.0 | Lower bound for PPA price search ($/kWh) |
| `ppa_price_y1_max` | float | `2.0` | ≥ 0.0 | Upper bound for PPA price search ($/kWh) |

### Response — `PPASingleOwnerSolveResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `npv` | float | **required** |  | Net present value of the equity cash flow at discount_rate ($) |
| `irr` | float? | **required** |  | Equity internal rate of return (fraction); null when the cash flow never changes sign |
| `lcoe` | float | **required** |  | Unlevered after-tax LCOE ($/kWh); independent of capital structure |
| `cash_flows_equity` | list[float] | **required** |  | After-tax equity cash flow by year, index 0 = close |
| `cash_flows_project` | list[float] | **required** |  | Unlevered project cash flow: excludes debt service and the interest tax shield |
| `energy_kwh` | list[float] | **required** |  | Generation by year (kWh) |
| `ppa_price` | list[float] | **required** |  | Effective price by year ($/kWh); a generation-weighted average in tou and hourly modes |
| `depreciation` | list[float] | **required** |  | Depreciation deduction by year ($) |
| `interest` | list[float] | **required** |  | Debt interest by year ($) |
| `taxes` | list[float] | **required** |  | Levered total tax (federal + state), never negative |
| `debt_service` | list[float] | **required** |  | Total debt service (interest plus principal) by year ($) |
| `dscr` | list[float?] | **required** |  | CFADS / debt service per year; null in years with no debt service |
| `debt_amount` | float | **required** |  | Debt principal drawn at close ($) |
| `capacity_revenue` | list[float] | **required** |  | Capacity payments by year ($); paid for availability, so they do not degrade with the array |
| `payback_years` | float? | **required** |  | Years to recover the equity investment; null if never recovered |
| `discounted_payback_years` | float? | **required** |  | As payback_years, discounting cash flows at discount_rate |
| `ppa_price_y1_solved` | float | **required** |  | PPA price ($/kWh) the solver returned |
| `converged` | bool | **required** |  | False when target_irr is unreachable within the search bounds; ppa_price_y1_solved is then only the closest price sampled, not a solution |
| `achieved_irr` | float? | **required** |  | Equity IRR actually produced by ppa_price_y1_solved |
| `solve_message` | str | **required** |  | Human-readable outcome of the PPA price search |

## `POST /solve`

Solve any model for the price that hits a target return.

The inputs are validated against the chosen model's own request schema, so a
bad body fails the same way it would on that model's compute endpoint.

### Request — `SolveRequest`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `model` | 'single-owner' | 'merchant' | 'community-solar' | 'leveraged-flip' | 'all-equity-flip' | 'sale-leaseback' | 'commercial' | 'third-party' | **required** |  | Which model to solve |
| `target` | float | **required** | ≥ -0.99 | Target return (fraction) for that model's headline IRR |
| `price_min` | float | `1e-06` | ≥ 0.0 | Lower bound of the price search |
| `price_max` | float | `2.0` | > 0.0 | Upper bound of the price search |
| `inputs` | object | **required** |  | A valid request body for the chosen model; its price field is overwritten |

### Response — `SolveResponse`

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `model` | str | **required** |  | The model that was solved |
| `price_field` | str | **required** |  | The input field the solver varied |
| `price_solved` | float | **required** |  | Price the solver returned. Only a solution when converged is true. |
| `metric` | str | **required** |  | The output the solver targeted |
| `target` | float | **required** |  | The value the solver aimed for |
| `achieved_metric` | float? | **required** |  | What that output actually came to at price_solved |
| `converged` | bool | **required** |  | False when the target is unreachable within the search bounds |
| `solve_message` | str | **required** |  | Why the search ended: converged, out of range, or a step discontinuity |
| `result` | object | **required** |  | Full model output at price_solved |

## `GET /health`

Returns `{"status": "ok"}`.

## `GET /`

Returns the service banner and the list of endpoints.
