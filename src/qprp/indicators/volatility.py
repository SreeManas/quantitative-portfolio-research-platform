import pandas as pd
from typing import Union
from qprp.indicators.base import validate_series, validate_window, wilder_smoothing

def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """
    True Range (TR).
    
    Mathematical Definition:
        TR_t = max(H_t - L_t, |H_t - C_{t-1}|, |L_t - C_{t-1}|)
        
    Args:
        high: High prices Series.
        low: Low prices Series.
        close: Close prices Series.
        
    Returns:
        pd.Series containing the True Range.
    """
    prev_close = close.shift(1)
    
    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    # The first TR is just H - L, since prev_close is NaN
    tr.iloc[0] = tr1.iloc[0]
    return tr

def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
    """
    Average True Range (ATR).
    
    Mathematical Definition:
        ATR_t = Wilder_Smoothing(TR_t, window)
        The first ATR is the simple average of the first 'window' TR values.
        
    Args:
        high: High prices Series.
        low: Low prices Series.
        close: Close prices Series.
        window: Smoothing window.
        
    Returns:
        pd.Series containing the mathematically correct ATR.
    """
    validate_window(window)
    tr = true_range(high, low, close)
    return wilder_smoothing(tr, window)
