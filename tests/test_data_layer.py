import numpy as np
import pandas as pd
import pytest
from unittest.mock import patch, MagicMock

from qprp.data.validation import (
    DataValidationError,
    validate_columns,
    validate_datetime_index,
    validate_missing_values,
    validate_no_duplicates,
    validate_sorted,
    validate_ohlcv,
)
from qprp.data.download import download_asset, download_multiple_assets, DataDownloadError
from qprp.data.loader import load_csv, load_multiple_csvs

def create_valid_ohlcv_df() -> pd.DataFrame:
    """Helper to create a valid minimal OHLCV DataFrame."""
    dates = pd.date_range("2024-01-01", periods=5, freq="D")
    data = {
        "Open": [100.0, 101.0, 102.0, 103.0, 104.0],
        "High": [101.0, 102.0, 103.0, 104.0, 105.0],
        "Low": [99.0, 100.0, 101.0, 102.0, 103.0],
        "Close": [100.5, 101.5, 102.5, 103.5, 104.5],
        "Volume": [1000, 1100, 1200, 1300, 1400],
    }
    return pd.DataFrame(data, index=dates)

# --- Validation Tests ---

def test_valid_dataset():
    """Test that a valid dataset passes all validations without raising an exception."""
    df = create_valid_ohlcv_df()
    validate_ohlcv(df)  # Should not raise

def test_missing_columns():
    """Test that missing required OHLCV columns raises an error."""
    df = create_valid_ohlcv_df()
    df = df.drop(columns=["High"])
    
    with pytest.raises(DataValidationError, match="Missing required columns: \\['High'\\]"):
        validate_columns(df, ['Open', 'High', 'Low', 'Close', 'Volume'])
        
    with pytest.raises(DataValidationError, match="Missing required columns"):
        validate_ohlcv(df)

def test_invalid_index():
    """Test that a non-datetime index raises an error."""
    df = create_valid_ohlcv_df()
    df.index = range(len(df))
    
    with pytest.raises(DataValidationError, match="Expected DatetimeIndex"):
        validate_datetime_index(df)

def test_duplicated_timestamps():
    """Test that duplicated timestamps raise an error."""
    df = create_valid_ohlcv_df()
    # Create a duplicate index by copying the first date
    new_index = list(df.index)
    new_index[1] = new_index[0]
    df.index = pd.DatetimeIndex(new_index)
    
    with pytest.raises(DataValidationError, match="Index contains duplicated timestamps"):
        validate_no_duplicates(df)

def test_unsorted_index():
    """Test that a non-chronological index raises an error."""
    df = create_valid_ohlcv_df()
    # Reverse the DataFrame to make it descending
    df = df.iloc[::-1]
    
    with pytest.raises(DataValidationError, match="Index is not monotonically increasing"):
        validate_sorted(df)

def test_missing_values():
    """Test that missing values (NaN) raise an error."""
    df = create_valid_ohlcv_df()
    df.iloc[2, df.columns.get_loc("Close")] = np.nan
    
    with pytest.raises(DataValidationError, match="Data contains missing values in columns"):
        validate_missing_values(df)

def test_empty_dataset():
    """Test that an empty DataFrame raises an error."""
    df = pd.DataFrame()
    
    with pytest.raises(DataValidationError, match="Dataset is empty"):
        validate_ohlcv(df)

# --- Download Tests ---

@patch("qprp.data.download.yf.download")
def test_download_asset_success(mock_yf_download):
    """Test successful download from yfinance."""
    mock_df = create_valid_ohlcv_df()
    mock_yf_download.return_value = mock_df
    
    df = download_asset("AAPL", "2024-01-01", "2024-01-05")
    
    assert not df.empty
    assert list(df.columns) == ['Open', 'High', 'Low', 'Close', 'Volume']
    mock_yf_download.assert_called_once_with("AAPL", start="2024-01-01", end="2024-01-05", progress=False)

@patch("qprp.data.download.yf.download")
def test_download_asset_empty(mock_yf_download):
    """Test download raises error when yfinance returns empty."""
    mock_yf_download.return_value = pd.DataFrame()
    
    with pytest.raises(DataDownloadError, match="No data returned for ticker"):
        download_asset("INVALID_TICKER", "2024-01-01", "2024-01-05")

@patch("qprp.data.download.yf.download")
def test_download_multi_index_columns(mock_yf_download):
    """Test handling of multi-index columns from yfinance."""
    mock_df = create_valid_ohlcv_df()
    # Simulate multi-index columns like yfinance sometimes returns for multiple tickers
    mock_df.columns = pd.MultiIndex.from_product([mock_df.columns, ['AAPL']])
    mock_yf_download.return_value = mock_df
    
    df = download_asset("AAPL", "2024-01-01", "2024-01-05")
    assert isinstance(df.columns, pd.Index)
    assert not isinstance(df.columns, pd.MultiIndex)
    assert 'Close' in df.columns

# --- Loader Tests ---

def test_load_csv_success(tmp_path):
    """Test successful loading and validation of a CSV file."""
    df = create_valid_ohlcv_df()
    file_path = tmp_path / "data.csv"
    df.to_csv(file_path)
    
    loaded_df = load_csv(file_path)
    assert len(loaded_df) == 5
    assert isinstance(loaded_df.index, pd.DatetimeIndex)

def test_load_csv_file_not_found():
    """Test loading a non-existent file."""
    with pytest.raises(FileNotFoundError, match="Data file not found"):
        load_csv("nonexistent.csv")

def test_load_csv_invalid_data(tmp_path):
    """Test that load_csv properly delegates to validate_ohlcv and catches errors."""
    df = create_valid_ohlcv_df()
    df = df.drop(columns=["High"])  # Invalid data
    file_path = tmp_path / "invalid_data.csv"
    df.to_csv(file_path)
    
    with pytest.raises(DataValidationError, match="Validation failed for"):
        load_csv(file_path)
