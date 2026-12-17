# Bluestock Mutual Fund Analytics
## Day 1 – Data Quality Summary

### 1. Dataset Overview

Ten CSV datasets were provided for the project. All ten datasets were successfully loaded using Python Pandas.

### 2. Dataset Inspection

The datasets were inspected using:
- `.shape` – to check rows and columns.
- `.dtypes` – to identify data types.
- `.head()` – to preview records.
- `.isnull().sum()` – to identify missing values.

### 3. Key Findings

- Fund Master contains 40 records and 15 columns.
- NAV History contains 46,000 records and 3 columns.
- Fund Master contains 10 unique fund houses.
- Two main categories were identified: Equity and Debt.
- Twelve sub-categories and five risk categories were identified.
- Fund Master and NAV History contain no duplicate rows.
- No missing values were found in Fund Master or NAV History.
- Monthly SIP Inflows contains 12 missing values in `yoy_growth_pct`. These may represent unavailable year-on-year growth values for the initial months and require further verification.

### 4. AMFI Code Validation

- Unique AMFI codes in Fund Master: 40.
- Unique AMFI codes in NAV History: 40.
- All 40 Fund Master AMFI codes were found in NAV History.
- No missing AMFI codes were identified during validation.

**Validation Result: Passed.**

### 5. Live NAV Data Ingestion

Live NAV data was fetched successfully from MFAPI for six mutual fund schemes:

1. HDFC Top 100 Direct – 125497
2. SBI Bluechip – 119551
3. ICICI Bluechip – 120503
4. Nippon Large Cap – 118632
5. Axis Bluechip – 119092
6. Kotak Bluechip – 120841

Total live NAV records fetched: 20,613.

The individual scheme files and combined NAV dataset were saved in `data/raw/`.

### 6. Conclusion

All ten provided datasets were successfully ingested and inspected. Live NAV data was fetched for six schemes, and AMFI code validation was successful. The identified missing values in the SIP dataset have been documented for further analysis.