import pandas as pd
from typing import List

class DataValidationError(Exception):
    """Exception raised for errors in the market data."""
    pass

def validate_columns(df: pd.DataFrame, required_columns: List[str]) -> None:
    """
    Validates that all required columns are present in the DataFrame.
    
    Args:
        df: The DataFrame to validate.
        required_columns: A list of column names that must exist.
        
    Raises:
        DataValidationError: If any required columns are missing.
    """
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise DataValidationError(f"Missing required columns: {missing}")

def validate_datetime_index(df: pd.DataFrame) -> None:
    """
    Validates that the DataFrame has a DatetimeIndex.
    
    Args:
        df: The DataFrame to validate.
        
    Raises:
        DataValidationError: If the index is not a DatetimeIndex.
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        raise DataValidationError(f"Expected DatetimeIndex, got {type(df.index).__name__}")

def validate_no_duplicates(df: pd.DataFrame) -> None:
    """
    Validates that the DataFrame index contains no duplicated timestamps.
    
    Args:
        df: The DataFrame to validate.
        
    Raises:
        DataValidationError: If the index contains duplicate values.
    """
    if df.index.has_duplicates:
        duplicates = df.index[df.index.duplicated()].unique()
        raise DataValidationError(f"Index contains duplicated timestamps. Examples: {list(duplicates)[:3]}")

def validate_sorted(df: pd.DataFrame) -> None:
    """
    Validates that the DataFrame index is monotonically increasing (chronological order).
    
    Args:
        df: The DataFrame to validate.
        
    Raises:
        DataValidationError: If the index is not monotonically increasing.
    """
    if not df.index.is_monotonic_increasing:
        raise DataValidationError("Index is not monotonically increasing (chronological order).")

def validate_missing_values(df: pd.DataFrame) -> None:
    """
    Validates that the DataFrame contains no missing (NaN) values.
    
    Args:
        df: The DataFrame to validate.
        
    Raises:
        DataValidationError: If any column contains missing values.
    """
    if df.isnull().values.any():
        null_counts = df.isnull().sum()
        missing_cols = null_counts[null_counts > 0].to_dict()
        raise DataValidationError(f"Data contains missing values in columns: {missing_cols}")

def validate_ohlcv(df: pd.DataFrame) -> None:
    """
    Performs a full suite of validations for an OHLCV dataset.
    
    Checks:
    1. Datetime index
    2. No duplicate timestamps
    3. Chronologically sorted
    4. Required OHLCV columns (Open, High, Low, Close, Volume)
    5. No missing values
    
    Args:
        df: The DataFrame to validate.
        
    Raises:
        DataValidationError: If any validation step fails.
    """
    if df.empty:
        raise DataValidationError("Dataset is empty.")
        
    validate_datetime_index(df)
    validate_no_duplicates(df)
    validate_sorted(df)
    
    required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    validate_columns(df, required_cols)
    
    validate_missing_values(df)
