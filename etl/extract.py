"""
Extract step of the Retail Sales ETL Pipeline.

Reads raw retail sales data from a CSV file into a pandas DataFrame.
Works with the UCI "Online Retail" dataset format:

    InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice,
    CustomerID, Country
"""

import logging

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def extract(file_path: str) -> pd.DataFrame:
    """
    Extract raw retail sales data from a CSV file.

    Args:
        file_path: Path to the raw CSV file.

    Returns:
        Raw DataFrame as read from the CSV file.
    """
    logger.info("Extracting data from %s", file_path)

    # The UCI Online Retail dataset is encoded as ISO-8859-1 (Latin-1)
    df = pd.read_csv(file_path, encoding="ISO-8859-1")

    logger.info("Extracted %s rows and %s columns", f"{len(df):,}", len(df.columns))
    return df


if __name__ == "__main__":
    raw_df = extract("../data/retail_sample.csv")
    print(raw_df.head())
    print(raw_df.info())
