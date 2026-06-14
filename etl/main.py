"""
Main orchestrator for the Retail Sales ETL Pipeline.

Runs: extract -> transform -> load

Usage:
    # Save results locally (no BigQuery needed)
    python main.py --input ../data/retail_sample.csv

    # Load into BigQuery
    python main.py --input ../data/retail_sample.csv --project YOUR_GCP_PROJECT
"""

import argparse
import logging

from extract import extract
from load import load
from transform import transform

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline(input_path: str, project_id: str = None, dataset_id: str = "retail_dw") -> dict:
    """Run the full ETL pipeline and return the resulting star-schema tables."""
    logger.info("=== Starting Retail Sales ETL Pipeline ===")

    raw_df = extract(input_path)
    tables = transform(raw_df)
    load(tables, project_id=project_id, dataset_id=dataset_id)

    logger.info("=== Pipeline complete ===")
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retail Sales ETL Pipeline")
    parser.add_argument("--input", default="../data/retail_sample.csv", help="Path to raw CSV file")
    parser.add_argument("--project", default=None, help="GCP project ID (omit to save locally)")
    parser.add_argument("--dataset", default="retail_dw", help="BigQuery dataset name")
    args = parser.parse_args()

    run_pipeline(args.input, args.project, args.dataset)
