
import pandas as pd
import glob
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

stats = {}


def load_file(pattern):
    files = glob.glob(str(RAW_DIR / pattern))

    if len(files) != 1:
        raise FileNotFoundError(
            f"Expected one file for {pattern}, found {len(files)}"
        )

    return pd.read_csv(files[0])


def parse_date(df, column, fmt=None):
    original = df[column].copy()

    if fmt:
        parsed = pd.to_datetime(
            original, format=fmt, errors="coerce"
        )
    else:
        parsed = pd.to_datetime(
            original, errors="coerce"
        )

    invalid = parsed.isna().sum()
    print(f"{column}: {invalid} invalid dates")

    df[column] = parsed
    df = df.dropna(subset=[column])

    return df


def convert_numeric(df, columns):
    for column in columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )
    return df


def save_cleaned(df, filename, source_rows):
    duplicates = df.duplicated().sum()
    df = df.drop_duplicates().copy()

    output = PROCESSED_DIR / filename
    df.to_csv(output, index=False, date_format="%Y-%m-%d")

    stats[filename] = {
        "source_rows": source_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": duplicates
    }

    print(f"\nSaved: {output}")
    print(f"Source rows: {source_rows}")
    print(f"Cleaned rows: {len(df)}")
    print(f"Duplicates removed: {duplicates}")

    return df

print("\n1. Cleaning investor transactions")

df = load_file("*_investor_transactions.csv")
source_rows = len(df)

df = parse_date(df, "transaction_date")

df["transaction_type"] = (
    df["transaction_type"].astype("string").str.strip().str.lower()
    .map({
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption"
    })
)

df["kyc_status"] = (
    df["kyc_status"].astype("string").str.strip().str.title()
)

df = convert_numeric(df, ["amount_inr", "annual_income_lakh"])

df = df.dropna(subset=[
    "transaction_type", "kyc_status", "amount_inr"
])

df = df[df["amount_inr"] > 0]
df = df[df["kyc_status"].isin(["Verified", "Pending"])]

save_cleaned(df, "investor_transactions.csv", source_rows)

print("\n2. Cleaning portfolio holdings")

df = load_file("*_portfolio_holdings.csv")
source_rows = len(df)

df = parse_date(df, "portfolio_date")

df = convert_numeric(df, [
    "amfi_code", "weight_pct",
    "market_value_cr", "current_price_inr"
])

df = df.dropna(subset=[
    "amfi_code", "weight_pct",
    "market_value_cr", "current_price_inr"
])

df = df[
    (df["weight_pct"] >= 0) &
    (df["weight_pct"] <= 100) &
    (df["market_value_cr"] >= 0) &
    (df["current_price_inr"] > 0)
]

save_cleaned(df, "portfolio_holdings.csv", source_rows)

print("\n3. Cleaning benchmark indices")

df = load_file("*_benchmark_indices.csv")
source_rows = len(df)

df = parse_date(df, "date")
df = convert_numeric(df, ["close_value"])

df = df.dropna(subset=["close_value"])
df = df[df["close_value"] > 0]

df = df.sort_values(["index_name", "date"])

save_cleaned(df, "benchmark_indices.csv", source_rows)

print("\n4. Cleaning fund master")

df = load_file("*_fund_master.csv")
source_rows = len(df)

df = parse_date(df, "launch_date")

df = convert_numeric(df, [
    "amfi_code", "expense_ratio_pct",
    "exit_load_pct", "min_sip_amount",
    "min_lumpsum_amount"
])

df = df.dropna(subset=["amfi_code", "expense_ratio_pct"])

invalid_expense = (
    (df["expense_ratio_pct"] < 0.1) |
    (df["expense_ratio_pct"] > 2.5)
)

print("Invalid expense ratios:", invalid_expense.sum())

df = df.sort_values("amfi_code")

save_cleaned(df, "fund_master.csv", source_rows)

print("\n5. Cleaning NAV history")

df = load_file("*_nav_history.csv")
source_rows = len(df)

df = parse_date(df, "date")

df = convert_numeric(df, ["amfi_code", "nav"])

