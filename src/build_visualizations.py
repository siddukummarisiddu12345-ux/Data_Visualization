"""End-to-end Data Visualization & Storytelling pipeline for Sample Superstore."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns

from download_data import download_dataset

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
CHARTS_DIR = OUTPUT_DIR / "charts"

PRIMARY_BLUE = "#1D3557"
TEAL = "#2A9D8F"
CORAL = "#E76F51"
AMBER = "#E9C46A"
SLATE = "#457B9D"

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.05)


def prepare_superstore_data(raw_path: Path) -> tuple[pd.DataFrame, dict]:
    """Extract clean Orders rows, merge Returns sheet rows, and engineer BI features."""
    raw_df = pd.read_csv(raw_path, encoding="latin1")

    # Note: This public CSV appends People and Returns sections below the 9,994 Orders rows.
    orders = raw_df[raw_df["Order Date"].notna()].copy()

    # Extract appended Returns rows (Row ID == 'Yes' and Order ID starts with 'CA-' or 'US-')
    returns_rows = raw_df[raw_df["Row ID"].astype(str).str.strip() == "Yes"]
    returned_ids = set(returns_rows["Order ID"].dropna().astype(str).str.strip())

    orders["Row ID"] = orders["Row ID"].astype(int)
    orders["Order Date"] = pd.to_datetime(orders["Order Date"])
    orders["Ship Date"] = pd.to_datetime(orders["Ship Date"])
    orders["Ship Days"] = (orders["Ship Date"] - orders["Order Date"]).dt.days
    orders["Order Year"] = orders["Order Date"].dt.year
    orders["Order Month"] = orders["Order Date"].dt.to_period("M").dt.to_timestamp()
    orders["Order Quarter"] = orders["Order Date"].dt.to_period("Q").astype(str)
    orders["Profit Margin (%)"] = np.where(
        orders["Sales"] > 0, (orders["Profit"] / orders["Sales"]) * 100, 0.0
    )
    orders["Is Loss"] = orders["Profit"] < 0
    orders["Returned"] = orders["Order ID"].astype(str).isin(returned_ids).map({True: "Yes", False: "No"})
    orders["Discount Tier"] = pd.cut(
        orders["Discount"],
        bins=[-0.01, 0.0, 0.15, 0.20, 0.40, 1.0],
        labels=["0% (No Disc.)", "1%-15%", "16%-20%", "21%-40%", ">40%"],
    )

    kpis = {
        "raw_csv_rows": int(len(raw_df)),
        "clean_order_rows": int(len(orders)),
        "unique_orders": int(orders["Order ID"].nunique()),
        "unique_customers": int(orders["Customer ID"].nunique()),
        "date_min": orders["Order Date"].min().strftime("%Y-%m-%d"),
        "date_max": orders["Order Date"].max().strftime("%Y-%m-%d"),
        "total_sales": round(float(orders["Sales"].sum()), 2),
        "total_profit": round(float(orders["Profit"].sum()), 2),
        "overall_margin_pct": round(float(orders["Profit"].sum() / orders["Sales"].sum() * 100), 2),
        "total_quantity": int(orders["Quantity"].sum()),
        "loss_order_line_pct": round(float(orders["Is Loss"].mean() * 100), 2),
        "returned_line_pct": round(float((orders["Returned"] == "Yes").mean() * 100), 2),
        "avg_ship_days": round(float(orders["Ship Days"].mean()), 2),
    }
    return orders, kpis


def save_chart(fig: plt.Figure, filename: str) -> None:
    """Save static chart at 300 DPI and release memory."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CHARTS_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved chart: {out_path}")


