# Retail Sales Data Warehouse & ETL Pipeline

A retail analytics data warehouse built with **Python**, **SQL**, and
**BigQuery**, using a **Star Schema** design (one fact table + four
dimension tables).

```
Raw CSV Files
      |
Python ETL (extract -> transform -> load)
      |
Data Cleaning
      |
BigQuery Staging Tables
      |
Star Schema (Fact & Dimension Tables)
      |
SQL Analytics Queries
      |
Power BI / Looker Studio Dashboard
```

## Star Schema

| Table          | Type      | Key columns                                                                 |
|----------------|-----------|------------------------------------------------------------------------------|
| `dim_customer` | Dimension | `customer_key`, `customer_id`                                               |
| `dim_product`  | Dimension | `product_key`, `stock_code`, `description`                                 |
| `dim_store`    | Dimension | `store_key`, `country`                                                      |
| `dim_date`     | Dimension | `date_key`, `full_date`, `day`, `month`, `year`, `weekday`                  |
| `fact_sales`   | Fact      | `sale_id`, `invoice_no`, `customer_key`, `product_key`, `store_key`, `date_key`, `quantity`, `sales_amount` |

## Project Structure

```
Retail-Sales-ETL/
|
|-- data/
|   |-- generate_sample_data.py   # creates a synthetic test dataset
|   |-- retail_sample.csv         # sample data (or drop in the real dataset as retail.csv)
|   `-- processed/                # local output of dim_*/fact_* tables (CSV)
|
|-- sql/
|   |-- create_tables.sql         # BigQuery DDL for the star schema
|   |-- validation.sql            # data quality checks
|   `-- analytics.sql             # KPI / dashboard queries
|
|-- etl/
|   |-- extract.py                # Step 1: read raw CSV
|   |-- transform.py              # Step 2: clean data + build star schema
|   |-- load.py                   # Step 3: load to BigQuery or local CSV
|   `-- main.py                   # orchestrates extract -> transform -> load
|
|-- dashboard/
|   `-- screenshots/              # dashboard screenshots go here
|
|-- requirements.txt
`-- README.md
```

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **(Optional) Get a larger dataset**

   - Recommended: [Online Retail Dataset (UCI)](https://archive.ics.uci.edu/dataset/352/online+retail) -- 500K+ records
   - Alternative: any Kaggle retail sales dataset with similar columns

   Save it as `data/retail.csv`. Or generate a small synthetic dataset for
   testing without downloading anything:

   ```bash
   cd data
   python generate_sample_data.py --rows 5000 --output retail_sample.csv
   ```

   Column requirements: `InvoiceNo, StockCode, Description, Quantity,
   InvoiceDate, UnitPrice, CustomerID, Country`

## Running the Pipeline

### Option A -- Local only (no BigQuery needed)

This is the easiest way to verify everything works. It writes the resulting
`dim_*` and `fact_sales` tables as CSV files to `data/processed/`.

```bash
cd etl
python main.py --input ../data/retail_sample.csv
```

### Option B -- Load into BigQuery

1. Create a Google Cloud project and enable the BigQuery API.
2. Create a service account with BigQuery Data Editor + Job User roles, and
   download its JSON key.
3. Authenticate:

   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
   ```

4. Run the pipeline, pointing at your project:

   ```bash
   cd etl
   python main.py --input ../data/retail_sample.csv --project YOUR_GCP_PROJECT_ID
   ```

   This creates the `retail_dw` dataset (if it doesn't exist) and loads
   `dim_customer`, `dim_product`, `dim_store`, `dim_date`, and `fact_sales`.

   If you'd rather create the tables with explicit schemas first, run
   `sql/create_tables.sql` in the BigQuery console before loading.

## Validation

Run the queries in `sql/validation.sql` in BigQuery to check for:

- Null foreign keys in `fact_sales`
- Duplicate `sale_id` values
- Orphaned fact rows (referencing missing dimension keys)
- Revenue totals matching between raw data and the fact table

## Analytics

`sql/analytics.sql` contains ready-to-use queries for:

- Top 10 products by revenue
- Top 10 customers by revenue
- Monthly revenue trend
- Sales by country
- Overall revenue / units / order KPIs
- Average order value by month

## Dashboard

Connect Power BI or Looker Studio directly to your `retail_dw` BigQuery
dataset (or to the views built from `analytics.sql`) and build:

- Revenue KPI card
- Monthly sales trend line chart
- Top 10 products bar chart
- Top customers table
- Sales by country map/bar chart

Save screenshots of the finished dashboard in `dashboard/screenshots/`.

## Resume Summary

> **Retail Sales Data Warehouse & ETL Pipeline** | SQL, Python, BigQuery, Data Modeling
> - Designed a retail analytics data warehouse using Star Schema architecture with a Sales fact table and Customer, Product, Store, and Date dimensions.
> - Built ETL pipelines processing 500K+ sales records using Python and SQL.
> - Loaded transformed datasets into BigQuery and implemented data quality validation checks.
> - Developed KPI-ready analytical datasets and dashboards for revenue, inventory, and customer analytics.
