"""
Portfolio construction module.

Provides allocation functions that translate momentum scores into portfolio
weight vectors. Each constructor accepts a score DataFrame and returns a
target weight DataFrame with identical index and columns.

Used by EXP-003 to isolate the effect of construction methodology.
"""
from .methods import (
    equal_weight_positive,
    top_two_8020,
    top_one_concentrated,
    apply_weekly_rebalance,
)

__all__ = [
    "equal_weight_positive",
    "top_two_8020",
    "top_one_concentrated",
    "apply_weekly_rebalance",
]
