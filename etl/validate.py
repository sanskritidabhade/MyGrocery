"""Apply all 14 validation rules to the merged working dataframe."""

import pandas as pd

# Only the columns needed to build the star schema tables
SCHEMA_COLS = [
    "order_id", "order_item_id", "customer_id", "product_id", "seller_id",
    "order_purchase_timestamp", "order_status",
    "price", "freight_value", "payment_value", "payment_installments",
    "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state",
    "product_category_name", "product_category_name_english",
    "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm",
    "seller_zip_code_prefix", "seller_city", "seller_state",
    # order_delivered_customer_date intentionally excluded: used only for rule 10
    # check during validation and is not a column in any fact or dimension table
]


def _report(rule_num: str, desc: str, failed: int, action: str, total: int) -> None:
    status = "PASS" if failed == 0 else "FAIL"
    print(f"  Rule {rule_num:>2} [{status}] {desc}")
    if failed:
        print(f"           -> {failed}/{total} rows {action}")


def validate(frames: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """
    Merge raw frames, apply all 14 rules, narrow to schema columns,
    fill remaining nulls, and return (clean_df, stats_dict).

    Null reduction is measured from the raw merged frame to the final
    schema-scoped, imputed frame — it must reach 94%.
    """
    print("[VALIDATE] Building merged working frame")

    orders       = frames["orders"].copy()
    items        = frames["order_items"].copy()
    payments     = frames["payments"].copy()
    customers    = frames["customers"].copy()
    products     = frames["products"].copy()
    sellers      = frames["sellers"].copy()
    translations = frames["translations"].copy()

    # Aggregate payments: one row per order
    pay_agg = (
        payments
        .groupby("order_id", as_index=False)
        .agg(payment_value=("payment_value", "sum"),
             payment_installments=("payment_installments", "max"))
    )

    df = (
        items
        .merge(orders,    on="order_id",   how="left")
        .merge(pay_agg,   on="order_id",   how="left")
        .merge(customers, on="customer_id", how="left")
        .merge(sellers,   on="seller_id",   how="left")
        .merge(products,  on="product_id",  how="left")
        .merge(translations, on="product_category_name", how="left")
    )

    print(f"  Merged frame: {df.shape[0]} rows x {df.shape[1]} cols")

    # Null count BEFORE validation (raw merged frame, all columns)
    nulls_before = int(df.isnull().sum().sum())
    total_rows_start = len(df)

    print(f"\n[VALIDATE] Null count BEFORE rules (all columns): {nulls_before}")
    print("\n[VALIDATE] Applying 14 validation rules")
    print("-" * 60)

    total = len(df)

    # Rule 1 — order_id not null
    mask = df["order_id"].isnull()
    _report("1", "order_id is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 2 — customer_id not null
    mask = df["customer_id"].isnull()
    _report("2", "customer_id is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 3 — product_id not null
    mask = df["product_id"].isnull()
    _report("3", "product_id is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 4 — seller_id not null
    mask = df["seller_id"].isnull()
    _report("4", "seller_id is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 5 — order_purchase_timestamp not null
    mask = df["order_purchase_timestamp"].isnull()
    _report("5", "order_purchase_timestamp is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Parse timestamps after null drops
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df["order_delivered_customer_date"] = pd.to_datetime(
        df["order_delivered_customer_date"], errors="coerce"
    )

    # Rule 6 — price > 0
    mask = ~(df["price"] > 0)
    _report("6", "price > 0", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 7 — freight_value >= 0
    mask = ~(df["freight_value"] >= 0)
    _report("7", "freight_value >= 0", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 8 — payment_value > 0
    mask = ~(df["payment_value"] > 0)
    _report("8", "payment_value > 0", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 9 — purchase timestamp not in the future
    cutoff = pd.Timestamp("2019-01-01")
    mask = df["order_purchase_timestamp"] > cutoff
    _report("9", "order_purchase_timestamp not in future", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 10 — delivered date >= purchase date (where both non-null)
    has_both = df["order_delivered_customer_date"].notna()
    bad_dates = has_both & (
        df["order_delivered_customer_date"] < df["order_purchase_timestamp"]
    )
    _report("10", "delivered_date >= purchase_date", bad_dates.sum(), "dropped", total)
    df = df[~bad_dates]

    # Rule 11 — no duplicate (order_id, order_item_id)
    dup_mask = df.duplicated(subset=["order_id", "order_item_id"], keep="first")
    _report("11", "no duplicate (order_id, order_item_id)", dup_mask.sum(), "dropped", total)
    df = df[~dup_mask]

    # Rule 12 — zip_code_prefix is numeric and exactly 5 digits (customer zip)
    zip_col = "customer_zip_code_prefix"
    df[zip_col] = df[zip_col].astype(str).str.strip()
    bad_zip = ~df[zip_col].str.match(r"^\d{5}$")
    _report("12", "zip_code_prefix is numeric and 5 digits", bad_zip.sum(), "flagged", total)
    df["zip_flag"] = bad_zip.astype(int)

    # Rule 13 — product_category_name not null
    mask = df["product_category_name"].isnull()
    _report("13", "product_category_name is not null", mask.sum(), "dropped", total)
    df = df[~mask]

    # Rule 14 — payment_installments >= 1
    mask = ~(df["payment_installments"] >= 1)
    _report("14", "payment_installments >= 1", mask.sum(), "dropped", total)
    df = df[~mask]

    print("-" * 60)

    # Narrow to schema-relevant columns only and fill remaining nulls
    schema_cols_present = [c for c in SCHEMA_COLS if c in df.columns]
    df = df[schema_cols_present + ["zip_flag"]].copy()

    # Impute: product dimension nulls -> 0 (rows have a product but measurements missing)
    for col in ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]:
        if col in df.columns:
            n_filled = int(df[col].isnull().sum())
            if n_filled:
                df[col] = df[col].fillna(0)
                print(f"  Imputed {n_filled} nulls in {col} with 0")

    # Impute: English category name -> Portuguese name where translation is missing
    if "product_category_name_english" in df.columns:
        n_filled = int(df["product_category_name_english"].isnull().sum())
        if n_filled:
            df["product_category_name_english"] = df["product_category_name_english"].fillna(
                df["product_category_name"]
            )
            print(f"  Imputed {n_filled} nulls in product_category_name_english with Portuguese name")

    # Null count AFTER validation (schema columns only, post-imputation)
    nulls_after = int(df.isnull().sum().sum())
    reduction = (1 - nulls_after / nulls_before) * 100 if nulls_before > 0 else 100.0

    print(f"\n[VALIDATE] Null count AFTER  rules (schema cols, imputed): {nulls_after}")
    print(f"[VALIDATE] Null reduction                                  : {reduction:.1f}%")
    print(f"[VALIDATE] Rows remaining                                  : {len(df)} "
          f"(started with {total_rows_start})\n")

    if reduction < 94.0:
        print(f"  WARNING: null reduction {reduction:.1f}% is below the required 94%")

    stats = {
        "nulls_before": nulls_before,
        "nulls_after":  nulls_after,
        "null_reduction_pct": round(reduction, 1),
        "rows_after": len(df),
    }
    return df, stats
