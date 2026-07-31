"""
EXP-004: Transaction Cost Sensitivity — Run Script

Research Question:
    Does the conclusion of EXP-002 — that the hybrid momentum signal underperforms
    the equal-weight benchmark — remain valid across the full range of plausible
    transaction cost assumptions, or is the finding dependent on the specific cost
    parameter chosen?

Hypothesis:
    The hybrid momentum signal's mean weekly excess return is a function of the
    transaction cost rate. The relationship either crosses zero at some level
    (breakeven exists) or remains uniformly negative across all levels including
    zero (no breakeven). Both outcomes are equally valid scientific results.

Statistical Design:
    Primary:     One-sample t-test on weekly excess returns at each cost level
    Regression 1: OLS — CAGR vs. transaction cost rate
    Regression 2: OLS — Mean weekly excess return vs. transaction cost rate

Reproducibility:
    The experiment is run twice automatically. All outputs are compared
    for exact agreement. Any difference is reported as a reproducibility failure.
"""

import sys
import json
import shutil
import hashlib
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
from scipy.stats import linregress

root_dir = Path(__file__).resolve().parents[4]
sys.path.append(str(root_dir))

from src.qprp.backtesting.engine import BacktestEngine
from src.qprp.experiments.framework import ExperimentContext
from src.qprp.strategies.construction_strategies import Top2_8020Strategy
from src.qprp.analytics import metrics as m


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def load_data(data_path: Path, start: str, end: str) -> pd.DataFrame:
    df = pd.read_csv(data_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    return df.loc[
        (df.index >= pd.to_datetime(start)) &
        (df.index <= pd.to_datetime(end))
    ]


def build_benchmark(df: pd.DataFrame) -> pd.Series:
    """
    Equal-weight buy-and-hold benchmark (1/3 each, no rebalancing, zero costs).
    Identical to EXP-002 and EXP-003 benchmark.
    Cost-invariant: computed once and held fixed across all sweep levels.
    """
    assets = ["GOLD", "NIFTY", "SPX"]
    return df[assets].pct_change().fillna(0.0).mean(axis=1)


def compute_metrics(net_returns: pd.Series) -> dict:
    return {
        "Total Return":   m.total_return(net_returns),
        "CAGR":           m.cagr(net_returns),
        "Ann Volatility": m.annualized_volatility(net_returns),
        "Sharpe Ratio":   m.sharpe_ratio(net_returns),
        "Sortino Ratio":  m.sortino_ratio(net_returns),
        "Max Drawdown":   m.maximum_drawdown(net_returns),
        "Calmar Ratio":   m.calmar_ratio(net_returns),
    }


def to_weekly(ret: pd.Series) -> pd.Series:
    return (1 + ret).resample("W").prod() - 1


def weekly_excess(strategy_ret: pd.Series, bench_ret: pd.Series) -> pd.Series:
    s_w = to_weekly(strategy_ret)
    b_w = to_weekly(bench_ret)
    idx = s_w.index.intersection(b_w.index)
    return (s_w.loc[idx] - b_w.loc[idx]).dropna()


# ---------------------------------------------------------------------------
# Statistical helpers
# ---------------------------------------------------------------------------

def excess_ttest(excess: pd.Series) -> dict:
    """One-sample t-test on weekly excess returns (H₀: mean = 0)."""
    t_stat, p_val = stats.ttest_1samp(excess, 0.0)
    n = len(excess)
    se = excess.std(ddof=1) / np.sqrt(n)
    ci_low  = excess.mean() - 1.96 * se
    ci_high = excess.mean() + 1.96 * se
    return {
        "t_stat":      round(float(t_stat), 6),
        "p_value_raw": round(float(p_val), 6),
        "mean_excess": round(float(excess.mean()), 8),
        "ci_95_low":   round(float(ci_low), 8),
        "ci_95_high":  round(float(ci_high), 8),
        "n_weeks":     int(n),
    }


def ols_regression(x: list, y: list, x_label: str, y_label: str) -> dict:
    """OLS regression of y on x. Returns slope, intercept, R², p-value."""
    x_arr = np.array(x, dtype=float)
    y_arr = np.array(y, dtype=float)
    slope, intercept, r_value, p_value, std_err = linregress(x_arr, y_arr)
    return {
        "x_label":   x_label,
        "y_label":   y_label,
        "slope":     round(float(slope), 8),
        "intercept": round(float(intercept), 8),
        "r_squared": round(float(r_value ** 2), 6),
        "p_value":   round(float(p_value), 6),
        "std_err":   round(float(std_err), 8),
    }


# ---------------------------------------------------------------------------
# Breakeven detection
# ---------------------------------------------------------------------------

def find_breakeven(cost_levels_bps: list, mean_excess: list) -> dict:
    """
    Identifies the breakeven transaction cost — the level at which mean weekly
    excess return transitions from positive to negative.
    Uses linear interpolation between adjacent levels that bracket the sign change.
    """
    for i in range(len(mean_excess) - 1):
        a, b = mean_excess[i], mean_excess[i + 1]
        if a >= 0 and b < 0:
            # Linear interpolation: x where y = 0
            xa, xb = cost_levels_bps[i], cost_levels_bps[i + 1]
            be = xa + (xb - xa) * (a / (a - b))
            return {
                "breakeven_exists": True,
                "breakeven_bps_interpolated": round(float(be), 2),
                "lower_bracket_bps": xa,
                "upper_bracket_bps": xb,
            }
    # All positive: breakeven above tested range
    if all(v >= 0 for v in mean_excess):
        return {
            "breakeven_exists": True,
            "breakeven_bps_interpolated": None,
            "note": "Strategy outperforms benchmark at all tested cost levels. "
                    "Breakeven is above the maximum tested level (50 bps).",
        }
    # All negative: no breakeven
    return {
        "breakeven_exists": False,
        "breakeven_bps_interpolated": None,
        "note": "Strategy underperforms benchmark at all tested cost levels "
                "including tc=0. No breakeven exists within the tested range.",
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

BENCH_COLOR  = "#6b7280"
STRAT_COLOR  = "#3b82f6"
REG_COLOR    = "#f59e0b"


def plot_cost_performance(cost_bps: list, cagr_vals: list,
                          bench_cagr: float, reg: dict,
                          breakeven: dict, out_path: Path) -> None:
    """Figure 1: CAGR vs. Transaction Cost with OLS regression line overlaid."""
    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(cost_bps, cagr_vals, "o-", color=STRAT_COLOR,
            linewidth=2, markersize=6, label="HybridMomentum 80/20")
    ax.axhline(bench_cagr, color=BENCH_COLOR, linestyle="--",
               linewidth=1.5, label=f"Benchmark CAGR ({bench_cagr:.4f})")

    # OLS regression line
    x_fit = np.linspace(min(cost_bps), max(cost_bps), 200)
    y_fit = reg["slope"] * x_fit + reg["intercept"]
    ax.plot(x_fit, y_fit, color=REG_COLOR, linestyle=":",
            linewidth=1.5, label=f"OLS fit (R²={reg['r_squared']:.3f})")

    # Breakeven marker
    if breakeven.get("breakeven_exists") and breakeven.get("breakeven_bps_interpolated"):
        be = breakeven["breakeven_bps_interpolated"]
        ax.axvline(be, color="red", linestyle="--", linewidth=1.2, alpha=0.7)
        ax.text(be + 0.5, ax.get_ylim()[0] * 0.98, f"Breakeven\n~{be:.1f} bps",
                color="red", fontsize=8, va="bottom")

    ax.set_title("Figure 1 — CAGR vs. Transaction Cost (EXP-004)", fontsize=13, pad=10)
    ax.set_xlabel("Transaction Cost (bps)")
    ax.set_ylabel("CAGR (annualised)")
    ax.set_xticks(cost_bps)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3, linestyle="--")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out_path.name}")


