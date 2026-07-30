"""
EXP-002: Momentum Signal Isolation — Run Script

Research Question:
    Does the hybrid momentum scoring mechanism produce a statistically significant
    asset selection signal when evaluated in isolation from volatility scaling and
    drawdown stops?

Hypothesis:
    The hybrid momentum scoring mechanism produces positive excess returns over an
    equal-weight benchmark after transaction costs, indicating that the signal
    contains genuine predictive information for relative asset ranking independent
    of downstream execution mechanics.

Bonferroni correction: alpha = 0.05, n_comparisons = 3 → alpha_corrected = 0.0167
"""

import sys
import json
from pathlib import Path
from scipy import stats
import numpy as np
import pandas as pd
import yaml

root_dir = Path(__file__).resolve().parents[4]
sys.path.append(str(root_dir))

from src.qprp.backtesting.engine import BacktestEngine
from src.qprp.experiments.framework import ExperimentContext
from src.qprp.strategies.naked_momentum import (
    SimpleMomentumStrategy,
    RiskAdjMomentumStrategy,
    HybridMomentumStrategy,
)
from src.qprp.analytics import metrics as m


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def compute_metrics(net_returns: pd.Series) -> dict:
    return {
        "Total Return": m.total_return(net_returns),
        "CAGR": m.cagr(net_returns),
        "Ann Volatility": m.annualized_volatility(net_returns),
        "Sharpe Ratio": m.sharpe_ratio(net_returns),
        "Sortino Ratio": m.sortino_ratio(net_returns),
        "Max Drawdown": m.maximum_drawdown(net_returns),
        "Calmar Ratio": m.calmar_ratio(net_returns),
    }


def weekly_excess(strategy_ret: pd.Series, bench_ret: pd.Series) -> pd.Series:
    """Weekly excess return of strategy vs benchmark, aligned on index."""
    s_weekly = (1 + strategy_ret).resample('W').prod() - 1
    b_weekly = (1 + bench_ret).resample('W').prod() - 1
    idx = s_weekly.index.intersection(b_weekly.index)
    return s_weekly.loc[idx] - b_weekly.loc[idx]


def ttest_excess(excess_weekly: pd.Series) -> dict:
    """One-sample t-test: H0 mean excess return == 0."""
    t_stat, p_val = stats.ttest_1samp(excess_weekly.dropna(), 0.0)
    n = len(excess_weekly.dropna())
    return {"t_stat": round(t_stat, 4), "p_value": round(p_val, 4), "n_weeks": n}


def hit_rate(strategy_ret: pd.Series, bench_ret: pd.Series) -> float:
    """Fraction of weeks the strategy outperforms the benchmark."""
    excess = weekly_excess(strategy_ret, bench_ret)
    return round(float((excess > 0).mean()), 4)


# ---------------------------------------------------------------------------
# Equal-weight benchmark
# ---------------------------------------------------------------------------

