import sys
from pathlib import Path
import pandas as pd
import yaml

root_dir = Path(__file__).resolve().parents[4]
sys.path.append(str(root_dir))

from src.qprp.backtesting.engine import BacktestEngine
from src.qprp.strategies.legacy_strategy import LegacyPortfolioStrategy
from src.qprp.experiments.framework import ExperimentContext
from src.qprp.analytics import metrics

def run_experiment():
    exp_dir = Path(__file__).parent
    
    # Load config
    with open(exp_dir / "config.yaml", "r") as f:
        config = yaml.safe_load(f)
        
    ctx = ExperimentContext(config["experiment"]["id"], base_dir=root_dir / "results")
    ctx.save_config(config)
    
    # Load data
    data_path = root_dir / "legacy" / "historical_data_2009_2024.csv"
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    start_date = pd.to_datetime(config["data"]["start_date"])
    end_date = pd.to_datetime(config["data"]["end_date"])
    df = df.loc[(df.index >= start_date) & (df.index <= end_date)]
    
    # Strategy & Engine
    strategy = LegacyPortfolioStrategy(
        target_vol=config["strategy"]["params"]["target_vol"],
        max_drawdown=config["strategy"]["params"]["max_drawdown"],
        dd_stop=config["strategy"]["params"]["dd_stop"]
    )
    
    engine = BacktestEngine(
        initial_capital=config["backtest"]["initial_capital"],
        transaction_cost=config["backtest"]["transaction_cost"],
        slippage=config["backtest"]["slippage"]
    )
    
    # Execute
    print("Executing strictly causal backtest in framework...")
    res = engine.run(strategy, df)
    
    # Metrics
    net_returns = res.daily_returns
    equity_curve = res.equity_curve
    cagr = metrics.cagr(net_returns)
    vol = metrics.annualized_volatility(net_returns)
    sharpe = metrics.sharpe_ratio(net_returns)
    sortino = metrics.sortino_ratio(net_returns)
    max_dd = metrics.maximum_drawdown(net_returns)
    calmar = metrics.calmar_ratio(net_returns)
    total_ret = metrics.total_return(net_returns)
    
    res = {
        "Total Return": total_ret,
        "CAGR": cagr,
        "Annualized Volatility": vol,
        "Sharpe Ratio": sharpe,
        "Sortino Ratio": sortino,
        "Max Drawdown": max_dd,
        "Calmar Ratio": calmar
    }
    
    print("=== NEW FRAMEWORK STRATEGY ===")
    for k, v in res.items():
        print(f"{k}: {v:.4f}")
        
    ctx.save_metrics(res)
    
    # Save output series for comparison plots
    pd.DataFrame({
        "Net_Returns": net_returns,
        "Equity": equity_curve
    }).to_csv(ctx.exp_dir / "backtest_results.csv")
    
    print(f"Experiment saved to {ctx.exp_dir}")
    
if __name__ == "__main__":
    run_experiment()
