"""
GlobalMart — Sales & Profitability Dashboard (Streamlit)
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "superstore_clean.csv"

DISCOUNT_BINS = [-0.01, 0, 0.1, 0.2, 0.3, 0.5, 1]
DISCOUNT_LABELS = ["0%", "1-10%", "11-20%", "21-30%", "31-50%", "50%+"]


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    df["disc_bucket"] = pd.cut(
        df["Discount"], bins=DISCOUNT_BINS, labels=DISCOUNT_LABELS
    )
    return df


def fmt_usd(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.0f}K"
    return f"${value:,.0f}"


def apply_filters(
    df: pd.DataFrame,
    years: list,
    categories: list,
    regions: list,
    markets: list,
) -> pd.DataFrame:
    filtered = df.copy()
    if years:
        filtered = filtered[filtered["Order Year"].isin(years)]
    if categories:
        filtered = filtered[filtered["Category"].isin(categories)]
    if regions:
        filtered = filtered[filtered["Region"].isin(regions)]
    if markets:
        filtered = filtered[filtered["Market"].isin(markets)]
    return filtered


def kpi_row(df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    margin = (total_profit / total_sales * 100) if total_sales else 0
    line_items = len(df)
    loss_pct = full_df["Is Loss"].mean() * 100
    date_min = full_df["Order Date"].min().strftime("%b %Y")
    date_max = full_df["Order Date"].max().strftime("%b %Y")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Sales", fmt_usd(total_sales), f"{date_min} – {date_max}")
    c2.metric("Total Profit", fmt_usd(total_profit), f"Margin {margin:.2f}%")
    c3.metric("Profit Margin", f"{margin:.2f}%")
    c4.metric("Line Items", f"{line_items:,}", f"{full_df['Order ID'].nunique():,} orders (full dataset)")
    c5.metric("Loss-Making Orders", f"{loss_pct:.1f}%", "Full dataset")


def monthly_trend_chart(df: pd.DataFrame) -> None:
    monthly = (
        df.groupby("Order Month", as_index=False)
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
        .sort_values("Order Month")
    )
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["Order Month"],
            y=monthly["sales"],
            name="Sales",
            line=dict(color="#0d9488", width=2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["Order Month"],
            y=monthly["profit"],
            name="Profit",
            yaxis="y2",
            line=dict(color="#0f172a", width=2),
        )
    )
    fig.update_layout(
        height=360,
        margin=dict(t=20, r=60, l=60, b=40),
        legend=dict(orientation="h", y=1.08),
        yaxis=dict(title="Sales ($)", tickformat="$,.0f"),
        yaxis2=dict(
            title="Profit ($)",
            overlaying="y",
            side="right",
            tickformat="$,.0f",
        ),
        xaxis=dict(showgrid=False),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)


def category_chart(df: pd.DataFrame) -> None:
    by_cat = (
        df.groupby("Category", as_index=False)
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
        .sort_values("profit", ascending=False)
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=by_cat["Category"],
            y=by_cat["sales"],
            name="Sales",
            marker_color="#cbd5e1",
        )
    )
    fig.add_trace(
        go.Bar(
            x=by_cat["Category"],
            y=by_cat["profit"],
            name="Profit",
            marker_color="#0d9488",
        )
    )
    fig.update_layout(
        barmode="group",
        height=300,
        margin=dict(t=10, r=10, l=50, b=40),
        yaxis=dict(tickformat="$,.0f"),
        legend=dict(orientation="h", y=1.15),
    )
    st.plotly_chart(fig, use_container_width=True)


def region_chart(df: pd.DataFrame) -> None:
    by_region = (
        df.groupby("Region", as_index=False)
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
    )
    by_region["margin"] = by_region["profit"] / by_region["sales"] * 100
    by_region = by_region.sort_values("margin")
    colors = [
        "#dc2626" if m < 0 else "#d97706" if m < 8 else "#0d9488"
        for m in by_region["margin"]
    ]
    fig = px.bar(
        by_region,
        x="margin",
        y="Region",
        orientation="h",
        color_discrete_sequence=colors,
    )
    fig.update_traces(marker=dict(color=colors))
    fig.update_layout(
        height=300,
        margin=dict(t=10, r=20, l=10, b=40),
        xaxis_title="Margin %",
        yaxis_title="",
        showlegend=False,
    )
    fig.update_xaxes(ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)


def discount_chart(full_df: pd.DataFrame) -> None:
    disc = (
        full_df.groupby("disc_bucket", observed=True)
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
        .reset_index()
    )
    disc["margin"] = disc["profit"] / disc["sales"] * 100
    colors = ["#dc2626" if m < 0 else "#0d9488" for m in disc["margin"]]
    fig = px.bar(disc, x="disc_bucket", y="margin", color_discrete_sequence=["#0d9488"])
    fig.update_traces(marker=dict(color=colors))
    fig.update_layout(
        height=300,
        margin=dict(t=10, r=10, l=50, b=40),
        xaxis_title="Discount Bucket",
        yaxis_title="Margin %",
        showlegend=False,
    )
    fig.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)


def subcategory_chart(full_df: pd.DataFrame) -> None:
    sub = (
        full_df.groupby("Sub Category", as_index=False)
        .agg(profit=("Profit", "sum"))
        .sort_values("profit")
    )
    colors = ["#dc2626" if p < 0 else "#0d9488" for p in sub["profit"]]
    fig = px.bar(sub, x="profit", y="Sub Category", orientation="h")
    fig.update_traces(marker=dict(color=colors))
    fig.update_layout(
        height=300,
        margin=dict(t=10, r=20, l=10, b=40),
        xaxis_title="Profit ($)",
        yaxis_title="",
        showlegend=False,
    )
    fig.update_xaxes(tickformat="$,.0f")
    st.plotly_chart(fig, use_container_width=True)


def product_tables(full_df: pd.DataFrame) -> None:
    prod = (
        full_df.groupby(["Product Name", "Category", "Sub Category"], as_index=False)
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            discount=("Discount", "mean"),
        )
    )
    prod["discount"] = (prod["discount"] * 100).round(1)

    top = prod.nlargest(10, "profit")[
        ["Product Name", "Category", "sales", "profit"]
    ].copy()
    top["sales"] = top["sales"].map(lambda x: f"${x:,.0f}")
    top["profit"] = top["profit"].map(lambda x: f"${x:,.0f}")

    bottom = prod.nsmallest(10, "profit")[
        ["Product Name", "Category", "sales", "profit", "discount"]
    ].copy()
    bottom["sales"] = bottom["sales"].map(lambda x: f"${x:,.0f}")
    bottom["profit"] = bottom["profit"].map(lambda x: f"${x:,.0f}")
    bottom["discount"] = bottom["discount"].map(lambda x: f"{x:.0f}%")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Top 10 Products by Profit**")
        st.dataframe(top, hide_index=True, use_container_width=True)
    with col2:
        st.markdown("**Bottom 10 Products by Profit**")
        st.dataframe(bottom, hide_index=True, use_container_width=True)


def main() -> None:
    st.set_page_config(
        page_title="GlobalMart — Sales & Profitability",
        layout="wide",
    )

    if not DATA_PATH.exists():
        st.error(
            f"Data file not found at `{DATA_PATH}`. "
            "Run `bash run_pipeline.sh` from the project directory first."
        )
        st.code(
            "cd ~/Documents/PortfolioInProgress/Sales-Profitability-Dashboard\n"
            "bash run_pipeline.sh",
            language="bash",
        )
        st.stop()

    df = load_data()

    st.title("GlobalMart — Sales & Profitability Dashboard")
    st.caption(
        "Global Superstore dataset · Jan 2011 – Dec 2014 · "
        "7 markets · 147 countries · 51,290 order line items"
    )

    with st.sidebar:
        st.header("Filters")
        years = st.multiselect(
            "Year",
            sorted(df["Order Year"].unique()),
            default=sorted(df["Order Year"].unique()),
        )
        categories = st.multiselect(
            "Category",
            sorted(df["Category"].unique()),
            default=sorted(df["Category"].unique()),
        )
        regions = st.multiselect(
            "Region",
            sorted(df["Region"].unique()),
            default=sorted(df["Region"].unique()),
        )
        markets = st.multiselect(
            "Market",
            sorted(df["Market"].unique()),
            default=sorted(df["Market"].unique()),
        )
        if st.button("Reset filters"):
            st.rerun()

    filtered = apply_filters(df, years, categories, regions, markets)

    kpi_row(filtered, df)

    st.subheader("Monthly Sales & Profit Trend")
    st.caption("Monthly performance based on selected filters.")
    monthly_trend_chart(filtered)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Profitability by Category")
        st.caption("Comparative sales and profit by product category.")
        category_chart(filtered)
    with col2:
        st.subheader("Margin by Region")
        st.caption("Regions ranked by profit margin percentage.")
        region_chart(filtered)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Discount Rate vs. Margin")
        st.caption("Profit margin by discount bucket across the full dataset.")
        discount_chart(df)
        st.info(
            "Margin turns negative above approximately 20% discount. "
            "Orders at 30% discount or higher represent over $1.5M in sales at a net loss."
        )
    with col4:
        st.subheader("Sub-Category Profit Ranking")
        st.caption("Aggregate profit by sub-category across the full dataset.")
        subcategory_chart(df)

    st.subheader("Product Performance")
    product_tables(df)

    st.caption(
        "Global Superstore dataset · Python (pandas) · SQL (SQLite) · Streamlit · Plotly"
    )


if __name__ == "__main__":
    main()
