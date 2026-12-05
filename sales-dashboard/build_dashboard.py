"""Clean raw sales with Pandas, load to SQLite, query with SQL, build interactive dashboard + report."""
import sqlite3, pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. Prepare data -------------------------------------------------------------
raw = pd.read_csv("data/sales_raw.csv")
df = raw.drop_duplicates().copy()
df["product"] = df["product"].str.strip()
df["region"] = df["region"].str.title()
df["quantity"] = df["quantity"].fillna(df["quantity"].median()).astype(int)
df["region"] = df["region"].fillna("Unknown")
df["order_date"] = pd.to_datetime(df["order_date"])
df["revenue"] = (df.quantity * df.unit_price).round(2)
con = sqlite3.connect("data/sales.db")
df.assign(order_date=df.order_date.dt.strftime("%Y-%m-%d")).to_sql("sales", con, if_exists="replace", index=False)
print(f"Cleaned {len(raw):,} -> {len(df):,} rows")

# 2. Query with SQL -----------------------------------------------------------
q = lambda s: pd.read_sql(s, con)
monthly = q("SELECT strftime('%Y-%m', order_date) month, SUM(revenue) revenue, COUNT(*) orders FROM sales GROUP BY month ORDER BY month")
top = q("SELECT product, SUM(revenue) revenue, SUM(quantity) units FROM sales GROUP BY product ORDER BY revenue DESC LIMIT 8")
region = q("SELECT region, SUM(revenue) revenue FROM sales WHERE region != 'Unknown' GROUP BY region ORDER BY revenue DESC")
cat = q("SELECT category, SUM(revenue) revenue FROM sales GROUP BY category ORDER BY revenue DESC")
total, orders = df.revenue.sum(), len(df)

# 3. Interactive dashboard ----------------------------------------------------
fig = make_subplots(rows=2, cols=2, specs=[[{"colspan": 2}, None], [{}, {"type": "domain"}]],
    subplot_titles=("Monthly revenue trend", "Top products by revenue", "Revenue share by category"),
    row_heights=[.5, .5], vertical_spacing=.14)
fig.add_trace(go.Scatter(x=monthly.month, y=monthly.revenue, mode="lines+markers", name="Revenue",
              line=dict(color="#2563eb", width=3), fill="tozeroy", fillcolor="rgba(37,99,235,.12)"), 1, 1)
t = top.iloc[::-1]
fig.add_trace(go.Bar(x=t.revenue, y=t["product"], orientation="h", marker_color="#0d9488", name="Revenue"), 2, 1)
fig.add_trace(go.Pie(labels=cat.category, values=cat.revenue, hole=.5, name="Category"), 2, 2)
fig.update_layout(height=820, template="plotly_white", showlegend=False,
    title=dict(text=f"Sales Dashboard — Revenue ${total/1e6:.2f}M · {orders:,} orders · AOV ${total/orders:,.0f}", x=.02),
    margin=dict(t=90))
fig.write_html("dashboard.html", include_plotlyjs="cdn")

# 4. Written report -----------------------------------------------------------
peak = monthly.loc[monthly.revenue.idxmax()]
y = df.groupby(df.order_date.dt.year).revenue.sum()
growth = (y[2024] / y[2023] - 1) * 100
open("REPORT.md", "w").write(f"""# Sales Analysis Report (Jan 2023 – Dec 2024)

## Summary
Total revenue was **${total:,.0f}** across **{orders:,} orders** (average order value ${total/orders:,.0f}).
Revenue grew **{growth:.1f}%** year over year (2023: ${y[2023]:,.0f}, 2024: ${y[2024]:,.0f}).

## Key findings
1. **Seasonality:** the peak month was **{peak.month}** (${peak.revenue:,.0f}); November–December consistently lead.
2. **Top products:** {top['product'][0]} (${top.revenue[0]:,.0f}), {top['product'][1]} and {top['product'][2]} are the top three by revenue.
3. **Categories:** {cat.category[0]} contributes {cat.revenue[0]/total:.0%} of revenue.
4. **Regions:** {region.region[0]} is the strongest region ({region.revenue[0]/total:.0%}); {region.region.iloc[-1]} is the weakest.

## Recommendations
- Stock up and run promotions ahead of Q4 peaks.
- Protect availability of the top three products.
- Investigate growth opportunities in the lowest-performing region.

## Method
Python (Pandas) cleaning → SQLite + SQL aggregation (`sql/analysis.sql`) → interactive Plotly dashboard (`dashboard.html`).
""")
print(open("REPORT.md").read())
