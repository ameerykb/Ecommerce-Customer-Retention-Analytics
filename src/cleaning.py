"""Turns the raw Olist tables into one clean row per order.

The raw data has several rows per order (one per item, per payment, and
sometimes more than one review). build_orders_table() puts it all together
so every later step (EDA, stats, segmentation, the model) works from the
same table.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# These two categories are missing from the translation file
MISSING_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparers",
}

ANALYSIS_START = pd.Timestamp("2017-01-01")
ANALYSIS_END = pd.Timestamp("2018-09-01")  # up to the end of Aug 2018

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
    """Add the English category name. Products with no category get 'unknown'."""
    mapping = dict(
        zip(translation["product_category_name"], translation["product_category_name_english"])
    )
    mapping.update(MISSING_TRANSLATIONS)
    out = products.copy()
    out["category"] = out["product_category_name"].map(mapping).fillna("unknown")
    return out


def aggregate_items(order_items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Sum up the items in each order.

    If an order has products from different categories, I use the category
    of the most expensive item as the order's main category.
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
    """Sum up the payments in each order. The main type is the one that paid the most."""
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
    """Some orders have two reviews. Keep the one answered last."""
    r = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
    out = r[["order_id", "review_score"]].copy()
    out["has_comment"] = r["review_comment_message"].notna().to_numpy()
    return out


def add_delivery_features(orders: pd.DataFrame) -> pd.DataFrame:
    """Work out delivery time, promised time and how late (or early) each order was."""
    out = orders.copy()
    day = pd.Timedelta(days=1)
    purchase = out["order_purchase_timestamp"]
    delivered = out["order_delivered_customer_date"]
    estimated = out["order_estimated_delivery_date"]

    out["delivery_days"] = (delivered - purchase) / day
    out["estimated_days"] = (estimated - purchase) / day
    out["delay_days"] = (delivered - estimated) / day  # below 0 means early
    # Late = delivered after the promised date (same rule as in the SQL)
    out["is_late"] = (delivered > estimated).astype("boolean")
    out.loc[delivered.isna(), "is_late"] = pd.NA
    out["delay_bucket"] = pd.cut(out["delay_days"], bins=DELAY_BINS, labels=DELAY_LABELS)

    # Some orders say the carrier collected them before they were bought.
    # Probably a data entry error, so flag them instead of dropping them.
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
    """Build the cleaned table with one row per order."""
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

    # How many delivered orders each real person (customer_unique_id) placed
    delivered = orders["order_status"] == "delivered"
    counts = orders[delivered].groupby("customer_unique_id")["order_id"].nunique()
    orders["customer_delivered_orders"] = (
        orders["customer_unique_id"].map(counts).fillna(0).astype(int)
    )
    orders["is_repeat_customer"] = orders["customer_delivered_orders"] > 1

    assert orders["order_id"].is_unique, "order table must have one row per order"
    return orders
