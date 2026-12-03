"""Tests for src/cleaning.py and src/data.py using small hand-made tables."""

from decimal import Decimal

import pandas as pd
import pytest

from src.cleaning import (
    aggregate_items,
    aggregate_payments,
    build_orders_table,
    latest_review,
    translate_categories,
)
from src.data import decimals_to_float

T = pd.Timestamp


@pytest.fixture
def dfs():
    orders = pd.DataFrame({
        "order_id": ["o1", "o2", "o3", "o4"],
        "customer_id": ["c1", "c2", "c3", "c4"],
        "order_status": ["delivered", "delivered", "delivered", "canceled"],
        "order_purchase_timestamp": [T("2017-03-01 10:00"), T("2017-03-05 12:00"),
                                     T("2017-06-01 09:00"), T("2016-10-01 08:00")],
        "order_approved_at": [T("2017-03-01 11:00"), T("2017-03-05 13:00"),
                              T("2017-06-01 10:00"), pd.NaT],
        "order_delivered_carrier_date": [T("2017-03-02"), T("2017-03-04"), T("2017-06-02"), pd.NaT],
        "order_delivered_customer_date": [T("2017-03-08 10:00"), T("2017-03-20 12:00"),
                                          T("2017-06-05 09:00"), pd.NaT],
        "order_estimated_delivery_date": [T("2017-03-15"), T("2017-03-15"), T("2017-06-20"),
                                          T("2016-10-20")],
    })
    customers = pd.DataFrame({
        "customer_id": ["c1", "c2", "c3", "c4"],
        "customer_unique_id": ["u1", "u2", "u1", "u3"],   # u1 ordered twice
        "customer_state": ["SP", "RJ", "SP", "BA"],
        "customer_city": ["sao paulo", "rio", "sao paulo", "salvador"],
    })
    order_items = pd.DataFrame({
        "order_id": ["o1", "o1", "o2", "o3"],
        "order_item_id": [1, 2, 1, 1],
        "product_id": ["p1", "p2", "p3", "p1"],
        "seller_id": ["s1", "s2", "s1", "s1"],
        "price": [50.0, 120.0, 30.0, 50.0],
        "freight_value": [10.0, 15.0, 8.0, 10.0],
    })
    order_payments = pd.DataFrame({
        "order_id": ["o1", "o1", "o2", "o3", "o4"],
        "payment_sequential": [1, 2, 1, 1, 1],
        "payment_type": ["voucher", "credit_card", "boleto", "credit_card", "boleto"],
        "payment_installments": [1, 3, 1, 2, 1],
        "payment_value": [20.0, 175.0, 38.0, 60.0, 40.0],
    })
    order_reviews = pd.DataFrame({
        "review_id": ["r1", "r2", "r3", "r4"],
        "order_id": ["o1", "o2", "o2", "o3"],            # o2 has two reviews
        "review_score": [5, 1, 3, 4],
        "review_comment_message": [None, "late!", "ok now", None],
        "review_answer_timestamp": [T("2017-03-09"), T("2017-03-21"), T("2017-03-25"),
                                    T("2017-06-06")],
    })
    products = pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "product_category_name": ["cama_mesa_banho", "pc_gamer", None],
    })
    translation = pd.DataFrame({
        "product_category_name": ["cama_mesa_banho"],
        "product_category_name_english": ["bed_bath_table"],
    })
    return {
        "orders": orders, "customers": customers, "order_items": order_items,
        "order_payments": order_payments, "order_reviews": order_reviews,
        "products": products, "category_translation": translation,
    }


def test_translate_categories_fills_missing_and_untranslated(dfs):
    out = translate_categories(dfs["products"], dfs["category_translation"])
    assert out["category"].tolist() == ["bed_bath_table", "pc_gamer", "unknown"]


def test_aggregate_items_sums_and_picks_most_expensive_category(dfs):
    products = translate_categories(dfs["products"], dfs["category_translation"])
    agg = aggregate_items(dfs["order_items"], products).set_index("order_id")
    assert agg.loc["o1", "n_items"] == 2
    assert agg.loc["o1", "items_value"] == 170.0
    assert agg.loc["o1", "freight_value"] == 25.0
    assert agg.loc["o1", "main_category"] == "pc_gamer"      # the 120.0 item
    assert agg.loc["o2", "main_category"] == "unknown"


def test_aggregate_payments(dfs):
    agg = aggregate_payments(dfs["order_payments"]).set_index("order_id")
    assert agg.loc["o1", "payment_total"] == 195.0
    assert agg.loc["o1", "main_payment_type"] == "credit_card"
    assert agg.loc["o1", "max_installments"] == 3
    assert agg.loc["o1", "n_payment_types"] == 2


def test_latest_review_keeps_one_per_order(dfs):
    r = latest_review(dfs["order_reviews"]).set_index("order_id")
    assert r.index.is_unique
    assert r.loc["o2", "review_score"] == 3                  # the later review
    assert bool(r.loc["o2", "has_comment"]) is True
    assert bool(r.loc["o1", "has_comment"]) is False


def test_build_orders_table(dfs):
    o = build_orders_table(dfs).set_index("order_id")
    assert len(o) == 4 and o.index.is_unique

    # lateness: o2 delivered 20 Mar, promised 15 Mar
    assert bool(o.loc["o2", "is_late"]) is True
    assert bool(o.loc["o1", "is_late"]) is False
    assert pd.isna(o.loc["o4", "is_late"])                   # never delivered
    assert o.loc["o1", "delivery_days"] == pytest.approx(7.0)
    assert o.loc["o2", "delay_bucket"] == "4-7 days late"    # 5.5 days late

    # data-quality flag: o2 carrier date before purchase
    assert bool(o.loc["o2", "dq_carrier_before_purchase"]) is True

    # analysis period: 2016 order is outside
    assert not o.loc["o4", "in_analysis_period"]

    # repeat customers counted on customer_unique_id, delivered orders only
    assert o.loc["o1", "customer_delivered_orders"] == 2
    assert bool(o.loc["o3", "is_repeat_customer"]) is True
    assert bool(o.loc["o2", "is_repeat_customer"]) is False

    # order with no items keeps missing item columns
    assert pd.isna(o.loc["o4", "main_category"])


def test_decimals_to_float():
    df = pd.DataFrame({"price": [Decimal("10.50"), Decimal("3.25")], "name": ["a", "b"]})
    out = decimals_to_float(df)
    assert out["price"].dtype == float
    assert out["name"].tolist() == ["a", "b"]          # text columns untouched
