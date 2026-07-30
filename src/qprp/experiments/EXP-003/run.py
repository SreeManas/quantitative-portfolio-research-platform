"""
EXP-003: Portfolio Construction Isolation — Run Script

Research Question:
    Does the portfolio construction methodology produce statistically distinguishable
    performance outcomes when the underlying signal, asset universe, rebalance
    schedule, and transaction cost regime are held constant?

Hypothesis:
    Under the tested conditions, varying the portfolio construction methodology
    either produces or does not produce statistically distinguishable mean weekly
    returns. The experiment measures whether construction methodology is a material
    determinant of strategy performance independent of signal quality.

Statistical Design:
    Primary:     3 pairwise paired t-tests, Bonferroni alpha = 0.0167
    Supplementary: per-method t-test vs benchmark, labelled as EXP-002 continuity
"""

import sys
import json
from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import yaml
from scipy import stats

root_dir = Path(__file__).resolve().parents[4]
sys.path.append(str(root_dir))

from src.qprp.backtesting.engine import BacktestEngine
from src.qprp.experiments.framework import ExperimentContext
from src.qprp.strategies.construction_strategies import (
    EWPStrategy,
    Top2_8020Strategy,
    TopOneStrategy,
)
from src.qprp.analytics import metrics as m


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_data(data_path: Path, start: str, end: str) -> pd.DataFrame:
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    return df.loc[(df.index >= pd.to_datetime(start)) & (df.index <= pd.to_datetime(end))]


def build_benchmark(df: pd.DataFrame) -> pd.Series:
    """
    Equal-weight buy-and-hold benchmark (1/3 each, no rebalancing, zero costs).
    Identical to EXP-002 benchmark. The benchmark incurs zero transaction costs
    by design: the experiment measures active rotation against a passive baseline.
    """
    assets = ["GOLD", "NIFTY", "SPX"]
    return df[assets].pct_change().fillna(0.0).mean(axis=1)


def compute_metrics(net_returns: pd.Series) -> dict:
    return {
        "Total Return":      m.total_return(net_returns),
        "CAGR":              m.cagr(net_returns),
        "Ann Volatility":    m.annualized_volatility(net_returns),
        "Sharpe Ratio":      m.sharpe_ratio(net_returns),
        "Sortino Ratio":     m.sortino_ratio(net_returns),
        "Max Drawdown":      m.maximum_drawdown(net_returns),
        "Calmar Ratio":      m.calmar_ratio(net_returns),
    }


def to_weekly(ret: pd.Series) -> pd.Series:
    return (1 + ret).resample("W").prod() - 1


def paired_ttest(a: pd.Series, b: pd.Series) -> dict:
    """Paired t-test between two aligned weekly return series."""
    idx = a.index.intersection(b.index)
    diff = a.loc[idx] - b.loc[idx]
    diff = diff.dropna()
    t_stat, p_val = stats.ttest_1samp(diff, 0.0)
    n = len(diff)
    se = diff.std(ddof=1) / np.sqrt(n)
    ci_low = diff.mean() - 1.96 * se
    ci_high = diff.mean() + 1.96 * se
    return {
        "t_stat":        round(t_stat, 4),
        "p_value_raw":   round(p_val, 4),
        "mean_diff":     round(diff.mean(), 6),
        "ci_95_low":     round(ci_low, 6),
        "ci_95_high":    round(ci_high, 6),
        "n_weeks":       n,
    }


