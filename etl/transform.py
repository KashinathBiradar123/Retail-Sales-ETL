"""
Transform step of the Retail Sales ETL Pipeline.

Cleans raw retail data and builds a star schema with:
    - dim_customer
    - dim_product
    - dim_store   (Country acts as the "store")
    - dim_date
    - fact_sales
"""

import logging

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw retail data:
        - standardize column names
        - drop exact duplicate rows
        - drop rows missing essential identifiers
        - remove cancelled invoices and non-positive quantity/price rows
        - fix data types
        - derive sales_amount = Quantity * UnitPrice
    """
    initial_rows = len(df)

    df.columns = [c.strip() for c in df.columns]

    df = df.drop_duplicates()

    df = df.dropna(subset=["CustomerID", "InvoiceNo", "StockCode", "InvoiceDate"])

    # Remove cancelled/returned invoices (InvoiceNo starting with 'C')
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    # Keep only valid sales: positive quantity and price
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

    df["CustomerID"] = df["CustomerID"].astype(int)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    df["sales_amount"] = df["Quantity"] * df["UnitPrice"]

    removed = initial_rows - len(df)
    logger.info(
        "Cleaned data: %s -> %s rows (%s removed)",
        f"{initial_rows:,}", f"{len(df):,}", f"{removed:,}",
    )
    return df


def build_dim_customer(df: pd.DataFrame) -> pd.DataFrame:
    """Build the Customer dimension with a surrogate key."""
    dim = df[["CustomerID"]].drop_duplicates().reset_index(drop=True)
    dim.insert(0, "customer_key", range(1, len(dim) + 1))
    dim = dim.rename(columns={"CustomerID": "customer_id"})
    return dim


def build_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    """Build the Product dimension with a surrogate key."""
    dim = (
        df[["StockCode", "Description"]]
        .drop_duplicates(subset=["StockCode"])
        .reset_index(drop=True)
    )
    dim.insert(0, "product_key", range(1, len(dim) + 1))
    dim = dim.rename(columns={"StockCode": "stock_code", "Description": "description"})
    return dim


def build_dim_store(df: pd.DataFrame) -> pd.DataFrame:
    """Build the Store dimension. Country acts as the store/location."""
    dim = df[["Country"]].drop_duplicates().reset_index(drop=True)
    dim.insert(0, "store_key", range(1, len(dim) + 1))
    dim = dim.rename(columns={"Country": "country"})
    return dim


def build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    """Build the Date dimension covering every distinct order date."""
    dates = pd.DataFrame({"full_date": df["InvoiceDate"].dt.date.unique()})
    dates["full_date"] = pd.to_datetime(dates["full_date"])
    dates = dates.sort_values("full_date").reset_index(drop=True)

    dates.insert(0, "date_key", range(1, len(dates) + 1))
    dates["day"] = dates["full_date"].dt.day
    dates["month"] = dates["full_date"].dt.month
    dates["year"] = dates["full_date"].dt.year
    dates["weekday"] = dates["full_date"].dt.day_name()

    return dates[["date_key", "full_date", "day", "month", "year", "weekday"]]


def build_fact_sales(
    df: pd.DataFrame,
    dim_customer: pd.DataFrame,
    dim_product: pd.DataFrame,
    dim_store: pd.DataFrame,
    dim_date: pd.DataFrame,
) -> pd.DataFrame:
    """Build the Sales fact table by joining cleaned data to surrogate keys."""
    fact = df.copy()
    fact["full_date"] = pd.to_datetime(fact["InvoiceDate"].dt.date)

    fact = fact.merge(dim_customer, left_on="CustomerID", right_on="customer_id", how="left")
    fact = fact.merge(dim_product, left_on="StockCode", right_on="stock_code", how="left")
    fact = fact.merge(dim_store, left_on="Country", right_on="country", how="left")
    fact = fact.merge(dim_date[["date_key", "full_date"]], on="full_date", how="left")

    fact = fact.rename(columns={"InvoiceNo": "invoice_no", "Quantity": "quantity"})
    fact.insert(0, "sale_id", range(1, len(fact) + 1))

    fact_sales = fact[[
        "sale_id", "invoice_no", "customer_key", "product_key",
        "store_key", "date_key", "quantity", "sales_amount",
    ]]

    return fact_sales


def transform(df: pd.DataFrame) -> dict:
    """
    Run the full transformation pipeline.

    Returns:
        Dict mapping table name -> DataFrame for every star-schema table:
        dim_customer, dim_product, dim_store, dim_date, fact_sales
    """
    df = clean_data(df)

    dim_customer = build_dim_customer(df)
    dim_product = build_dim_product(df)
    dim_store = build_dim_store(df)
    dim_date = build_dim_date(df)
    fact_sales = build_fact_sales(df, dim_customer, dim_product, dim_store, dim_date)

    logger.info("dim_customer: %s rows", f"{len(dim_customer):,}")
    logger.info("dim_product:  %s rows", f"{len(dim_product):,}")
    logger.info("dim_store:    %s rows", f"{len(dim_store):,}")
    logger.info("dim_date:     %s rows", f"{len(dim_date):,}")
    logger.info("fact_sales:   %s rows", f"{len(fact_sales):,}")

    return {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_store": dim_store,
        "dim_date": dim_date,
        "fact_sales": fact_sales,
    }
