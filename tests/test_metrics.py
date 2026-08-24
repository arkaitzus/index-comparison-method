import pandas as pd
import pytest

from ipcm.metrics import classify_disagreement, pairwise_comparison


def test_pairwise_comparison_all_wins():
    s1 = pd.Series([10, 20, 30], index=["A", "B", "C"])
    s2 = pd.Series([5, 15, 25], index=["A", "B", "C"])

    result = pairwise_comparison(s1, s2)

    assert result["net_wins"] == 1.0
    assert result["median_diff"] == 5.0
    assert result["n_countries"] == 3


def test_pairwise_comparison_identical_series():
    s1 = pd.Series([10, 20, 30], index=["A", "B", "C"])

    result = pairwise_comparison(s1, s1)

    assert result["net_wins"] == "-"
    assert result["median_diff"] == 0.0


def test_pairwise_comparison_balanced_wins_and_losses():
    s1 = pd.Series([10, 30], index=["A", "B"])
    s2 = pd.Series([20, 5], index=["A", "B"])

    result = pairwise_comparison(s1, s2)

    # 1 win (B: 30>5), 1 loss (A: 10<20) -> net wins = 0
    assert result["net_wins"] == 0.0


def test_pairwise_comparison_aligns_and_drops_missing():
    s1 = pd.Series([10, 20, None], index=["A", "B", "C"])
    s2 = pd.Series([5, 15, 25], index=["A", "B", "C"])

    result = pairwise_comparison(s1, s2)

    # only A and B are usable once NaNs are dropped
    assert result["n_countries"] == 2


@pytest.mark.parametrize(
    "net_wins,median_diff,expected",
    [
        (0.0, 0.0, "Very small"),
        (0.0, 3.0, "Very small"),
        (0.0, 7.0, "Small"),
        (0.0, 15.0, "Moderate"),
        (0.0, 25.0, "Large"),
        (0.0, 50.0, "Very large"),
        (1.0, 0.0, "Large"),
    ],
)
def test_classify_disagreement_thresholds(net_wins, median_diff, expected):
    assert classify_disagreement(net_wins, median_diff) == expected


def test_classify_disagreement_handles_identical_series():
    assert classify_disagreement("-", 0.0) is None


def test_classify_disagreement_handles_missing_values():
    assert classify_disagreement(float("nan"), 5.0) is None
