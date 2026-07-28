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
    
    # 1. Capture Legacy Intermediate State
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
    
    # 2. Capture New Framework Intermediate State
    from src.qprp.strategies.legacy_strategy import LegacyPortfolioStrategy
    strat = LegacyPortfolioStrategy()
    # Mocking generating signals
    assets = ['GOLD', 'NIFTY', 'SPX']
    df_new = df[assets].copy()
    returns_new = df_new.pct_change().fillna(0.0)
    
    mom_3m_new = (df_new.pct_change(periods=63) > 0).astype(int)
    mom_6m_new = (df_new.pct_change(periods=126) > 0).astype(int)
    mom_12m_new = (df_new.pct_change(periods=252) > 0).astype(int)
    simple_mom_new = (mom_3m_new + mom_6m_new + mom_12m_new) / 3
    new_simple_mom = simple_mom_new.shift(1).fillna(0)
    
    ram_3m_new = risk_adj_mom(df_new, 63)
    ram_6m_new = risk_adj_mom(df_new, 126)
    ram_12m_new = risk_adj_mom(df_new, 252)
    ram_avg_new = (ram_3m_new + ram_6m_new + ram_12m_new) / 3
    new_ram_avg = ram_avg_new.shift(1).fillna(0)
    
    ram_abs_max = new_ram_avg.abs().max(axis=1)
    ram_norm = new_ram_avg.div(ram_abs_max.replace(0, 1), axis=0)
    new_hybrid_score = 0.5 * new_simple_mom + 0.5 * ram_norm
    
    new_weights = pd.DataFrame(0.0, index=returns_new.index, columns=returns_new.columns)
    for t in returns_new.index:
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
            
    new_weights_weekly = new_weights.resample('W').first().reindex(returns_new.index, method='ffill')
    new_port_raw_ret = (returns_new * new_weights_weekly.shift(1).fillna(0.0)).sum(axis=1)
    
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
            print(f"[{name}] MISMATCH! Max Diff: {max_diff:.6f}, Mean Diff: {mean_diff:.6f}. First divergence at {first_diff_idx}")
            print(f"     Legacy: \n{s1.loc[first_diff_idx]}")
            print(f"     New: \n{s2.loc[first_diff_idx]}")
        else:
            print(f"[{name}] IDENTICAL.")
            
    print("--- PARITY AUDIT ---")
    compare("Simple Mom", leg_simple_mom, new_simple_mom)
    compare("RAM Avg", leg_ram_avg, new_ram_avg)
    compare("Hybrid Score", leg_hybrid_score, new_hybrid_score)
    compare("Base Weights", leg_weights, new_weights)
    compare("Weekly Weights", leg_weights_weekly, new_weights_weekly)
    compare("Raw Port Return", leg_port_raw_ret, new_port_raw_ret)
    
if __name__ == "__main__":
    run_audit()
