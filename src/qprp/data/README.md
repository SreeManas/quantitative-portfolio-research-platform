# Data Layer (`src/qprp/data/`)

This module provides the foundational data acquisition and validation infrastructure for the research platform. It ensures that all experiments receive clean, structurally valid, and mathematically sound market data.

## Modules

### `download.py`
Handles fetching OHLCV (Open, High, Low, Close, Volume) data from Yahoo Finance (`yfinance`). 
- **`download_asset()`**: Fetches a single asset and ensures the response is a flat dataframe with expected columns.
- **`download_multiple_assets()`**: Wraps single asset downloads, handles errors gracefully, and optionally saves the raw datasets to a specified directory.

### `loader.py`
Handles loading data from disk for experimental runs.
- **`load_csv()`**: Loads a CSV and immediately passes it through the validation suite. Fails loudly if the data is corrupted or misformatted.
- **`load_multiple_csvs()`**: Loads and validates a batch of datasets.

### `validation.py`
The core defense mechanism against data-driven research errors. It exposes granular validation functions and a comprehensive `validate_ohlcv()` wrapper.
- **`validate_datetime_index()`**: Ensures the index is time-series compatible.
- **`validate_no_duplicates()`**: Protects against duplicate timestamps.
- **`validate_sorted()`**: Enforces chronological ordering.
- **`validate_columns()`**: Ensures `['Open', 'High', 'Low', 'Close', 'Volume']` exist.
- **`validate_missing_values()`**: Prohibits any `NaN` values.

## Expected Schema
All downstream components (indicators, strategies, metrics) assume the following schema:
- **Index**: `pd.DatetimeIndex` (Chronologically sorted, no duplicates)
- **Columns**: `Open`, `High`, `Low`, `Close`, `Volume` (Exact casing, no missing values)

## Design Decisions
1. **Strict Failure Mode**: `loader.py` and `validation.py` are designed to fail loudly. Missing values or incorrect schemas raise `DataValidationError` rather than silently imputing data or dropping rows. This prevents upstream data issues from polluting downstream experiments.
2. **yfinance Abstraction**: Downloader functions abstract the `yfinance` interface. If we switch to a different provider in the future (e.g., Bloomberg, Polygon), only `download_asset()` needs to be modified.
