# Legacy Code — Original Implementation

This directory contains the **original, unmodified** code from the High Calmar Multi-Asset Portfolio Strategy project as it existed before the research platform transformation began on 2026-07-16.

## Purpose

These files are preserved for:

1. **Baseline reproduction (EXP-001):** Strategy V0 must reproduce these exact metrics
2. **Historical record:** Documents what the original strategy actually computed
3. **V0 → V1 comparison:** The difference between legacy and corrected metrics is the paper's central finding

## Contents

### Strategy Files

| File | Description | Lines |
|------|-------------|-------|
| `portfolio_high_calmar.py` | Main portfolio orchestrator: data loading, allocation, analytics, Word export | 443 |
| `high_calmar_strategy.py` | Gold strategy: MA crossover + RSI + vol targeting + ATR stop | 67 |
| `nifty_high_calmar_strategy.py` | NIFTY strategy: EMA crossover + RSI + vol targeting + ATR stop | 84 |
| `spx_high_calmar_strategy.py` | SPX strategy: multi-factor + regime filter + manual loop | 395 |
| `download_and_save_historical_data.py` | Data download script (Close-only) | 36 |

### Data

| File | Description |
|------|-------------|
| `historical_data_2009_2024.csv` | Close-only prices for GOLD, NIFTY (USD), SPX. 3807 rows. 2009-01-02 to 2024-12-30. |

### Documentation

| File | Description |
|------|-------------|
| `High_Calmar_Strategy_Documentation.md` | Original strategy documentation (Markdown) |
| `High_Calmar_Strategy_Documentation.docx` | Original strategy documentation (Word) |

### Outputs (`outputs/`)

Generated results from the original strategy run. These serve as the reference metrics for EXP-001.

| File | Description |
|------|-------------|
| `portfolio_daily_teardown.csv` | Daily portfolio returns and cumulative returns |
| `portfolio_monthly_returns.csv` | Monthly return breakdown |
| `portfolio_running_cagr.csv` | Rolling 1-year CAGR |
| `portfolio_return_curve.png` | Portfolio equity curve plot |
| `portfolio_running_cagr.png` | Running CAGR plot |
| `positions_time_series.png` | Asset position time series |
| `signals_time_series.png` | Asset signal time series |
| `trade_log.csv` | Trade entry/exit log |

## Reported Metrics (to be reproduced in EXP-001)

| Metric | Value |
|--------|-------|
| CAGR | 17.56% |
| Max Drawdown | -3.11% |
| Sharpe Ratio | 2.37 |
| Calmar Ratio | 5.65 |

## Known Scientific Issues

These are **intentionally preserved** in the legacy code. They will be corrected in Strategy V1.

1. **Incorrect ATR:** Uses `rolling(2).max/min` on Close prices instead of actual High/Low data
2. **Look-ahead bias:** Portfolio allocation normalizes momentum using full-sample maximum
3. **Curve-fitting:** SPX strategy has 20+ manually-tuned magic numbers
4. **Close-only data:** CSV contains no OHLC data, making ATR fundamentally wrong

> **Do not modify these files.** They are a frozen historical record.
