"""Cleaning and feature engineering: build one clean row per order.

The raw data has several rows per order (items, payments, reviews).
`build_orders_table` combines them into a single order-level table that
the EDA, statistics, segmentation and model phases all start from.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Two categories in products have no English name in the translation file
MISSING_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparers",
}

ANALYSIS_START = pd.Timestamp("2017-01-01")
ANALYSIS_END = pd.Timestamp("2018-09-01")  # exclusive: data ends Aug 2018

DELAY_BINS = [-np.inf, -7, 0, 3, 7, 14, np.inf]
DELAY_LABELS = [
    "7+ days early",
    "0-7 days early",
    "1-3 days late",
    "4-7 days late",
    "8-14 days late",
    "15+ days late",
]


def translate_categories(products: pd.DataFrame, translation: pd.DataFrame) -> pd.DataFrame:
    """Add `category` (English) to products; missing categories become 'unknown'."""
    mapping = dict(
        zip(translation["product_category_name"], translation["product_category_name_english"])
    )
    mapping.update(MISSING_TRANSLATIONS)
    out = products.copy()
    out["category"] = out["product_category_name"].map(mapping).fillna("unknown")
    return out


def aggregate_items(order_items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """One row per order: item counts, value, freight, and main category.

    The main category is the category of the most expensive item in the order.
    """
    items = order_items.merge(products[["product_id", "category"]], on="product_id", how="left")
    items["category"] = items["category"].fillna("unknown")

    agg = items.groupby("order_id").agg(
        n_items=("order_item_id", "count"),
        n_products=("product_id", "nunique"),
        n_sellers=("seller_id", "nunique"),
        items_value=("price", "sum"),
        freight_value=("freight_value", "sum"),
    )
    main = (
        items.sort_values(["order_id", "price"], ascending=[True, False])
        .drop_duplicates("order_id")
        .set_index("order_id")[["category", "seller_id"]]
        .rename(columns={"category": "main_category", "seller_id": "main_seller_id"})
    )
    return agg.join(main).reset_index()


def aggregate_payments(payments: pd.DataFrame) -> pd.DataFrame:
    """One row per order: total paid, main payment type, max installments."""
    agg = payments.groupby("order_id").agg(
        payment_total=("payment_value", "sum"),
        max_installments=("payment_installments", "max"),
        n_payment_types=("payment_type", "nunique"),
    )
    main = (
        payments.sort_values(["order_id", "payment_value"], ascending=[True, False])
        .drop_duplicates("order_id")
        .set_index("order_id")["payment_type"]
        .rename("main_payment_type")
    )
    return agg.join(main).reset_index()


def latest_review(reviews: pd.DataFrame) -> pd.DataFrame:
    """One review per order: the most recently answered one."""
    r = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
    out = r[["order_id", "review_score"]].copy()
    out["has_comment"] = r["review_comment_message"].notna().to_numpy()
    return out


def add_delivery_features(orders: pd.DataFrame) -> pd.DataFrame:
    """Delivery times (in days) and lateness, from the order timestamps."""
    out = orders.copy()
    day = pd.Timedelta(days=1)
    purchase = out["order_purchase_timestamp"]
    delivered = out["order_delivered_customer_date"]
    estimated = out["order_estimated_delivery_date"]

    out["delivery_days"] = (delivered - purchase) / day
    out["estimated_days"] = (estimated - purchase) / day
    out["delay_days"] = (delivered - estimated) / day  # negative = early
    # Same rule as the SQL analysis: delivered after the promised date
    out["is_late"] = (delivered > estimated).astype("boolean")
    out.loc[delivered.isna(), "is_late"] = pd.NA
    out["delay_bucket"] = pd.cut(out["delay_days"], bins=DELAY_BINS, labels=DELAY_LABELS)

    # Data-quality flag: carrier pickup recorded before the purchase itself
    out["dq_carrier_before_purchase"] = out["order_delivered_carrier_date"] < purchase
    return out


def add_time_features(orders: pd.DataFrame) -> pd.DataFrame:
    out = orders.copy()
    ts = out["order_purchase_timestamp"]
    out["purchase_month"] = ts.dt.to_period("M").dt.to_timestamp()
    out["purchase_weekday"] = ts.dt.day_name()
    out["purchase_hour"] = ts.dt.hour
    out["in_analysis_period"] = (ts >= ANALYSIS_START) & (ts < ANALYSIS_END)
    return out


def build_orders_table(dfs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine all tables into one clean row per order."""
    products = translate_categories(dfs["products"], dfs["category_translation"])

    orders = dfs["orders"].merge(
        dfs["customers"][["customer_id", "customer_unique_id", "customer_state", "customer_city"]],
        on="customer_id",
        how="left",
    )
    orders = (
        orders.merge(aggregate_items(dfs["order_items"], products), on="order_id", how="left")
        .merge(aggregate_payments(dfs["order_payments"]), on="order_id", how="left")
        .merge(latest_review(dfs["order_reviews"]), on="order_id", how="left")
    )
    orders["has_comment"] = orders["has_comment"].astype("boolean")
    orders = add_delivery_features(orders)
    orders = add_time_features(orders)

    # Repeat-purchase features, counted on delivered orders per real customer
    delivered = orders["order_status"] == "delivered"
    counts = orders[delivered].groupby("customer_unique_id")["order_id"].nunique()
    orders["customer_delivered_orders"] = (
        orders["customer_unique_id"].map(counts).fillna(0).astype(int)
    )
    orders["is_repeat_customer"] = orders["customer_delivered_orders"] > 1

    assert orders["order_id"].is_unique, "order table must have one row per order"
    return orders
