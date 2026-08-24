"""Core IPCM metrics: net wins, median difference, and the disagreement
classification used throughout the paper's figures.
"""
from __future__ import annotations

from itertools import permutations

import numpy as np
import pandas as pd

# Weight given to direction (net wins) vs. magnitude (median difference)
# in the disagreement classification. Matches the paper: magnitude is
# weighted more heavily so that large score discrepancies aren't hidden
# by a balanced count of wins and losses.
DIRECTION_WEIGHT = 0.2
MAGNITUDE_WEIGHT = 0.8

# The three sub-dimensions common to all six indices, used by both
# Figure 4 (dimension-level IPCM results) and Figure SM1 (dimension-level
# correlation matrices) so both figures always agree on which dimensions
# to include.
SUB_DIMENSIONS = ["economy", "society", "environment"]

DISAGREEMENT_THRESHOLDS = [
    (0.05, "Very small"),
    (0.10, "Small"),
    (0.20, "Moderate"),
    (0.30, "Large"),
]
DISAGREEMENT_MAX_LABEL = "Very large"


def pairwise_comparison(s1: pd.Series, s2: pd.Series) -> dict:
    """Compare two aligned score series for the same set of countries.

    Returns pearson/spearman correlation, net wins, and median difference
    (I1 − I2). net_wins is the string '-' if the two series are identical
    (matching the original script's handling of comparing an index to
    itself).
    """
    s1, s2 = s1.align(s2, join="inner")
    mask = s1.notna() & s2.notna()
    s1, s2 = s1[mask], s2[mask]

    pearson = s1.corr(s2, method="pearson")
    spearman = s1.corr(s2, method="spearman")

    wins_1 = (s1 > s2).sum()
    wins_2 = (s2 > s1).sum()
    ties = (s1 == s2).sum()
    total = wins_1 + wins_2 + ties

    if s1.equals(s2):
        net_wins = "-"
    elif total == 0:
        net_wins = np.nan
    else:
        net_wins = (wins_1 - wins_2) / total

    median_diff = (s1 - s2).median()

    return {
        "pearson": pearson,
        "spearman": spearman,
        "net_wins": net_wins,
        "median_diff": median_diff,
        "n_countries": total,
    }


def classify_disagreement(net_wins, median_diff) -> str | None:
    """Classify a (net_wins, median_diff) pair into a disagreement band,
    following the thresholds defined in the paper's methodology section.

    Returns None if net_wins/median_diff aren't usable (identical series,
    missing data).
    """
    if net_wins == "-" or pd.isna(net_wins) or pd.isna(median_diff):
        return None

    score = DIRECTION_WEIGHT * abs(net_wins) + MAGNITUDE_WEIGHT * (abs(median_diff) / 100)

    for threshold, label in DISAGREEMENT_THRESHOLDS:
        if score < threshold:
            return label
    return DISAGREEMENT_MAX_LABEL


def build_results_dict(
    data_dict: dict[str, pd.DataFrame],
    dimensions: list[str],
    idx_names: list[str],
) -> dict[str, pd.DataFrame]:
    """Run pairwise_comparison for every ordered pair of indices, for
    every dimension. Returns {dimension: results_dim DataFrame}, where
    results_dim has one row per (metric, index2) and one column per
    index1 — matching the layout used by the original analysis script.
    """
    results_dict = {}

    metrics = ["pearson", "spearman", "net_wins", "median_diff"]

    for dim in dimensions:
        rows = [f"{m}_{idx}" for m in metrics for idx in idx_names]
        results_dim = pd.DataFrame(index=rows, columns=idx_names)

        for idx2, data_2 in data_dict.items():
            for idx1, data_1 in data_dict.items():
                result = pairwise_comparison(data_1[dim], data_2[dim])
                for metric in metrics:
                    results_dim.loc[f"{metric}_{idx2}", idx1] = result[metric]

        results_dict[dim] = results_dim

    return results_dict


def iter_pairs(idx_names: list[str]):
    """All ordered pairs (idx1, idx2) of distinct index names."""
    return permutations(idx_names, 2)
