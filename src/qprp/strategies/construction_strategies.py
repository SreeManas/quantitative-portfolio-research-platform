"""
EXP-003: Portfolio Construction Strategies

Three strategy classes that consume the identical HybridMomentumStrategy signal
but differ only in how they translate that signal into portfolio weights.

The signal generation is delegated to the shared module functions from
naked_momentum.py. The only thing that varies across classes is the
allocation method applied to the hybrid score.

This ensures that any performance difference observed in EXP-003 is
attributable exclusively to portfolio construction, not to the signal.
"""

import pandas as pd
from .base import BaseStrategy
from .naked_momentum import ASSETS, _simple_momentum, _risk_adj_momentum
from ..construction.methods import (
    equal_weight_positive,
    top_two_8020,
    top_one_concentrated,
    apply_weekly_rebalance,
)


def _compute_hybrid_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes the hybrid momentum score identical to EXP-002 Variant C.

    50/50 blend of:
      - Simple momentum (binary positive-return indicator, 3/6/12m lookbacks)
      - Risk-adjusted momentum (return/vol, cross-sectionally normalised axis=1)

    Both components are shifted by 1 day for strict causality.
    """
    simple = _simple_momentum(df)
    ram = _risk_adj_momentum(df)
    row_max = ram.abs().max(axis=1).replace(0, 1)
    ram_norm = ram.div(row_max, axis=0)
    return 0.5 * simple + 0.5 * ram_norm


class _ConstructionStrategyBase(BaseStrategy):
    """Base class for EXP-003 construction strategies."""

    def __init__(self, method_name: str):
        self._method_name = method_name
        super().__init__({"construction_method": method_name})

    def _validate_parameters(self) -> None:
        pass

    def _allocate(self, scores: pd.DataFrame) -> pd.DataFrame:
        raise NotImplementedError

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data[ASSETS].copy()

        # 1. Compute the fixed hybrid momentum signal (identical for all methods).
        scores = _compute_hybrid_score(df)

        # 2. Apply the construction-specific allocation.
        daily_weights = self._allocate(scores)

        # 3. Apply the shared weekly rebalance schedule.
        return apply_weekly_rebalance(daily_weights)


class EWPStrategy(_ConstructionStrategyBase):
    """
    Method 1: Equal-Weight Positive (EWP).
    Allocates equally among all assets with a positive hybrid score.
    Signal is used as a binary filter only; magnitudes are ignored.
    """

    def __init__(self):
        super().__init__("EWP")

    def _allocate(self, scores: pd.DataFrame) -> pd.DataFrame:
        return equal_weight_positive(scores)


class Top2_8020Strategy(_ConstructionStrategyBase):
    """
    Method 2: 80/20 Top-Two (Baseline from EXP-002 Variant C).
    80% to highest-scoring asset, 20% to second-highest positive.
    """

    def __init__(self):
        super().__init__("80_20")

    def _allocate(self, scores: pd.DataFrame) -> pd.DataFrame:
        return top_two_8020(scores)


class TopOneStrategy(_ConstructionStrategyBase):
    """
    Method 3: Top-One Concentrated.
    100% to the single highest-scoring asset.
    """

    def __init__(self):
        super().__init__("Top1")

    def _allocate(self, scores: pd.DataFrame) -> pd.DataFrame:
        return top_one_concentrated(scores)
