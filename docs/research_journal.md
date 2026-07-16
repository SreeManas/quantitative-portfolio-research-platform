# Research Journal

*A human-readable engineering notebook documenting discoveries, failures, reasoning, and milestones.*

*Unlike CLAUDE.md (which serves as machine memory for AI continuity), this journal explains the thinking behind decisions in narrative form, for future researchers and for the paper.*

---

## Entry 001 — Project Origin and Transformation

**Date:** 2026-07-16

### Context

This project began as a quantitative portfolio strategy targeting high risk-adjusted returns (Calmar ratio > 5) using systematic strategies on Gold, NIFTY, and SPX. The original implementation was manually tuned until it produced impressive historical metrics: CAGR 17.56%, Sharpe 2.37, Calmar 5.65, Max Drawdown -3.11%.

These numbers look too good. A Calmar ratio above 3 sustained over 15 years is extremely rare in published, validated strategies. Institutional quant funds with teams of PhDs and billions in capital typically target Sharpe ratios of 1.5–2.0. A solo researcher achieving 2.37 on three basic assets with a momentum strategy should trigger immediate skepticism.

### The Decision to Transform

Rather than continuing to tune the strategy for better metrics (which would only deepen the overfitting), we decided to transform the project into a research platform that answers a more honest and scientifically interesting question:

> Can a manually designed systematic multi-asset portfolio strategy generalize out-of-sample after rigorous scientific validation, and what proportion of its reported in-sample performance can be attributed to overfitting?

This reframing is important because it makes negative results valuable. If the strategy does not generalize — and I suspect it will not — that finding is itself a contribution to the literature on overfitting in systematic strategies.

### Initial Code Audit Findings

During the first code review, I found the following issues:

1. **The ATR is fundamentally wrong.** The code computes ATR using `rolling(2).max/min` on Close prices as a proxy for High/Low. But ATR requires actual intraday High and Low prices. This isn't an approximation — it's a different quantity entirely. The impact: all stop-loss levels and position sizing decisions are based on incorrect volatility estimates.

2. **There is look-ahead bias in the portfolio allocation.** The hybrid momentum score normalizes risk-adjusted momentum using `ram_avg.abs().max()` — the global maximum across the entire 15-year dataset. This means the allocation decision at any point in time uses information from the future to normalize scores. This is subtle and easy to miss.

3. **The SPX strategy is severely curve-fit.** The `combined_spx_strategies()` function contains 20+ magic numbers: signal threshold 0.33, weight distribution 0.42/0.22/0.17/0.19, RSI thresholds 28/73, Bollinger multiplier 2.1, position size caps 0.6/3.2, leverage factor 1.9. None of these have documented justification.

4. **There is no out-of-sample validation.** Every parameter was tuned on the full 2009–2024 dataset. This is the definition of in-sample optimization.

### Architectural Decisions Made Today

- **Strategy versioning (V0→V1→V2→V3):** Each major revision is immutable. The comparison between V0 (legacy, with flaws) and V1 (corrected, same logic) quantifies the "overfitting tax."

- **Paper from day 1:** The research paper evolves alongside the codebase. Working title: "Deconstructing Backtest Alpha: A Systematic Study of Overfitting in Multi-Asset Momentum Strategies."

- **Infrastructure before code:** Phase 0 produces only documentation, configuration, and scaffolding. No strategy code until the research framework is in place.

- **Experiment IDs (EXP-001 through EXP-008):** Each experiment has a formal protocol with hypothesis, expected outcome, and configuration file.

### What I Expect to Find

I expect that:

- V0 → V1 (correcting ATR and removing look-ahead bias) will reduce the Calmar ratio from 5.65 to somewhere around 2–3. The max drawdown will worsen significantly because the correct ATR will produce wider stops and the look-ahead bias removal will produce less "perfect" allocation timing.

- Walk-forward validation will show significant degradation. The out-of-sample Sharpe will likely be between 0.3 and 1.0 — positive but far from the in-sample 2.37.

- The SPX strategy will show the largest degradation because it has the most curve-fitted parameters.

If I'm wrong about any of these predictions, that will be interesting too.

---

*Next entry: After Phase 0 completion and Phase 1 begins.*
