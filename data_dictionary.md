# Bluestock Mutual Fund Analytics
## Data Dictionary

**Project:** Mutual Fund Analytics – Data Cleaning and SQL Database Design  
**Intern:** Shifa Khanum  
**Date:** 22 December 2026  
**Database:** SQLite (`bluestock_mf.db`)

---

## 1. Project Overview

This project involves cleaning, validating, organizing and analyzing mutual fund datasets.

The database uses a relational star-schema design consisting of:
- Dimension tables: `dim_fund`, `dim_date`
- Fact tables: `fact_nav`, `fact_transactions`, `fact_performance`, `fact_aum`
- Supporting tables: `portfolio_holdings`, `benchmark_indices`, `monthly_sip_inflows`, `category_inflows`, `industry_folio_count`

The cleaned datasets are stored in the `data/processed/` directory.

## 2. Dimension Tables

### 2.1 dim_fund

**Purpose:** Stores mutual fund scheme details and classification information.

| Column | Data Type | Description |
|---|---|---|
| fund_key | INTEGER | Primary key identifying each fund |
| amfi_code | INTEGER | Unique AMFI scheme code |
| fund_house | TEXT | Mutual fund company or fund house |
| scheme_name | TEXT | Name of the mutual fund scheme |
| category | TEXT | Broad fund category |
| sub_category | TEXT | Specific fund sub-category |
| plan | TEXT | Direct or Regular plan |
| launch_date | TEXT | Scheme launch date |
| benchmark | TEXT | Benchmark index of the scheme |
| expense_ratio_pct | REAL | Annual expense ratio in percentage |
| exit_load_pct | REAL | Exit load percentage |
| min_sip_amount | REAL | Minimum SIP investment amount |
| min_lumpsum_amount | REAL | Minimum lump-sum investment |
| fund_manager | TEXT | Name of the fund manager |
| risk_category | TEXT | Risk classification |
| sebi_category_code | TEXT | SEBI category identifier |

### 2.2 dim_date

**Purpose:** Stores calendar information used for date-based analysis.

| Column | Data Type | Description |
|---|---|---|
| date_key | INTEGER | Primary key in YYYYMMDD format |
| full_date | TEXT | Complete date in YYYY-MM-DD format |
| year | INTEGER | Calendar year |
| month | INTEGER | Month number |
| day | INTEGER | Day of the month |
| quarter | INTEGER | Calendar quarter |
| month_name | TEXT | Name of the month |
| day_name | TEXT | Name of the weekday |

## 3. Fact Tables

### 3.1 fact_nav

**Purpose:** Stores historical Net Asset Value records for mutual fund schemes.

| Column | Data Type | Description |
|---|---|---|
| nav_id | INTEGER | Primary key |
| fund_key | INTEGER | Foreign key referencing dim_fund |
| date_key | INTEGER | Foreign key referencing dim_date |
| nav | REAL | Net Asset Value of the scheme |

**Validation:** NAV must be greater than zero. Each fund has at most one NAV record per date.

### 3.2 fact_transactions

**Purpose:** Stores investor mutual fund transaction information.

| Column | Data Type | Description |
|---|---|---|
| transaction_id | INTEGER | Primary key |
| investor_id | TEXT | Unique investor identifier in source data |
| fund_key | INTEGER | Foreign key referencing dim_fund |
| date_key | INTEGER | Foreign key referencing dim_date |
| transaction_type | TEXT | SIP, Lumpsum or Redemption |
| amount_inr | REAL | Transaction amount in INR |
| state | TEXT | Investor's state |
| city | TEXT | Investor's city |
| city_tier | TEXT | City classification |
| age_group | TEXT | Investor age group |
| gender | TEXT | Investor gender as supplied in source |
| annual_income_lakh | REAL | Annual income in lakh rupees |
| payment_mode | TEXT | Mode of transaction payment |
| kyc_status | TEXT | Verified or Pending |

**Validation:** Transaction amount must be greater than zero. Transaction types and KYC statuses are standardized.

### 3.3 fact_performance

**Purpose:** Stores mutual fund return and risk-performance metrics.

| Column | Data Type | Description |
|---|---|---|
| performance_id | INTEGER | Primary key |
| fund_key | INTEGER | Unique foreign key referencing dim_fund |
| return_1yr_pct | REAL | One-year return percentage |
| return_3yr_pct | REAL | Three-year return percentage |
| return_5yr_pct | REAL | Five-year return percentage |
| benchmark_3yr_pct | REAL | Benchmark three-year return |
| alpha | REAL | Excess return relative to benchmark |
| beta | REAL | Market sensitivity measure |
| sharpe_ratio | REAL | Risk-adjusted return measure |
| sortino_ratio | REAL | Downside-risk-adjusted return measure |
| std_dev_ann_pct | REAL | Annualized standard deviation |
| max_drawdown_pct | REAL | Maximum observed percentage decline |
| aum_crore | REAL | Assets under management in crore |
| expense_ratio_pct | REAL | Expense ratio percentage |
| morningstar_rating | REAL | Morningstar rating |
| risk_grade | TEXT | Risk grade classification |
| anomaly_flag | INTEGER | Indicates whether an anomaly was detected |
| anomaly_reason | TEXT | Explanation of detected anomaly, if any |

