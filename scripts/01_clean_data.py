"""
Clean the Global Superstore dataset (2011-2014, 7 markets, 147 countries)
and engineer profitability metrics for the Sales & Profitability Dashboard project.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_CANDIDATES = [
    ROOT / "data" / "superstore.csv",
    ROOT.parent / "superstore.csv",
]
RAW_PATH = next((p for p in RAW_CANDIDATES if p.exists()), RAW_CANDIDATES[0])
OUT_PATH = ROOT / "data" / "superstore_clean.csv"

if not RAW_PATH.exists():
    raise FileNotFoundError(
        f"Raw data not found. Place superstore.csv in data/ or download it from Kaggle."
    )

df = pd.read_csv(RAW_PATH)

# Drop junk/tutorial columns not part of the real schema
df = df.drop(columns=["记录数", "Market2", "weeknum"], errors="ignore")

# Clean column names: Order.Date -> Order Date
df.columns = [c.replace(".", " ") for c in df.columns]

# Parse dates
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

# Dedup / sanity checks
before = len(df)
df = df.drop_duplicates()
dupes_removed = before - len(df)

# Feature engineering
df["Order Year"] = df["Order Date"].dt.year
df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
df["Order Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
df["Ship Lag Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Profit Margin"] = np.where(df["Sales"] > 0, df["Profit"] / df["Sales"], 0)
df["Is Loss"] = df["Profit"] < 0

# Reorder columns sensibly
cols = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Lag Days", "Ship Mode",
    "Order Priority", "Customer ID", "Customer Name", "Segment", "Market", "Country",
    "Region", "State", "City", "Category", "Sub Category", "Product ID", "Product Name",
    "Sales", "Quantity", "Discount", "Shipping Cost", "Profit", "Profit Margin", "Is Loss",
    "Order Year", "Order Month", "Order Quarter",
]
df = df[[c for c in cols if c in df.columns]]

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_PATH, index=False)

print(f"Duplicates removed: {dupes_removed}")
print(f"Final shape: {df.shape}")
print(f"Date range: {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")
print(f"Markets: {df['Market'].unique().tolist()}")
print(f"Total Sales: ${df['Sales'].sum():,.0f}")
print(f"Total Profit: ${df['Profit'].sum():,.0f}")
print(f"Overall Margin: {df['Profit'].sum() / df['Sales'].sum():.2%}")
print(f"Loss-making orders: {df['Is Loss'].sum()} ({df['Is Loss'].mean():.1%})")
print(f"Saved: {OUT_PATH}")
