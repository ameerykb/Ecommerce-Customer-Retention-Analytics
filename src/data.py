"""Load the Olist tables into pandas, from MySQL (default) or the raw CSVs.

    from src.data import load_tables
    dfs = load_tables()               # from MySQL, using .env
    dfs = load_tables(source="csv")   # from data/raw/ (no database needed)
"""

from __future__ import annotations

import os
from decimal import Decimal
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# table name -> raw CSV file
TABLE_FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "geolocation": "olist_geolocation_dataset.csv",
}

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": ["shipping_limit_date"],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}

# Zip prefixes have leading zeros, so they must stay text
ZIP_COLUMNS = ["customer_zip_code_prefix", "seller_zip_code_prefix", "geolocation_zip_code_prefix"]

# geolocation (1M rows) is only loaded when asked for explicitly
DEFAULT_TABLES = [t for t in TABLE_FILES if t != "geolocation"]


def load_env(path: Path = ROOT / ".env") -> None:
    """Read KEY=VALUE lines from .env into os.environ."""
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Copy .env.example to .env first.")
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


def get_engine():
    """SQLAlchemy engine for the MySQL database configured in .env."""
    from sqlalchemy import URL, create_engine

    load_env()
    return create_engine(
        URL.create(
            "mysql+pymysql",
            username=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            host=os.environ.get("MYSQL_HOST", "localhost"),
            port=int(os.environ.get("MYSQL_PORT", "3306")),
            database=os.environ.get("MYSQL_DATABASE", "olist"),
        )
    )


def decimals_to_float(df: pd.DataFrame) -> pd.DataFrame:
    """MySQL DECIMAL columns arrive as Python Decimal objects; make them floats."""
    for col in df.columns:
        if df[col].dtype == object:
            sample = df[col].dropna()
            if len(sample) and isinstance(sample.iloc[0], Decimal):
                df[col] = df[col].astype(float)
    return df


def _fix_types(table: str, df: pd.DataFrame) -> pd.DataFrame:
    for col in DATE_COLUMNS.get(table, []):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in ZIP_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype("string")
    return decimals_to_float(df)


def load_tables(source: str = "mysql", tables: list[str] | None = None) -> dict[str, pd.DataFrame]:
    """Return {table name: DataFrame} with dates parsed and numbers as floats."""
    tables = tables or DEFAULT_TABLES
    unknown = set(tables) - set(TABLE_FILES)
    if unknown:
        raise ValueError(f"Unknown tables: {sorted(unknown)}")

    dfs: dict[str, pd.DataFrame] = {}
    if source == "mysql":
        engine = get_engine()
        with engine.connect() as conn:
            for t in tables:
                dfs[t] = pd.read_sql(f"SELECT * FROM {t}", conn)
    elif source == "csv":
        raw = ROOT / "data" / "raw"
        for t in tables:
            dtype = {c: str for c in ZIP_COLUMNS}
            dfs[t] = pd.read_csv(raw / TABLE_FILES[t], dtype=dtype, encoding="utf-8-sig")
    else:
        raise ValueError("source must be 'mysql' or 'csv'")

    return {t: _fix_types(t, df) for t, df in dfs.items()}
