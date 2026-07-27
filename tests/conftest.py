"""Shared test fixtures for the QPRP test suite.

Provides reusable sample data and configuration objects that are used
across multiple test modules. All fixtures produce deterministic data
using fixed random seeds for reproducibility.
"""

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_ohlcv() -> pd.DataFrame:
    """Generate a deterministic sample OHLCV DataFrame for testing.

    Returns 252 trading days (~1 year) of synthetic price data with
    realistic OHLCV structure. Prices start at 100 and follow a
    geometric random walk with known seed.
    """
    rng = np.random.default_rng(42)
    n_days = 252
    dates = pd.bdate_range(start="2020-01-02", periods=n_days)

    # Generate close prices as geometric random walk
    log_returns = rng.normal(loc=0.0003, scale=0.01, size=n_days)
    close = 100.0 * np.exp(np.cumsum(log_returns))

    # Generate OHLC from close with realistic intraday ranges
    intraday_range = rng.uniform(0.005, 0.02, size=n_days)
    high = close * (1 + intraday_range / 2)
    low = close * (1 - intraday_range / 2)
    open_price = close * (1 + rng.normal(0, 0.003, size=n_days))

    # Ensure OHLC consistency: low <= open,close <= high
    open_price = np.clip(open_price, low, high)

    volume = rng.integers(1_000_000, 10_000_000, size=n_days)

    return pd.DataFrame(
        {
            "Open": open_price,
            "High": high,
            "Low": low,
            "Close": close,
            "Volume": volume,
        },
        index=dates,
    )


@pytest.fixture
def sample_close_only() -> pd.Series:
    """Generate a deterministic close-only price Series.

    Matches the legacy data format (Close prices only, no OHLC).
    Uses the same seed as sample_ohlcv for consistency.
    """
    rng = np.random.default_rng(42)
    n_days = 252
    dates = pd.bdate_range(start="2020-01-02", periods=n_days)
    log_returns = rng.normal(loc=0.0003, scale=0.01, size=n_days)
    close = 100.0 * np.exp(np.cumsum(log_returns))
    return pd.Series(close, index=dates, name="Close")


@pytest.fixture
def sample_returns() -> pd.Series:
    """Generate a deterministic daily returns Series for metrics testing."""
    rng = np.random.default_rng(42)
    n_days = 252
    dates = pd.bdate_range(start="2020-01-02", periods=n_days)
    returns = rng.normal(loc=0.0003, scale=0.01, size=n_days)
    return pd.Series(returns, index=dates, name="Returns")


@pytest.fixture
def sample_multi_asset_prices() -> pd.DataFrame:
    """Generate deterministic multi-asset price data (GOLD, NIFTY, SPX).

    Simulates 3 correlated assets for portfolio-level testing.
    """
    rng = np.random.default_rng(42)
    n_days = 756  # ~3 years
    dates = pd.bdate_range(start="2018-01-02", periods=n_days)

    # Correlated returns via Cholesky decomposition
    correlation = np.array([
        [1.0, 0.1, -0.2],   # GOLD
        [0.1, 1.0, 0.6],    # NIFTY
        [-0.2, 0.6, 1.0],   # SPX
    ])
    chol = np.linalg.cholesky(correlation)
    uncorrelated = rng.normal(size=(n_days, 3))
    correlated_returns = uncorrelated @ chol.T

    # Scale to realistic daily vol
    daily_vols = [0.012, 0.015, 0.010]  # Gold, NIFTY, SPX
    daily_means = [0.0002, 0.0003, 0.0003]
    for i in range(3):
        correlated_returns[:, i] = (
            correlated_returns[:, i] * daily_vols[i] + daily_means[i]
        )

    prices = 100.0 * np.exp(np.cumsum(correlated_returns, axis=0))
    return pd.DataFrame(
        prices,
        index=dates,
        columns=["GOLD", "NIFTY", "SPX"],
    )
