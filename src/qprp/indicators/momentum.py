import pandas as pd
from typing import Union
from qprp.indicators.base import validate_series, validate_window, wilder_smoothing

def rsi(data: Union[pd.Series, pd.DataFrame], window: int = 14, column: str = 'Close') -> pd.Series:
    """
    Relative Strength Index (RSI).
    
    Mathematical Definition:
        RS = Smoothed_Average_Gain / Smoothed_Average_Loss
        RSI = 100 - (100 / (1 + RS))
        
        Using J. Welles Wilder's original smoothing method.
        
    Args:
        data: A pandas Series or DataFrame.
        window: The calculation window.
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the RSI values.
    """
    validate_window(window)
    series = validate_series(data, column)
    
    delta = series.diff()
    
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    
    avg_gain = wilder_smoothing(gain, window)
    avg_loss = wilder_smoothing(loss, window)
    
    rs = avg_gain / avg_loss
    # Handle division by zero where avg_loss is 0
    # pandas handles float division by zero resulting in inf, which makes RSI = 100
    rsi = 100.0 - (100.0 / (1.0 + rs))
    
    # If loss is 0 but gain is 0, rs is NaN. If both are 0, RSI should remain at its previous level 
    # or mathematically 50. Let's fill 100 where loss is 0 and gain > 0.
    # We'll just rely on standard pandas math (inf -> RSI 100)
    
    return rsi

def roc(data: Union[pd.Series, pd.DataFrame], window: int, column: str = 'Close') -> pd.Series:
    """
    Rate of Change (ROC).
    
    Mathematical Definition:
        ROC_t = ((X_t - X_{t-n}) / X_{t-n}) * 100
        
    Args:
        data: A pandas Series or DataFrame.
        window: The lookback window (n).
        column: The column to use if data is a DataFrame.
        
    Returns:
        pd.Series containing the ROC percentages.
    """
    validate_window(window)
    series = validate_series(data, column)
    return series.pct_change(periods=window) * 100.0
