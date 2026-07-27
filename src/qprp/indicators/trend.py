import pandas as pd
from typing import Union
from qprp.indicators.base import validate_series, validate_window

def rolling_max(data: Union[pd.Series, pd.DataFrame], window: int, column: str = 'Close') -> pd.Series:
    """
    Rolling Maximum.
    
    Args:
        data: A pandas Series or DataFrame.
        window: The rolling window period.
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the rolling maximum.
    """
    validate_window(window)
    series = validate_series(data, column)
    return series.rolling(window=window, min_periods=window).max()

def rolling_min(data: Union[pd.Series, pd.DataFrame], window: int, column: str = 'Close') -> pd.Series:
    """
    Rolling Minimum.
    
    Args:
        data: A pandas Series or DataFrame.
        window: The rolling window period.
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the rolling minimum.
    """
    validate_window(window)
    series = validate_series(data, column)
    return series.rolling(window=window, min_periods=window).min()

def highest_high(high: pd.Series, window: int) -> pd.Series:
    """
    Highest High.
    
    Args:
        high: A pandas Series of High prices.
        window: The rolling window period.
        
    Returns:
        pd.Series containing the Highest High.
    """
    return rolling_max(high, window)

def lowest_low(low: pd.Series, window: int) -> pd.Series:
    """
    Lowest Low.
    
    Args:
        low: A pandas Series of Low prices.
        window: The rolling window period.
        
    Returns:
        pd.Series containing the Lowest Low.
    """
    return rolling_min(low, window)
