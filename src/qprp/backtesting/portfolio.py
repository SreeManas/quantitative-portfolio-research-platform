import pandas as pd

class Portfolio:
    """
    Manages the tracking of portfolio equity and returns based on realized positions.
    """
    def __init__(self, initial_capital: float = 1.0):
        self.initial_capital = initial_capital
        
    def calculate_returns(self, executed_positions: pd.DataFrame, execution_costs: pd.DataFrame, data: pd.DataFrame):
        """
        Calculates the portfolio daily returns and equity curve mathematically.
        
        Portfolio Return Formulation:
        r_p(t) = Σ_i w_i(t−1) × r_i(t)
        
        where:
        - w_i(t−1) is the executed position in asset i after execution delay.
        - r_i(t) is the return of asset i at time t.
        
        Args:
            executed_positions: Realized portfolio weights (DataFrame).
            execution_costs: Transaction costs incurred (DataFrame).
            data: Market data prices (DataFrame).
            
        Returns:
            Tuple of (net_returns, equity_curve) as pd.Series.
        """
        # r_i(t): Asset returns
        asset_returns = data.pct_change().fillna(0.0)
        
        # w_i(t-1): Causality shift
        prev_positions = executed_positions.shift(1).fillna(0.0)
        
        # w_i(t-1) * r_i(t)
        gross_returns = prev_positions.mul(asset_returns)
        
        # Σ_i (w_i(t-1) * r_i(t))
        gross_returns = gross_returns.sum(axis=1)
        execution_costs = execution_costs.sum(axis=1)
        
        # Net returns
        net_returns = gross_returns - execution_costs
        
        # Compounded equity curve: E(t) = E(t-1) * (1 + r_p(t))
        equity_curve = (1.0 + net_returns).cumprod() * self.initial_capital
        
        return net_returns, equity_curve
