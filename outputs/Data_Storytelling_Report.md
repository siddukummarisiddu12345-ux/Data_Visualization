# Data Visualization & Storytelling Report — Sample Superstore (2015–2018)

## 1. Executive Summary
- **Date Range**: `2015-01-03` to `2018-12-30` (`9,994` clean order lines from `5,009` orders across `793` customers).
- **Headline KPIs**:
  - **Total Revenue**: `$2,297,200.86`
  - **Total Net Profit**: `$286,397.02` (`12.47%` overall margin)
  - **Loss-Making Order Lines**: `18.72%`
  - **Returned Order Line Rate**: `8.00%`
  - **Average Shipping Lead Time**: `3.96 days`

---

## 2. Key Visual Insights

### Insight 1 — Strong Top-Line Growth & Q4 Seasonality (`01_executive_kpi_dashboard.png`, `02_monthly_sales_profit_trend.png`)
Revenue climbs steadily year over year with dramatic Q4 (September–December) surges driven by corporate year-end purchasing and holiday retail demand. However, net profit does not scale proportionally in every peak month because heavy promotional discounting erodes margins.

### Insight 2 — Sub-Category Profit Polarity (`03_category_subcategory_profitability.png`)
- **Top Profit Engines**:
  - `Copiers`: `$55,617.82` profit on `$149,528.03` sales
  - `Phones`: `$44,515.73` profit on `$330,007.05` sales
  - `Accessories`: `$41,936.64` profit on `$167,380.32` sales
- **Major Profit Drains**:
  - `Tables`: `$-17,725.48` net loss despite `$206,965.53` in sales
  - `Bookcases`: `$-3,472.56` net loss
  - `Supplies`: `$-1,189.10` net loss

### Insight 3 — The 20% Discount Cliff (`04_discount_vs_profit_impact.png`)
- **0% Discount**: Mean profit `$+66.90` per line (`0.0%` loss rate)
- **16%–20% Discount**: Mean profit `$+24.70` per line (`13.7%` loss rate)
- **21%–40% Discount**: Mean profit plunges to `$-77.86` (`90.2%` loss rate)
- **>40% Discount**: Mean profit collapses to `$-106.71` (`100.0%` loss rate)

### Insight 4 — Regional Margin Disparity & State Concentration (`05_region_segment_heatmap.png`, `06_shipping_mode_pareto.png`)
- **West Region**: Highest profit margin at `14.94%` (`$108,418.45` profit).
- **Central Region**: Lowest profit margin at `7.92%` (`$39,706.36` profit), dragged down by deep discounting in Texas and Illinois.

---

## 3. Strategic Business Recommendations
1. **Cap Standard Discounts at 20%**: Require VP/finance approval for any discount above 20%, particularly on Furniture (`Tables`, `Bookcases`).
2. **Reprice or Bundle Loss-Making Furniture**: Bundle `Tables` with high-margin `Chairs` or `Accessories`, and renegotiate freight/supplier costs.
3. **Replicate West Region Pricing Discipline in Central**: Audit Central region promo policies (especially Texas) where high revenue produces net losses.
4. **Pre-Stage Q4 Inventory & Carrier Capacity**: Lock in Standard/Second Class carrier capacity ahead of September–November demand spikes.
