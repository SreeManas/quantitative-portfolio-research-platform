import pandas as pd
import numpy as np

class ExecutionLayer:
    """
    Simulates the execution of trades based on target positions.
    Enforces long/flat constraints and calculates transaction costs.
    
    Execution Timeline & Constraints:
    - Position Limits: Target positions are strictly bounded to [min_position, max_position].
    - Leverage clipping: Target weights exceeding limits are clipped to preserve deterministic
      continuity, ensuring a backtest does not crash midway through if a volatile strategy 
      generates an aggressive weight.
    - Multi-Asset Support: This layer natively supports single-asset and multi-asset
      via purely vectorized `pd.DataFrame` operations.
    - Timing: Trades execute precisely at the Close of Day T, with transaction costs 
      deducted immediately.
    """
    def __init__(self, 
                 transaction_cost: float = 0.0, 
                 slippage: float = 0.0,
                 min_position: float = 0.0,
                 max_position: float = 1.0):
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.min_position = min_position
        self.max_position = max_position
        
    def process(self, target_positions: pd.DataFrame, data: pd.DataFrame):
        """
        Translates target positions into realized positions and execution costs.
        
        Args:
            target_positions: Target portfolio weight(s) DataFrame.
            data: Market data DataFrame.
            
        Returns:
            Tuple of (executed_positions, execution_costs, trade_deltas).
        """
        # Enforce configurable bounds.
        # We clip rather than raise exceptions to ensure stable, deterministic execution.
        executed_positions = target_positions.clip(lower=self.min_position, upper=self.max_position)
        
        # Fill the initial position NA with 0.0
        if executed_positions.isna().all().all():
            executed_positions = executed_positions.fillna(0.0)
        else:
            executed_positions = executed_positions.ffill().fillna(0.0)
            
        # Calculate trade deltas
        trade_deltas = executed_positions - executed_positions.shift(1).fillna(0.0)
        
        # Calculate execution costs
        execution_costs = trade_deltas.abs() * (self.transaction_cost + self.slippage)
        
        return executed_positions, execution_costs, trade_deltas
