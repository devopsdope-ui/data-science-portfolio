# Sales Analysis Report (Jan 2023 – Dec 2024)

## Summary
Total revenue was **$7,590,873** across **15,356 orders** (average order value $494).
Revenue grew **8.2%** year over year (2023: $3,645,728, 2024: $3,945,146).

## Key findings
1. **Seasonality:** the peak month was **2024-11** ($405,943); November–December consistently lead.
2. **Top products:** Laptop Pro 15 ($3,131,336), 4K Monitor and Tablet 10in are the top three by revenue.
3. **Categories:** Electronics contributes 66% of revenue.
4. **Regions:** North is the strongest region (28%); South is the weakest.

## Recommendations
- Stock up and run promotions ahead of Q4 peaks.
- Protect availability of the top three products.
- Investigate growth opportunities in the lowest-performing region.

## Method
Python (Pandas) cleaning → SQLite + SQL aggregation (`sql/analysis.sql`) → interactive Plotly dashboard (`dashboard.html`).
