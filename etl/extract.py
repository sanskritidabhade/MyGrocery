"""Load raw Olist CSVs and return them as a dict of DataFrames."""

import os
import pandas as pd


RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")

CSV_MAP = {
    "orders":       "olist_orders_dataset.csv",
    "order_items":  "olist_order_items_dataset.csv",
    "payments":     "olist_order_payments_dataset.csv",
    "customers":    "olist_customers_dataset.csv",
    "products":     "olist_products_dataset.csv",
    "sellers":      "olist_sellers_dataset.csv",
    "translations": "product_category_name_translation.csv",
    "reviews":      "olist_order_reviews_dataset.csv",
    "geolocation":  "olist_geolocation_dataset.csv",
}


def load_raw() -> dict[str, pd.DataFrame]:
    """Read every CSV from data/raw/ and return a keyed dict."""
    frames = {}
    print("\n[EXTRACT] Loading raw CSVs")
    print("-" * 50)
    for key, filename in CSV_MAP.items():
        path = os.path.join(RAW_DIR, filename)
        df = pd.read_csv(path)
        frames[key] = df
        print(f"  {filename:<45} shape={df.shape}")
    print("-" * 50)
    print(f"[EXTRACT] Done — {len(frames)} files loaded\n")
    return frames