**Validation:** Expense ratio must be between 0.1% and 2.5%. Ratings must be within the valid 1–5 range. Anomaly checks were performed during cleaning.

### 3.4 fact_aum

**Purpose:** Stores Assets Under Management information by fund house and date.

| Column | Data Type | Description |
|---|---|---|
| aum_id | INTEGER | Primary key |
| date_key | INTEGER | Foreign key referencing dim_date |
| fund_house | TEXT | Mutual fund company |
| aum_lakh_crore | REAL | AUM in lakh crore |
| aum_crore | REAL | AUM in crore |
| num_schemes | INTEGER | Number of schemes managed by the fund house |

## 4. Supporting Tables

### 4.1 portfolio_holdings

**Purpose:** Stores underlying stock holdings of mutual fund portfolios.

| Column | Data Type | Description |
|---|---|---|
| amfi_code | INTEGER | AMFI scheme code |
| stock_symbol | TEXT | Stock market symbol |
| stock_name | TEXT | Company or stock name |
| sector | TEXT | Industry sector |
| weight_pct | REAL | Portfolio allocation percentage |
| market_value_cr | REAL | Market value in crore |
| current_price_inr | REAL | Current stock price in INR |
| portfolio_date | TEXT | Portfolio reporting date |

### 4.2 benchmark_indices

**Purpose:** Stores benchmark index closing values.

| Column | Data Type | Description |
|---|---|---|
| date | TEXT | Observation date |
| index_name | TEXT | Benchmark index name |
| close_value | REAL | Closing index value |

### 4.3 monthly_sip_inflows

**Purpose:** Tracks monthly Systematic Investment Plan inflows.

| Column | Data Type | Description |
|---|---|---|
| month | TEXT | Reporting month |
| sip_inflow_crore | REAL | Monthly SIP inflow in crore |
| active_sip_accounts_crore | REAL | Active SIP accounts in crore |
| new_sip_accounts_lakh | REAL | New SIP accounts in lakh |
| sip_aum_lakh_crore | REAL | SIP AUM in lakh crore |
| yoy_growth_pct | REAL | Year-over-year growth percentage |

**Note:** Missing YoY growth values for January–December 2022 were retained because prior-year comparison data was unavailable.

### 4.4 category_inflows

**Purpose:** Stores monthly net inflows across mutual fund categories.

| Column | Data Type | Description |
|---|---|---|
| month | TEXT | Reporting month |
| category | TEXT | Mutual fund category |
| net_inflow_crore | REAL | Net inflow in crore |

### 4.5 industry_folio_count

**Purpose:** Tracks industry-wide mutual fund folio counts.

| Column | Data Type | Description |
|---|---|---|
| month | TEXT | Reporting month |
| total_folios_crore | REAL | Total folios in crore |
| equity_folios_crore | REAL | Equity folios in crore |
| debt_folios_crore | REAL | Debt folios in crore |
| hybrid_folios_crore | REAL | Hybrid folios in crore |
| others_folios_crore | REAL | Other-category folios in crore |

## 5. Data Cleaning and Validation

The following cleaning operations were performed:

1. Parsed date columns into standardized YYYY-MM-DD format.
2. Standardized transaction types to SIP, Lumpsum and Redemption.
3. Standardized KYC status values.
4. Converted numerical columns into appropriate numeric types.
5. Validated transaction amounts to ensure values were greater than zero.
6. Validated NAV values to ensure they were greater than zero.
7. Checked and removed duplicate NAV observations where applicable.
8. Sorted NAV records by AMFI code and date.
9. Checked expense ratios against the 0.1%–2.5% validation range.
10. Checked scheme-performance data for anomalies.
11. Preserved missing YoY growth values where historical comparison data was unavailable.

## 6. Database Relationships

The database follows a star-schema structure.

- `dim_fund` connects to `fact_nav`, `fact_transactions` and `fact_performance`.
- `dim_date` connects to `fact_nav`, `fact_transactions` and `fact_aum`.
- `fact_aum` stores fund-house-level AUM observations.
- Supporting tables store additional portfolio, benchmark, SIP and industry information.

Primary keys and foreign keys maintain referential integrity.

## 7. Data Sources

The database was developed using the 10 supplied raw CSV datasets:

1. Investor Transactions
2. Portfolio Holdings
3. Benchmark Indices
4. Fund Master
5. NAV History
6. AUM by Fund House
7. Monthly SIP Inflows
8. Category Inflows
9. Industry Folio Count
10. Scheme Performance

## 8. Final Dataset Summary

| Dataset | Records |
|---|---:|
| Investor Transactions | 32,778 |
| Portfolio Holdings | 322 |
| Benchmark Indices | 8,050 |
| Fund Master | 40 |
| NAV History | 46,000 |
| AUM by Fund House | 90 |
| Monthly SIP Inflows | 48 |
| Category Inflows | 144 |
| Industry Folio Count | 21 |
| Scheme Performance | 40 |
| **Total** | **93,533** |

**Database integrity check:** Passed.

**Foreign key validation:** No violations detected.

---

**End of Data Dictionary**