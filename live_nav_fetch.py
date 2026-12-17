
import requests
import pandas as pd
from pathlib import Path

# Folder to save the downloaded NAV data
OUTPUT_FOLDER = Path("data/raw")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Six mutual fund schemes and their AMFI codes
schemes = {
    "HDFC Top 100 Direct": "125497",
    "SBI Bluechip": "119551",
    "ICICI Bluechip": "120503",
    "Nippon Large Cap": "118632",
    "Axis Bluechip": "119092",
    "Kotak Bluechip": "120841"
}

all_nav_data = []

print("BLUESTOCK - LIVE NAV DATA FETCH")
print("=" * 50)

for scheme_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching: {scheme_name}")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        # Extract NAV records
        nav_records = result.get("data", [])

        if not nav_records:
            print("No NAV records found.")
            continue

        df = pd.DataFrame(nav_records)

        # Convert NAV into numeric format
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

        # Add scheme information
        df["scheme_name"] = scheme_name
        df["amfi_code"] = scheme_code

        # Keep relevant columns
        df = df[["amfi_code", "scheme_name", "date", "nav"]]

        # Save individual scheme data
        filename = OUTPUT_FOLDER / f"live_nav_{scheme_code}.csv"
        df.to_csv(filename, index=False)

        all_nav_data.append(df)

        print("Records fetched:", len(df))
        print("Saved to:", filename)

    except requests.exceptions.RequestException as error:
        print("Request failed:", error)

    except (ValueError, KeyError) as error:
        print("Data processing error:", error)

# Combine all six schemes into one CSV
if all_nav_data:
    combined_df = pd.concat(all_nav_data, ignore_index=True)

    combined_file = OUTPUT_FOLDER / "live_nav_all_schemes.csv"
    combined_df.to_csv(combined_file, index=False)

    print("\nTotal NAV records:", len(combined_df))
    print("Combined file saved:", combined_file)

print("\nNAV FETCHING COMPLETED!")
