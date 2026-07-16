# System Architecture

## Overview

The Quantitative Portfolio Research Platform (QPRP) is organized as a modular Python package designed to support reproducible quantitative finance research. The architecture separates concerns into distinct layers, each with a clear responsibility.

## Package Structure

```
src/qprp/
├── config.py          Configuration loading and validation
├── data/              Data acquisition and management
├── indicators/        Technical indicator computation
├── strategies/        Signal generation (versioned)
├── portfolio/         Portfolio construction and risk management
├── backtesting/       Backtesting engine and validation
├── validation/        Statistical validation
├── analytics/         Performance metrics and visualization
└── experiment/        Experiment tracking and reproducibility
```

## Data Flow

```
Raw OHLCV Data
    │
    ▼
┌──────────┐
│  Loader  │  Validate, align, handle missing data
└──────────┘
    │
    ▼
┌──────────────┐
│  Indicators  │  RSI, ATR, MA, volatility estimators
└──────────────┘
    │
    ▼
┌──────────────┐
│  Strategies  │  Generate signals per asset (versioned: V0, V1, V2, V3)
└──────────────┘
    │
    ▼
┌──────────────┐
│  Portfolio   │  Allocation weights, risk management, cost model
└──────────────┘
    │
    ▼
┌──────────────────┐
│  Backtesting     │  Walk-forward, train/test split, benchmark comparison
└──────────────────┘
    │
    ▼
┌──────────────┐
│  Validation  │  Bootstrap CI, Monte Carlo, sensitivity analysis
└──────────────┘
    │
    ▼
┌──────────────┐
│  Analytics   │  Metrics, figures, experiment reports
└──────────────┘
```

## Design Principles

### 1. Separation of Signal and Execution

Strategies produce signals (direction and strength). The backtesting engine handles execution, position sizing adjustments, and cost application. This prevents strategies from embedding execution logic (a problem in the legacy SPX code, which contained a manual event loop).

### 2. Configuration-Driven Parameters

All parameters live in YAML configuration files (`config/`). No magic numbers in code. Each parameter is documented with its source and justification.

### 3. Strategy Versioning

Strategy versions (V0, V1, V2, V3) are immutable once created. Each version is a separate module. Comparisons between versions are the primary research output.

### 4. Reproducibility by Design

- All random processes use seeded RNGs
- Experiment configurations fully specify all parameters
- Data provenance is recorded
- Results are logged with their configuration

### 5. Abstract Data Layer

The data module provides an abstract interface so data sources can be swapped (e.g., yfinance → Tiingo) without changing downstream code.

## Key Interfaces

### Strategy Interface

Every strategy must implement:
- `generate_signals(data) → DataFrame` — produce daily signal values
- `get_parameters() → dict` — return all parameter values for logging

### Experiment Interface

Every experiment is defined by:
- A YAML configuration file
- A unique experiment ID (EXP-NNN)
- Recorded results (metrics, curves, reports)

## Dependencies

Core: pandas, numpy, matplotlib, pyyaml, yfinance

Development: pytest, ruff, mypy

Dashboard (optional): streamlit

Note: `empyrical` is deliberately excluded. We implement our own metrics for full control and transparency.
