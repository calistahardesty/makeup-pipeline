"""
pipeline.py — run the whole pipeline: extract, transform, save.

    python code/pipeline.py              uses the saved download if there is one
    python code/pipeline.py --refresh    downloads fresh data from the API first

Writes three CSV files to cache/ for the dashboard (code/dashboard.py):

    products_clean.csv   one row per product
    product_tags.csv     one row per (product, tag)
    brand_summary.csv    one row per (brand, product type)
"""

import argparse

from extract import get_products
from transform import brand_summary, clean_products, tags_table

PRODUCTS_FILE = "cache/products_clean.csv"
TAGS_FILE = "cache/product_tags.csv"
SUMMARY_FILE = "cache/brand_summary.csv"


def run(refresh: bool = False) -> dict:
    """Extract, transform and save. Returns the three tables, by name."""
    raw = get_products(refresh=refresh)
    products = clean_products(raw)
    tags = tags_table(products)
    summary = brand_summary(products)

    # A list can't go in a CSV cell, so save the tags as "vegan; natural".
    saved = products.assign(tags=products["tags"].apply("; ".join))
    saved.to_csv(PRODUCTS_FILE, index=False)
    tags.to_csv(TAGS_FILE, index=False)
    summary.to_csv(SUMMARY_FILE, index=False)

    print(f"{len(raw)} products downloaded, {len(products)} kept after cleaning")
    print(f"{products['price'].isna().sum()} have no usable price")
    print(f"{products['brand'].nunique()} brands, "
          f"{products['product_type'].nunique()} product types, "
          f"{len(tags)} product tags")
    print(f"Saved {PRODUCTS_FILE}, {TAGS_FILE} and {SUMMARY_FILE}")
    return {"products": products, "tags": tags, "summary": summary}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the makeup data pipeline.")
    parser.add_argument("--refresh", action="store_true",
                        help="download fresh data from the API")
    args = parser.parse_args()
    run(refresh=args.refresh)