def bench_ttest(strategy_ret: pd.Series, bench_ret: pd.Series) -> dict:
    """One-sample t-test of weekly excess returns vs benchmark (EXP-002 continuity)."""
    s_w = to_weekly(strategy_ret)
    b_w = to_weekly(bench_ret)
    idx = s_w.index.intersection(b_w.index)
    excess = (s_w.loc[idx] - b_w.loc[idx]).dropna()
    t_stat, p_val = stats.ttest_1samp(excess, 0.0)
    n = len(excess)
    se = excess.std(ddof=1) / np.sqrt(n)
    ci_low = excess.mean() - 1.96 * se
    ci_high = excess.mean() + 1.96 * se
    return {
        "t_stat":      round(t_stat, 4),
        "p_value_raw": round(p_val, 4),
        "mean_excess": round(excess.mean(), 6),
        "ci_95_low":   round(ci_low, 6),
        "ci_95_high":  round(ci_high, 6),
        "n_weeks":     n,
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

COLORS = {
    "Benchmark": "#6b7280",
    "EWP":       "#3b82f6",
    "80_20":     "#f59e0b",
    "Top1":      "#10b981",
}
LABELS = {
    "Benchmark": "Benchmark (EW Buy-Hold)",
    "EWP":       "Method 1: EWP",
    "80_20":     "Method 2: 80/20 Top-Two",
    "Top1":      "Method 3: Top-One",
}


def plot_equity_curves(all_returns: dict, out_path: Path) -> None:
    """Figure 1: Cumulative equity curves for all methods and benchmark."""
    fig, ax = plt.subplots(figsize=(12, 6))
    for key, ret in all_returns.items():
        curve = (1 + ret).cumprod()
        ax.plot(curve.index, curve.values,
                label=LABELS[key], color=COLORS[key],
                linewidth=2.0 if key == "Benchmark" else 1.5,
                linestyle="--" if key == "Benchmark" else "-")
    ax.set_title("Figure 1 — Cumulative Equity Curves (EXP-003)", fontsize=14, pad=12)
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Value (Starting at 1.0)")
    ax.legend(loc="upper left", fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fx"))
    ax.grid(True, alpha=0.3, linestyle="--")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out_path.name}")


def plot_metrics_bar(metrics_dict: dict, out_path: Path) -> None:
    """Figure 2: Grouped bar chart of CAGR and Sharpe Ratio."""
    keys_order = ["Benchmark", "EWP", "80_20", "Top1"]
    metric_keys = ["CAGR", "Sharpe Ratio"]
    x = np.arange(len(metric_keys))
    width = 0.18
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, key in enumerate(keys_order):
        vals = [metrics_dict[key][mk] for mk in metric_keys]
        offset = (i - 1.5) * width
        bars = ax.bar(x + offset, vals, width, label=LABELS[key],
                      color=COLORS[key], alpha=0.85)
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.003,
                    f"{h:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(["CAGR (annualised)", "Sharpe Ratio"])
    ax.set_title("Figure 2 — CAGR and Sharpe Ratio by Construction Method (EXP-003)",
                 fontsize=13, pad=12)
    ax.set_ylabel("Value")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, axis="y", alpha=0.3, linestyle="--")
    ax.axhline(0, color="black", linewidth=0.8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out_path.name}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_experiment():
    exp_dir = Path(__file__).parent
    with open(exp_dir / "config.yaml") as f:
        config = yaml.safe_load(f)

    ctx = ExperimentContext(config["experiment"]["id"], base_dir=root_dir / "results")
    ctx.save_config(config)
    out_dir = ctx.exp_dir

    bonf_alpha     = config["statistics"]["bonferroni_alpha"]
    bonf_alpha_b   = config["statistics"]["bonferroni_alpha_bench"]

    # Load data
    df = load_data(
        root_dir / "legacy" / "historical_data_2009_2024.csv",
        config["data"]["start_date"],
        config["data"]["end_date"],
    )

    tc = config["backtest"]["transaction_cost"]
    bench_returns = build_benchmark(df)

    # Run all three construction methods
    strategies = {
        "EWP":   EWPStrategy(),
        "80_20": Top2_8020Strategy(),
        "Top1":  TopOneStrategy(),
    }

    all_returns    = {"Benchmark": bench_returns}
    all_metrics    = {"Benchmark": compute_metrics(bench_returns)}
    weekly_returns = {"Benchmark": to_weekly(bench_returns)}

    for name, strategy in strategies.items():
        print(f"  Running method {name}...")
        engine = BacktestEngine(
            initial_capital=config["backtest"]["initial_capital"],
            transaction_cost=tc,
            slippage=config["backtest"]["slippage"],
        )
        res = engine.run(strategy, df)
        net_ret = res.daily_returns
        all_returns[name]    = net_ret
        all_metrics[name]    = compute_metrics(net_ret)
        weekly_returns[name] = to_weekly(net_ret)

    # ---------------------------------------------------------------------------
    # Primary Analysis: pairwise paired t-tests
    # ---------------------------------------------------------------------------
    method_names = ["EWP", "80_20", "Top1"]
    pairs = list(combinations(method_names, 2))

    pairwise_results = {}
    for a, b in pairs:
        key = f"{a}_vs_{b}"
        pairwise_results[key] = paired_ttest(weekly_returns[a], weekly_returns[b])
        pairwise_results[key]["sig_bonf"] = bool(pairwise_results[key]["p_value_raw"] < bonf_alpha)

    # ---------------------------------------------------------------------------
    # Supplementary: benchmark comparison (EXP-002 continuity)
    # ---------------------------------------------------------------------------
    bench_results = {}
    for name in method_names:
        bench_results[name] = bench_ttest(all_returns[name], bench_returns)
        bench_results[name]["sig_bonf"] = bool(bench_results[name]["p_value_raw"] < bonf_alpha_b)

    # ---------------------------------------------------------------------------
    # Print results
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 76)
    print("EXP-003: PORTFOLIO CONSTRUCTION ISOLATION — RESULTS")
    print("=" * 76)

    print("\n--- Metrics Table ---")
    row_keys = ["Total Return", "CAGR", "Ann Volatility",
                "Sharpe Ratio", "Sortino Ratio", "Max Drawdown", "Calmar Ratio"]
    header = f"{'Metric':<22} {'Benchmark':>12} {'EWP':>12} {'80/20':>12} {'Top-One':>12}"
    print(header)
    print("-" * len(header))
    for rk in row_keys:
        row = f"{rk:<22} {all_metrics['Benchmark'][rk]:>12.4f}"
        for nm in method_names:
            row += f" {all_metrics[nm][rk]:>12.4f}"
        print(row)

    print("\n--- Primary Analysis: Pairwise Paired t-Tests ---")
    print(f"Bonferroni correction: alpha/3 = {bonf_alpha}")
    hdr = (f"{'Comparison':<18} {'t-stat':>8} {'p-raw':>8} "
           f"{'Bonf sig':>10} {'Mean Diff':>12} {'95% CI Low':>12} {'95% CI High':>12}")
    print(hdr)
    print("-" * len(hdr))
    pair_labels = {"EWP_vs_80_20": "EWP vs 80/20",
                   "EWP_vs_Top1":  "EWP vs Top-One",
                   "80_20_vs_Top1": "80/20 vs Top-One"}
    for key, label in pair_labels.items():
        r = pairwise_results[key]
        sig = "YES" if r["sig_bonf"] else "NO"
        print(f"{label:<18} {r['t_stat']:>8.4f} {r['p_value_raw']:>8.4f} "
              f"{sig:>10} {r['mean_diff']:>12.6f} {r['ci_95_low']:>12.6f} {r['ci_95_high']:>12.6f}")

    print("\n--- Supplementary: Benchmark Comparison (EXP-002 Continuity) ---")
    print(f"Bonferroni correction: alpha/3 = {bonf_alpha_b}")
    print(f"NOTE: These are supplementary context. They are NOT the primary finding of EXP-003.")
    hdr2 = f"{'Method':<10} {'t-stat':>8} {'p-raw':>8} {'Bonf sig':>10} {'Mean Excess':>12}"
    print(hdr2)
    print("-" * len(hdr2))
    for name in method_names:
        r = bench_results[name]
        sig = "YES" if r["sig_bonf"] else "NO"
        print(f"{name:<10} {r['t_stat']:>8.4f} {r['p_value_raw']:>8.4f} "
              f"{sig:>10} {r['mean_excess']:>12.6f}")



    # ---------------------------------------------------------------------------
    # Figures
    # ---------------------------------------------------------------------------
    print("\n--- Generating Figures ---")
    plot_equity_curves(all_returns, out_dir / "figure1_equity_curves.png")
    plot_metrics_bar(all_metrics, out_dir / "figure2_metrics_bar.png")

    # ---------------------------------------------------------------------------
    # Save outputs
    # ---------------------------------------------------------------------------
    summary = {
        "metrics": {k: v for k, v in all_metrics.items()},
        "pairwise_tests": pairwise_results,
        "benchmark_tests_supplementary": bench_results,
        "statistical_parameters": {
            "bonferroni_alpha": bonf_alpha,
            "bonferroni_alpha_bench": bonf_alpha_b,
            "n_comparisons": 3,
        },
    }
    ctx.save_metrics(summary)
    for name, ret in all_returns.items():
        ret.to_csv(out_dir / f"returns_{name}.csv", header=True)

    print(f"\nAll outputs saved to {out_dir}")
    return summary, all_returns, all_metrics, pairwise_results, bench_results


if __name__ == "__main__":
    run_experiment()
