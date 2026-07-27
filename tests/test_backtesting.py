import pytest
import pandas as pd
import numpy as np
from qprp.strategies.base import BaseStrategy
from qprp.backtesting.execution import ExecutionLayer
from qprp.backtesting.portfolio import Portfolio
from qprp.backtesting.engine import BacktestEngine, BacktestResult

class DummyStrategy(BaseStrategy):
    def _validate_parameters(self) -> None:
        pass
        
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        # Day 0: NaN
        # Day 1: 1.0 (long)
        # Day 2: 1.0 (long)
        # Day 3: -0.5 (short - should be clipped to 0.0)
        # Day 4: 2.0 (leverage)
        signals = [np.nan, 1.0, 1.0, -0.5, 2.0]
        return pd.DataFrame({'Close': signals}, index=data.index)

@pytest.fixture
def dummy_data():
    dates = pd.date_range("2024-01-01", periods=5)
    # Prices: 100 -> 110 (+10%) -> 110 (0%) -> 99 (-10%) -> 108.9 (+10%)
    close = [100.0, 110.0, 110.0, 99.0, 108.9]
    return pd.DataFrame({"Close": close}, index=dates)

def test_execution_layer(dummy_data):
    layer = ExecutionLayer(transaction_cost=0.01, slippage=0.005) # Total 1.5%
    strategy = DummyStrategy({})
    target_signals = pd.DataFrame(strategy.generate_signals(dummy_data))
    
    executed, costs, deltas = layer.process(target_signals, dummy_data)
    
    # Expected Executed:
    # Day 0: 0.0 (NaN filled)
    # Day 1: 1.0
    # Day 2: 1.0
    # Day 3: 0.0 (clipped -0.5)
    # Day 4: 1.0 (clipped 2.0 to 1.0 bounds)
    np.testing.assert_array_equal(executed.values.flatten(), [0.0, 1.0, 1.0, 0.0, 1.0])
    
    # Expected Deltas (executed - shifted(1)):
    # Day 0: 0.0
    # Day 1: 1.0 - 0.0 = 1.0
    # Day 2: 1.0 - 1.0 = 0.0
    # Day 3: 0.0 - 1.0 = -1.0
    # Day 4: 1.0 - 0.0 = 1.0
    np.testing.assert_array_equal(deltas.values.flatten(), [0.0, 1.0, 0.0, -1.0, 1.0])
    
    # Expected Costs (abs(delta) * 0.015):
    np.testing.assert_almost_equal(costs.values.flatten(), [0.0, 0.015, 0.0, 0.015, 0.015])

def test_portfolio_layer(dummy_data):
    portfolio = Portfolio(initial_capital=100.0)
    
    # Executed: 0.0, 1.0, 1.0, 0.0, 1.0
    executed = pd.DataFrame({'Close': [0.0, 1.0, 1.0, 0.0, 1.0]}, index=dummy_data.index)
    costs = pd.DataFrame({'Close': [0.0, 0.01, 0.0, 0.01, 0.01]}, index=dummy_data.index)
    
    net_returns, equity = portfolio.calculate_returns(executed, costs, dummy_data)
    
    # Asset Returns:
    # D0: 0.0 (filled NA)
    # D1: 10%
    # D2: 0%
    # D3: -10%
    # D4: 10%
    
    # Gross Returns (prev_pos * asset_return):
    # D0: 0.0 * 0.0 = 0.0
    # D1: 0.0 * 0.1 = 0.0
    # D2: 1.0 * 0.0 = 0.0
    # D3: 1.0 * -0.1 = -0.1
    # D4: 0.0 * 0.1 = 0.0
    
    # Net Returns (gross - costs):
    # D0: 0.0 - 0.0 = 0.0
    # D1: 0.0 - 0.01 = -0.01
    # D2: 0.0 - 0.0 = 0.0
    # D3: -0.1 - 0.01 = -0.11
    # D4: 0.0 - 0.01 = -0.01
    
    expected_returns = [0.0, -0.01, 0.0, -0.11, -0.01]
    np.testing.assert_almost_equal(net_returns.values, expected_returns)
    
    # Equity:
    # D0: 100 * (1 + 0) = 100.0
    # D1: 100 * 0.99 = 99.0
    # D2: 99.0 * 1.0 = 99.0
    # D3: 99.0 * 0.89 = 88.11
    # D4: 88.11 * 0.99 = 87.2289
    
    expected_equity = [100.0, 99.0, 99.0, 88.11, 87.2289]
    np.testing.assert_almost_equal(equity.values, expected_equity)

