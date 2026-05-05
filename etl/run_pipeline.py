"""Entry point: runs the full ETL pipeline extract -> validate -> transform -> load."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from etl.extract   import load_raw
from etl.validate  import validate
from etl.transform import transform
from etl.load      import load


def main() -> None:
    print("=" * 60)
    print("  E-Commerce Star Schema ETL Pipeline")
    print("=" * 60)

    # Step 1: Extract
    frames = load_raw()

    # Step 2: Validate
    clean_df, stats = validate(frames)

    # Step 3: Transform
    tables = transform(clean_df, frames)

    # Step 4: Load
    load(tables)

    # Final summary
    print("=" * 60)
    print("  PIPELINE SUMMARY")
    print("=" * 60)
    print(f"  Null count before validation : {stats['nulls_before']}")
    print(f"  Null count after  validation : {stats['nulls_after']}")
    print(f"  Null reduction               : {stats['null_reduction_pct']}%")
    print(f"  Rows in clean working frame  : {stats['rows_after']}")
    print()
    for name, df in tables.items():
        print(f"  {name:<22} {len(df):>7} rows")
    print("=" * 60)


if __name__ == "__main__":
    main()
