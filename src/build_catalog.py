"""Stage 1, step 2: turn the raw catalog JSON into one table.

Reads  data/raw/catalog/products_*.json   (made by download_catalog.py)
Writes data/processed/products.parquet    (one row per product)

Run from the project folder:  .venv/Scripts/python -m src.build_catalog
"""
import json
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
CATALOG_DIR = PROJECT_DIR / "data" / "raw" / "catalog"
OUT_PATH = PROJECT_DIR / "data" / "processed" / "products.parquet"


def flatten_product(product: dict) -> dict:
    """Turn one product from the JSON into one flat row (a dict)."""
    row = {
        "productId": product["productId"],
        "name": product["name"],
        "groupId": product["groupId"],
        "url": product["url"],
    }

    # Each pair like {"name": "Rarity", "value": "Common"} becomes a column
    for pair in product.get("extendedData", []):
        row[pair["name"]] = pair["value"]

    return row


def main() -> None:
    rows = []

    # One file per set; each file's products are in its "results" list
    for path in CATALOG_DIR.glob("products_*.json"):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for product in data.get("results", []):
            rows.append(flatten_product(product))

    df = pd.DataFrame(rows)  # pandas fills in NaN where a product lacks a field

    # Quick checks: row count (expect 33,109), columns, share missing per column
    print(f"Number of rows: {len(df)}")
    print(f"Column names: {list(df.columns)}")
    print(f"Missing values per column:\n{df.isna().mean().sort_values()}")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT_PATH, index=False)
    print(f"Saved {len(df)} rows to {OUT_PATH}")


if __name__ == "__main__":
    main()
