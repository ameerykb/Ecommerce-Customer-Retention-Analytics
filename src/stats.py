"""Small helpers for the statistical tests in Phase 3.

scipy has the tests themselves. These add the extra numbers I want to
report next to a p-value: effect sizes and confidence intervals.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def wilson_ci(successes: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Confidence interval for a proportion (Wilson method).

    Works better than the usual p +/- 1.96 * se when the proportion is small,
    like a 3% repeat rate.
    """
    if n == 0:
        return (np.nan, np.nan)
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - half, centre + half)


def two_proportion_ztest(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float]:
    """z-test for the difference between two proportions. Returns (z, p-value)."""
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    p_value = 2 * stats.norm.sf(abs(z))
    return z, p_value


def cramers_v(table: pd.DataFrame | np.ndarray) -> float:
    """Effect size for a chi-square test. 0 = no link, 1 = perfect link.

    Rough guide: 0.1 small, 0.3 medium, 0.5 large (for a 2-column table).
    """
    table = np.asarray(table)
    chi2 = stats.chi2_contingency(table, correction=False)[0]
    n = table.sum()
    k = min(table.shape) - 1
    return float(np.sqrt(chi2 / (n * k)))


def rank_biserial(x, y) -> float:
    """Effect size for the Mann-Whitney U test.

    It's the chance that a random value from x is bigger than one from y,
    minus the chance it's smaller. Ranges from -1 to 1, 0 means no difference.
    """
    x, y = np.asarray(x), np.asarray(y)
    u = stats.mannwhitneyu(x, y, alternative="two-sided").statistic
    return float(2 * u / (len(x) * len(y)) - 1)
