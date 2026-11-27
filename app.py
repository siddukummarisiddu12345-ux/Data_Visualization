"""
Task 3 — Streamlit Data Visualization App: Sample Superstore
CodeAlpha Data Analytics Internship
Run: streamlit run app.py
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import streamlit as st

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "src"
DATA_RAW = ROOT / "data" / "raw" / "superstore_sales.csv"
DATA_PROC = ROOT / "data" / "processed" / "superstore_tableau_ready.csv"
CHARTS_DIR = ROOT / "outputs" / "charts"
DASH_HTML = ROOT / "outputs" / "interactive_dashboard.html"
STORY_REPORT = ROOT / "outputs" / "Data_Storytelling_Report.md"
KPI_JSON = ROOT / "outputs" / "kpi_summary.json"

sys.path.insert(0, str(SRC_DIR))

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Task 3 · Superstore Data Viz",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY_BLUE = "#1D3557"
TEAL = "#2A9D8F"
CORAL = "#E76F51"
AMBER = "#E9C46A"
SLATE = "#457B9D"

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.0)


# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    if not DATA_PROC.exists():
        with st.spinner("Building visualization pipeline — first-time setup (< 30 s) …"):
            from download_data import download_dataset
            from build_visualizations import main as run_viz
            run_viz()
    df = pd.read_csv(DATA_PROC)
    # Parse date columns safely
    for col in ["Order Date", "Ship Date", "Order Month"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    # Restore categorical column types
    if "Discount Tier" in df.columns:
        tier_order = ["0% (No Disc.)", "1%-15%", "16%-20%", "21%-40%", ">40%"]
        df["Discount Tier"] = pd.Categorical(df["Discount Tier"], categories=tier_order, ordered=True)
    if "Is Loss" in df.columns:
        df["Is Loss"] = df["Is Loss"].astype(bool)
    kpis = json.loads(KPI_JSON.read_text(encoding="utf-8")) if KPI_JSON.exists() else {}
    return df, kpis


df, kpis = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/data-configuration.png", width=64)
    st.title("🛒 Viz Controls")
    st.markdown("**Task 3 · Data Visualization**")
    st.markdown("Dataset: *Sample Superstore (2015–2018)*")
    st.divider()

    year_opts = sorted(df["Order Year"].unique().tolist())
    years = st.multiselect("Year", year_opts, default=year_opts)

    region_opts = sorted(df["Region"].dropna().unique().tolist())
    regions = st.multiselect("Region", region_opts, default=region_opts)

    seg_opts = sorted(df["Segment"].dropna().unique().tolist())
    segments = st.multiselect("Segment", seg_opts, default=seg_opts)

    cat_opts = sorted(df["Category"].dropna().unique().tolist())
    categories = st.multiselect("Category", cat_opts, default=cat_opts)

    st.divider()
    st.caption("CodeAlpha Internship · 2024")

fdf = df[
    df["Order Year"].isin(years)
    & df["Region"].isin(regions)
    & df["Segment"].isin(segments)
    & df["Category"].isin(categories)
]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🛒 Data Visualization & Business Intelligence — Sample Superstore")
st.markdown(
    "Executive dashboards and actionable stories from **9,994 orders across 4 years**, "
    "revealing what drives profit — and what destroys it."
)
st.divider()

# ── KPI Metrics Row ───────────────────────────────────────────────────────────
total_sales = fdf["Sales"].sum()
total_profit = fdf["Profit"].sum()
margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
loss_pct = fdf["Is Loss"].mean() * 100 if "Is Loss" in fdf.columns else 0
n_orders = fdf["Order ID"].nunique()

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("💰 Total Sales", f"${total_sales:,.0f}")
m2.metric("📈 Total Profit", f"${total_profit:,.0f}", delta=f"{margin:.1f}% margin")
m3.metric("🛒 Unique Orders", f"{n_orders:,}")
m4.metric("🔴 Loss-Making Lines", f"{loss_pct:.1f}%", delta_color="inverse")
m5.metric("🚚 Avg Ship Days",
          f"{fdf['Ship Days'].mean():.1f}" if "Ship Days" in fdf.columns else "N/A")

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Sales & Profit Trends",
    "🧁 Product Analysis",
    "💸 Discount Impact",
    "🗺️ Regional & Segment View",
    "🚢 Shipping",
    "📄 Story Report & Gallery",
])

# ══════════════════════════════════════════════════════════
# TAB 1 — Sales & Profit Trends
# ══════════════════════════════════════════════════════════
with tab1:
    st.subheader("Revenue & Profit Trend (Monthly & Yearly)")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        monthly = fdf.groupby("Order Month")[["Sales", "Profit"]].sum().reset_index().sort_values("Order Month")
        monthly["Sales_MA3"] = monthly["Sales"].rolling(3).mean()

        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(x=monthly["Order Month"], y=monthly["Sales"],
                                       name="Monthly Sales", line={"color": SLATE, "width": 1.8},
                                       opacity=0.65))
        fig_trend.add_trace(go.Scatter(x=monthly["Order Month"], y=monthly["Sales_MA3"],
                                       name="3-Month Avg", line={"color": PRIMARY_BLUE, "width": 2.6}))
        fig_trend.add_trace(go.Bar(x=monthly["Order Month"], y=monthly["Profit"],
                                   name="Monthly Profit",
                                   marker_color=[TEAL if p >= 0 else CORAL for p in monthly["Profit"]],
                                   yaxis="y2", opacity=0.7))
        fig_trend.update_layout(
            title="Monthly Revenue with 3-Month Rolling Average & Profit Bars",
            yaxis={"title": "Sales ($)", "side": "left"},
            yaxis2={"title": "Profit ($)", "side": "right", "overlaying": "y", "showgrid": False},
            legend={"orientation": "h"},
            height=420,
            template="plotly_white",
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        st.markdown("**Annual Summary**")
        yearly = fdf.groupby("Order Year")[["Sales", "Profit"]].sum().reset_index()
        yearly["Margin (%)"] = (yearly["Profit"] / yearly["Sales"] * 100).round(2)
        yearly["Sales"] = yearly["Sales"].round(0).astype(int)
        yearly["Profit"] = yearly["Profit"].round(0).astype(int)
        st.dataframe(yearly, use_container_width=True, hide_index=True)

        st.markdown("**Top 5 Revenue Months**")
        top5 = monthly.nlargest(5, "Sales")[["Order Month", "Sales", "Profit"]].copy()
        top5["Order Month"] = top5["Order Month"].dt.strftime("%b %Y")
        top5["Sales"] = top5["Sales"].round(0).astype(int)
        top5["Profit"] = top5["Profit"].round(0).astype(int)
        st.dataframe(top5, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("**Quarter-over-Quarter Comparison**")
    if "Order Quarter" in fdf.columns:
        qtr = fdf.groupby("Order Quarter")[["Sales", "Profit"]].sum().reset_index()
        qtr_fig = px.bar(qtr, x="Order Quarter", y=["Sales", "Profit"], barmode="group",
                         color_discrete_map={"Sales": PRIMARY_BLUE, "Profit": TEAL},
                         title="Quarterly Revenue & Profit",
                         template="plotly_white")
        st.plotly_chart(qtr_fig, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 2 — Product Analysis
# ══════════════════════════════════════════════════════════
with tab2:
    st.subheader("Category & Sub-Category Profitability")

    sub = (
        fdf.groupby(["Category", "Sub-Category"])[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .assign(Margin=lambda d: (d["Profit"] / d["Sales"] * 100).round(2))
        .sort_values("Profit")
    )

    # Interactive diverging bar
    sub_colors = [CORAL if p < 0 else TEAL for p in sub["Profit"]]
    fig_sub = go.Figure(go.Bar(
        y=sub["Sub-Category"],
        x=sub["Profit"],
        orientation="h",
        marker_color=sub_colors,
        text=[f"${p:+,.0f} ({m:+.1f}%)" for p, m in zip(sub["Profit"], sub["Margin"])],
        textposition="outside",
    ))
    fig_sub.add_vline(x=0, line_color="#1E293B", line_width=1.5)
    fig_sub.update_layout(
        title="Net Profit by Sub-Category — Tables & Bookcases Are Loss Leaders",
        xaxis_title="Net Profit ($)",
        height=520,
        template="plotly_white",
    )
    st.plotly_chart(fig_sub, use_container_width=True)

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Category KPI Table**")
        cat_tbl = (
            fdf.groupby("Category")[["Sales", "Profit"]]
            .sum()
            .assign(Margin_Pct=lambda d: (d["Profit"] / d["Sales"] * 100).round(2))
            .reset_index()
        )
        st.dataframe(cat_tbl, use_container_width=True, hide_index=True)

    with col_b:
        st.markdown("**Sub-Category Treemap**")
        fig_tree = px.treemap(
            sub, path=["Category", "Sub-Category"], values="Sales",
            color="Profit", color_continuous_scale=["#E76F51", "#FFFFFF", "#2A9D8F"],
            color_continuous_midpoint=0,
            title="Sub-Category Revenue Treemap (colour = Profit)",
        )
        st.plotly_chart(fig_tree, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 3 — Discount Impact
# ══════════════════════════════════════════════════════════
with tab3:
    st.subheader("The Discount Cliff: Where Profitability Collapses")
    st.info(
        "📌 **Key Finding**: Discounts above **20%** flip the average order line from profitable to a net loss. "
        "Above 40%, nearly every line item loses money."
    )

    if "Discount Tier" in fdf.columns:
        disc_stats = (
            fdf.groupby("Discount Tier", observed=False)
            .agg(
                Mean_Profit=("Profit", "mean"),
                Median_Profit=("Profit", "median"),
                Loss_Rate_Pct=("Is Loss", lambda s: s.mean() * 100),
                Order_Lines=("Profit", "count"),
                Total_Revenue=("Sales", "sum"),
            )
            .reset_index()
        )

        col_a, col_b = st.columns(2)

        with col_a:
            fig_disc_profit = px.bar(
                disc_stats, x="Discount Tier", y="Mean_Profit",
                text="Mean_Profit",
                color="Mean_Profit",
                color_continuous_scale=["#E76F51", "#FFCA3A", "#2A9D8F"],
                color_continuous_midpoint=0,
                title="Mean Profit per Order Line by Discount Tier",
                template="plotly_white",
            )
            fig_disc_profit.update_traces(texttemplate="$%{text:+.1f}", textposition="outside")
            fig_disc_profit.add_hline(y=0, line_color="#1E293B", line_width=1.5)
            fig_disc_profit.update_layout(showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig_disc_profit, use_container_width=True)

        with col_b:
            fig_loss = px.bar(
                disc_stats, x="Discount Tier", y="Loss_Rate_Pct",
                text="Loss_Rate_Pct",
                color_discrete_sequence=[SLATE],
                title="% of Loss-Making Order Lines by Discount Tier",
                template="plotly_white",
            )
            fig_loss.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig_loss.update_layout(yaxis_range=[0, 110])
            st.plotly_chart(fig_loss, use_container_width=True)

        st.markdown("**Discount Tier Statistics Table**")
        disc_display = disc_stats.copy()
        disc_display["Mean_Profit"] = disc_display["Mean_Profit"].round(2)
        disc_display["Loss_Rate_Pct"] = disc_display["Loss_Rate_Pct"].round(1)
        disc_display["Total_Revenue"] = disc_display["Total_Revenue"].round(0).astype(int)
        st.dataframe(disc_display, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("**Scatter: Discount vs Profit (sample, coloured by Category)**")
    sample = fdf.sample(min(2000, len(fdf)), random_state=42)
    fig_scatter = px.scatter(
        sample, x="Discount", y="Profit", color="Category",
        opacity=0.5, size_max=6,
        trendline="lowess",
        color_discrete_map={"Furniture": CORAL, "Office Supplies": TEAL, "Technology": PRIMARY_BLUE},
        title="Discount vs Profit (LOWESS trend) — Profitability Collapses Above 20%",
        template="plotly_white",
    )
    fig_scatter.add_vline(x=0.2, line_dash="dash", line_color="#1E293B",
                          annotation_text="20% Threshold", annotation_position="top right")
    st.plotly_chart(fig_scatter, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 4 — Regional & Segment View
# ══════════════════════════════════════════════════════════
with tab4:
    st.subheader("Regional & Customer Segment Performance")

    col_a, col_b = st.columns(2)

    with col_a:
        reg_seg = (
            fdf.groupby(["Region", "Segment"])[["Sales", "Profit"]]
            .sum().reset_index()
            .assign(Margin=lambda d: (d["Profit"] / d["Sales"] * 100).round(2))
        )
        fig_rs = px.bar(
            reg_seg, x="Region", y="Margin", color="Segment", barmode="group",
            color_discrete_sequence=px.colors.qualitative.Set2,
            title="Profit Margin (%) by Region × Segment",
            template="plotly_white",
        )
        st.plotly_chart(fig_rs, use_container_width=True)

    with col_b:
        sales_piv = fdf.pivot_table(
            index="Region", columns="Segment", values="Sales", aggfunc="sum"
        ).div(1000).round(1)
        margin_piv = (
            fdf.pivot_table(index="Region", columns="Segment", values="Profit", aggfunc="sum")
            / fdf.pivot_table(index="Region", columns="Segment", values="Sales", aggfunc="sum")
            * 100
        ).round(2)

        view_choice = st.radio("Show heatmap of:", ["Sales ($K)", "Profit Margin (%)"])
        pivot_data = sales_piv if view_choice == "Sales ($K)" else margin_piv
        fig_hm, ax_hm = plt.subplots(figsize=(6, 3.5))
        cmap = "Blues" if view_choice == "Sales ($K)" else "RdYlGn"
        center_val = None if view_choice == "Sales ($K)" else 12
        sns.heatmap(pivot_data, annot=True, fmt=".1f", cmap=cmap,
                    center=center_val, linewidths=0.5,
                    cbar_kws={"label": view_choice}, ax=ax_hm)
        ax_hm.set_title(f"{view_choice} by Region & Segment", fontweight="bold")
        st.pyplot(fig_hm, use_container_width=True)
        plt.close()

    st.divider()
    st.markdown("**Top 10 States by Revenue (with Profit)**")
    top_states = (
        fdf.groupby("State")[["Sales", "Profit"]]
        .sum()
        .nlargest(10, "Sales")
        .reset_index()
        .assign(Margin=lambda d: (d["Profit"] / d["Sales"] * 100).round(2))
    )
    fig_states = px.bar(
        top_states, x="State", y="Sales", color="Profit",
        color_continuous_scale=["#E76F51", "#FFFFFF", "#2A9D8F"],
        color_continuous_midpoint=0,
        text="Margin",
        title="Top 10 States by Revenue (Colour = Profit, Label = Margin %)",
        template="plotly_white",
    )
    fig_states.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    st.plotly_chart(fig_states, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 5 — Shipping
# ══════════════════════════════════════════════════════════
with tab5:
    st.subheader("Shipping Mode & Delivery Lead Times")

    col_a, col_b = st.columns(2)
    with col_a:
        if "Ship Days" in fdf.columns:
            fig_ship = px.box(
                fdf.dropna(subset=["Ship Mode", "Ship Days"]),
                x="Ship Mode",
                y="Ship Days",
                color="Ship Mode",
                color_discrete_sequence=px.colors.sequential.Viridis_r,
                category_orders={"Ship Mode": ["Same Day", "First Class", "Second Class", "Standard Class"]},
                title="Delivery Lead Time (Days) by Shipping Tier",
                template="plotly_white",
            )
            fig_ship.update_layout(showlegend=False)
            st.plotly_chart(fig_ship, use_container_width=True)

    with col_b:
        ship_mode_sales = fdf.groupby("Ship Mode")[["Sales", "Profit"]].sum().reset_index()
        fig_sm = px.bar(
            ship_mode_sales, x="Ship Mode", y=["Sales", "Profit"], barmode="group",
            color_discrete_map={"Sales": PRIMARY_BLUE, "Profit": TEAL},
            title="Revenue & Profit by Shipping Mode",
            template="plotly_white",
        )
        st.plotly_chart(fig_sm, use_container_width=True)

    st.divider()
    st.markdown("**State Revenue Pareto (80/20 Concentration)**")
    state_sales = fdf.groupby("State")["Sales"].sum().sort_values(ascending=False)
    cum_pct = (state_sales.cumsum() / state_sales.sum() * 100).reset_index()
    cum_pct.columns = ["State", "Cumulative %"]
    cum_pct["Sales"] = state_sales.values
    top_states_pareto = cum_pct.head(20)

    fig_pareto = make_subplots(specs=[[{"secondary_y": True}]])
    fig_pareto.add_trace(
        go.Bar(x=top_states_pareto["State"], y=top_states_pareto["Sales"] / 1e3,
               name="State Sales ($K)", marker_color=PRIMARY_BLUE),
        secondary_y=False,
    )
    fig_pareto.add_trace(
        go.Scatter(x=top_states_pareto["State"], y=top_states_pareto["Cumulative %"],
                   name="Cumulative %", line={"color": CORAL, "width": 2.5}),
        secondary_y=True,
    )
    fig_pareto.add_hline(y=80, line_dash="dash", secondary_y=True,
                         line_color=TEAL, annotation_text="80% Revenue Threshold")
    fig_pareto.update_layout(title="Top 20 States Pareto — Revenue Concentration",
                              template="plotly_white", height=400)
    fig_pareto.update_yaxes(title_text="Sales ($K)", secondary_y=False)
    fig_pareto.update_yaxes(title_text="Cumulative Revenue Share (%)", secondary_y=True)
    st.plotly_chart(fig_pareto, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 6 — Story Report & Gallery
# ══════════════════════════════════════════════════════════
with tab6:
    col_a, col_b = st.columns([1.2, 1])

    with col_a:
        st.subheader("📖 Data Storytelling Report")
        if STORY_REPORT.exists():
            st.markdown(STORY_REPORT.read_text(encoding="utf-8"))
        else:
            st.info("Run the visualization pipeline to generate the report.")

    with col_b:
        st.subheader("⬇️ Downloads")
        if DATA_PROC.exists():
            st.download_button(
                "⬇️ Download Tableau-Ready CSV",
                data=DATA_PROC.read_bytes(),
                file_name="superstore_tableau_ready.csv",
                mime="text/csv",
            )
        if DASH_HTML.exists():
            st.download_button(
                "⬇️ Download Interactive HTML Dashboard",
                data=DASH_HTML.read_bytes(),
                file_name="interactive_dashboard.html",
                mime="text/html",
            )

    st.divider()
    st.subheader("📸 Static Chart Gallery (300 DPI)")
    if CHARTS_DIR.exists():
        charts = sorted(CHARTS_DIR.glob("*.png"))
        if charts:
            cols_gallery = st.columns(2)
            for idx, chart_path in enumerate(charts):
                with cols_gallery[idx % 2]:
                    st.image(str(chart_path), caption=chart_path.stem, use_container_width=True)
        else:
            st.info("Charts appear here after running `python src/build_visualizations.py`.")
