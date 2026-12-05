-- Monthly revenue trend
SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(revenue),2) AS revenue,
       COUNT(*) AS orders, ROUND(AVG(revenue),2) AS avg_order_value
FROM sales GROUP BY month ORDER BY month;

-- Top 5 products by revenue
SELECT product, category, ROUND(SUM(revenue),2) AS revenue, SUM(quantity) AS units
FROM sales GROUP BY product, category ORDER BY revenue DESC LIMIT 5;

-- Revenue by region and category
SELECT region, category, ROUND(SUM(revenue),2) AS revenue
FROM sales GROUP BY region, category ORDER BY region, revenue DESC;

-- Month-over-month growth
WITH m AS (SELECT strftime('%Y-%m', order_date) AS month, SUM(revenue) AS rev FROM sales GROUP BY month)
SELECT month, ROUND(rev,2) AS revenue,
       ROUND(100.0*(rev - LAG(rev) OVER (ORDER BY month)) / LAG(rev) OVER (ORDER BY month),1) AS mom_growth_pct
FROM m;
