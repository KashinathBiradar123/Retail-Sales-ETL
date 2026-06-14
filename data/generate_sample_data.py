"""
Generate a synthetic retail sales dataset that mirrors the structure of the
UCI "Online Retail" dataset:

    InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice,
    CustomerID, Country

This lets you develop and test the ETL pipeline locally without downloading
the full 500K+ row dataset. The real dataset can be dropped into this folder
as `retail.csv` and used the same way -- the pipeline doesn't care which one
it gets, as long as the columns match.

Usage:
    python generate_sample_data.py --rows 5000 --output retail_sample.csv
"""

import argparse
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

PRODUCTS = [
    ("85123A", "WHITE HANGING HEART T-LIGHT HOLDER"),
    ("71053", "WHITE METAL LANTERN"),
    ("84406B", "CREAM CUPID HEARTS COAT HANGER"),
    ("84029G", "KNITTED UNION FLAG HOT WATER BOTTLE"),
    ("84029E", "RED WOOLLY HOTTIE WHITE HEART"),
    ("22752", "SET 7 BABUSHKA NESTING BOXES"),
    ("21730", "GLASS STAR FROSTED T-LIGHT HOLDER"),
    ("22633", "HAND WARMER UNION JACK"),
    ("22632", "HAND WARMER RED POLKA DOT"),
    ("21212", "PACK OF 72 RETROSPOT CAKE CASES"),
    ("20725", "LUNCH BAG RED RETROSPOT"),
    ("20727", "LUNCH BAG BLACK SKULL"),
    ("22423", "REGENCY CAKESTAND 3 TIER"),
    ("23203", "JUMBO BAG DOILEY PATTERNS"),
    ("47566", "PARTY BUNTING"),
]

COUNTRIES = [
    "United Kingdom", "Germany", "France", "EIRE", "Spain",
    "Netherlands", "Belgium", "Switzerland", "Portugal", "Australia",
]


def generate(n_rows: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    random.seed(seed)

    start_date = datetime(2010, 12, 1)
    end_date = datetime(2011, 12, 9)
    date_range_days = (end_date - start_date).days

    n_customers = max(50, n_rows // 20)
    customer_ids = rng.integers(12000, 12000 + n_customers, size=n_rows)

    rows = []
    invoice_no = 536365
    for i in range(n_rows):
        if i % 8 == 0:
            invoice_no += 1

        stock_code, description = random.choice(PRODUCTS)
        quantity = int(rng.integers(1, 25))
        unit_price = round(float(rng.uniform(0.5, 15.0)), 2)
        invoice_date = start_date + timedelta(
            days=int(rng.integers(0, date_range_days)),
            hours=int(rng.integers(8, 18)),
            minutes=int(rng.integers(0, 60)),
        )
        country = random.choice(COUNTRIES)

        # Occasionally inject dirty data so the cleaning step has work to do
        if rng.random() < 0.01:
            customer_id = np.nan
        else:
            customer_id = customer_ids[i]

        if rng.random() < 0.005:
            quantity = -abs(quantity)  # simulate a returned item

        rows.append({
            "InvoiceNo": str(invoice_no) if rng.random() > 0.003 else f"C{invoice_no}",
            "StockCode": stock_code,
            "Description": description,
            "Quantity": quantity,
            "InvoiceDate": invoice_date.strftime("%m/%d/%Y %H:%M"),
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Country": country,
        })

    df = pd.DataFrame(rows)

    # Inject some exact duplicate rows so de-duplication has something to do
    dup_sample = df.sample(frac=0.01, random_state=seed)
    df = pd.concat([df, dup_sample], ignore_index=True)

    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic retail dataset")
    parser.add_argument("--rows", type=int, default=5000, help="Number of base rows to generate")
    parser.add_argument("--output", default="retail_sample.csv", help="Output CSV path")
    args = parser.parse_args()

    out_df = generate(args.rows)
    out_df.to_csv(args.output, index=False)
    print(f"Generated {len(out_df):,} rows -> {args.output}")
