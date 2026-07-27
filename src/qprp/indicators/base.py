import pandas as pd
from typing import Union
import numpy as np

def validate_series(data: Union[pd.Series, pd.DataFrame], column: str = 'Close') -> pd.Series:
    """
    Validates input data and returns a pandas Series.
    If a DataFrame is provided, extracts the specified column.
    """
    if isinstance(data, pd.DataFrame):
        if column not in data.columns:
            raise ValueError(f"DataFrame must contain '{column}' column.")
        return data[column]
    elif isinstance(data, pd.Series):
        return data
    else:
        raise TypeError("Input must be a pandas Series or DataFrame.")

def validate_window(window: int, min_window: int = 1) -> None:
    """Validates that the window is a valid integer."""
    if not isinstance(window, int):
        raise TypeError(f"Window must be an integer, got {type(window).__name__}.")
    if window < min_window:
        raise ValueError(f"Window must be at least {min_window}.")

def wilder_smoothing(series: pd.Series, window: int) -> pd.Series:
    """
    Applies Wilder's Smoothing.
    
    Mathematical Definition:
        A_t = (A_{t-1} * (n-1) + X_t) / n
        where n = window.
        
    Initialization:
        The first value is the Simple Moving Average (SMA) of the first 'window' periods.
    """
    validate_window(window)
    
    if len(series) < window:
        return pd.Series(np.nan, index=series.index)
        
    out = np.full_like(series, np.nan, dtype=float)
    valid_idx = series.first_valid_index()
    if valid_idx is None:
        return pd.Series(np.nan, index=series.index)
    
    start_pos = series.index.get_loc(valid_idx)
    if start_pos + window > len(series):
        return pd.Series(out, index=series.index)
        
    first_val = series.iloc[start_pos : start_pos + window].mean()
    out[start_pos + window - 1] = first_val
    
    alpha = 1.0 / window
    vals = series.values
    
    for i in range(start_pos + window, len(series)):
        if np.isnan(vals[i]):
            out[i] = np.nan
        else:
            if not np.isnan(out[i-1]):
                out[i] = out[i-1] + alpha * (vals[i] - out[i-1])
            
    return pd.Series(out, index=series.index)
