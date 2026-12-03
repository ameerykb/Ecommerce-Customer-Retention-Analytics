"""Load the 9 Olist CSVs from data/raw/ into MySQL.

Usage (from the project root, with .venv active):
    python src/load_to_mysql.py

Steps:
1. Reads MySQL settings from .env (copy .env.example to .env first).
2. Runs sql/01_schema.sql (creates the `olist` database and tables).
3. Loads each CSV in parent-to-child order so foreign keys are satisfied.
4. Prints row counts in the CSV vs. in MySQL as a quick check.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import pymysql
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
SCHEMA_FILE = ROOT / "sql" / "01_schema.sql"

# Table, CSV file and date columns. Parent tables come first so the
# foreign keys don't fail.
TABLES: list[tuple[str, str, list[str]]] = [
    ("category_translation", "product_category_name_translation.csv", []),
    ("geolocation", "olist_geolocation_dataset.csv", []),
    ("customers", "olist_customers_dataset.csv", []),
    ("sellers", "olist_sellers_dataset.csv", []),
    ("products", "olist_products_dataset.csv", []),
    (
        "orders",
        "olist_orders_dataset.csv",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    ),
    ("order_items", "olist_order_items_dataset.csv", ["shipping_limit_date"]),
    ("order_payments", "olist_order_payments_dataset.csv", []),
    (
        "order_reviews",
        "olist_order_reviews_dataset.csv",
        ["review_creation_date", "review_answer_timestamp"],
    ),
]

# Zip codes start with zeros (e.g. 01037), so keep them as text
ZIP_COLUMNS = {
    "geolocation_zip_code_prefix",
    "customer_zip_code_prefix",
    "seller_zip_code_prefix",
}


def load_env(path: Path) -> None:
    """Small .env reader, so I don't need python-dotenv just for this."""
    if not path.exists():
        sys.exit(f"Missing {path.name}. Copy .env.example to .env and add your MySQL password.")
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def mysql_settings() -> dict[str, str | int]:
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "olist"),
    }


def run_schema(cfg: dict) -> None:
    """Run sql/01_schema.sql one statement at a time."""
    sql = SCHEMA_FILE.read_text(encoding="utf-8")
    # Remove the comment lines, then split on ;
    cleaned = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
    statements = [s.strip() for s in cleaned.split(";") if s.strip()]
    conn = pymysql.connect(
        host=cfg["host"], port=cfg["port"], user=cfg["user"], password=cfg["password"]
    )
    try:
        with conn.cursor() as cur:
            for stmt in statements:
                cur.execute(stmt)
        conn.commit()
    finally:
        conn.close()
    print(f"Schema created from {SCHEMA_FILE.name}")


def read_csv(csv_name: str, date_cols: list[str]) -> pd.DataFrame:
    path = RAW_DIR / csv_name
    if not path.exists():
        sys.exit(f"Missing {path}. Download the Olist dataset from Kaggle into data/raw/.")
    dtype = {col: str for col in ZIP_COLUMNS}
    # utf-8-sig removes a hidden character at the start of one of the files
    df = pd.read_csv(path, dtype=dtype, encoding="utf-8-sig")
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def main() -> None:
    load_env(ROOT / ".env")
    cfg = mysql_settings()
    run_schema(cfg)

    # URL.create handles passwords with @ or # in them
    url = URL.create(
        "mysql+pymysql",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=cfg["port"],
        database=cfg["database"],
        query={"charset": "utf8mb4"},
    )
    engine = create_engine(url)

    print(f"\n{'table':<22}{'csv rows':>12}{'mysql rows':>12}")
    with engine.begin() as conn:
        for table, csv_name, date_cols in TABLES:
            df = read_csv(csv_name, date_cols)
            df.to_sql(table, conn, if_exists="append", index=False, chunksize=5000, method="multi")
            db_rows = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            flag = "" if db_rows == len(df) else "  <-- mismatch"
            print(f"{table:<22}{len(df):>12,}{db_rows:>12,}{flag}")

    print("\nDone. Open MySQL Workbench and run: USE olist; SHOW TABLES;")


if __name__ == "__main__":
    main()
