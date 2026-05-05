"""Write all star-schema tables to SQLite at data/warehouse.db."""

import os
import pandas as pd
from sqlalchemy import create_engine, text

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "warehouse.db")


def load(tables: dict[str, pd.DataFrame]) -> None:
    """Drop-and-recreate every table in the warehouse, then write all rows."""
    db_url = f"sqlite:///{os.path.abspath(DB_PATH)}"
    engine = create_engine(db_url, echo=False)

    print(f"[LOAD] Writing to {os.path.abspath(DB_PATH)}")

    with engine.begin() as conn:
        # Drop in reverse FK order so constraints are not violated
        for tbl in reversed(list(tables.keys())):
            conn.execute(text(f"DROP TABLE IF EXISTS {tbl}"))

    for name, df in tables.items():
        df.to_sql(name, engine, if_exists="replace", index=False)
        print(f"  {name:<20} {len(df):>7} rows loaded")

    print(f"[LOAD] Done\n")
