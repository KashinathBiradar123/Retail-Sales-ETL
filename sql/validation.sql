-- =====================================================================
-- Retail Sales Data Warehouse -- Validation Queries
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Null foreign key checks on fact_sales
--    (should return 0 if every fact row maps to a dimension row)
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS null_customer_keys
FROM `retail_dw.fact_sales`
WHERE customer_key IS NULL;

SELECT COUNT(*) AS null_product_keys
FROM `retail_dw.fact_sales`
WHERE product_key IS NULL;

SELECT COUNT(*) AS null_store_keys
FROM `retail_dw.fact_sales`
WHERE store_key IS NULL;

SELECT COUNT(*) AS null_date_keys
FROM `retail_dw.fact_sales`
WHERE date_key IS NULL;

-- ---------------------------------------------------------------------
-- 2. Duplicate sale_id check
--    (should return zero rows if sale_id is unique)
-- ---------------------------------------------------------------------
SELECT sale_id, COUNT(*) AS occurrences
FROM `retail_dw.fact_sales`
GROUP BY sale_id
HAVING COUNT(*) > 1;

-- ---------------------------------------------------------------------
-- 3. Revenue validation: compare raw data total vs fact table total
--    Replace `retail_dw.raw_sales` with your staging table name.
--    The two totals should match (within rounding).
-- ---------------------------------------------------------------------
SELECT SUM(quantity * unit_price) AS raw_total_revenue
FROM `retail_dw.raw_sales`;

SELECT SUM(sales_amount) AS fact_total_revenue
FROM `retail_dw.fact_sales`;

-- ---------------------------------------------------------------------
-- 4. Orphan checks: fact rows whose dimension keys don't exist
--    (should return zero rows for a clean star schema)
-- ---------------------------------------------------------------------
SELECT f.sale_id
FROM `retail_dw.fact_sales` f
LEFT JOIN `retail_dw.dim_customer` c ON f.customer_key = c.customer_key
WHERE c.customer_key IS NULL;

SELECT f.sale_id
FROM `retail_dw.fact_sales` f
LEFT JOIN `retail_dw.dim_product` p ON f.product_key = p.product_key
WHERE p.product_key IS NULL;

SELECT f.sale_id
FROM `retail_dw.fact_sales` f
LEFT JOIN `retail_dw.dim_store` s ON f.store_key = s.store_key
WHERE s.store_key IS NULL;

SELECT f.sale_id
FROM `retail_dw.fact_sales` f
LEFT JOIN `retail_dw.dim_date` d ON f.date_key = d.date_key
WHERE d.date_key IS NULL;

-- ---------------------------------------------------------------------
-- 5. Sanity check: negative or zero sales amounts (should be none)
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS non_positive_sales
FROM `retail_dw.fact_sales`
WHERE sales_amount <= 0;