def chart_01_executive_kpi_dashboard(df: pd.DataFrame, kpis: dict) -> None:
    """Build a multi-panel executive summary dashboard figure."""
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 4, height_ratios=[0.85, 1.8, 1.8], hspace=0.42, wspace=0.32)
    fig.suptitle(
        "Superstore Executive BI Dashboard (2015–2018)",
        fontsize=17,
        fontweight="bold",
        color=PRIMARY_BLUE,
        y=0.98,
    )

    # Top KPI cards
    cards = [
        ("Total Sales", f"${kpis['total_sales']:,.0f}", f"{kpis['unique_orders']:,} unique orders", PRIMARY_BLUE),
        ("Total Profit", f"${kpis['total_profit']:,.0f}", f"{kpis['overall_margin_pct']:.1f}% net profit margin", TEAL),
        ("Loss-Making Lines", f"{kpis['loss_order_line_pct']:.1f}%", f"{int(df['Is Loss'].sum()):,} of {len(df):,} line items", CORAL),
        ("Avg Delivery Lead Time", f"{kpis['avg_ship_days']:.1f} days", f"Return line rate: {kpis['returned_line_pct']:.1f}%", SLATE),
    ]
    for idx, (title, value, sub, color) in enumerate(cards):
        ax = fig.add_subplot(gs[0, idx])
        ax.set_facecolor("#F8FAFC")
        for spine in ax.spines.values():
            spine.set_color(color)
            spine.set_linewidth(2)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.5, 0.74, title, ha="center", va="center", fontsize=11, fontweight="bold", color="#334155")
        ax.text(0.5, 0.43, value, ha="center", va="center", fontsize=20, fontweight="bold", color=color)
        ax.text(0.5, 0.16, sub, ha="center", va="center", fontsize=9.5, color="#64748B")

    # Row 2 Left: Annual Sales & Profit
    ax1 = fig.add_subplot(gs[1, :2])
    yearly = df.groupby("Order Year")[["Sales", "Profit"]].sum().reset_index()
    x = np.arange(len(yearly))
    w = 0.36
    b1 = ax1.bar(x - w / 2, yearly["Sales"] / 1e3, width=w, label="Sales ($K)", color=PRIMARY_BLUE)
    b2 = ax1.bar(x + w / 2, yearly["Profit"] / 1e3, width=w, label="Profit ($K)", color=TEAL)
    ax1.bar_label(b1, fmt="$%.0fK", padding=2, fontsize=9)
    ax1.bar_label(b2, fmt="$%.0fK", padding=2, fontsize=9)
    ax1.set_xticks(x)
    ax1.set_xticklabels(yearly["Order Year"])
    ax1.set_title("Annual Revenue & Profit Trajectory (Steady YoY Growth)", fontweight="bold")
    ax1.set_ylabel("USD ($ Thousands)")
    ax1.set_ylim(0, yearly["Sales"].max() / 1e3 * 1.18)
    ax1.legend()

    # Row 2 Right: Category Profit Margin & Sales
    ax2 = fig.add_subplot(gs[1, 2:])
    cat = (
        df.groupby("Category")[["Sales", "Profit"]]
        .sum()
        .assign(Margin=lambda d: d["Profit"] / d["Sales"] * 100)
        .sort_values("Margin")
    )
    colors = [CORAL if m < 5 else TEAL for m in cat["Margin"]]
    bars = ax2.barh(cat.index, cat["Margin"], color=colors, height=0.52)
    for bar, (_, row) in zip(bars, cat.iterrows()):
        ax2.text(
            row["Margin"] + 0.4,
            bar.get_y() + bar.get_height() / 2,
            f"{row['Margin']:.1f}%  (${row['Profit'] / 1e3:.1f}K profit)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )
    ax2.set_title("Profit Margin by Product Category (Furniture Lags Severely)", fontweight="bold")
    ax2.set_xlabel("Profit Margin (%)")
    ax2.set_xlim(0, cat["Margin"].max() * 1.55)

    # Row 3 Left: Top 8 States by Sales
    ax3 = fig.add_subplot(gs[2, :2])
    top_states = df.groupby("State")[["Sales", "Profit"]].sum().nlargest(8, "Sales").sort_values("Sales")
    state_colors = [CORAL if p < 0 else SLATE for p in top_states["Profit"]]
    bars = ax3.barh(top_states.index, top_states["Sales"] / 1e3, color=state_colors, height=0.6)
    for bar, (_, row) in zip(bars, top_states.iterrows()):
        ax3.text(
            row["Sales"] / 1e3 + 5,
            bar.get_y() + bar.get_height() / 2,
            f"${row['Sales'] / 1e3:.0f}K (P: ${row['Profit'] / 1e3:+.1f}K)",
            va="center",
            fontsize=8.8,
        )
    ax3.set_title("Top 8 States by Revenue (Red = Net Loss: TX & PA)", fontweight="bold")
    ax3.set_xlabel("Sales ($ Thousands)")
    ax3.set_xlim(0, top_states["Sales"].max() / 1e3 * 1.38)

    # Row 3 Right: Segment Contribution
    ax4 = fig.add_subplot(gs[2, 2:])
    seg = df.groupby("Segment")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
    x_s = np.arange(len(seg))
    ax4.bar(x_s - 0.18, seg["Sales"] / 1e3, width=0.35, label="Sales ($K)", color=PRIMARY_BLUE)
    ax4.bar(x_s + 0.18, seg["Profit"] / 1e3, width=0.35, label="Profit ($K)", color=AMBER)
    for i, (_, row) in enumerate(seg.iterrows()):
        margin = row["Profit"] / row["Sales"] * 100
        ax4.text(i, row["Sales"] / 1e3 + 25, f"Margin: {margin:.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax4.set_xticks(x_s)
    ax4.set_xticklabels(seg.index)
    ax4.set_title("Sales & Profit by Customer Segment", fontweight="bold")
    ax4.set_ylabel("USD ($ Thousands)")
    ax4.set_ylim(0, seg["Sales"].max() / 1e3 * 1.18)
    ax4.legend()

    save_chart(fig, "01_executive_kpi_dashboard.png")


def chart_02_monthly_trend(df: pd.DataFrame) -> None:
    """Plot monthly revenue & profit time series with 3-month rolling trend and Q4 peaks."""
    monthly = df.groupby("Order Month")[["Sales", "Profit"]].sum().sort_index()
    monthly["Sales_MA3"] = monthly["Sales"].rolling(3).mean()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8.5), sharex=True, gridspec_kw={"height_ratios": [2, 1.2]})
    fig.suptitle(
        "Strong Q4 Seasonality Drives Revenue Surges While Profit Margins Fluctuate",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    ax1.plot(monthly.index, monthly["Sales"] / 1e3, color=SLATE, alpha=0.65, linewidth=1.6, marker="o", markersize=4, label="Monthly Sales")
    ax1.plot(monthly.index, monthly["Sales_MA3"] / 1e3, color=PRIMARY_BLUE, linewidth=2.6, label="3-Month Rolling Avg")
    ax1.set_ylabel("Sales ($ Thousands)")
    ax1.set_title("Monthly Revenue with 3-Month Trend Line", fontweight="bold")
    ax1.legend(loc="upper left")

    # Annotate top 3 peak months
    top_months = monthly.nlargest(3, "Sales")
    for dt, row in top_months.iterrows():
        ax1.annotate(
            f"{dt.strftime('%b %Y')}\n${row['Sales'] / 1e3:.0f}K",
            xy=(dt, row["Sales"] / 1e3),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=PRIMARY_BLUE,
            arrowprops={"arrowstyle": "->", "color": PRIMARY_BLUE, "lw": 0.9},
        )
    ax1.set_ylim(0, monthly["Sales"].max() / 1e3 * 1.22)

    profit_colors = [TEAL if p >= 0 else CORAL for p in monthly["Profit"]]
    ax2.bar(monthly.index, monthly["Profit"] / 1e3, width=22, color=profit_colors, alpha=0.85)
    ax2.axhline(0, color="#1E293B", linewidth=1)
    ax2.set_ylabel("Profit ($ Thousands)")
    ax2.set_xlabel("Order Month")
    ax2.set_title("Monthly Net Profit (Teal = Profitable, Coral = Net Loss)", fontweight="bold")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    save_chart(fig, "02_monthly_sales_profit_trend.png")


def chart_03_subcategory_profitability(df: pd.DataFrame) -> None:
    """Diverging bar chart of profit by sub-category annotated with sales and margin."""
    sub = (
        df.groupby(["Category", "Sub-Category"])[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .assign(Margin=lambda d: d["Profit"] / d["Sales"] * 100)
        .sort_values("Profit")
    )

    fig, ax = plt.subplots(figsize=(13, 8))
    colors = [CORAL if p < 0 else TEAL for p in sub["Profit"]]
    bars = ax.barh(sub["Sub-Category"], sub["Profit"] / 1e3, color=colors, height=0.68)
    ax.axvline(0, color="#1E293B", linewidth=1.2)

    for bar, (_, row) in zip(bars, sub.iterrows()):
        val = row["Profit"] / 1e3
        offset = 1.2 if val >= 0 else -1.2
        ha = "left" if val >= 0 else "right"
        ax.text(
            val + offset,
            bar.get_y() + bar.get_height() / 2,
            f"${val:+.1f}K ({row['Margin']:+.1f}%)",
            va="center",
            ha=ha,
            fontsize=9,
            fontweight="bold",
        )

    ax.set_title(
        "Sub-Category Profitability: Copiers & Phones Lead While Tables & Bookcases Bleed Profit",
        fontsize=13.5,
        fontweight="bold",
        pad=14,
    )
    ax.set_xlabel("Total Net Profit ($ Thousands)")
    ax.set_xlim(sub["Profit"].min() / 1e3 * 1.45, sub["Profit"].max() / 1e3 * 1.32)

    fig.tight_layout()
    save_chart(fig, "03_category_subcategory_profitability.png")


def chart_04_discount_impact(df: pd.DataFrame) -> None:
    """Show the exact discount threshold where profitability collapses."""
    tier_stats = (
        df.groupby("Discount Tier", observed=False)
        .agg(
            Mean_Profit=("Profit", "mean"),
            Loss_Rate=("Is Loss", lambda s: s.mean() * 100),
            Order_Lines=("Profit", "count"),
        )
        .reset_index()
    )

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6))
    fig.suptitle(
        "The Discount Cliff: Discounts Above 20% Turn Orders Unprofitable",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    # Left: Mean Profit per line item by discount tier
    bar_colors = [TEAL if v >= 0 else CORAL for v in tier_stats["Mean_Profit"]]
    bars = axes[0].bar(tier_stats["Discount Tier"], tier_stats["Mean_Profit"], color=bar_colors, width=0.58)
    axes[0].axhline(0, color="#1E293B", linewidth=1.1)
    for bar, (_, row) in zip(bars, tier_stats.iterrows()):
        y_pos = row["Mean_Profit"] + (4 if row["Mean_Profit"] >= 0 else -10)
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            y_pos,
            f"${row['Mean_Profit']:+.1f}\n(n={int(row['Order_Lines']):,})",
            ha="center",
            va="bottom" if row["Mean_Profit"] >= 0 else "top",
            fontsize=8.8,
            fontweight="bold",
        )
    axes[0].set_title("Average Profit per Line Item by Discount Tier", fontweight="bold")
    axes[0].set_ylabel("Mean Profit ($)")
    axes[0].set_xlabel("Discount Bucket")
    axes[0].set_ylim(tier_stats["Mean_Profit"].min() * 1.35, tier_stats["Mean_Profit"].max() * 1.25)

    # Right: Loss-making order line percentage
    bars2 = axes[1].bar(tier_stats["Discount Tier"], tier_stats["Loss_Rate"], color=SLATE, width=0.58)
    for bar, val in zip(bars2, tier_stats["Loss_Rate"]):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            val + 2,
            f"{val:.1f}%",
            ha="center",
            fontsize=9.5,
            fontweight="bold",
        )
    axes[1].set_title("Share of Loss-Making Order Lines by Discount Tier", fontweight="bold")
    axes[1].set_ylabel("Loss-Making Orders (%)")
    axes[1].set_xlabel("Discount Bucket")
    axes[1].set_ylim(0, 112)

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save_chart(fig, "04_discount_vs_profit_impact.png")