def build_benchmark(df: pd.DataFrame) -> pd.Series:
    """
    Naive equal-weight buy-and-hold benchmark (1/3 each asset, no rebalancing).
    The benchmark never rebalances so it incurs zero transaction costs by design.
    This asymmetry is intentional: we test whether active momentum rotation
    generates sufficient alpha to overcome its own trading costs.
    """
    assets = ['GOLD', 'NIFTY', 'SPX']
    ret = df[assets].pct_change().fillna(0.0)
    return ret.mean(axis=1)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_experiment():
    exp_dir = Path(__file__).parent
    with open(exp_dir / "config.yaml") as f:
        config = yaml.safe_load(f)

    ctx = ExperimentContext(config["experiment"]["id"], base_dir=root_dir / "results")
    ctx.save_config(config)

    # Load data
    data_path = root_dir / "legacy" / "historical_data_2009_2024.csv"
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    start = pd.to_datetime(config["data"]["start_date"])
    end = pd.to_datetime(config["data"]["end_date"])
    df = df.loc[(df.index >= start) & (df.index <= end)]

    tc = config["backtest"]["transaction_cost"]
    alpha = config["statistics"]["alpha"]
    bonf_alpha = config["statistics"]["bonferroni_alpha"]

    # Equal-weight benchmark
    bench_returns = build_benchmark(df)

    # Strategies
    variants = {
        "A_Simple":   SimpleMomentumStrategy(),
        "B_RiskAdj":  RiskAdjMomentumStrategy(),
        "C_Hybrid":   HybridMomentumStrategy(),
    }

    results = {}
    for name, strategy in variants.items():
        print(f"\nRunning variant {name}...")
        engine = BacktestEngine(
            initial_capital=config["backtest"]["initial_capital"],
            transaction_cost=tc,
            slippage=config["backtest"]["slippage"],
        )
        res = engine.run(strategy, df)
        net_ret = res.daily_returns

        met = compute_metrics(net_ret)
        excess = weekly_excess(net_ret, bench_returns)
        ttest = ttest_excess(excess)
        hr = hit_rate(net_ret, bench_returns)

        results[name] = {
            "metrics": met,
            "t_test_raw": ttest,
            "hit_rate": hr,
            "returns": net_ret,
        }

    # Benchmark metrics
    bench_metrics = compute_metrics(bench_returns)

    # ---------------------------------------------------------------------------
    # Report
    # ---------------------------------------------------------------------------

    print("\n" + "=" * 72)
    print("EXP-002: MOMENTUM SIGNAL ISOLATION — RESULTS")
    print("=" * 72)

    print("\n--- Metrics Table ---")
    header = f"{'Metric':<22} {'Benchmark':>12} {'A:Simple':>12} {'B:RiskAdj':>12} {'C:Hybrid':>12}"
    print(header)
    print("-" * len(header))
    for key in bench_metrics:
        row = f"{key:<22} {bench_metrics[key]:>12.4f}"
        for name in ["A_Simple", "B_RiskAdj", "C_Hybrid"]:
            row += f" {results[name]['metrics'][key]:>12.4f}"
        print(row)

    print("\n--- Statistical Tests (weekly excess returns vs equal-weight) ---")
    print(f"{'Variant':<12} {'t-stat':>10} {'p-value':>10} {'p<0.05':>8} {'p<0.0167 (Bonf)':>18} {'N weeks':>8} {'Hit Rate':>10}")
    print("-" * 80)
    for name in ["A_Simple", "B_RiskAdj", "C_Hybrid"]:
        t = results[name]["t_test_raw"]
        hr = results[name]["hit_rate"]
        sig_raw  = "YES" if t["p_value"] < alpha else "NO"
        sig_bonf = "YES" if t["p_value"] < bonf_alpha else "NO"
        print(f"{name:<12} {t['t_stat']:>10.4f} {t['p_value']:>10.4f} {sig_raw:>8} {sig_bonf:>18} {t['n_weeks']:>8} {hr:>10.4f}")

    # ---------------------------------------------------------------------------
    # Conclusion
    # ---------------------------------------------------------------------------

    any_sig_bonf = any(
        results[n]["t_test_raw"]["p_value"] < bonf_alpha
        for n in ["A_Simple", "B_RiskAdj", "C_Hybrid"]
    )
    any_sig_raw = any(
        results[n]["t_test_raw"]["p_value"] < alpha
        for n in ["A_Simple", "B_RiskAdj", "C_Hybrid"]
    )

    print("\n--- Conclusion ---")
    if any_sig_bonf:
        conclusion = (
            "HYPOTHESIS SUPPORTED. At least one momentum variant produces "
            "statistically significant positive excess returns over the equal-weight "
            f"benchmark at the Bonferroni-corrected threshold (alpha={bonf_alpha}). "
            "The momentum signal contains genuine predictive information for relative "
            "asset ranking, independent of downstream execution mechanics."
        )
    elif any_sig_raw:
        conclusion = (
            "PARTIALLY SUPPORTED. At least one variant is significant at raw alpha "
            f"({alpha}) but not at the Bonferroni-corrected threshold ({bonf_alpha}). "
            "Evidence is weak; results may reflect a Type I error."
        )
    else:
        conclusion = (
            "HYPOTHESIS NOT SUPPORTED. No variant produces statistically significant "
            f"excess returns at either threshold (raw alpha={alpha}, Bonf={bonf_alpha}). "
            "The momentum signal, in isolation, lacks demonstrable predictive power "
            "for relative asset selection in this universe and time period."
        )
    print(conclusion)

    # Persist
    summary = {
        "benchmark": bench_metrics,
        "variants": {
            name: {
                "metrics": results[name]["metrics"],
                "t_test": results[name]["t_test_raw"],
                "hit_rate": results[name]["hit_rate"],
            }
            for name in ["A_Simple", "B_RiskAdj", "C_Hybrid"]
        },
        "statistical_parameters": {
            "alpha": alpha,
            "bonferroni_alpha": bonf_alpha,
            "n_comparisons": config["statistics"]["bonferroni_n"],
        },
        "conclusion": conclusion,
    }
    ctx.save_metrics(summary)

    results_dir = root_dir / "results" / "experiments" / "EXP-002"
    for name in ["A_Simple", "B_RiskAdj", "C_Hybrid"]:
        results[name]["returns"].to_csv(results_dir / f"returns_{name}.csv", header=True)
    bench_returns.to_csv(results_dir / "returns_Benchmark.csv", header=True)

    print(f"\nOutputs saved to {results_dir}")


if __name__ == "__main__":
    run_experiment()
