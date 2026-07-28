import numpy as np
import pandas as pd
from .base import BaseStrategy

class LegacyPortfolioStrategy(BaseStrategy):
    """
    Causal implementation of the legacy high-calmar portfolio strategy.
    
    Reproduces the behavioral logic of portfolio_high_calmar.py while removing
    the look-ahead bias and adhering to the framework's strict causal execution model.
    """
    
    def __init__(self, target_vol: float = 0.12, max_drawdown: float = 0.025, dd_stop: float = 0.035):
        self.target_vol = target_vol
        self.max_drawdown = max_drawdown
        self.dd_stop = dd_stop
        super().__init__({
            "target_vol": target_vol,
            "max_drawdown": max_drawdown,
            "dd_stop": dd_stop
        })
        
    def _validate_parameters(self) -> None:
        if self.target_vol <= 0:
            raise ValueError("target_vol must be positive")
        if self.max_drawdown <= 0 or self.dd_stop <= 0:
            raise ValueError("drawdown limits must be positive")
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates the target positions for the multi-asset portfolio based on the
        legacy hybrid momentum scoring and volatility scaling.
        """
        assets = ['GOLD', 'NIFTY', 'SPX']
        df = data[assets].copy()
        
        returns = df.pct_change().fillna(0.0)
        
        # 1. Simple momentum (3/6/12 month positive returns)
        mom_3m = (df.pct_change(periods=63) > 0).astype(int)
        mom_6m = (df.pct_change(periods=126) > 0).astype(int)
        mom_12m = (df.pct_change(periods=252) > 0).astype(int)
        simple_mom = (mom_3m + mom_6m + mom_12m) / 3
        # In legacy, they explicitly shifted momentum by 1 day before weighting.
        # We preserve this behavioral quirk.
        simple_mom = simple_mom.shift(1).fillna(0)
        
        # 2. Risk-adjusted momentum (3/6/12 month lookback, annualized volatility)
        def risk_adj_mom(prices, lookback):
            ret = prices.pct_change(periods=lookback)
            vol = prices.pct_change().rolling(lookback).std() * np.sqrt(252)
            return ret / (vol + 1e-8)
            
        ram_3m = risk_adj_mom(df, 63)
        ram_6m = risk_adj_mom(df, 126)
        ram_12m = risk_adj_mom(df, 252)
        ram_avg = (ram_3m + ram_6m + ram_12m) / 3
        # Legacy also shifted this by 1 day.
        ram_avg = ram_avg.shift(1).fillna(0)
        
        # 3. Hybrid momentum score: blend simple and risk-adjusted
        ram_abs_max = ram_avg.abs().max(axis=1)
        ram_norm = ram_avg.div(ram_abs_max.replace(0, 1), axis=0)
        hybrid_score = 0.5 * simple_mom + 0.5 * ram_norm
        
        # 4. 80/20 allocation: 80% to best, 20% to next best (if positive)
        weights = pd.DataFrame(0.0, index=returns.index, columns=returns.columns)
        for t in returns.index:
            row = hybrid_score.loc[t]
            if (row <= 0).all():
                continue
            max_score = row.max()
            best_assets = row[row == max_score].index
            if len(best_assets) == 1:
                weights.loc[t, best_assets[0]] = 0.8
                others = row[(row > 0) & (row.index != best_assets[0])].sort_values(ascending=False).index
                if len(others) > 0:
                    weights.loc[t, others[0]] = 0.2
            else:
                weights.loc[t, best_assets] = 1.0 / len(best_assets)
                
        # 5. Rebalance at specified frequency (weekly)
        weights = weights.resample('W').first().reindex(returns.index, method='ffill')
        
        # 6. Portfolio volatility targeting
        # Calculate raw returns causally to avoid lookahead bias present in legacy.
        # Target pos at T uses data up to T. So raw return at T is from holding weights(T-1) during T.
        port_raw_ret = (returns * weights.shift(1).fillna(0.0)).sum(axis=1)
        rolling_vol = port_raw_ret.rolling(63).std() * np.sqrt(252)
        
        scale = self.target_vol / (rolling_vol + 1e-8)
        scale = scale.clip(upper=2.0).fillna(1.0)
        
        # In legacy, they applied scale(T) directly to return(T) (lookahead bias).
        # We apply scale(T) to target position(T) to be held for return(T+1).
        port_ret_scaled = port_raw_ret * scale.shift(1).fillna(1.0)
        
        # 7. Dynamic drawdown stop 
        cum = (1 + port_ret_scaled).cumprod()
        hwm = cum.cummax()
        drawdown = 1 - (cum / hwm.replace(0, 1))
        in_market = (drawdown <= self.dd_stop).astype(float)
        in_market = in_market.fillna(1.0)
        
        port_ret_market = port_ret_scaled * in_market.shift(1).fillna(1.0)
        
        # 8. Enhanced drawdown control
        cum2 = (1 + port_ret_market).cumprod()
        hwm2 = cum2.cummax()
        drawdown2 = 1 - (cum2 / hwm2.replace(0, 1))
        dd_scale = np.where(drawdown2 > self.max_drawdown, 1 - (drawdown2 - self.max_drawdown) * 40, 1.0)
        dd_scale = np.clip(dd_scale, 0.0, 1.0)
        dd_scale = pd.Series(dd_scale, index=drawdown2.index)
        
        # Target pos at T = weight(T) * scale(T) * in_market(T) * dd_scale(T)
        target_positions = weights.multiply(scale, axis=0) \
                                  .multiply(in_market, axis=0) \
                                  .multiply(dd_scale, axis=0)
                                  
        return target_positions