def chart_05_region_segment_heatmap(df: pd.DataFrame) -> None:
    """Create side-by-side heatmaps of Sales ($K) and Profit Margin (%) across Region x Segment."""
    sales_piv = df.pivot_table(index="Region", columns="Segment", values="Sales", aggfunc="sum") / 1e3
    profit_piv = df.pivot_table(index="Region", columns="Segment", values="Profit", aggfunc="sum") / 1e3
    margin_piv = (profit_piv / sales_piv) * 100

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    fig.suptitle(
        "Regional & Segment Performance: West Leads Margins While Central Lags",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    sns.heatmap(sales_piv, annot=True, fmt=".1f", cmap="Blues", linewidths=0.6, cbar_kws={"label": "Sales ($K)"}, ax=axes[0])
    axes[0].set_title("Total Sales ($ Thousands)", fontweight="bold")

    sns.heatmap(margin_piv, annot=True, fmt=".1f", cmap="RdYlGn", center=12, linewidths=0.6, cbar_kws={"label": "Profit Margin (%)"}, ax=axes[1])
    axes[1].set_title("Net Profit Margin (%)", fontweight="bold")

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save_chart(fig, "05_region_segment_heatmap.png")


def chart_06_shipping_and_pareto(df: pd.DataFrame) -> None:
    """Plot shipping mode lead times and State revenue Pareto (80/20) curve."""
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6))
    fig.suptitle(
        "Operational & Geographic Concentration: Delivery Lead Times & State Pareto",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    # Left: Ship Mode lead time boxplot
    order_modes = ["Same Day", "First Class", "Second Class", "Standard Class"]
    sns.boxplot(
        data=df,
        x="Ship Mode",
        y="Ship Days",
        order=order_modes,
        hue="Ship Mode",
        palette="viridis",
        legend=False,
        ax=axes[0],
    )
    mode_counts = df["Ship Mode"].value_counts()
    axes[0].set_xticks(range(len(order_modes)))
    axes[0].set_xticklabels([f"{m}\n(n={mode_counts[m]:,})" for m in order_modes])
    axes[0].set_title("Delivery Lead Time (Days) by Shipping Tier", fontweight="bold")
    axes[0].set_ylabel("Days from Order to Ship")
    axes[0].set_xlabel("")

    # Right: Top 15 States Pareto
    state_sales = df.groupby("State")["Sales"].sum().sort_values(ascending=False)
    cum_pct = state_sales.cumsum() / state_sales.sum() * 100
    n_80 = int((cum_pct <= 80).sum()) + 1
    top15 = state_sales.head(15)
    top15_cum = cum_pct.head(15)

    ax_bar = axes[1]
    ax_bar.bar(range(len(top15)), top15.values / 1e3, color=PRIMARY_BLUE, alpha=0.85, label="State Sales ($K)")
    ax_bar.set_xticks(range(len(top15)))
    ax_bar.set_xticklabels(top15.index, rotation=45, ha="right", fontsize=8.5)
    ax_bar.set_ylabel("Sales ($ Thousands)")
    ax_bar.set_title(f"Top 15 States Pareto ({n_80} of {len(state_sales)} States Drive 80% of Sales)", fontweight="bold")

    ax_line = ax_bar.twinx()
    ax_line.plot(range(len(top15)), top15_cum.values, color=CORAL, marker="o", linewidth=2.2, label="Cumulative %")
    ax_line.axhline(80, color=TEAL, linestyle="--", linewidth=1.3, label="80% Threshold")
    ax_line.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax_line.set_ylim(0, 105)
    ax_line.set_ylabel("Cumulative Revenue Share")

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save_chart(fig, "06_shipping_mode_pareto.png")


def build_interactive_dashboard(df: pd.DataFrame, kpis: dict) -> None:
    """Create a self-contained interactive Plotly HTML dashboard."""
    monthly = df.groupby("Order Month")[["Sales", "Profit"]].sum().reset_index()
    sub = df.groupby("Sub-Category")[["Sales", "Profit"]].sum().sort_values("Profit").reset_index()
    reg_seg = (
        df.groupby(["Region", "Segment"])[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .assign(Margin=lambda d: d["Profit"] / d["Sales"] * 100)
    )
    disc = df.groupby("Discount Tier", observed=False)[["Profit", "Sales"]].mean().reset_index()

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Monthly Sales & Profit Trend",
            "Profit by Sub-Category ($)",
            "Mean Profit per Order Line by Discount Tier",
            "Profit Margin (%) by Region & Segment",
        ),
        vertical_spacing=0.16,
        horizontal_spacing=0.12,
    )

    fig.add_trace(
        go.Scatter(x=monthly["Order Month"], y=monthly["Sales"], name="Monthly Sales", line={"color": PRIMARY_BLUE, "width": 2.5}),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(x=monthly["Order Month"], y=monthly["Profit"], name="Monthly Profit", line={"color": TEAL, "width": 2}),
        row=1,
        col=1,
    )

    sub_colors = [CORAL if p < 0 else TEAL for p in sub["Profit"]]
    fig.add_trace(
        go.Bar(
            y=sub["Sub-Category"],
            x=sub["Profit"],
            orientation="h",
            marker_color=sub_colors,
            name="Sub-Category Profit",
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    disc_colors = [TEAL if p >= 0 else CORAL for p in disc["Profit"]]
    fig.add_trace(
        go.Bar(
            x=disc["Discount Tier"].astype(str),
            y=disc["Profit"],
            marker_color=disc_colors,
            name="Mean Profit",
            showlegend=False,
        ),
        row=2,
        col=1,
    )

    for seg in reg_seg["Segment"].unique():
        seg_df = reg_seg[reg_seg["Segment"] == seg]
        fig.add_trace(
            go.Bar(x=seg_df["Region"], y=seg_df["Margin"].round(2), name=seg),
            row=2,
            col=2,
        )

    fig.update_layout(
        title={
            "text": (
                f"Superstore Interactive BI Dashboard | Sales: ${kpis['total_sales']:,.0f} | "
                f"Profit: ${kpis['total_profit']:,.0f} ({kpis['overall_margin_pct']:.1f}% Margin)"
            ),
            "x": 0.5,
        },
        template="plotly_white",
        height=850,
        barmode="group",
    )

    out_html = OUTPUT_DIR / "interactive_dashboard.html"
    fig.write_html(out_html, include_plotlyjs="cdn")
    print(f"Saved interactive dashboard: {out_html}")


def write_storytelling_report(df: pd.DataFrame, kpis: dict) -> None:
    """Write a Business Data Storytelling report matching the generated visuals."""
    sub = df.groupby("Sub-Category")[["Sales", "Profit"]].sum().sort_values("Profit")
    worst_sub = sub.head(3)
    best_sub = sub.tail(3).iloc[::-1]
    disc = df.groupby("Discount Tier", observed=False).agg(
        mean_profit=("Profit", "mean"), loss_pct=("Is Loss", lambda s: s.mean() * 100)
    )
    reg = df.groupby("Region")[["Sales", "Profit"]].sum().assign(margin=lambda d: d["Profit"] / d["Sales"] * 100)

    report = f"""# Data Visualization & Storytelling Report — Sample Superstore (2015–2018)

## 1. Executive Summary
- **Date Range**: `{kpis["date_min"]}` to `{kpis["date_max"]}` (`{kpis["clean_order_rows"]:,}` clean order lines from `{kpis["unique_orders"]:,}` orders across `{kpis["unique_customers"]:,}` customers).
- **Headline KPIs**:
  - **Total Revenue**: `${kpis["total_sales"]:,.2f}`
  - **Total Net Profit**: `${kpis["total_profit"]:,.2f}` (`{kpis["overall_margin_pct"]:.2f}%` overall margin)
  - **Loss-Making Order Lines**: `{kpis["loss_order_line_pct"]:.2f}%`
  - **Returned Order Line Rate**: `{kpis["returned_line_pct"]:.2f}%`
  - **Average Shipping Lead Time**: `{kpis["avg_ship_days"]:.2f} days`

---

## 2. Key Visual Insights

### Insight 1 — Strong Top-Line Growth & Q4 Seasonality (`01_executive_kpi_dashboard.png`, `02_monthly_sales_profit_trend.png`)
Revenue climbs steadily year over year with dramatic Q4 (September–December) surges driven by corporate year-end purchasing and holiday retail demand. However, net profit does not scale proportionally in every peak month because heavy promotional discounting erodes margins.

### Insight 2 — Sub-Category Profit Polarity (`03_category_subcategory_profitability.png`)
- **Top Profit Engines**:
  - `Copiers`: `${best_sub.loc["Copiers", "Profit"]:,.2f}` profit on `${best_sub.loc["Copiers", "Sales"]:,.2f}` sales
  - `Phones`: `${best_sub.loc["Phones", "Profit"]:,.2f}` profit on `${best_sub.loc["Phones", "Sales"]:,.2f}` sales
  - `Accessories`: `${best_sub.loc["Accessories", "Profit"]:,.2f}` profit on `${best_sub.loc["Accessories", "Sales"]:,.2f}` sales
- **Major Profit Drains**:
  - `Tables`: `${worst_sub.loc["Tables", "Profit"]:,.2f}` net loss despite `${worst_sub.loc["Tables", "Sales"]:,.2f}` in sales
  - `Bookcases`: `${worst_sub.loc["Bookcases", "Profit"]:,.2f}` net loss
  - `Supplies`: `${worst_sub.loc["Supplies", "Profit"]:,.2f}` net loss

### Insight 3 — The 20% Discount Cliff (`04_discount_vs_profit_impact.png`)
- **0% Discount**: Mean profit `${disc.loc["0% (No Disc.)", "mean_profit"]:+.2f}` per line (`{disc.loc["0% (No Disc.)", "loss_pct"]:.1f}%` loss rate)
- **16%–20% Discount**: Mean profit `${disc.loc["16%-20%", "mean_profit"]:+.2f}` per line (`{disc.loc["16%-20%", "loss_pct"]:.1f}%` loss rate)
- **21%–40% Discount**: Mean profit plunges to `${disc.loc["21%-40%", "mean_profit"]:+.2f}` (`{disc.loc["21%-40%", "loss_pct"]:.1f}%` loss rate)
- **>40% Discount**: Mean profit collapses to `${disc.loc[">40%", "mean_profit"]:+.2f}` (`{disc.loc[">40%", "loss_pct"]:.1f}%` loss rate)

### Insight 4 — Regional Margin Disparity & State Concentration (`05_region_segment_heatmap.png`, `06_shipping_mode_pareto.png`)
- **West Region**: Highest profit margin at `{reg.loc["West", "margin"]:.2f}%` (`${reg.loc["West", "Profit"]:,.2f}` profit).
- **Central Region**: Lowest profit margin at `{reg.loc["Central", "margin"]:.2f}%` (`${reg.loc["Central", "Profit"]:,.2f}` profit), dragged down by deep discounting in Texas and Illinois.

---

## 3. Strategic Business Recommendations
1. **Cap Standard Discounts at 20%**: Require VP/finance approval for any discount above 20%, particularly on Furniture (`Tables`, `Bookcases`).
2. **Reprice or Bundle Loss-Making Furniture**: Bundle `Tables` with high-margin `Chairs` or `Accessories`, and renegotiate freight/supplier costs.
3. **Replicate West Region Pricing Discipline in Central**: Audit Central region promo policies (especially Texas) where high revenue produces net losses.
4. **Pre-Stage Q4 Inventory & Carrier Capacity**: Lock in Standard/Second Class carrier capacity ahead of September–November demand spikes.
"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "Data_Storytelling_Report.md").write_text(report, encoding="utf-8")
    print(f"Saved report: {OUTPUT_DIR / 'Data_Storytelling_Report.md'}")


def main() -> None:
    """Run the full Data Visualization pipeline."""
    raw_path = download_dataset()
    df, kpis = prepare_superstore_data(raw_path)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    tableau_path = PROCESSED_DIR / "superstore_tableau_ready.csv"
    df.to_csv(tableau_path, index=False)
    print(f"Saved Tableau-ready dataset: {tableau_path}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "kpi_summary.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    chart_01_executive_kpi_dashboard(df, kpis)
    chart_02_monthly_trend(df)
    chart_03_subcategory_profitability(df)
    chart_04_discount_impact(df)
    chart_05_region_segment_heatmap(df)
    chart_06_shipping_and_pareto(df)
    build_interactive_dashboard(df, kpis)
    write_storytelling_report(df, kpis)
    print("Task 3 Data Visualization pipeline completed successfully.")


if __name__ == "__main__":
    main()