def test_engine_integration(dummy_data):
    engine = BacktestEngine(initial_capital=1.0, transaction_cost=0.01, slippage=0.0)
    strategy = DummyStrategy({})
    
    result = engine.run(strategy, dummy_data)
    
    assert isinstance(result, BacktestResult)
    assert result.trade_count == 3  # Trades on D1, D3, D4
    assert len(result.portfolio_history) == 5
    
    summary = result.to_dict()
    assert "Final_Equity" in summary
    assert summary["Trade_Count"] == 3
    
    # Test Immutability
    from dataclasses import FrozenInstanceError
    with pytest.raises(FrozenInstanceError):
        result.trade_count = 5


def test_configurable_leverage_and_shorting(dummy_data):
    # Test shorting and leverage bounds: [-2.0, 2.0]
    engine = BacktestEngine(min_position=-2.0, max_position=2.0)
    
    class ShortLeverageStrategy(BaseStrategy):
        def _validate_parameters(self) -> None: pass
        def generate_signals(self, data):
            # Target weights: -3.0 (clips to -2.0), -1.5, 0.0, 2.0, 5.0 (clips to 2.0)
            return pd.DataFrame({'Close': [-3.0, -1.5, 0.0, 2.0, 5.0]}, index=data.index)
            
    strategy = ShortLeverageStrategy({})
    result = engine.run(strategy, dummy_data)
    
    np.testing.assert_array_equal(result.executed_positions.values.flatten(), [-2.0, -1.5, 0.0, 2.0, 2.0])

def test_multi_asset_execution():
    dates = pd.date_range("2024-01-01", periods=3)
    # Multi-asset dummy price data
    multi_data = pd.DataFrame({
        "GOLD": [100.0, 110.0, 110.0],  # +10%, 0%
        "SPX": [50.0, 50.0, 45.0]       # 0%, -10%
    }, index=dates)
    
    engine = BacktestEngine(min_position=-1.0, max_position=1.0)
    
    class MultiAssetStrategy(BaseStrategy):
        def _validate_parameters(self) -> None: pass
        def generate_signals(self, data):
            # Target weight DataFrame
            return pd.DataFrame({
                "GOLD": [1.0, 1.0, 0.5],
                "SPX":  [-0.5, 0.0, 1.0] 
            }, index=data.index)
            
    strategy = MultiAssetStrategy({})
    result = engine.run(strategy, multi_data)
    
    # Assert executed positions DataFrame matches
    assert isinstance(result.executed_positions, pd.DataFrame)
    np.testing.assert_array_equal(result.executed_positions["GOLD"].values, [1.0, 1.0, 0.5])
    np.testing.assert_array_equal(result.executed_positions["SPX"].values, [-0.5, 0.0, 1.0])
    
    # Check returns sum across axis=1
    # Day 0: 0
    # Day 1: Prev [1.0, -0.5]. Asset ret: [10%, 0%]. Gross = 0.1 + 0 = 0.1
    # Day 2: Prev [1.0, 0.0]. Asset ret: [0%, -10%]. Gross = 0.0 + 0 = 0.0
    expected_returns = [0.0, 0.1, 0.0]
    np.testing.assert_almost_equal(result.daily_returns.values, expected_returns)

def test_single_asset_backward_compatibility(dummy_data):
    engine = BacktestEngine(initial_capital=100.0, transaction_cost=0.01, slippage=0.005)
    
    # Old style single asset strategy returning a pd.Series
    class LegacySingleAssetStrategy(BaseStrategy):
        def _validate_parameters(self) -> None: pass
        def generate_signals(self, data: pd.DataFrame) -> pd.Series:
            return pd.DataFrame({'Close': [np.nan, 1.0, 1.0, -0.5, 2.0]}, index=data.index)
            
    strategy = LegacySingleAssetStrategy({})
    result = engine.run(strategy, dummy_data)
    
    # Verify exact outputs of previous single-asset implementation
    # Expected executed positions (clipped): 0.0, 1.0, 1.0, 0.0, 1.0
    np.testing.assert_array_equal(result.executed_positions.values.flatten(), [0.0, 1.0, 1.0, 0.0, 1.0])
    
    # Expected trade count: 3 trades (0->1, 1->0, 0->1)
    assert result.trade_count == 3
    
    # Expected equity curve based on earlier test calculations
    expected_equity = [100.0, 98.5, 98.5, 87.1725, 85.8649]
    np.testing.assert_almost_equal(result.equity_curve.values, expected_equity, decimal=4)
