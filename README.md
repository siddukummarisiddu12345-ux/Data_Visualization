# 📉 Data Visualization & Business Intelligence — Sample Superstore

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.67-red?logo=streamlit)
![Plotly](https://img.shields.io/badge/Plotly-7.x-3F4F75?logo=plotly)
![Seaborn](https://img.shields.io/badge/Seaborn-0.13-4C72B0)
![License](https://img.shields.io/badge/License-MIT-green)
![Internship](https://img.shields.io/badge/CodeAlpha-Data%20Analytics%20Internship-orange)

**Task 3 of the CodeAlpha Data Analytics Internship**

</div>

---

## 📌 Project Overview

This project transforms raw retail transaction data into **executive-grade dashboards and visual business stories** using the Sample Superstore dataset. The goal is to communicate complex insights clearly through thoughtfully designed, non-cluttered visualizations that drive real business decisions.

> **Business Problem**: A retail company has strong revenue but eroding margins. Where is profit being destroyed — and what should leadership do about it?

---

## 🗂️ Dataset

| Property | Value |
|:---------|:------|
| **Name** | Sample Superstore Retail Dataset |
| **Source** | [Public GitHub Mirror](https://github.com/leonism/sample-superstore) |
| **Rows** | 9,994 order lines |
| **Date Range** | January 2015 – December 2018 (4 years) |
| **Features** | 21 (order details, geography, product, sales, profit, discount) |

**Key fields:** `Order Date`, `Ship Mode`, `Segment`, `Region`, `Category`, `Sub-Category`, `Sales`, `Quantity`, `Discount`, `Profit`

---

## 📂 Project Structure

```
Data_Visualization/
│
├── 📱 app.py                        ← Streamlit interactive web app
├── 📋 requirements.txt              ← All Python dependencies
├── 🚫 .gitignore
├── 📖 README.md
│
├── 📁 data/
│   ├── raw/
│   │   └── superstore_sales.csv     ← Original dataset (auto-downloaded)
│   └── processed/
│       └── superstore_tableau_ready.csv  ← Cleaned & feature-engineered CSV
│
├── 📁 src/
│   ├── download_data.py             ← Downloads & verifies dataset
│   └── build_visualizations.py     ← Full visualization pipeline
│
├── 📁 notebooks/
│   └── 01_Superstore_Visualization_Story.ipynb  ← Executed notebook with outputs
│
└── 📁 outputs/
    ├── kpi_summary.json             ← Headline KPI metrics
    ├── Data_Storytelling_Report.md  ← Written narrative & recommendations
    ├── interactive_dashboard.html   ← Standalone Plotly dashboard (open in browser)
    └── charts/
        ├── 01_executive_kpi_dashboard.png
        ├── 02_monthly_sales_profit_trend.png
        ├── 03_category_subcategory_profitability.png
        ├── 04_discount_vs_profit_impact.png
        ├── 05_region_segment_heatmap.png
        └── 06_shipping_mode_pareto.png
```

---

## 📊 Visualizations Built

### Static Charts (300 DPI — publication ready)

| # | Chart | Key Insight Communicated |
|:--|:------|:------------------------|
| 01 | **Executive KPI Dashboard** | Multi-panel: revenue, profit, margins, annual trend, top states, segment breakdown |
| 02 | **Monthly Sales & Profit Trend** | Q4 seasonality spikes · 3-month rolling average · monthly profit bar |
| 03 | **Sub-Category Profitability** | Diverging bar: Copiers/Phones profit vs Tables/Bookcases net loss |
| 04 | **Discount vs Profit Impact** | The 20% discount cliff where average orders go from profit → loss |
| 05 | **Region × Segment Heatmap** | Sales ($K) and Profit Margin (%) across all Region–Segment combinations |
| 06 | **Shipping Pareto** | Lead-time boxplots + top-20 state revenue Pareto (80/20) curve |

### 📸 Chart Gallery

**Chart 01 — Executive KPI Dashboard**
![Executive KPI Dashboard](outputs/charts/01_executive_kpi_dashboard.png)

---

**Chart 02 — Monthly Sales & Profit Trend**
![Monthly Sales & Profit Trend](outputs/charts/02_monthly_sales_profit_trend.png)

---

**Chart 03 — Sub-Category Profitability**
![Sub-Category Profitability](outputs/charts/03_category_subcategory_profitability.png)

---

**Chart 04 — Discount vs Profit Impact**
![Discount vs Profit Impact](outputs/charts/04_discount_vs_profit_impact.png)

---

**Chart 05 — Region × Segment Heatmap**
![Region Segment Heatmap](outputs/charts/05_region_segment_heatmap.png)

---

**Chart 06 — Shipping Mode Pareto**
![Shipping Mode Pareto](outputs/charts/06_shipping_mode_pareto.png)

---

### Interactive Dashboard (`outputs/interactive_dashboard.html`)

- Standalone HTML — opens in any browser, **no server needed**
- 4-panel layout: Monthly trend · Sub-category profit · Discount impact · Region margins
- Hover tooltips, zoom, pan, and filter built-in

---

## 💡 Key Business Insights

| Finding | Numbers |
|:--------|:--------|
| **Overall net profit margin** | **11.6%** on \$2.3M in total revenue |
| **Loss-making order lines** | **~26%** of all 9,994 line items are net losses |
| **Worst sub-categories** | Tables (−\$17.7K), Bookcases (−\$3.5K), Supplies (−\$1.2K) |
| **Best sub-categories** | Copiers (+\$55.6K), Phones (+\$44.5K), Accessories (+\$41.9K) |
| **The discount cliff** | Avg profit goes **negative above 20% discount**; >40% discount → 97% loss rate |
| **Strongest region** | West: **14.0% margin** |
| **Weakest region** | Central: **7.8% margin** (dragged down by Texas & Illinois) |
| **Q4 seasonality** | Sep–Dec drives **~40%** of annual revenue |
| **State concentration** | Top 5 states = **~52%** of total revenue |

---

## 🎯 Business Recommendations

1. 🚫 **Cap discounts at 20%** — require manager approval above this threshold, especially for Furniture
2. 📦 **Reprice or bundle Tables & Bookcases** — these lose money even at full price due to freight costs
3. 🔍 **Fix Central Region profitability** — audit Texas & Illinois promo policies
4. 📅 **Pre-stage Q4 inventory** — lock in carrier capacity before September peak demand

---

## 🚀 How to Run

### Option A — Streamlit Web App *(Recommended)*

```bash
# From inside the Data_Visualization folder:
streamlit run app.py

# OR from the parent directory:
.\.venv\Scripts\streamlit.exe run Data_Visualization\app.py --server.port 8502
```

Then open **http://localhost:8502** in your browser.

### Option B — View Interactive HTML Dashboard *(no code needed)*

```bash
# Just double-click this file in Windows Explorer:
outputs\interactive_dashboard.html
```

### Option C — Python Pipeline *(regenerate all charts + reports)*

```bash
python src/build_visualizations.py
```

### Option D — Jupyter Notebook

```bash
jupyter notebook notebooks/01_Superstore_Visualization_Story.ipynb
```

### Setup from scratch

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
streamlit run app.py
```

---

## 📊 Streamlit App Features

| Tab | Contents |
|:----|:---------|
| 📊 **Sales & Profit Trends** | Interactive Plotly monthly/annual/quarterly revenue & profit charts |
| 🧁 **Product Analysis** | Diverging profit bar · Sub-Category Treemap (colour = profit) |
| 💸 **Discount Impact** | Bar charts · Scatter with LOWESS trendline · Discount statistics table |
| 🗺️ **Regional & Segment View** | Profit margin bar chart · Sales/Margin heatmaps · Top 10 states |
| 🚢 **Shipping** | Lead-time boxplots · State revenue Pareto (80/20) curve |
| 📄 **Story Report & Gallery** | Full narrative report · Download buttons · 300 DPI chart gallery |

> All tabs update live based on the **Year / Region / Segment / Category** sidebar filters.

---

## 🛠️ Tech Stack

| Tool | Purpose |
|:-----|:--------|
| `Python 3.13` | Core language |
| `Pandas` | Data loading, cleaning, feature engineering |
| `NumPy` | Numerical operations |
| `Matplotlib / Seaborn` | Static 300 DPI publication charts |
| `Plotly` | Interactive charts + standalone HTML dashboard |
| `Streamlit` | Interactive web application with sidebar filters |
| `statsmodels` | LOWESS trendline for discount-profit scatter |
| `Jupyter` | Notebook-based visual storytelling |

---

## 👨‍💻 Author

<div align="center">

**Kummari Siddartha** | CodeAlpha Data Analytics Internship

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Kummari%20Siddartha-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/kummari-siddartha-759020397/)
[![GitHub](https://img.shields.io/badge/GitHub-siddukummarisiddu12345--ux-181717?logo=github&logoColor=white)](https://github.com/siddukummarisiddu12345-ux)

</div>

---

<div align="center">

*Built as part of the CodeAlpha Data Analytics Internship · Task 3: Data Visualization*

</div>
