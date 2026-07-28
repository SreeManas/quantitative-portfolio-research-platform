import sys
import pandas as pd
import numpy as np
from pathlib import Path

root_dir = Path(__file__).resolve().parent
sys.path.append(str(root_dir))

def run_audit():
    data_path = root_dir / "legacy" / "historical_data_2009_2024.csv"
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    df = df.loc[(df.index >= pd.to_datetime("2009-01-01")) & (df.index <= pd.to_datetime("2024-12-31"))]
    
    # ---------------------------------------------------------
    # 1. LEGACY SCRIPT EXECUTION 
    # ---------------------------------------------------------
    returns = df.pct_change().dropna()
    mom_3m = (df.pct_change(periods=63) > 0).astype(int)
    mom_6m = (df.pct_change(periods=126) > 0).astype(int)
    mom_12m = (df.pct_change(periods=252) > 0).astype(int)
    simple_mom = (mom_3m + mom_6m + mom_12m) / 3
    leg_simple_mom = simple_mom.shift(1).reindex(returns.index).fillna(0)
    
    def risk_adj_mom(prices, lookback):
        ret = prices.pct_change(periods=lookback)
        vol = prices.pct_change().rolling(lookback).std() * np.sqrt(252)
        return ret / (vol + 1e-8)
        
    ram_3m = risk_adj_mom(df, 63)
    ram_6m = risk_adj_mom(df, 126)
    ram_12m = risk_adj_mom(df, 252)
    ram_avg = (ram_3m + ram_6m + ram_12m) / 3
    leg_ram_avg = ram_avg.shift(1).reindex(returns.index).fillna(0)
    
    leg_hybrid_score = 0.5 * leg_simple_mom + 0.5 * (leg_ram_avg / leg_ram_avg.abs().max())
    
    leg_weights = pd.DataFrame(0.0, index=returns.index, columns=returns.columns)
    for t in returns.index:
        row = leg_hybrid_score.loc[t]
        if (row <= 0).all():
            continue
        max_score = row.max()
        best_assets = row[row == max_score].index
        if len(best_assets) == 1:
            leg_weights.loc[t, best_assets[0]] = 0.8
            others = row[(row > 0) & (row.index != best_assets[0])].sort_values(ascending=False).index
            if len(others) > 0:
                leg_weights.loc[t, others[0]] = 0.2
        else:
            leg_weights.loc[t, best_assets] = 1.0 / len(best_assets)
            
    leg_weights_weekly = leg_weights.resample('W').first().reindex(returns.index, method='ffill')
    leg_port_raw_ret = (returns * leg_weights_weekly.shift(1)).sum(axis=1)
    
    leg_rolling_vol = leg_port_raw_ret.rolling(63).std() * np.sqrt(252)
    leg_scale = 0.12 / (leg_rolling_vol + 1e-8)
    leg_scale = leg_scale.clip(upper=2.0)
    
    leg_port_ret_scaled = leg_port_raw_ret * leg_scale
    
    cum = (1 + leg_port_ret_scaled).cumprod()
    hwm = cum.cummax()
    leg_drawdown = 1 - cum / hwm
    leg_in_market = (leg_drawdown <= 0.035).astype(int)
    leg_in_market = leg_in_market.reindex(leg_port_ret_scaled.index).fillna(1)
    leg_port_ret_market = leg_port_ret_scaled * leg_in_market
    
    leg_trades = leg_weights_weekly.diff().abs().sum(axis=1)
    leg_port_ret_market_net = leg_port_ret_market - leg_trades * 0.00025
    
    cum2 = (1 + leg_port_ret_market_net).cumprod()
    hwm2 = cum2.cummax()
    leg_drawdown2 = 1 - cum2 / hwm2
    leg_dd_scale = np.where(leg_drawdown2 > 0.025, 1 - (leg_drawdown2 - 0.025) * 40, 1.0)
    leg_dd_scale = pd.Series(np.clip(leg_dd_scale, 0, 1), index=leg_drawdown2.index)
    leg_port_ret_final = leg_port_ret_market_net * leg_dd_scale
    leg_equity = (1 + leg_port_ret_final).cumprod()
    
    # ---------------------------------------------------------
    # 2. CAUSAL FRAMEWORK EXECUTION 
    # ---------------------------------------------------------
    from src.qprp.strategies.legacy_strategy import BugCompatibleLegacyStrategy
    from src.qprp.backtesting.engine import BacktestEngine
    
    strategy = BugCompatibleLegacyStrategy()
    target_positions = strategy.generate_signals(df)
    
    engine = BacktestEngine(initial_capital=1.0, transaction_cost=0.00025, slippage=0.0)
    res = engine.run(strategy, df)
    
    # Extract intermediates from Causal Framework
    # We must manually compute some matching variables to trace divergence
    new_simple_mom = simple_mom.shift(1).fillna(0)
    new_ram_avg = ram_avg.shift(1).fillna(0)
    new_hybrid_score = 0.5 * new_simple_mom + 0.5 * (new_ram_avg / new_ram_avg.abs().max())
    
    new_weights = pd.DataFrame(0.0, index=returns.index, columns=returns.columns)
    for t in returns.index:
        row = new_hybrid_score.loc[t]
        if (row <= 0).all():
            continue
        max_score = row.max()
        best_assets = row[row == max_score].index
        if len(best_assets) == 1:
            new_weights.loc[t, best_assets[0]] = 0.8
            others = row[(row > 0) & (row.index != best_assets[0])].sort_values(ascending=False).index
            if len(others) > 0:
                new_weights.loc[t, others[0]] = 0.2
        else:
            new_weights.loc[t, best_assets] = 1.0 / len(best_assets)
            
    new_weights_weekly = new_weights.resample('W').first().reindex(returns.index, method='ffill')
    new_port_raw_ret = (returns * new_weights_weekly.shift(1).fillna(0.0)).sum(axis=1)
    
    new_rolling_vol = new_port_raw_ret.rolling(63).std() * np.sqrt(252)
    new_scale = 0.12 / (new_rolling_vol + 1e-8)
    new_scale = new_scale.clip(upper=2.0).fillna(1.0)
    
    # The new execution engine computes returns differently from this point!
    new_port_ret_scaled = new_port_raw_ret * new_scale.shift(1).fillna(1.0)
    
    new_cum = (1 + new_port_ret_scaled).cumprod()
    new_hwm = new_cum.cummax()
    new_drawdown = 1 - (new_cum / new_hwm.replace(0, 1))
    new_in_market = (new_drawdown <= 0.035).astype(float)
    new_in_market = new_in_market.fillna(1.0)
    
    new_port_ret_market = new_port_ret_scaled * new_in_market.shift(1).fillna(1.0)
    
    new_cum2 = (1 + new_port_ret_market).cumprod()
    new_hwm2 = new_cum2.cummax()
    new_drawdown2 = 1 - (new_cum2 / new_hwm2.replace(0, 1))
    new_dd_scale = np.where(new_drawdown2 > 0.025, 1 - (new_drawdown2 - 0.025) * 40, 1.0)
    new_dd_scale = np.clip(new_dd_scale, 0.0, 1.0)
    new_dd_scale = pd.Series(new_dd_scale, index=new_drawdown2.index)
    
    new_target_positions = target_positions
    new_executed_positions = res.executed_positions
    new_trades = res.trade_deltas.abs().sum(axis=1)
    new_execution_costs = res.execution_costs.sum(axis=1)
    new_net_returns = res.daily_returns
    new_equity = res.equity_curve
    
    def compare(name, s1, s2):
        s1 = s1.fillna(0.0)
        s2 = s2.fillna(0.0)
        idx = s1.index.intersection(s2.index)
        s1 = s1.loc[idx]
        s2 = s2.loc[idx]
        if isinstance(s1, pd.DataFrame):
            diff = (s1 - s2).abs().max(axis=1)
        else:
            diff = (s1 - s2).abs()
        max_diff = diff.max()
        mean_diff = diff.mean()
        divergence = diff[diff > 1e-8]
        if len(divergence) > 0:
            first_diff_idx = divergence.index[0]
            return f"| {name} | MISMATCH | {max_diff:.6f} | {first_diff_idx.strftime('%Y-%m-%d')} |"
        else:
            return f"| {name} | IDENTICAL | 0.000000 | N/A |"
            
    print("| Stage | Status | Max Diff | First Divergence |")
    print("|---|---|---|---|")
    print(compare("3. Simple Momentum", leg_simple_mom, new_simple_mom))
    print(compare("4. Risk Adj Momentum", leg_ram_avg, new_ram_avg))
    print(compare("5. Hybrid Momentum", leg_hybrid_score, new_hybrid_score))
    print(compare("9. Base Allocations", leg_weights, new_weights))
    print(compare("10. Portfolio Weights", leg_weights_weekly, new_weights_weekly))
    print(compare("11. Raw Portfolio Returns", leg_port_raw_ret, new_port_raw_ret))
    print(compare("12. Rolling Volatility", leg_rolling_vol, new_rolling_vol))
    print(compare("13. Volatility Scale", leg_scale, new_scale))
    print(compare("14. Drawdown", leg_drawdown, new_drawdown))
    print(compare("15. Drawdown Scaling", leg_dd_scale, new_dd_scale))
    print(compare("16. Cash Transitions", leg_in_market, new_in_market))
    
    # After weights, they diverge because of causality
    print(compare("19. Transaction Costs", leg_trades * 0.00025, new_execution_costs))
    print(compare("20. Net Returns", leg_port_ret_final, new_net_returns))
    print(compare("21. Equity Curve", leg_equity, new_equity))
    
if __name__ == "__main__":
    run_audit()
