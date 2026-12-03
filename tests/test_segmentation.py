"""Tests for the RFM scoring and cluster naming in src/segmentation.py."""

import pandas as pd
import pytest

from src.segmentation import add_rfm, assign_segment, build_customer_table, name_clusters, score

T = pd.Timestamp


def test_score_gives_five_equal_groups():
    s = score(pd.Series(range(100)))
    assert s.value_counts().tolist() == [20] * 5
    assert s.iloc[0] == 1 and s.iloc[-1] == 5


def test_score_reverse_rewards_low_values():
    s = score(pd.Series(range(100)), reverse=True)
    assert s.iloc[0] == 5 and s.iloc[-1] == 1


@pytest.mark.parametrize("r, m, f, expected", [
    (5, 1, 3, "Loyal (recent)"),
    (1, 5, 2, "Loyal (lapsing)"),
    (5, 5, 1, "New high spenders"),
    (4, 2, 1, "New customers"),
    (3, 5, 1, "Cooling down"),
    (2, 4, 1, "At-risk high spenders"),
    (1, 1, 1, "Lost"),
])
def test_assign_segment(r, m, f, expected):
    assert assign_segment(r, m, f) == expected


def test_build_customer_table():
    orders = pd.DataFrame({
        "customer_unique_id": ["a", "a", "b", "c"],
        "order_id": ["o1", "o2", "o3", "o4"],
        "order_purchase_timestamp": [T("2018-01-01 10:00"), T("2018-01-01 18:00"),
                                     T("2018-03-01"), T("2018-06-01")],
        "payment_total": [100.0, 50.0, 30.0, 200.0],
        "review_score": [5, 4, None, 1],
        "is_late": [False, False, False, True],
        "max_installments": [1, 2, 1, 10],
        "delivery_days": [5.0, 6.0, 7.0, 20.0],
        "customer_state": ["SP", "SP", "RJ", "BA"],
        "main_category": ["toys", "baby", "auto", "toys"],
    })
    c = build_customer_table(orders, reference_date=T("2018-07-01"))
    assert c.loc["a", "frequency"] == 2
    assert c.loc["a", "monetary"] == 150.0
    assert c.loc["a", "first_category"] == "toys"
    assert not c.loc["a", "returned_later"]          # both orders on the same day
    assert c.loc["c", "recency"] == 30
    assert bool(c.loc["c", "any_late"]) is True


def test_add_rfm_labels_every_customer():
    customers = pd.DataFrame({
        "recency": range(10, 110, 10),
        "monetary": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
        "frequency": [1] * 9 + [2],
    })
    out = add_rfm(customers)
    assert out["segment"].notna().all()
    assert out["segment"].iloc[-1] == "Loyal (lapsing)"   # 2 orders, oldest


def test_name_clusters_uses_the_profile_not_the_number():
    profile = pd.DataFrame({
        "frequency":        [1.0, 1.0, 2.1, 1.0, 1.0, 1.0],
        "any_late":         [0.0, 1.0, 0.1, 0.0, 0.0, 0.0],
        "avg_review":       [4.7, 2.6, 4.2, 4.4, 4.6, 1.8],
        "avg_installments": [1.8, 3.0, 3.3, 7.6, 2.0, 2.4],
        "recency":          [126, 188, 198, 232, 382, 217],
    }, index=[0, 1, 2, 3, 4, 5])
    names = name_clusters(profile)
    assert names == {
        2: "Repeat buyers",
        1: "Had a late delivery",
        3: "Big-ticket instalment buyers",
        0: "Recent small spenders",
        4: "Older small spenders",
        5: "Unhappy, delivered on time",
    }
