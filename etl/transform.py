"""Build all 7 star-schema tables from the validated working dataframe."""

import pandas as pd

STATE_REGION = {
    "AM": "Norte",   "RR": "Norte",   "AP": "Norte",   "PA": "Norte",
    "TO": "Norte",   "RO": "Norte",   "AC": "Norte",
    "MA": "Nordeste","PI": "Nordeste","CE": "Nordeste","RN": "Nordeste",
    "PB": "Nordeste","PE": "Nordeste","AL": "Nordeste","SE": "Nordeste",
    "BA": "Nordeste",
    "MT": "Centro-Oeste","MS": "Centro-Oeste","GO": "Centro-Oeste","DF": "Centro-Oeste",
    "SP": "Sudeste","RJ": "Sudeste","MG": "Sudeste","ES": "Sudeste",
    "PR": "Sul","SC": "Sul","RS": "Sul",
}


def build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    """Generate dim_date from all unique purchase dates in the dataset."""
    dates = df["order_purchase_timestamp"].dt.date.unique()
    date_df = pd.DataFrame({"full_date": pd.to_datetime(dates)}).sort_values("full_date").reset_index(drop=True)
    date_df["date_key"]     = range(1, len(date_df) + 1)
    date_df["year"]         = date_df["full_date"].dt.year
    date_df["quarter"]      = date_df["full_date"].dt.quarter
    date_df["month"]        = date_df["full_date"].dt.month
    date_df["month_name"]   = date_df["full_date"].dt.strftime("%B")
    date_df["week_of_year"] = date_df["full_date"].dt.isocalendar().week.astype(int)
    date_df["day_of_week"]  = date_df["full_date"].dt.dayofweek + 1  # 1=Mon
    date_df["day_name"]     = date_df["full_date"].dt.strftime("%A")
    date_df["is_weekend"]   = (date_df["full_date"].dt.dayofweek >= 5).astype(int)
    date_df["full_date"]    = date_df["full_date"].dt.date.astype(str)
    cols = ["date_key","full_date","year","quarter","month","month_name",
            "week_of_year","day_of_week","day_name","is_weekend"]
    return date_df[cols]


def build_dim_customer(df: pd.DataFrame) -> pd.DataFrame:
    """One row per unique customer_id."""
    cust = (
        df[["customer_id","customer_unique_id",
            "customer_zip_code_prefix","customer_city","customer_state"]]
        .drop_duplicates(subset=["customer_id"])
        .reset_index(drop=True)
    )
    cust.insert(0, "customer_key", range(1, len(cust) + 1))
    cust = cust.rename(columns={
        "customer_zip_code_prefix": "zip_code_prefix",
        "customer_city":  "city",
        "customer_state": "state",
    })
    return cust[["customer_key","customer_id","customer_unique_id","zip_code_prefix","city","state"]]


def build_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    """One row per unique product_id with English category name."""
    prod = (
        df[["product_id","product_category_name","product_category_name_english",
            "product_weight_g","product_length_cm","product_height_cm","product_width_cm"]]
        .drop_duplicates(subset=["product_id"])
        .reset_index(drop=True)
    )
    # volume = L x W x H
    prod["volume_cm3"] = (
        prod["product_length_cm"].fillna(0)
        * prod["product_width_cm"].fillna(0)
        * prod["product_height_cm"].fillna(0)
    )
    prod.insert(0, "product_key", range(1, len(prod) + 1))
    prod = prod.rename(columns={
        "product_category_name":         "category_portuguese",
        "product_category_name_english":  "category_english",
        "product_weight_g":               "weight_g",
    })
    return prod[["product_key","product_id","category_portuguese","category_english","weight_g","volume_cm3"]]


def build_dim_store(df: pd.DataFrame) -> pd.DataFrame:
    """One row per unique seller_id."""
    store = (
        df[["seller_id","seller_zip_code_prefix","seller_city","seller_state"]]
        .drop_duplicates(subset=["seller_id"])
        .reset_index(drop=True)
    )
    store.insert(0, "store_key", range(1, len(store) + 1))
    store = store.rename(columns={
        "seller_zip_code_prefix": "zip_code_prefix",
        "seller_city":  "city",
        "seller_state": "state",
    })
    return store[["store_key","seller_id","zip_code_prefix","city","state"]]


def build_dim_region() -> pd.DataFrame:
    """Static mapping of Brazilian states to geographic regions."""
    rows = [{"state": s, "region_name": r} for s, r in STATE_REGION.items()]
    region_df = pd.DataFrame(rows).sort_values("state").reset_index(drop=True)
    region_df.insert(0, "region_key", range(1, len(region_df) + 1))
    return region_df[["region_key","state","region_name"]]