def plot_sharpe_vs_cost(cost_bps: list, sharpe_vals: list,
                        bench_sharpe: float, out_path: Path) -> None:
    """Figure 2: Sharpe Ratio vs. Transaction Cost."""
    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(cost_bps, sharpe_vals, "s-", color=STRAT_COLOR,
            linewidth=2, markersize=6, label="HybridMomentum 80/20")
    ax.axhline(bench_sharpe, color=BENCH_COLOR, linestyle="--",
               linewidth=1.5, label=f"Benchmark Sharpe ({bench_sharpe:.4f})")

    ax.set_title("Figure 2 — Sharpe Ratio vs. Transaction Cost (EXP-004)", fontsize=13, pad=10)
    ax.set_xlabel("Transaction Cost (bps)")
    ax.set_ylabel("Sharpe Ratio")
    ax.set_xticks(cost_bps)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3, linestyle="--")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out_path.name}")


# ---------------------------------------------------------------------------
# Reproducibility verification
# ---------------------------------------------------------------------------

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_reproducibility(out_dir_1: Path, out_dir_2: Path,
                            files_to_check: list) -> dict:
    """
    Compares outputs from two runs byte-for-byte (via SHA-256).
    Any hash mismatch is reported as a reproducibility failure.
    """
    results = {}
    all_pass = True
    for filename in files_to_check:
        p1 = out_dir_1 / filename
        p2 = out_dir_2 / filename
        if not p1.exists() or not p2.exists():
            results[filename] = {"status": "MISSING", "match": False}
            all_pass = False
            continue
        h1 = file_sha256(p1)
        h2 = file_sha256(p2)
        match = h1 == h2
        results[filename] = {
            "status": "PASS" if match else "FAIL",
            "match": match,
            "sha256_run1": h1,
            "sha256_run2": h2,
        }
        if not match:
            all_pass = False

    return {"all_pass": all_pass, "files": results}


