-- =====================================================================
-- Retail Sales Data Warehouse -- Star Schema DDL (BigQuery)
-- =====================================================================
-- Run this after creating the dataset, e.g.:
--   bq mk --dataset YOUR_PROJECT:retail_dw
-- or in BigQuery console:
--   CREATE SCHEMA IF NOT EXISTS `your_project.retail_dw`;
-- =====================================================================

-- ---------------------------------------------------------------------
-- Dimension: Customer
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `retail_dw.dim_customer` (
  customer_key INT64 NOT NULL,
  customer_id  INT64 NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimension: Product
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `retail_dw.dim_product` (
  product_key INT64  NOT NULL,
  stock_code  STRING NOT NULL,
  description STRING
);

-- ---------------------------------------------------------------------
-- Dimension: Store (Country acts as the store/location)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `retail_dw.dim_store` (
  store_key INT64  NOT NULL,
  country   STRING NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimension: Date
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `retail_dw.dim_date` (
  date_key  INT64 NOT NULL,
  full_date DATE  NOT NULL,
  day       INT64,
  month     INT64,
  year      INT64,
  weekday   STRING
);

-- ---------------------------------------------------------------------
-- Fact: Sales
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `retail_dw.fact_sales` (
  sale_id      INT64   NOT NULL,
  invoice_no   STRING,
  customer_key INT64,
  product_key  INT64,
  store_key    INT64,
  date_key     INT64,
  quantity     INT64,
  sales_amount NUMERIC
);
