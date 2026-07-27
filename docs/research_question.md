# Research Question (Version 1.0)

**Working Title:** Deconstructing Backtest Alpha: A Systematic Study of Overfitting in Multi-Asset Momentum Strategies

## Research Question
How does reported historical performance of a manually-designed systematic multi-asset portfolio strategy degrade as sources of backtesting bias (data errors, look-ahead bias, and in-sample optimization) are progressively removed through rigorous scientific validation?

## Motivation
The development of systematic trading strategies often conflates in-sample optimization with out-of-sample prediction. By taking an existing strategy with exceptionally strong reported metrics (Calmar > 5) and systematically applying scientific rigor, we can empirically decompose its reported performance into genuine predictive edge versus artifacts of overfitting and methodological flaws.

## Hypothesis
The vast majority of the reported in-sample performance is illusory. Progressive removal of data errors (e.g., incorrect ATR), look-ahead bias, and the application of out-of-sample walk-forward validation will cause the strategy's risk-adjusted performance metrics to degrade significantly, converging toward zero or slightly underperforming passive benchmarks.

## Null Hypothesis
The strategy possesses genuine, robust predictive power. Scientific corrections and out-of-sample validation will not significantly alter the risk-adjusted returns, and the strategy will maintain statistically significant alpha over passive benchmarks.

## Success Criteria
- Successful reproduction of the legacy strategy metrics (V0).
- Precise quantification of the performance impact of specific data/bias corrections (V1).
- Rigorous out-of-sample evaluation using walk-forward optimization (V2).
- Final conclusions drawn from statistically valid metrics rather than point estimates, regardless of whether the strategy ultimately "works" or fails.

## Limitations
- **Survivorship Bias:** The asset universe (Gold, NIFTY, SPX) consists of entities that survived the study period.
- **Data Snooping:** The researcher has seen the historical data during development (mitigated by a strict 2024+ holdout period).
- **Universe Size:** Findings on this 3-asset universe may not universally apply to broad cross-sectional strategies.
- **Data Quality:** Relies on Yahoo Finance; may contain unadjusted splits, dividend errors, or missing data.

## Out-of-Scope Topics
- High-frequency trading (HFT) or intraday microstructure analysis.
- Live execution, order routing, or slippage optimization.
- Expanding the universe to hundreds of equities (unless briefly touched upon in generalization experiments).
- Machine learning or alternative AI-based prediction models.
