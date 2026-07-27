import pytest
import pandas as pd
import numpy as np
from qprp.strategies.base import BaseStrategy
from qprp.backtesting.engine import BacktestEngine, BacktestResult

def test_multi_asset_integration():
    """
    End-to-end integration test for a three-asset portfolio.
    Assets: GOLD, NIFTY, SPX
    """
    dates = pd.date_range("2024-01-01", periods=4)
    
    # 1. Market Data (Prices)
    # Day 0: 100, 100, 100
    # Day 1: 110 (+10%), 90 (-10%), 105 (+5%)
    # Day 2: 121 (+10%), 99 (+10%), 105 (0%)
    # Day 3: 121 (0%),   99 (0%),   94.5 (-10%)
    data = pd.DataFrame({
        "GOLD":  [100.0, 110.0, 121.0, 121.0],
        "NIFTY": [100.0,  90.0,  99.0,  99.0],
        "SPX":   [100.0, 105.0, 105.0,  94.5]
    }, index=dates)
    
    # 2. Strategy implementation
    class TriAssetStrategy(BaseStrategy):
        def _validate_parameters(self) -> None: pass
        
        def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
            # Day 0: 0.50, 0.30, 0.20
            # Day 1: 0.50, 0.30, 0.20 (no change)
            # Day 2: 0.00, 1.00, -0.50 (sell gold, long NIFTY, short SPX)
            # Day 3: 0.00, 0.00, 0.00 (flat)
            return pd.DataFrame({
                "GOLD":  [0.50, 0.50,  0.00, 0.00],
                "NIFTY": [0.30, 0.30,  1.00, 0.00],
                "SPX":   [0.20, 0.20, -0.50, 0.00]
            }, index=data.index)
            
    strategy = TriAssetStrategy({})
    
    # 3. Engine execution (costs: 0.01)
    engine = BacktestEngine(
        initial_capital=100.0, 
        transaction_cost=0.01, 
        slippage=0.00, 
        min_position=-1.0, 
        max_position=1.0
    )
    result = engine.run(strategy, data)
    
    # 4. Manual Verification
    
    # --- Executed Positions ---
    # Day 0: NaN filled to 0.0 inside execution layer before shift?
    # Wait, the target is 0.50, 0.30, 0.20. It gets executed on Day 0 Close.
    # So executed positions are exactly the targets.
    np.testing.assert_array_almost_equal(
        result.executed_positions["GOLD"].values, [0.50, 0.50, 0.0, 0.0]
    )
    
    # --- Trade Deltas ---
    # Day 0: [0.5, 0.3, 0.2] - [0, 0, 0] = [0.5, 0.3, 0.2]
    # Day 1: [0.5, 0.3, 0.2] - [0.5, 0.3, 0.2] = [0, 0, 0]
    # Day 2: [0, 1.0, -0.5] - [0.5, 0.3, 0.2] = [-0.5, 0.7, -0.7]
    # Day 3: [0, 0, 0] - [0, 1.0, -0.5] = [0, -1.0, 0.5]
    
    expected_deltas = pd.DataFrame({
        "GOLD":  [0.5,  0.0, -0.5,  0.0],
        "NIFTY": [0.3,  0.0,  0.7, -1.0],
        "SPX":   [0.2,  0.0, -0.7,  0.5]
    }, index=dates)
    np.testing.assert_array_almost_equal(result.trade_deltas.values, expected_deltas.values)
    
    # --- Trade Count ---
    # Deltas != 0: Day 0 (3), Day 2 (3), Day 3 (2) -> Total 8 trades
    assert result.trade_count == 8
    
    # --- Execution Costs ---
    # sum(abs(deltas)) * 0.01
    # Day 0: (0.5 + 0.3 + 0.2) * 0.01 = 1.0 * 0.01 = 0.010
    # Day 1: 0 * 0.01 = 0.000
    # Day 2: (0.5 + 0.7 + 0.7) * 0.01 = 1.9 * 0.01 = 0.019
    # Day 3: (0 + 1.0 + 0.5) * 0.01 = 1.5 * 0.01 = 0.015
    expected_costs = [0.010, 0.000, 0.019, 0.015]
    np.testing.assert_array_almost_equal(result.execution_costs.sum(axis=1).values, expected_costs)
    
    # --- Gross Returns ---
    # Asset Returns r_i(t):
    # Day 0: [0, 0, 0]
    # Day 1: [0.1, -0.1, 0.05]
    # Day 2: [0.1, 0.1, 0.0]
    # Day 3: [0.0, 0.0, -0.1]
    #
    # Prev Positions w_i(t-1):
    # Day 0: [0, 0, 0]
    # Day 1: [0.5, 0.3, 0.2]
    # Day 2: [0.5, 0.3, 0.2]
    # Day 3: [0.0, 1.0, -0.5]
    #
    # Gross r_p(t) = sum(w * r):
    # Day 0: 0
    # Day 1: (0.5*0.1) + (0.3*-0.1) + (0.2*0.05) = 0.05 - 0.03 + 0.01 = 0.03
    # Day 2: (0.5*0.1) + (0.3*0.1) + (0.2*0.0) = 0.05 + 0.03 + 0.0 = 0.08
    # Day 3: (0.0*0.0) + (1.0*0.0) + (-0.5*-0.1) = 0 + 0 + 0.05 = 0.05
    expected_gross = [0.0, 0.03, 0.08, 0.05]
    
    # --- Net Returns ---
    # r_p(t) - costs
    # Day 0: 0.0 - 0.010 = -0.010
    # Day 1: 0.03 - 0.000 = 0.030
    # Day 2: 0.08 - 0.019 = 0.061
    # Day 3: 0.05 - 0.015 = 0.035
    expected_net = [-0.010, 0.030, 0.061, 0.035]
    np.testing.assert_array_almost_equal(result.daily_returns.values, expected_net)
    
    # --- Cumulative Equity ---
    # E(t) = E(t-1) * (1 + r_net)
    # Day 0: 100 * (1 - 0.01) = 99.00
    # Day 1: 99 * 1.03 = 101.97
    # Day 2: 101.97 * 1.061 = 108.19017
    # Day 3: 108.19017 * 1.035 = 111.97682595
    expected_equity = [99.00, 101.97, 108.19017, 111.97682595]
    np.testing.assert_array_almost_equal(result.equity_curve.values, expected_equity, decimal=5)
