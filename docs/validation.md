# Validation Record

This document tracks the validation status of every scientific and engineering requirement.

---

## Scientific Validation Checklist

| # | Requirement | Status | Phase | Experiment | Notes |
|---|-------------|--------|-------|------------|-------|
| 1 | Proper OHLCV data | ⬜ Not started | Phase 1 | — | Legacy uses Close-only |
| 2 | Correct ATR implementation | ⬜ Not started | Phase 1 | — | Legacy ATR is mathematically wrong |
| 3 | Look-ahead bias removed | ⬜ Not started | Phase 2 | EXP-002 | Legacy normalizes with full-sample max |
| 4 | Baseline reproduction (V0) | ⬜ Not started | Phase 1 | EXP-001 | Must match legacy metrics |
| 5 | Train/Test split | ⬜ Not started | Phase 3 | EXP-003 | 2009–2019 / 2020–2024 |
| 6 | Walk-forward validation | ⬜ Not started | Phase 3 | EXP-003 | Rolling 5yr train / 1yr test |
| 7 | Benchmark comparison | ⬜ Not started | Phase 3 | EXP-004 | Buy-and-hold, 60/40, risk-parity |
| 8 | Parameter sensitivity analysis | ⬜ Not started | Phase 4 | EXP-005 | ±20% grid search |
| 9 | Monte Carlo validation | ⬜ Not started | Phase 4 | EXP-006 | 10,000 bootstrap simulations |
| 10 | Statistical significance | ⬜ Not started | Phase 4 | EXP-007 | Bootstrap CI, Sharpe test |
| 11 | Generalization test | ⬜ Not started | Phase 5 | EXP-008 | Extended universe or period |

## Engineering Validation Checklist

| # | Requirement | Status | Notes |
|---|-------------|--------|-------|
| 1 | Unit tests for indicators | ⬜ Not started | RSI, ATR, MA against reference values |
| 2 | Unit tests for metrics | ⬜ Not started | CAGR, Sharpe, Calmar, Sortino |
| 3 | Integration tests | ⬜ Not started | Full pipeline run |
| 4 | CI pipeline | ⬜ Not started | GitHub Actions |
| 5 | Type checking (mypy) | ⬜ Not started | |
| 6 | Linting (ruff) | ⬜ Not started | |
| 7 | Documentation complete | ⬜ Not started | All docs/ files populated |

## Known Limitations

| Limitation | Impact | Mitigation |
|-----------|--------|------------|
| Survivorship bias | Gold, NIFTY, SPX all survived the study period | Documented as limitation in paper |
| Data snooping | Developer has seen data during development | Reserve 2024+ as holdout |
| Small asset universe | Only 3 assets | EXP-008 tests generalization |
| yfinance data quality | May have gaps, adjustments, revisions | Document limitations, validate data |
