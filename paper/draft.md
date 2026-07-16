# Deconstructing Backtest Alpha: A Systematic Study of Overfitting in Multi-Asset Momentum Strategies

**Author:** Bangaru

**Date:** 2026

---

## Abstract

*[To be written after EXP-002 and EXP-003 are complete.]*

We investigate the extent to which a manually-designed systematic multi-asset momentum strategy — originally reporting a Calmar ratio of 5.65 and Sharpe ratio of 2.37 over a 15-year backtest period — suffers from in-sample overfitting. By systematically correcting data errors (incorrect ATR computation from Close-only data), removing look-ahead bias (full-sample normalization in momentum scoring), and applying walk-forward validation, we decompose the reported performance into genuine and illusory components. Our results suggest that [findings to be reported].

---

## 1. Introduction

### 1.1 Motivation

The development of systematic trading strategies often follows a dangerous workflow: parameters are tuned until historical metrics look impressive, and the resulting backtest is presented as evidence of strategy quality. This process conflates in-sample optimization with out-of-sample prediction, producing strategies that appear robust but fail in live trading.

This paper takes a different approach. Rather than presenting a strategy and claiming its metrics prove effectiveness, we take an existing strategy with strong reported metrics and systematically investigate how much of that performance is real versus how much is an artifact of overfitting, data errors, and methodological flaws.

### 1.2 Research Question

> Can a manually designed systematic multi-asset portfolio strategy generalize out-of-sample after rigorous scientific validation, and what proportion of its reported in-sample performance can be attributed to overfitting?

### 1.3 Contributions

1. We quantify the performance impact of a common data error (computing ATR from Close-only data vs. proper OHLCV data) in a production-like strategy
2. We demonstrate how subtle look-ahead bias in momentum normalization inflates backtest metrics
3. We provide a reproducible framework for stress-testing systematic strategies through walk-forward validation, parameter sensitivity analysis, and Monte Carlo simulation
4. We report results honestly, including any degradation in performance after methodological corrections

### 1.4 Paper Organization

Section 2 reviews related work on overfitting in systematic strategies. Section 3 describes the original strategy and its reported metrics. Section 4 presents our methodology for decomposing performance. Section 5 reports results across four strategy versions (V0–V3). Section 6 discusses implications and limitations. Section 7 concludes.

---

## 2. Related Work

### 2.1 Overfitting in Backtesting

*[To be expanded. Key references:]*

- Bailey, D.H. & López de Prado, M. (2014). The Deflated Sharpe Ratio.
- Bailey, D.H. et al. (2014). Pseudo-Mathematics and Financial Charlatanism.
- Harvey, C.R. & Liu, Y. (2015). Backtesting.
- Harvey, C.R. et al. (2016). ... and the Cross-Section of Expected Returns.

### 2.2 Momentum Strategies

*[To be expanded. Key references:]*

- Jegadeesh, N. & Titman, S. (1993). Returns to Buying Winners and Selling Losers.
- Fama, E.F. & French, K.R. (1996). Multifactor Explanations of Asset Pricing Anomalies.
- Asness, C.S. et al. (2013). Value and Momentum Everywhere.

### 2.3 Walk-Forward Validation

*[To be expanded.]*

---

## 3. The Original Strategy

### 3.1 Strategy Description

*[Describe the multi-asset momentum/mean-reversion strategy with volatility targeting and drawdown control.]*

### 3.2 Reported Performance

| Metric | Value |
|--------|-------|
| CAGR | 17.56% |
| Max Drawdown | -3.11% |
| Sharpe Ratio | 2.37 |
| Calmar Ratio | 5.65 |
| Period | 2009–2024 |
| Assets | Gold, NIFTY (USD), S&P 500 |

### 3.3 Red Flags

*[Discuss why these metrics should trigger skepticism: Calmar > 5 is extremely rare; the number of tunable parameters vs. the degrees of freedom in the data.]*

---

## 4. Methodology

### 4.1 Strategy Versioning

*[Describe V0 → V1 → V2 → V3 progression.]*

### 4.2 Data Corrections

*[Describe the ATR fix: Close-only proxy vs. proper OHLCV.]*

### 4.3 Bias Removal

*[Describe the look-ahead bias in momentum normalization and its correction.]*

### 4.4 Walk-Forward Validation

*[Describe the rolling-window out-of-sample testing methodology.]*

### 4.5 Statistical Tests

*[Describe bootstrap confidence intervals, parameter sensitivity, Monte Carlo simulation, Sharpe significance.]*

---

## 5. Results

### 5.1 Baseline Reproduction (EXP-001)

*[V0 metrics — confirm we can reproduce the legacy results.]*

### 5.2 Impact of Scientific Corrections (EXP-002)

*[V0 → V1 comparison. Decompose: ATR fix alone, bias fix alone, combined. This is the central result.]*

### 5.3 Out-of-Sample Performance (EXP-003)

*[Walk-forward validation results. In-sample vs. out-of-sample comparison.]*

### 5.4 Benchmark Comparison (EXP-004)

*[Does the strategy outperform passive benchmarks?]*

### 5.5 Parameter Sensitivity (EXP-005)

*[Heatmaps showing robustness or fragility of parameter choices.]*

### 5.6 Monte Carlo Analysis (EXP-006)

*[Distribution of drawdowns under resampling.]*

### 5.7 Statistical Significance (EXP-007)

*[Sharpe ratio significance tests with confidence intervals.]*

---

## 6. Discussion

### 6.1 The Overfitting Tax

*[Quantify how much performance was illusory.]*

### 6.2 Implications for Strategy Development

*[Lessons for practitioners.]*

### 6.3 Limitations

*[Survivorship bias, data snooping, small universe, yfinance data quality.]*

---

## 7. Conclusion

*[To be written after all experiments are complete.]*

---

## References

*[See references.bib]*

---

## Appendix

### A. Complete Parameter Tables

*[Extracted from config/default.yaml]*

### B. Strategy Version Comparison Tables

*[V0 vs V1 vs V2 vs V3 metrics side by side]*

### C. Reproducibility Instructions

*[How to reproduce every result in this paper from the repository.]*
