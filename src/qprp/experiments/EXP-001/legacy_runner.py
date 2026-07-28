import sys
import pandas as pd
from pathlib import Path

# Add the root directory to path to import legacy code
root_dir = Path(__file__).resolve().parents[4]
sys.path.append(str(root_dir))

from legacy.portfolio_high_calmar import portfolio_allocation, evaluate_performance

def run_legacy_baseline():
    """Runs the legacy portfolio_high_calmar.py to generate baseline metrics."""
    data_path = root_dir / "legacy" / "historical_data_2009_2024.csv"
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    df = df.loc[(df.index >= pd.to_datetime("2009-01-01")) & (df.index <= pd.to_datetime("2024-12-31"))]
    
    # Same params as legacy main()
    port_ret, weights = portfolio_allocation(
        df, 
        max_drawdown=0.025, 
        rebalance_freq='W', 
        scaling_mode='dynamic', 
        leverage=1.0, 
        transaction_cost=0.00025, 
        target_vol=0.12, 
        dd_stop=0.035
    )
    
    metrics = evaluate_performance(port_ret)
    
    # Calculate Total Return 
    cum = (1 + port_ret).cumprod()
    total_ret = cum.iloc[-1] - 1.0
    metrics['Total Return'] = total_ret
    
    print("=== LEGACY STRATEGY BASELINE ===")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")
        
    return metrics, port_ret, weights

if __name__ == "__main__":
    run_legacy_baseline()