def build_fact_sales(df: pd.DataFrame, dim_date, dim_customer,
                     dim_product, dim_store, dim_region) -> pd.DataFrame:
    """Join validated items to all dimension keys to form fact_sales."""
    # Build lookup dicts for FK resolution
    date_lookup   = dict(zip(dim_date["full_date"],      dim_date["date_key"]))
    cust_lookup   = dict(zip(dim_customer["customer_id"], dim_customer["customer_key"]))
    prod_lookup   = dict(zip(dim_product["product_id"],   dim_product["product_key"]))
    store_lookup  = dict(zip(dim_store["seller_id"],      dim_store["store_key"]))
    region_lookup = dict(zip(dim_region["state"],         dim_region["region_key"]))

    fact = df.copy()
    fact["date_str"]     = pd.to_datetime(fact["order_purchase_timestamp"]).dt.date.astype(str)
    fact["date_key"]     = fact["date_str"].map(date_lookup)
    fact["customer_key"] = fact["customer_id"].map(cust_lookup)
    fact["product_key"]  = fact["product_id"].map(prod_lookup)
    fact["store_key"]    = fact["seller_id"].map(store_lookup)
    fact["region_key"]   = fact["customer_state"].map(region_lookup)

    fact = fact.dropna(subset=["date_key","customer_key","product_key","store_key"])
    fact = fact.reset_index(drop=True)
    fact.insert(0, "sale_key", range(1, len(fact) + 1))

    cols = ["sale_key","order_id","order_item_id","customer_key","product_key",
            "store_key","date_key","region_key","price","freight_value",
            "payment_value","payment_installments"]
    return fact[cols]


def build_fact_returns(df: pd.DataFrame, frames: dict, dim_date,
                       dim_customer, dim_region) -> pd.DataFrame:
    """
    Derive fact_returns from orders with status in ('cancelled', 'unavailable').
    Uses the full orders frame (not just validated items) to capture all returns.
    """
    orders = frames["orders"].copy()
    returns_raw = orders[orders["order_status"].isin(["cancelled", "unavailable"])].copy()

    customers = frames["customers"][["customer_id","customer_state"]].drop_duplicates()
    returns_raw = returns_raw.merge(customers, on="customer_id", how="left")

    returns_raw["order_purchase_timestamp"] = pd.to_datetime(
        returns_raw["order_purchase_timestamp"], errors="coerce"
    )
    returns_raw = returns_raw.dropna(subset=["order_purchase_timestamp"])
    returns_raw["date_str"] = returns_raw["order_purchase_timestamp"].dt.date.astype(str)

    date_lookup   = dict(zip(dim_date["full_date"],      dim_date["date_key"]))
    cust_lookup   = dict(zip(dim_customer["customer_id"], dim_customer["customer_key"]))
    region_lookup = dict(zip(dim_region["state"],         dim_region["region_key"]))

    returns_raw["date_key"]     = returns_raw["date_str"].map(date_lookup)
    returns_raw["customer_key"] = returns_raw["customer_id"].map(cust_lookup)
    returns_raw["region_key"]   = returns_raw["customer_state"].map(region_lookup)

    returns_raw = returns_raw.dropna(subset=["customer_key"]).reset_index(drop=True)
    returns_raw.insert(0, "return_key", range(1, len(returns_raw) + 1))

    cols = ["return_key","order_id","customer_key","date_key","region_key","order_status"]
    return returns_raw[cols]


def transform(df: pd.DataFrame, frames: dict) -> dict[str, pd.DataFrame]:
    """Build and return all 7 star-schema tables."""
    print("[TRANSFORM] Building dimension and fact tables")

    dim_date     = build_dim_date(df)
    dim_customer = build_dim_customer(df)
    dim_product  = build_dim_product(df)
    dim_store    = build_dim_store(df)
    dim_region   = build_dim_region()

    print(f"  dim_date     : {len(dim_date)} rows")
    print(f"  dim_customer : {len(dim_customer)} rows")
    print(f"  dim_product  : {len(dim_product)} rows")
    print(f"  dim_store    : {len(dim_store)} rows")
    print(f"  dim_region   : {len(dim_region)} rows")

    fact_sales   = build_fact_sales(df, dim_date, dim_customer, dim_product, dim_store, dim_region)
    fact_returns = build_fact_returns(df, frames, dim_date, dim_customer, dim_region)

    print(f"  fact_sales   : {len(fact_sales)} rows")
    print(f"  fact_returns : {len(fact_returns)} rows")
    print(f"[TRANSFORM] Done\n")

    return {
        "dim_date":     dim_date,
        "dim_customer": dim_customer,
        "dim_product":  dim_product,
        "dim_store":    dim_store,
        "dim_region":   dim_region,
        "fact_sales":   fact_sales,
        "fact_returns": fact_returns,
    }