# ---------------------------------------------------------------------------
# Core experiment
# ---------------------------------------------------------------------------

def run_single(config: dict, out_dir: Path, df: pd.DataFrame,
               bench_returns: pd.Series) -> dict:
    """
    Executes the full 9-level cost sweep and saves all raw outputs.
    Returns the complete results dictionary.
    """
    cost_levels_bps = config["sweep"]["transaction_cost_bps"]
    consistency_bps = config["sweep"]["consistency_check_bps"]

    sweep_metrics     = {}
    sweep_ttest       = {}
    all_returns       = {}
    mean_excess_list  = []
    cagr_list         = []
    sharpe_list        = []

    bench_metrics = compute_metrics(bench_returns)

    print("\n  Sweep:")
    for tc_bps in cost_levels_bps:
        tc = tc_bps / 10_000.0
        label = f"tc_{tc_bps}bps"

        strategy = Top2_8020Strategy()
        engine = BacktestEngine(
            initial_capital=config["backtest"]["initial_capital"],
            transaction_cost=tc,
            slippage=config["backtest"]["slippage"],
        )
        res = engine.run(strategy, df)
        net_ret = res.daily_returns

        met = compute_metrics(net_ret)
        exc = weekly_excess(net_ret, bench_returns)
        tt  = excess_ttest(exc)

        sweep_metrics[label] = {"tc_bps": tc_bps, **met}
        sweep_ttest[label]   = {"tc_bps": tc_bps, **tt}
        all_returns[label]   = net_ret

        mean_excess_list.append(tt["mean_excess"])
        cagr_list.append(met["CAGR"])
        sharpe_list.append(met["Sharpe Ratio"])

        flag = " ← consistency check" if tc_bps == consistency_bps else ""
        print(f"    {tc_bps:>3} bps | CAGR={met['CAGR']:.4f} | "
              f"Sharpe={met['Sharpe Ratio']:.4f} | "
              f"MeanExcess={tt['mean_excess']:.6f}{flag}")

    # -------------------------------------------------------------------
    # Regressions
    # -------------------------------------------------------------------
    reg1 = ols_regression(
        x=cost_levels_bps,
        y=cagr_list,
        x_label="Transaction Cost (bps)",
        y_label="CAGR",
    )
    reg2 = ols_regression(
        x=cost_levels_bps,
        y=mean_excess_list,
        x_label="Transaction Cost (bps)",
        y_label="Mean Weekly Excess Return",
    )

    # -------------------------------------------------------------------
    # Breakeven
    # -------------------------------------------------------------------
    breakeven = find_breakeven(cost_levels_bps, mean_excess_list)

    # -------------------------------------------------------------------
    # Print summary
    # -------------------------------------------------------------------
    print(f"\n  Regression 1 (CAGR vs tc): "
          f"slope={reg1['slope']:.6f}, intercept={reg1['intercept']:.6f}, "
          f"R²={reg1['r_squared']:.4f}, p={reg1['p_value']:.4f}")
    print(f"  Regression 2 (MeanExcess vs tc): "
          f"slope={reg2['slope']:.6f}, intercept={reg2['intercept']:.6f}, "
          f"R²={reg2['r_squared']:.4f}, p={reg2['p_value']:.4f}")
    print(f"  Breakeven: {breakeven}")

    # -------------------------------------------------------------------
    # Save raw outputs
    # -------------------------------------------------------------------

    # metrics.json
    metrics_out = {
        "benchmark": bench_metrics,
        "sweep": sweep_metrics,
    }
    with open(out_dir / "metrics.json", "w") as f:
        json.dump(metrics_out, f, indent=4)

    # regression.json
    regression_out = {
        "regression_1_cagr_vs_tc":         reg1,
        "regression_2_mean_excess_vs_tc":  reg2,
        "breakeven":                       breakeven,
    }
    with open(out_dir / "regression.json", "w") as f:
        json.dump(regression_out, f, indent=4)

    # t-test results
    with open(out_dir / "ttest_results.json", "w") as f:
        json.dump(sweep_ttest, f, indent=4)

    # return series CSVs
    bench_returns.to_csv(out_dir / "returns_Benchmark.csv", header=True)
    for label, ret in all_returns.items():
        ret.to_csv(out_dir / f"returns_{label}.csv", header=True)

    # Figures
    print("\n  Generating figures...")
    plot_cost_performance(
        cost_bps=cost_levels_bps,
        cagr_vals=cagr_list,
        bench_cagr=bench_metrics["CAGR"],
        reg=reg1,
        breakeven=breakeven,
        out_path=out_dir / "figure1_cost_performance.png",
    )
    plot_sharpe_vs_cost(
        cost_bps=cost_levels_bps,
        sharpe_vals=sharpe_list,
        bench_sharpe=bench_metrics["Sharpe Ratio"],
        out_path=out_dir / "figure2_sharpe_vs_cost.png",
    )

    print(f"\n  All outputs saved to {out_dir}")
    return {
        "metrics":    metrics_out,
        "regression": regression_out,
        "ttest":      sweep_ttest,
        "breakeven":  breakeven,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_experiment():
    exp_dir = Path(__file__).parent
    with open(exp_dir / "config.yaml") as f:
        config = yaml.safe_load(f)

    results_base = root_dir / "results" / "experiments" / "EXP-004"

    # Load data and benchmark once — both runs use identical inputs
    df = load_data(
        root_dir / "legacy" / "historical_data_2009_2024.csv",
        config["data"]["start_date"],
        config["data"]["end_date"],
    )
    bench_returns = build_benchmark(df)

    # Save config snapshot
    results_base.mkdir(parents=True, exist_ok=True)
    with open(results_base / "config_snapshot.json", "w") as f:
        json.dump(config, f, indent=4)

    # -------------------------------------------------------------------
    # Run 1
    # -------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXP-004: RUN 1")
    print("=" * 72)
    run1_dir = results_base / "run_1"
    run1_dir.mkdir(parents=True, exist_ok=True)
    run_single(config, run1_dir, df, bench_returns)

    # -------------------------------------------------------------------
    # Run 2  (reproducibility verification)
    # -------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXP-004: RUN 2  (reproducibility verification)")
    print("=" * 72)
    run2_dir = results_base / "run_2"
    run2_dir.mkdir(parents=True, exist_ok=True)
    run_single(config, run2_dir, df, bench_returns)

    # -------------------------------------------------------------------
    # Reproducibility check
    # -------------------------------------------------------------------
    cost_levels_bps = config["sweep"]["transaction_cost_bps"]
    files_to_check = (
        ["metrics.json", "regression.json", "ttest_results.json",
         "returns_Benchmark.csv",
         "figure1_cost_performance.png",
         "figure2_sharpe_vs_cost.png"]
        + [f"returns_tc_{bps}bps.csv" for bps in cost_levels_bps]
    )

    print("\n" + "=" * 72)
    print("REPRODUCIBILITY VERIFICATION")
    print("=" * 72)
    repro = verify_reproducibility(run1_dir, run2_dir, files_to_check)

    with open(results_base / "reproducibility.json", "w") as f:
        json.dump(repro, f, indent=4)

    status_str = "PASS" if repro["all_pass"] else "FAIL"
    print(f"\n  Overall: {status_str}")
    for fname, info in repro["files"].items():
        marker = "✓" if info["match"] else "✗"
        print(f"    {marker}  {fname}")

    if not repro["all_pass"]:
        failed = [k for k, v in repro["files"].items() if not v["match"]]
        raise RuntimeError(
            f"REPRODUCIBILITY FAILURE: outputs differ between Run 1 and Run 2 "
            f"for: {failed}"
        )

    # Copy canonical outputs to results root for convenience
    for fname in ["metrics.json", "regression.json", "ttest_results.json",
                  "figure1_cost_performance.png", "figure2_sharpe_vs_cost.png"]:
        shutil.copy2(run1_dir / fname, results_base / fname)

    print(f"\n  Canonical outputs copied to {results_base}")
    return repro


if __name__ == "__main__":
    run_experiment()
