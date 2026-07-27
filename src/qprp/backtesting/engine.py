import pandas as pd
import numpy as np
from typing import Dict, Any, Union

from qprp.strategies.base import BaseStrategy
from qprp.backtesting.execution import ExecutionLayer
from qprp.backtesting.portfolio import Portfolio

from dataclasses import dataclass

@dataclass(frozen=True)
class BacktestResult:
    """
    Structured result object containing full execution history and curves.
    This object is immutable (@dataclass(frozen=True)) because it represents
    the finalized, completed outcome of a backtest experiment.
    
    Execution Timeline & Causality:
    1. Signal Generation: The strategy computes target positions at the Close of Day T, using data up to Day T.
    2. Execution: Trades are executed precisely at the Close of Day T.
    3. Costs: Slippage and transaction costs are immediately deducted from the portfolio at the Close of Day T.
    4. Returns: The realized position held overnight earns the return of Day T+1.
    """
    equity_curve: pd.Series
    daily_returns: pd.Series
    executed_positions: pd.DataFrame
    trade_deltas: pd.DataFrame
    execution_costs: pd.DataFrame
    trade_count: int
    portfolio_history: pd.DataFrame
        
    def to_dict(self) -> Dict[str, Any]:
        """Serializes basic results for logging."""
        return {
            "Final_Equity": float(self.equity_curve.iloc[-1]),
            "Trade_Count": self.trade_count
        }

class BacktestEngine:
    """
    Lightweight, deterministic research execution engine.
    Orchestrates signals -> execution -> portfolio returns.
    """
    def __init__(self, 
                 initial_capital: float = 1.0, 
                 transaction_cost: float = 0.0, 
                 slippage: float = 0.0,
                 min_position: float = 0.0,
                 max_position: float = 1.0):
        self.execution = ExecutionLayer(
            transaction_cost=transaction_cost, 
            slippage=slippage,
            min_position=min_position,
            max_position=max_position
        )
        self.portfolio = Portfolio(initial_capital)
        
    def run(self, strategy: BaseStrategy, data: pd.DataFrame) -> BacktestResult:
        """
        Executes the backtest for a given strategy and market data.
        
        Args:
            strategy: An initialized strategy implementing BaseStrategy.
            data: Validated OHLCV or Multi-Asset market data.
            
        Returns:
            BacktestResult object containing the full deterministic history.
        """
        # 1. Strategy generates signals deterministically
        target_positions = strategy.generate_signals(data)
        
        # 2. Execution layer applies realistic constraints
        executed_positions, execution_costs, trade_deltas = self.execution.process(
            target_positions, data
        )
        
        # 3. Portfolio calculates daily net returns and compounded equity
        net_returns, equity_curve = self.portfolio.calculate_returns(executed_positions, execution_costs, data)
        # 4. Synthesize results
        trade_count = int((trade_deltas != 0).sum().sum())
        
        portfolio_history = pd.DataFrame({
            'Execution_Cost': execution_costs.sum(axis=1),
            'Daily_Return': net_returns,
            'Equity': equity_curve
        })
        
        return BacktestResult(
            equity_curve=equity_curve,
            daily_returns=net_returns,
            executed_positions=executed_positions,
            trade_deltas=trade_deltas,
            execution_costs=execution_costs,
            trade_count=trade_count,
            portfolio_history=portfolio_history
        )
