
import pandas as pd
import sqlite3
from pathlib import Path
from sqlalchemy import create_engine, event

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

# Read cleaned datasets
files = {
    "investor_transactions": "investor_transactions.csv",
    "portfolio_holdings": "portfolio_holdings.csv",
    "benchmark_indices": "benchmark_indices.csv",
    "fund_master": "fund_master.csv",
    "nav_history": "nav_history.csv",
    "aum_by_fund_house": "aum_by_fund_house.csv",
    "monthly_sip_inflows": "monthly_sip_inflows.csv",
    "category_inflows": "category_inflows.csv",
    "industry_folio_count": "industry_folio_count.csv",
    "scheme_performance": "scheme_performance.csv"
}

data = {
    name: pd.read_csv(DATA_DIR / filename)
    for name, filename in files.items()
}

# Convert date columns to ISO date strings
date_columns = {
    "investor_transactions": ["transaction_date"],
    "portfolio_holdings": ["portfolio_date"],
    "benchmark_indices": ["date"],
    "fund_master": ["launch_date"],
    "nav_history": ["date"],
    "aum_by_fund_house": ["date"],
    "monthly_sip_inflows": ["month"],
    "category_inflows": ["month"],
    "industry_folio_count": ["month"]
}

for dataset, columns in date_columns.items():
    for column in columns:
        data[dataset][column] = pd.to_datetime(
            data[dataset][column], errors="coerce"
        ).dt.strftime("%Y-%m-%d")

# Create SQLite engine
engine = create_engine(f"sqlite:///{DB_PATH}")

# Enable foreign key enforcement on every connection
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys=ON")

# Execute database schema
schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

with engine.begin() as connection:
    raw_connection = connection.connection.driver_connection
    raw_connection.executescript(schema_sql)

print("Database schema created successfully.")

# 1. Load dimension: dim_fund
funds = data["fund_master"].copy()

funds.to_sql(
    "dim_fund",
    engine,
    if_exists="append",
    index=False
)

print("dim_fund loaded.")

# 2. Build dim_date using all relevant date columns
all_dates = []

for dataset, columns in date_columns.items():
    for column in columns:
        all_dates.extend(
            data[dataset][column].dropna().tolist()
        )

unique_dates = sorted(set(all_dates))

date_dimension = pd.DataFrame({"full_date": unique_dates})
date_dimension["date_key"] = pd.to_datetime(
    date_dimension["full_date"]
).dt.strftime("%Y%m%d").astype(int)

parsed_dates = pd.to_datetime(date_dimension["full_date"])

date_dimension["year"] = parsed_dates.dt.year
date_dimension["month"] = parsed_dates.dt.month
date_dimension["day"] = parsed_dates.dt.day
date_dimension["quarter"] = parsed_dates.dt.quarter
date_dimension["month_name"] = parsed_dates.dt.month_name()
date_dimension["day_name"] = parsed_dates.dt.day_name()

date_dimension = date_dimension[
    [
        "date_key", "full_date", "year", "month",
        "day", "quarter", "month_name", "day_name"
    ]
]

date_dimension.to_sql(
    "dim_date",
    engine,
    if_exists="append",
    index=False
)

print("dim_date loaded.")

# Create lookup dictionaries
with engine.connect() as connection:
    fund_lookup = pd.read_sql(
        "SELECT fund_key, amfi_code FROM dim_fund",
        connection
    )

    date_lookup = pd.read_sql(
        "SELECT date_key, full_date FROM dim_date",
        connection
    )

fund_map = dict(zip(fund_lookup["amfi_code"], fund_lookup["fund_key"]))
date_map = dict(zip(date_lookup["full_date"], date_lookup["date_key"]))

# 3. Load fact_nav
nav = data["nav_history"].copy()
nav["fund_key"] = nav["amfi_code"].map(fund_map)
nav["date_key"] = nav["date"].map(date_map)

fact_nav = nav[["fund_key", "date_key", "nav"]]

fact_nav.to_sql(
    "fact_nav",
    engine,
    if_exists="append",
    index=False
)

print("fact_nav loaded.")

# 4. Load fact_transactions
transactions = data["investor_transactions"].copy()
transactions["fund_key"] = transactions["amfi_code"].map(fund_map)
transactions["date_key"] = transactions["transaction_date"].map(date_map)

fact_transactions = transactions[
    [
        "investor_id", "fund_key", "date_key",
        "transaction_type", "amount_inr", "state",
        "city", "city_tier", "age_group", "gender",
        "annual_income_lakh", "payment_mode", "kyc_status"
    ]
]

fact_transactions.to_sql(
    "fact_transactions",
    engine,
    if_exists="append",
    index=False
)

print("fact_transactions loaded.")

# 5. Load fact_performance
performance = data["scheme_performance"].copy()
performance["fund_key"] = performance["amfi_code"].map(fund_map)

performance_columns = [
    "fund_key", "return_1yr_pct", "return_3yr_pct",
    "return_5yr_pct", "benchmark_3yr_pct", "alpha",
    "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct",
    "aum_crore", "expense_ratio_pct",
    "morningstar_rating", "risk_grade",
    "anomaly_flag", "anomaly_reason"
]

fact_performance = performance[performance_columns]

fact_performance.to_sql(
    "fact_performance",
    engine,
    if_exists="append",
    index=False
)

print("fact_performance loaded.")

# 6. Load fact_aum
aum = data["aum_by_fund_house"].copy()
aum["date_key"] = aum["date"].map(date_map)

fact_aum = aum[
    [
        "date_key", "fund_house", "aum_lakh_crore",
        "aum_crore", "num_schemes"
    ]
]

fact_aum.to_sql(
    "fact_aum",
    engine,
    if_exists="append",
    index=False
)

print("fact_aum loaded.")

# 7. Load remaining supporting datasets
supporting_tables = [
    "portfolio_holdings",
    "benchmark_indices",
    "monthly_sip_inflows",
    "category_inflows",
    "industry_folio_count"
]

for table in supporting_tables:
    data[table].to_sql(
        table,
        engine,
        if_exists="replace",
        index=False
    )
    print(f"{table} loaded.")

# 8. Verify row counts
print("\nDATABASE ROW COUNT VERIFICATION")
print("-" * 45)

tables = [
    "dim_fund", "dim_date", "fact_nav",
    "fact_transactions", "fact_performance",
    "fact_aum", "portfolio_holdings",
    "benchmark_indices", "monthly_sip_inflows",
    "category_inflows", "industry_folio_count"
]

with engine.connect() as connection:
    for table in tables:
        count = connection.exec_driver_sql(
            f"SELECT COUNT(*) FROM {table}"
        ).scalar_one()

        print(f"{table}: {count} rows")

print("\nDatabase loading completed successfully.")
print("Database location:", DB_PATH)
