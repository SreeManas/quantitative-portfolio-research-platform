import pandas as pd
from typing import Union
from qprp.indicators.base import validate_series, validate_window

def sma(data: Union[pd.Series, pd.DataFrame], window: int, column: str = 'Close') -> pd.Series:
    """
    Simple Moving Average (SMA).
    
    Mathematical Definition:
        SMA_t = (X_{t} + X_{t-1} + ... + X_{t-n+1}) / n
        
    Args:
        data: A pandas Series or DataFrame.
        window: The rolling window period (n).
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the SMA.
    """
    validate_window(window)
    series = validate_series(data, column)
    return series.rolling(window=window, min_periods=window).mean()

def ema(data: Union[pd.Series, pd.DataFrame], window: int, column: str = 'Close') -> pd.Series:
    """
    Exponential Moving Average (EMA).
    
    Mathematical Definition:
        EMA_t = (X_t - EMA_{t-1}) * alpha + EMA_{t-1}
        where alpha = 2 / (n + 1).
        
    Args:
        data: A pandas Series or DataFrame.
        window: The span of the EMA (n).
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the EMA.
    """
    validate_window(window)
    series = validate_series(data, column)
    return series.ewm(span=window, adjust=False, min_periods=window).mean()
