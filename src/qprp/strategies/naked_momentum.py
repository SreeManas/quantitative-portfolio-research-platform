"""
EXP-002: Naked Momentum Strategies

Three stripped-down momentum strategies that isolate the scoring signal from
all downstream execution mechanics (no volatility scaling, no drawdown stops).
Used exclusively to test whether the momentum signal contains genuine predictive
information for relative asset ranking.

Variants:
    A - SimpleMomentumStrategy:     80/20 allocation on simple momentum score only.
    B - RiskAdjMomentumStrategy:    80/20 allocation on risk-adjusted momentum score only.
    C - HybridMomentumStrategy:     80/20 allocation on hybrid 50/50 blend.

All variants:
    - Shift signals by 1 day (strict causality).
    - Rebalance weekly.
    - Apply no volatility scaling.
    - Apply no drawdown stops.
    - Use causal cross-sectional (axis=1) normalization.
    - Are compatible with the frozen BacktestEngine.
"""

import numpy as np
import pandas as pd
from .base import BaseStrategy

ASSETS = ['GOLD', 'NIFTY', 'SPX']
LOOKBACKS = [63, 126, 252]   # ~3m, 6m, 12m in trading days


def _compute_returns(df: pd.DataFrame) -> pd.DataFrame:
    return df.pct_change().fillna(0.0)


def _simple_momentum(df: pd.DataFrame) -> pd.DataFrame:
    """Binary positive-return indicator averaged over 3/6/12-month lookbacks, shifted 1 day."""
    scores = [(df.pct_change(periods=lb) > 0).astype(int) for lb in LOOKBACKS]
    raw = sum(scores) / len(scores)
    return raw.shift(1).fillna(0)


def _risk_adj_momentum(df: pd.DataFrame) -> pd.DataFrame:
    """Return / annualised volatility for each lookback, averaged, shifted 1 day."""
    def _ram(prices: pd.DataFrame, lb: int) -> pd.DataFrame:
        ret = prices.pct_change(periods=lb)
        vol = prices.pct_change().rolling(lb).std() * np.sqrt(252)
        return ret / (vol + 1e-8)

    scores = [_ram(df, lb) for lb in LOOKBACKS]
    raw = sum(scores) / len(scores)
    return raw.shift(1).fillna(0)


def _allocate_8020(score_row: pd.Series) -> pd.Series:
    """
    Applies 80/20 allocation: 80% to highest-scoring asset, 20% to second-highest
    (if its score is positive). Returns all-zero if no asset has a positive score.
    """
    weights = pd.Series(0.0, index=score_row.index)
    positive = score_row[score_row > 0]
    if positive.empty:
        return weights
    ranked = positive.sort_values(ascending=False)
    weights[ranked.index[0]] = 0.8
    if len(ranked) > 1:
        weights[ranked.index[1]] = 0.2
    return weights


def _build_weights(scores: pd.DataFrame, index: pd.Index) -> pd.DataFrame:
    """Applies 80/20 allocation row-by-row, resampled to weekly rebalance."""
    daily_weights = pd.DataFrame(
        [_allocate_8020(scores.loc[t]) for t in index],
        index=index,
        columns=scores.columns
    )
    weekly_weights = daily_weights.resample('W').first().reindex(index, method='ffill')
    return weekly_weights


class _NakedMomentumBase(BaseStrategy):
    """
    Shared infrastructure for all naked momentum variants.
    Subclasses implement _score() to return the scoring DataFrame.
    """

    def __init__(self):
        super().__init__({"variant": self.__class__.__name__})

    def _validate_parameters(self) -> None:
        pass  # No tunable parameters in naked momentum variants.

    def _score(self, df: pd.DataFrame) -> pd.DataFrame:
        raise NotImplementedError

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data[ASSETS].copy()
        returns = _compute_returns(df)

        scores = self._score(df)
        weights = _build_weights(scores, returns.index)

        # Target position at T is held overnight and earns return at T+1.
        # The BacktestEngine handles the T→T+1 shift internally via portfolio.
        # We return the weight to be executed at close of T.
        return weights


class SimpleMomentumStrategy(_NakedMomentumBase):
    """Variant A: Simple momentum only."""

    def _score(self, df: pd.DataFrame) -> pd.DataFrame:
        return _simple_momentum(df)


class RiskAdjMomentumStrategy(_NakedMomentumBase):
    """
    Variant B: Risk-adjusted momentum only, normalised cross-sectionally
    (axis=1) to ensure comparable scale across assets each day.
    """

    def _score(self, df: pd.DataFrame) -> pd.DataFrame:
        ram = _risk_adj_momentum(df)
        row_max = ram.abs().max(axis=1).replace(0, 1)
        return ram.div(row_max, axis=0)


class HybridMomentumStrategy(_NakedMomentumBase):
    """
    Variant C: 50/50 hybrid of simple and risk-adjusted momentum.
    Risk-adjusted component is normalised cross-sectionally (axis=1).
    This is the causal, bug-corrected version of the original signal.
    """

    def _score(self, df: pd.DataFrame) -> pd.DataFrame:
        simple = _simple_momentum(df)
        ram = _risk_adj_momentum(df)
        row_max = ram.abs().max(axis=1).replace(0, 1)
        ram_norm = ram.div(row_max, axis=0)
        return 0.5 * simple + 0.5 * ram_norm
