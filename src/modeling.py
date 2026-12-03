"""Features and evaluation helpers for the bad-review model (Phase 5).

The model predicts whether an order gets a bad review (1 or 2 stars).
There are two versions, depending on when Olist would use it:

- at purchase: only things known when the customer pays
- at delivery: the same, plus how the delivery actually went
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

NUMERIC_AT_PURCHASE = [
    "items_value",
    "freight_value",
    "freight_ratio",
    "n_items",
    "n_sellers",
    "max_installments",
    "estimated_days",
    "purchase_hour",
    "purchase_dayofweek",
    "purchase_month",
    "same_state",
]
CATEGORICAL = ["main_category", "main_payment_type", "customer_state", "seller_state"]
DELIVERY = ["delivery_days", "delay_days"]

FEATURES_AT_PURCHASE = NUMERIC_AT_PURCHASE + CATEGORICAL
FEATURES_AT_DELIVERY = FEATURES_AT_PURCHASE + DELIVERY

SPLIT_DATE = pd.Timestamp("2018-04-01")


def build_model_table(orders: pd.DataFrame, sellers: pd.DataFrame) -> pd.DataFrame:
    """Delivered, reviewed orders with the model features and the target.

    `orders` is the cleaned order table from Phase 2, `sellers` the raw sellers
    table (for the seller's state).
    """
    df = orders[
        (orders["order_status"] == "delivered")
        & orders["in_analysis_period"]
        & orders["order_delivered_customer_date"].notna()
        & orders["review_score"].notna()
    ].copy()

    df = df.merge(
        sellers[["seller_id", "seller_state"]],
        left_on="main_seller_id",
        right_on="seller_id",
        how="left",
    ).drop(columns="seller_id")

    ts = df["order_purchase_timestamp"]
    df["purchase_dayofweek"] = ts.dt.day_of_week
    df["purchase_month"] = ts.dt.month
    df["same_state"] = (df["seller_state"] == df["customer_state"]).astype(int)
    df["freight_ratio"] = df["freight_value"] / df["items_value"]

    for col in CATEGORICAL:
        df[col] = df[col].astype("category")

    df["bad_review"] = (df["review_score"] <= 2).astype(int)
    return df


def time_split(df: pd.DataFrame, split_date: pd.Timestamp = SPLIT_DATE):
    """Train on orders before the split date, test on orders after it.

    Splitting by time instead of at random is closer to real use: the model
    is trained on the past and then used on new orders.
    """
    before = df["order_purchase_timestamp"] < split_date
    return df[before], df[~before]


def capture_at_top(y_true, scores, share: float = 0.10) -> tuple[float, float]:
    """If Olist checked the `share` riskiest orders, what would it catch?

    Returns (share of all bad reviews caught, share of checked orders that
    really were bad).
    """
    y_true = np.asarray(y_true)
    scores = np.asarray(scores)
    k = max(1, int(round(len(scores) * share)))
    top = np.argsort(-scores, kind="stable")[:k]
    caught = y_true[top].sum()
    return caught / y_true.sum(), caught / k


def evaluate(y_true, scores) -> dict[str, float]:
    """The numbers I report for every model."""
    recall_10, precision_10 = capture_at_top(y_true, scores, 0.10)
    return {
        "ROC AUC": roc_auc_score(y_true, scores),
        "PR AUC": average_precision_score(y_true, scores),
        "bad reviews caught in top 10%": recall_10,
        "precision in top 10%": precision_10,
    }