df = df.sort_values(["amfi_code", "date"])

missing_before = df["nav"].isna().sum()

df["nav"] = (
    df.groupby("amfi_code")["nav"].ffill()
)

print("Missing NAV before forward-fill:", missing_before)
print("Missing NAV after forward-fill:", df["nav"].isna().sum())

df = df.dropna(subset=["amfi_code", "nav"])
df = df[df["nav"] > 0]

df = df.drop_duplicates(
    subset=["amfi_code", "date"], keep="last"
)

save_cleaned(df, "nav_history.csv", source_rows)

print("\n6. Cleaning AUM by fund house")

df = load_file("*_aum_by_fund_house.csv")
source_rows = len(df)

df = parse_date(df, "date")

df = convert_numeric(df, [
    "aum_lakh_crore", "aum_crore", "num_schemes"
])

df = df.dropna(subset=[
    "aum_lakh_crore", "aum_crore", "num_schemes"
])

df = df[
    (df["aum_lakh_crore"] >= 0) &
    (df["aum_crore"] >= 0) &
    (df["num_schemes"] > 0)
]

df = df.sort_values(["fund_house", "date"])

save_cleaned(df, "aum_by_fund_house.csv", source_rows)

print("\n7. Cleaning monthly SIP inflows")

df = load_file("*_monthly_sip_inflows.csv")
source_rows = len(df)

df = parse_date(df, "month")

df = convert_numeric(df, [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
])

print("Missing YoY growth values:", df["yoy_growth_pct"].isna().sum())

save_cleaned(df, "monthly_sip_inflows.csv", source_rows)

print("\n8. Cleaning category inflows")

df = load_file("*_category_inflows.csv")
source_rows = len(df)

df = parse_date(df, "month")
df = convert_numeric(df, ["net_inflow_crore"])

df = df.dropna(subset=["net_inflow_crore"])
df = df.sort_values(["category", "month"])

save_cleaned(df, "category_inflows.csv", source_rows)

print("\n9. Cleaning industry folio count")

df = load_file("*_industry_folio_count.csv")
source_rows = len(df)

df = parse_date(df, "month")

folio_columns = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

df = convert_numeric(df, folio_columns)
df = df.dropna(subset=folio_columns)

for column in folio_columns:
    df = df[df[column] >= 0]

save_cleaned(df, "industry_folio_count.csv", source_rows)

print("\n10. Cleaning scheme performance")

df = load_file("*_scheme_performance.csv")
source_rows = len(df)

numeric_columns = [
    "amfi_code",
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

df = convert_numeric(df, numeric_columns)

df["anomaly_flag"] = False
df["anomaly_reason"] = ""

def flag_anomaly(condition, reason):
    global df

    df.loc[condition, "anomaly_flag"] = True

    existing = df.loc[condition, "anomaly_reason"]

    df.loc[condition, "anomaly_reason"] = existing.apply(
        lambda x: f"{x}; {reason}".strip("; ")
    )

for column in numeric_columns:
    flag_anomaly(df[column].isna(), f"Invalid or missing {column}")

flag_anomaly(
    (df["expense_ratio_pct"] < 0.1) |
    (df["expense_ratio_pct"] > 2.5),
    "Expense ratio outside 0.1%-2.5%"
)

flag_anomaly(
    ~df["morningstar_rating"].between(1, 5),
    "Rating outside 1-5"
)

flag_anomaly(
    df["aum_crore"] < 0,
    "Negative AUM"
)

flag_anomaly(
    df["std_dev_ann_pct"] < 0,
    "Negative standard deviation"
)

flag_anomaly(
    df["max_drawdown_pct"] > 0,
    "Positive maximum drawdown"
)

print("Anomalous performance records:", df["anomaly_flag"].sum())

save_cleaned(df, "scheme_performance.csv", source_rows)

print("\n" + "=" * 60)
print("DATA CLEANING SUMMARY")
print("=" * 60)

summary = pd.DataFrame(stats).T
print(summary.to_string())

print("\nTotal processed datasets:", len(stats))
print("Output folder:", PROCESSED_DIR.resolve())
print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
