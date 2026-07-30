"""
Portfolio construction allocation methods for EXP-003.

Each function takes a score DataFrame (assets as columns, dates as index)
and returns a weight DataFrame with the same shape. The score DataFrame is
produced once from the fixed HybridMomentumStrategy signal; only the
allocation logic differs between methods.

All methods:
- Return weights in [0, 1].
- Allocate zero to assets with non-positive scores.
- Are stateless pure functions (no side effects).

apply_weekly_rebalance() is a shared utility that resamples daily weights
to weekly boundaries via forward-fill, exactly matching the rebalance
schedule used in EXP-002.
"""

import pandas as pd


def apply_weekly_rebalance(daily_weights: pd.DataFrame) -> pd.DataFrame:
    """
    Resamples daily weights to a weekly rebalance schedule.

    Picks the first weight of each calendar week and forward-fills to all
    trading days in that week. Matches the 'W' resample used in EXP-002.
    """
    return (
        daily_weights
        .resample("W")
        .first()
        .reindex(daily_weights.index, method="ffill")
    )


def _allocate_row_ewp(score_row: pd.Series) -> pd.Series:
    """Equal-weight allocation among all positive-scoring assets (single row)."""
    weights = pd.Series(0.0, index=score_row.index)
    positive = score_row[score_row > 0]
    if positive.empty:
        return weights
    weights[positive.index] = 1.0 / len(positive)
    return weights


def _allocate_row_8020(score_row: pd.Series) -> pd.Series:
    """80/20 allocation: 80% top asset, 20% second-highest positive (single row)."""
    weights = pd.Series(0.0, index=score_row.index)
    positive = score_row[score_row > 0]
    if positive.empty:
        return weights
    ranked = positive.sort_values(ascending=False)
    weights[ranked.index[0]] = 0.8
    if len(ranked) > 1:
        weights[ranked.index[1]] = 0.2
    return weights


def _allocate_row_top_one(score_row: pd.Series) -> pd.Series:
    """100% concentration in the single highest-scoring asset (single row)."""
    weights = pd.Series(0.0, index=score_row.index)
    positive = score_row[score_row > 0]
    if positive.empty:
        return weights
    weights[positive.idxmax()] = 1.0
    return weights


def _apply_row_allocator(scores: pd.DataFrame, allocator) -> pd.DataFrame:
    """Applies a row-level allocator across every date in the score DataFrame."""
    return pd.DataFrame(
        [allocator(scores.loc[t]) for t in scores.index],
        index=scores.index,
        columns=scores.columns,
    )


def equal_weight_positive(scores: pd.DataFrame) -> pd.DataFrame:
    """
    Method 1 — Equal-Weight Positive (EWP).

    Allocates equally among all assets with a positive hybrid momentum score.
    Uses the signal only as a binary filter; score magnitudes are ignored.
    Assets with zero or negative scores receive zero weight.

    Returns daily weights (not yet rebalanced to weekly schedule).
    """
    return _apply_row_allocator(scores, _allocate_row_ewp)


def top_two_8020(scores: pd.DataFrame) -> pd.DataFrame:
    """
    Method 2 — 80/20 Top-Two (Baseline, identical to EXP-002 Variant C).

    Allocates 80% to the highest-scoring asset and 20% to the second-highest
    (only if its score is positive). Uses ordinal ranking.

    Returns daily weights (not yet rebalanced to weekly schedule).
    """
    return _apply_row_allocator(scores, _allocate_row_8020)


def top_one_concentrated(scores: pd.DataFrame) -> pd.DataFrame:
    """
    Method 3 — Top-One Concentrated.

    Allocates 100% to the single highest-scoring asset.
    All remaining assets receive zero regardless of score magnitude.

    Returns daily weights (not yet rebalanced to weekly schedule).
    """
    return _apply_row_allocator(scores, _allocate_row_top_one)
