"""Tests for the helpers in src/stats.py."""

import numpy as np
import pytest

from src.stats import cramers_v, rank_biserial, two_proportion_ztest, wilson_ci


def test_wilson_ci_contains_the_proportion_and_stays_in_range():
    low, high = wilson_ci(30, 1000)
    assert low < 0.03 < high
    assert 0 <= low and high <= 1


def test_wilson_ci_with_zero_successes_starts_at_zero():
    low, high = wilson_ci(0, 50)
    assert low == pytest.approx(0, abs=1e-12)
    assert high > 0


def test_ztest_same_proportions_gives_no_difference():
    z, p = two_proportion_ztest(30, 100, 60, 200)
    assert z == pytest.approx(0)
    assert p == pytest.approx(1)


def test_ztest_clear_difference_is_significant():
    z, p = two_proportion_ztest(80, 100, 20, 100)
    assert z > 0
    assert p < 0.001


def test_cramers_v_perfect_and_no_link():
    assert cramers_v(np.array([[50, 0], [0, 50]])) == pytest.approx(1)
    assert cramers_v(np.array([[25, 25], [25, 25]])) == pytest.approx(0)


def test_rank_biserial_direction():
    assert rank_biserial([5, 6, 7], [1, 2, 3]) == pytest.approx(1)
    assert rank_biserial([1, 2, 3], [5, 6, 7]) == pytest.approx(-1)
