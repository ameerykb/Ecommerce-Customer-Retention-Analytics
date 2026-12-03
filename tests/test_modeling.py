"""Tests for the model helpers in src/modeling.py."""

import numpy as np
import pandas as pd
import pytest

from src.modeling import (FEATURES_AT_DELIVERY, build_model_table, capture_at_top,
                          evaluate, time_split)

T = pd.Timestamp


@pytest.fixture
def orders():
    return pd.DataFrame({
        "order_id": ["o1", "o2", "o3", "o4"],
        "order_status": ["delivered", "delivered", "delivered", "canceled"],
        "in_analysis_period": [True, True, True, True],
        "order_delivered_customer_date": [T("2018-02-10"), T("2018-05-10"), T("2018-05-12"), pd.NaT],
        "order_purchase_timestamp": [T("2018-02-01 10:00"), T("2018-05-01 15:00"),
                                     T("2018-05-02 09:00"), T("2018-05-03")],
        "review_score": [5.0, 1.0, np.nan, 3.0],
        "main_seller_id": ["s1", "s2", "s1", "s1"],
        "customer_state": ["SP", "RJ", "SP", "SP"],
        "freight_value": [10.0, 20.0, 5.0, 5.0],
        "items_value": [100.0, 50.0, 40.0, 40.0],
        "n_items": [1, 2, 1, 1],
        "n_sellers": [1, 1, 1, 1],
        "max_installments": [1, 3, 1, 1],
        "estimated_days": [20.0, 15.0, 10.0, 10.0],
        "purchase_hour": [10, 15, 9, 0],
        "main_category": ["toys", "auto", "toys", "toys"],
        "main_payment_type": ["boleto", "credit_card", "boleto", "boleto"],
        "delivery_days": [9.0, 9.0, 10.0, np.nan],
        "delay_days": [-11.0, -6.0, 0.0, np.nan],
    })


@pytest.fixture
def sellers():
    return pd.DataFrame({"seller_id": ["s1", "s2"], "seller_state": ["SP", "MG"]})


def test_build_model_table_keeps_only_delivered_reviewed_orders(orders, sellers):
    df = build_model_table(orders, sellers)
    assert df["order_id"].tolist() == ["o1", "o2"]


def test_build_model_table_features_and_target(orders, sellers):
    df = build_model_table(orders, sellers).set_index("order_id")
    assert df.loc["o1", "same_state"] == 1
    assert df.loc["o2", "same_state"] == 0          # MG seller, RJ customer
    assert df.loc["o2", "freight_ratio"] == pytest.approx(0.4)
    assert df.loc["o2", "bad_review"] == 1
    assert df.loc["o1", "bad_review"] == 0
    assert set(FEATURES_AT_DELIVERY) <= set(df.columns)


def test_time_split(orders, sellers):
    train, test = time_split(build_model_table(orders, sellers))
    assert train["order_id"].tolist() == ["o1"]
    assert test["order_id"].tolist() == ["o2"]


def test_capture_at_top():
    y = [1, 0, 1, 0, 0, 0, 0, 0, 0, 1]
    scores = [0.9, 0.1, 0.8, 0.2, 0.3, 0.1, 0.1, 0.2, 0.3, 0.05]
    caught, precision = capture_at_top(y, scores, share=0.2)   # top 2 orders
    assert caught == pytest.approx(2 / 3)
    assert precision == pytest.approx(1.0)


def test_evaluate_perfect_model():
    y = [0, 0, 1, 1]
    result = evaluate(y, [0.1, 0.2, 0.8, 0.9])
    assert result["ROC AUC"] == pytest.approx(1.0)
    assert result["PR AUC"] == pytest.approx(1.0)
