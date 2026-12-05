# Sales Data Analysis Dashboard

End-to-end sales analysis: raw data → cleaning → SQL → interactive dashboard → written report.

## What I did
- **Prepared** 15,506 raw order rows with Python (Pandas): removed duplicates, fixed inconsistent text, handled missing values, derived revenue.
- **Loaded into SQLite** and wrote SQL for monthly trends, top products, region/category splits and MoM growth ([`sql/analysis.sql`](sql/analysis.sql)).
- **Built an interactive dashboard** showing monthly trends and top products ([`dashboard.html`](dashboard.html), open in a browser).
- **Wrote a short report** of findings and recommendations: [`REPORT.md`](REPORT.md).

## Run it
```bash
pip install -r ../requirements.txt
python generate_data.py
python build_dashboard.py
```
> Built with Plotly so it runs without a licence. To replicate it in **Power BI / Tableau**, connect to `data/sales.db` (or export the `sales` table to CSV) and reuse the queries in `sql/analysis.sql`.
