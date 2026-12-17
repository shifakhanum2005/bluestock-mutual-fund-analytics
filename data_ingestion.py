
import pandas as pd
from pathlib import Path

# Folder containing all CSV datasets
DATA_FOLDER = Path("data/raw")

# Find all CSV files
csv_files = list(DATA_FOLDER.glob("*.csv"))

print("BLUESTOCK - DATA INGESTION")
print("=" * 50)

# Load and inspect every dataset
for file in csv_files:
    print(f"\nDataset: {file.name}")

    df = pd.read_csv(file)

    print("Shape (Rows, Columns):", df.shape)

    print("\nColumn Data Types:")
    print(df.dtypes)

    print("\nFirst 5 Records:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

print("\nAll datasets processed successfully!")


# ------------------------------------------
# FUND MASTER EXPLORATION
# ------------------------------------------

print("\n\nFUND MASTER EXPLORATION")
print("=" * 50)

fund_file = list(DATA_FOLDER.glob("*_fund_master.csv"))[0]
nav_file = list(DATA_FOLDER.glob("*_nav_history.csv"))[0]

fund_df = pd.read_csv(fund_file)
nav_df = pd.read_csv(nav_file)

print("\nUnique Fund Houses:")
print(fund_df["fund_house"].unique())

print("\nUnique Categories:")
print(fund_df["category"].unique())

print("\nUnique Sub-Categories:")
print(fund_df["sub_category"].unique())

print("\nUnique Risk Categories:")
print(fund_df["risk_category"].unique())

# ------------------------------------------
# AMFI CODE VALIDATION
# ------------------------------------------

print("\n\nAMFI CODE VALIDATION")
print("=" * 50)

fund_codes = set(fund_df["amfi_code"].dropna())
nav_codes = set(nav_df["amfi_code"].dropna())

missing_codes = fund_codes - nav_codes

print("Unique AMFI codes in Fund Master:", len(fund_codes))
print("Unique AMFI codes in NAV History:", len(nav_codes))

if not missing_codes:
    print("Validation Result: All Fund Master codes exist in NAV History.")
else:
    print("Validation Result: Some codes are missing from NAV History.")
    print("Missing AMFI Codes:", missing_codes)

# ------------------------------------------
# DATA QUALITY SUMMARY
# ------------------------------------------

print("\n\nDATA QUALITY SUMMARY")
print("=" * 50)

print("Fund Master duplicate rows:", fund_df.duplicated().sum())
print("NAV History duplicate rows:", nav_df.duplicated().sum())

print("\nMissing values in Fund Master:")
print(fund_df.isnull().sum())

print("\nMissing values in NAV History:")
print(nav_df.isnull().sum())
