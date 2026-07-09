"""
Load the cleaned Superstore data into a SQLite database so the project has a
real SQL layer, not just pandas.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "superstore_clean.csv"
DB_PATH = ROOT / "data" / "superstore.db"

df = pd.read_csv(CSV_PATH, parse_dates=["Order Date", "Ship Date"])
df.columns = [c.replace(" ", "_") for c in df.columns]

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DB_PATH.exists():
    DB_PATH.unlink()

conn = sqlite3.connect(DB_PATH)
df.to_sql("orders", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX idx_category ON orders(Category);")
conn.execute("CREATE INDEX idx_region ON orders(Region);")
conn.execute("CREATE INDEX idx_market ON orders(Market);")
conn.execute("CREATE INDEX idx_year ON orders(Order_Year);")
conn.commit()

cur = conn.execute("SELECT COUNT(*), SUM(Sales), SUM(Profit) FROM orders;")
print("Rows, Total Sales, Total Profit:", cur.fetchone())
conn.close()
print(f"SQLite DB built: {DB_PATH}")
