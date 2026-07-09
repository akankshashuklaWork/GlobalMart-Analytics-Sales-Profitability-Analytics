# GlobalMart Analytics — Sales & Profitability Analytics System

This project analyzes retail sales and profitability across 51,290 order line items from the Global Superstore dataset (2011–2014). It walks through the full analytics workflow — from raw data cleaning to SQL analysis to an interactive Streamlit dashboard — and surfaces where revenue is growing but profit is not.

## Dashboard Preview

![Monthly sales and profit trend](assets/dashboard-overview.png)

![Category profitability and regional margin](assets/dashboard-category-region.png)

![Discount rate vs. margin analysis](assets/dashboard-discount-analysis.png)

*Streamlit dashboard — filterable by year, category, region, and market.*

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [What This Project Answers](#2-what-this-project-answers)
3. [Tech Stack](#3-tech-stack)
4. [Data Sources](#4-data-sources)
5. [System Architecture](#5-system-architecture)
6. [Python Pipelines](#6-python-pipelines)
7. [Database & Table Structures](#7-database--table-structures)
8. [SQL Analysis Queries](#8-sql-analysis-queries)
9. [Dashboard](#9-dashboard)
10. [Results & Key Findings](#10-results--key-findings)
11. [How to Run This Project](#11-how-to-run-this-project)
12. [Lessons Learned](#12-lessons-learned)
13. [Future Work](#13-future-work)
14. [References](#14-references)

---

## 1. Project Overview

Revenue can look healthy on paper while profitability quietly erodes — through deep discounts, unprofitable product lines, or regional pricing gaps. This project builds a complete analytics system to find those gaps and turn them into clear, actionable recommendations.

**What the system does:**

- Cleans and prepares 51,290 retail transactions using Python (pandas)
- Engineers profitability metrics (margin, loss flags, shipping lag, time dimensions)
- Loads data into SQLite for structured SQL analysis
- Runs 12 documented SQL queries covering KPIs, segmentation, and trends
- Delivers results through an interactive Streamlit dashboard

**Business context:** GlobalMart is a fictional retail brand used to frame the analysis. All data comes from the public [Global Superstore dataset](https://www.kaggle.com/datasets/kyanyoga/global-superstore-dataset) on Kaggle, covering 7 markets and 147 countries.

---

## 2. What This Project Answers

| # | Question |
|---|---|
| 1 | What are the overall sales, profit, and margin KPIs? |
| 2 | Which categories and sub-categories are profitable vs. loss-making? |
| 3 | At what discount level does profitability turn negative? |
| 4 | Which regions have strong sales but weak margins? |
| 5 | Did revenue growth from 2011–2014 come with margin improvement? |
| 6 | Which products contribute the most and least to profit? |
| 7 | How do customer segments and shipping modes affect profitability? |

---

## 3. Tech Stack

| Layer | Tools |
|---|---|
| Data cleaning & feature engineering | Python 3, pandas, numpy |
| Analytics database | SQLite |
| SQL analysis | 12 queries (GROUP BY, CASE, HAVING) |
| Dashboard | Streamlit, Plotly (Python) |
| Orchestration | Shell scripts (`run_pipeline.sh`, `run_streamlit.sh`) |

---

## 4. Data Sources

### Global Superstore Dataset

| Attribute | Detail |
|---|---|
| Source | [Kaggle — Global Superstore](https://www.kaggle.com/code/abdelazizelserty/global-superstore-dataset?select=superstore.csv) |
| Period | January 2011 – December 2014 |
| Line items | 51,290 |
| Unique orders | 25,035 |
| Markets | US, EU, LATAM, Africa, APAC, EMEA, Canada |
| Countries | 147 |
| Categories | Technology, Office Supplies, Furniture |

The raw file (`data/superstore.csv`) is included in this repository. After running the pipeline, the following files are generated locally:

| File | Description | Records |
|---|---|---|
| `data/superstore_clean.csv` | Cleaned data with engineered features | 51,290 |
| `data/superstore.db` | SQLite database | 51,290 |

---

## 5. System Architecture

```
Raw CSV  →  Python ETL  →  Clean CSV  →  SQLite DB  →  SQL Analysis
                              ↓
                         Streamlit Dashboard (app.py)
```

```mermaid
flowchart LR
    A["superstore.csv"] --> B["01_clean_data.py"]
    B --> C["superstore_clean.csv"]
    C --> D["02_build_sql_db.py"]
    D --> E[("superstore.db")]
    E --> F["analysis_queries.sql"]
    C --> G["app.py — Streamlit"]
```

---

## 6. Python Pipelines

Run both steps with one command:

```bash
bash run_pipeline.sh
```

| Step | Script | What it does |
|---|---|---|
| 1 | `scripts/01_clean_data.py` | Cleans raw CSV, engineers features, writes `superstore_clean.csv` |
| 2 | `scripts/02_build_sql_db.py` | Loads clean data into SQLite with indexes |

### Feature engineering (Pipeline 1)

| Column | How it's built | Why it matters |
|---|---|---|
| Order Year / Month / Quarter | Extracted from Order Date | Filtering and trend analysis |
| Ship Lag Days | Ship Date − Order Date | Shipping performance |
| Profit Margin | Profit ÷ Sales | Line-item profitability |
| Is Loss | Profit < 0 | Flags loss-making orders |

---

## 7. Database & Table Structures

All analytical data lives in `data/superstore.db`, table `orders` (one row per line item).

**Key columns:**

| Column | Type | Description |
|---|---|---|
| Order_ID | TEXT | Order identifier |
| Order_Date / Ship_Date | TIMESTAMP | Order and shipment dates |
| Category / Sub_Category | TEXT | Product hierarchy |
| Market / Region / Country | TEXT | Geography |
| Segment | TEXT | Consumer, Corporate, Home Office |
| Sales / Profit / Discount | FLOAT | Financial metrics |
| Profit_Margin | FLOAT | Profit-to-sales ratio |
| Is_Loss | BOOLEAN | True when Profit < 0 |

Indexes are created on `Category`, `Region`, `Market`, and `Order_Year` for faster query performance.

---

## 8. SQL Analysis Queries

All 12 queries are in [`sql/analysis_queries.sql`](sql/analysis_queries.sql), each with comments explaining the business purpose.

### Top-line KPIs

| Metric | Value |
|---|---|
| Total sales | $12,642,905 |
| Total profit | $1,467,457 |
| Overall margin | 11.61% |
| Loss-making orders | 24.5% |

### Profitability by category

| Category | Sales | Profit | Margin |
|---|---|---|---|
| Technology | $4,744,691 | $663,779 | 13.99% |
| Office Supplies | $3,787,330 | $518,474 | 13.69% |
| Furniture | $4,110,884 | $285,205 | 6.94% |

Furniture generates the second-highest revenue but the lowest margin.

### Discount vs. profitability

| Discount | Margin |
|---|---|
| 0% | 25.32% |
| 1–10% | 17.23% |
| 11–20% | 9.86% |
| 21–30% | −5.53% |
| 31–50% | −32.39% |
| 50%+ | −111.02% |

Margin turns negative above ~20% discount. Orders at 30%+ represent over $1.5M in sales at a net loss.

### Additional queries (8–12)

Product rankings, customer segment analysis, ship mode trade-offs, and monthly trend data.

---

## 9. Dashboard

The Streamlit app (`app.py`) reads from the cleaned dataset and provides interactive filters and charts.

- **How to run:** `bash run_streamlit.sh` or `streamlit run app.py`
- **URL:** http://localhost:8501

**Features:**

- Sidebar filters: Year, Category, Region, Market
- KPI cards: Total Sales, Total Profit, Profit Margin, Line Items, Loss-Making Orders
- Monthly sales and profit trend (dual-axis)
- Profitability by category and margin by region
- Discount rate vs. margin analysis
- Sub-category profit ranking
- Top 10 and bottom 10 products by profit

---

## 10. Results & Key Findings

### Finding 1 — Revenue grew, margin did not

Sales rose from $2.26M (2011) to $4.30M (2014), a 90% increase. Margin stayed flat at 11–12% every year.

**Recommendation:** Tie sales incentives to profit margin, not revenue alone.

### Finding 2 — Discounts above 20% destroy margin

$1.9M in sales were transacted at discounts above 20%, producing a combined loss of $814K.

**Recommendation:** Require finance approval for discounts above 20%.

### Finding 3 — Tables sub-category is structurally unprofitable

Tables is the only sub-category with negative profit (−$64,083), and the loss appears across all major markets.

**Recommendation:** Review pricing and supplier costs; consider discontinuation.

### Finding 4 — Southeast Asia: high volume, near-zero margin

Southeast Asia generated $884K in sales but retained only 2.02% margin — the lowest of any region.

**Recommendation:** Shift regional targets from volume to margin.

### Finding 5 — Nearly 1 in 4 orders loses money

24.5% of line items (12,544 of 51,290) were sold at a net loss. Furniture drives much of this with a 6.94% category margin.

**Recommendation:** Add pre-transaction alerts for SKUs projected to lose money.

---

## 11. How to Run This Project

### Prerequisites

- Python 3.10+
- Git

### Setup and run

```bash
git clone https://github.com/akankshashuklaWork/GlobalMart-Analytics-Sales-Profitability-Analytics.git
cd GlobalMart-Analytics-Sales-Profitability-Analytics

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

bash run_pipeline.sh               # clean data → build SQLite
bash run_streamlit.sh              # launch dashboard at localhost:8501
```

### Run SQL queries manually

```bash
sqlite3 data/superstore.db < sql/analysis_queries.sql
```

### Verify the data loaded correctly

```sql
SELECT COUNT(*), ROUND(SUM(Sales), 0), ROUND(SUM(Profit), 0) FROM orders;
-- Expected: 51290 | 12642905 | 1467457
```

---

## 12. Lessons Learned

1. **Caching keeps Streamlit responsive.** Using `@st.cache_data` on the dataset load avoids re-reading 51K rows on every filter change.

2. **Revenue and profit tell different stories.** Furniture ranks second in sales but last in margin — volume alone would hide the problem.

3. **Discount bucketing reveals non-linear erosion.** Margin doesn't decline evenly with discount rate; it drops sharply above 20%. Average discount metrics miss this.

4. **HAVING clauses surface structural issues.** Filtering for negative aggregate profit immediately isolated Tables as the only loss-making sub-category.

5. **Reproducible pipelines need portable paths.** Using `pathlib` relative to the script location ensures the pipeline runs consistently on any machine.

---

## 13. Future Work

| Enhancement | Description |
|---|---|
| dbt models | Modular SQL transformations (staging → mart) |
| Airflow orchestration | Scheduled pipeline runs with failure alerts |
| Cloud warehouse | Snowflake or BigQuery for production scale |
| Jupyter notebook | Exploratory analysis with narrative |
| Data quality tests | Automated validation via dbt or Great Expectations |
| CI/CD | GitHub Actions to rebuild and validate on every push |

---

## 14. References

1. [Global Superstore Dataset (Kaggle)](https://www.kaggle.com/datasets/kyanyoga/global-superstore-dataset)
2. [pandas Documentation](https://pandas.pydata.org/docs/)
3. [SQLite Documentation](https://www.sqlite.org/docs.html)
4. [Plotly Documentation](https://plotly.com/python/)
5. [Streamlit Documentation](https://docs.streamlit.io/)

---

**Author:** Akanksha Shukla

**Repository:** [github.com/akankshashuklaWork/GlobalMart-Analytics-Sales-Profitability-Analytics](https://github.com/akankshashuklaWork/GlobalMart-Analytics-Sales-Profitability-Analytics)

**License:** MIT

**July 2026**
