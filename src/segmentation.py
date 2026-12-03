"""Customer table and RFM segments for Phase 4.

RFM stands for Recency (days since the last order), Frequency (number of
orders) and Monetary (total spent). Each customer gets a 1-5 score for
recency and monetary value, and a segment name based on those scores.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

SEGMENT_ORDER = [
    "Loyal (recent)",
    "Loyal (lapsing)",
    "New high spenders",
    "New customers",
    "Cooling down",
    "At-risk high spenders",
    "Lost",
]


def build_customer_table(orders: pd.DataFrame, reference_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """One row per real customer (customer_unique_id), from the cleaned order table.

    Expects delivered orders only. Recency is counted from the day after the
    last purchase in the data, unless a reference date is given.
    """
    if reference_date is None:
        reference_date = orders["order_purchase_timestamp"].max().normalize() + pd.Timedelta(days=1)

    customers = orders.groupby("customer_unique_id").agg(
        first_purchase=("order_purchase_timestamp", "min"),
        last_purchase=("order_purchase_timestamp", "max"),
        frequency=("order_id", "nunique"),
        monetary=("payment_total", "sum"),
        avg_review=("review_score", "mean"),
        any_late=("is_late", "max"),
        avg_installments=("max_installments", "mean"),
        avg_delivery_days=("delivery_days", "mean"),
        state=("customer_state", "first"),
    )
    customers["recency"] = (reference_date - customers["last_purchase"]).dt.days
    customers["any_late"] = customers["any_late"].astype(bool)

    # Category of the first order, and whether they came back on a later day
    ordered = orders.sort_values("order_purchase_timestamp")
    customers["first_category"] = ordered.groupby("customer_unique_id")["main_category"].first()
    first_day = ordered.groupby("customer_unique_id")["order_purchase_timestamp"].min().dt.normalize()
    later = ordered["order_purchase_timestamp"].dt.normalize() > ordered["customer_unique_id"].map(first_day)
    customers["returned_later"] = later.groupby(ordered["customer_unique_id"]).any()
    return customers


def score(values: pd.Series, reverse: bool = False) -> pd.Series:
    """Split values into five equal-sized groups and score them 1 to 5.

    reverse=True gives the lowest values the highest score (used for recency,
    where fewer days since the last order is better).
    """
    ranks = values.rank(method="first")
    scores = pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)
    return 6 - scores if reverse else scores


def assign_segment(r: int, m: int, frequency: int) -> str:
    """Turn R and M scores (1-5) and the number of orders into a segment name."""
    if frequency > 1:
        return "Loyal (recent)" if r >= 3 else "Loyal (lapsing)"
    if r >= 4:
        return "New high spenders" if m >= 4 else "New customers"
    if r == 3:
        return "Cooling down"
    return "At-risk high spenders" if m >= 4 else "Lost"


def add_rfm(customers: pd.DataFrame) -> pd.DataFrame:
    """Add R and M scores and the segment name to the customer table."""
    out = customers.copy()
    out["r_score"] = score(out["recency"], reverse=True)
    out["m_score"] = score(out["monetary"])
    out["segment"] = [
        assign_segment(r, m, f) for r, m, f in zip(out["r_score"], out["m_score"], out["frequency"])
    ]
    out["segment"] = pd.Categorical(out["segment"], categories=SEGMENT_ORDER, ordered=True)
    return out


def kmeans_features(customers: pd.DataFrame) -> pd.DataFrame:
    """The columns used for K-Means, with skewed money and order counts logged.

    The few customers with no review get the average review, so they don't
    get dropped.
    """
    return pd.DataFrame({
        "recency": customers["recency"],
        "log_frequency": np.log1p(customers["frequency"]),
        "log_monetary": np.log1p(customers["monetary"]),
        "avg_review": customers["avg_review"].fillna(customers["avg_review"].mean()),
        "any_late": customers["any_late"].astype(int),
        "avg_installments": customers["avg_installments"].fillna(1),
    }, index=customers.index)


def name_clusters(profile: pd.DataFrame) -> dict[int, str]:
    """Give the six K-Means clusters readable names from their average values.

    K-Means numbers its clusters in a random order, so the names are picked by
    what each cluster looks like rather than by its number. `profile` needs one
    row per cluster with the columns frequency, any_late, avg_review,
    avg_installments and recency.
    """
    names: dict[int, str] = {}
    left = profile.copy()

    # Pick one cluster at a time, then remove it so it can't be picked again
    for column, pick, name in [
        ("frequency", "max", "Repeat buyers"),
        ("any_late", "max", "Had a late delivery"),
        ("avg_review", "min", "Unhappy, delivered on time"),
        ("avg_installments", "max", "Big-ticket instalment buyers"),
        ("recency", "min", "Recent small spenders"),
    ]:
        cluster = left[column].idxmax() if pick == "max" else left[column].idxmin()
        names[cluster] = name
        left = left.drop(index=cluster)

    for cluster in left.index:
        names[cluster] = "Older small spenders"
    return names
