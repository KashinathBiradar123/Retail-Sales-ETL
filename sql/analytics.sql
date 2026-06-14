-- =====================================================================
-- Retail Sales Data Warehouse -- Analytics Queries
-- =====================================================================

-- ---------------------------------------------------------------------
-- Top 10 products by revenue
-- ---------------------------------------------------------------------
SELECT
  p.description AS product_name,
  SUM(f.sales_amount) AS revenue,
  SUM(f.quantity) AS units_sold
FROM `retail_dw.fact_sales` f
JOIN `retail_dw.dim_product` p ON f.product_key = p.product_key
GROUP BY p.description
ORDER BY revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Top 10 customers by revenue
-- ---------------------------------------------------------------------
SELECT
  c.customer_id,
  SUM(f.sales_amount) AS revenue,
  COUNT(DISTINCT f.sale_id) AS num_orders
FROM `retail_dw.fact_sales` f
JOIN `retail_dw.dim_customer` c ON f.customer_key = c.customer_key
GROUP BY c.customer_id
ORDER BY revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Monthly revenue trend
-- ---------------------------------------------------------------------
SELECT
  d.year,
  d.month,
  SUM(f.sales_amount) AS revenue
FROM `retail_dw.fact_sales` f
JOIN `retail_dw.dim_date` d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- ---------------------------------------------------------------------
-- Sales by country
-- ---------------------------------------------------------------------
SELECT
  s.country,
  SUM(f.sales_amount) AS revenue,
  SUM(f.quantity) AS units_sold
FROM `retail_dw.fact_sales` f
JOIN `retail_dw.dim_store` s ON f.store_key = s.store_key
GROUP BY s.country
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Overall revenue KPI
-- ---------------------------------------------------------------------
SELECT
  SUM(sales_amount) AS total_revenue,
  SUM(quantity) AS total_units_sold,
  COUNT(DISTINCT sale_id) AS total_orders
FROM `retail_dw.fact_sales`;

-- ---------------------------------------------------------------------
-- Average order value by month
-- ---------------------------------------------------------------------
SELECT
  d.year,
  d.month,
  SUM(f.sales_amount) / COUNT(DISTINCT f.invoice_no) AS avg_order_value
FROM `retail_dw.fact_sales` f
JOIN `retail_dw.dim_date` d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
