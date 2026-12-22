
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "bluestock_mf.db"
SQL_PATH = BASE_DIR / "queries.sql"

# Connect to SQLite database
connection = sqlite3.connect(DB_PATH)

# Read SQL file
sql_text = SQL_PATH.read_text(encoding="utf-8")

# Split and execute individual queries
queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

print("TOTAL QUERIES:", len(queries))
print("=" * 60)

for index, query in enumerate(queries, start=1):

    # Skip comment-only sections
    if not query or not any(
        line.strip() and not line.strip().startswith("--")
        for line in query.splitlines()
    ):
        continue

    print(f"\nQUERY {index}")
    print("-" * 60)

    try:
        result = pd.read_sql_query(query, connection)
        print(result.to_string(index=False))

    except Exception as error:
        print("ERROR:", error)

connection.close()

print("\nAll SQL queries executed.")
