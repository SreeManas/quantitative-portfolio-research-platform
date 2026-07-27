import numpy as np
import pandas as pd
import pytest

from qprp.indicators import (
    sma, ema, true_range, atr, rsi, roc,
    rolling_max, rolling_min, highest_high, lowest_low
)
from qprp.indicators.base import wilder_smoothing, validate_window

def get_test_series():
    return pd.Series([10.0, 11.0, 12.0, 13.0, 14.0])

def test_validate_window():
    with pytest.raises(TypeError):
        validate_window(3.5)
    with pytest.raises(ValueError):
        validate_window(0)
    validate_window(3)  # should not raise

def test_wilder_smoothing():
    data = pd.Series([10.0, 11.0, 12.0, 13.0, 14.0])
    result = wilder_smoothing(data, window=3)
    
    # expected:
    # idx 0: NaN
    # idx 1: NaN
    # idx 2: mean(10,11,12) = 11.0
    # idx 3: 11.0 + 1/3 * (13.0 - 11.0) = 11.6666...
    # idx 4: 11.6666... + 1/3 * (14.0 - 11.6666...) = 12.4444...
    
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    np.testing.assert_almost_equal(result.iloc[2], 11.0)
    np.testing.assert_almost_equal(result.iloc[3], 11.66666666)
    np.testing.assert_almost_equal(result.iloc[4], 12.44444444)

def test_sma():
    data = get_test_series()
    result = sma(data, window=3)
    
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    np.testing.assert_almost_equal(result.iloc[2], 11.0)
    np.testing.assert_almost_equal(result.iloc[3], 12.0)
    np.testing.assert_almost_equal(result.iloc[4], 13.0)

def test_ema():
    data = get_test_series()
    result = ema(data, window=3)
    
    # pandas ewm(span=3, adjust=False) initialized at index 0
    # y0 = 10
    # y1 = 10 + 0.5*(11-10) = 10.5
    # y2 = 10.5 + 0.5*(12-10.5) = 11.25
    # y3 = 11.25 + 0.5*(13-11.25) = 12.125
    # y4 = 12.125 + 0.5*(14-12.125) = 13.0625
    
    assert pd.isna(result.iloc[0])  # due to min_periods=3
    assert pd.isna(result.iloc[1])  # due to min_periods=3
    np.testing.assert_almost_equal(result.iloc[2], 11.25)
    np.testing.assert_almost_equal(result.iloc[3], 12.125)
    np.testing.assert_almost_equal(result.iloc[4], 13.0625)

def test_true_range():
    high = pd.Series([10.0, 12.0, 15.0, 14.0])
    low = pd.Series([8.0, 9.0, 11.0, 12.0])
    close = pd.Series([9.0, 11.0, 12.0, 13.0])
    
    result = true_range(high, low, close)
    
    # TR_0: 10 - 8 = 2
    # TR_1: max(12-9, |12-9|, |9-9|) = 3
    # TR_2: max(15-11, |15-11|, |11-11|) = 4
    # TR_3: max(14-12, |14-12|, |12-12|) = 2
    
    np.testing.assert_almost_equal(result.iloc[0], 2.0)
    np.testing.assert_almost_equal(result.iloc[1], 3.0)
    np.testing.assert_almost_equal(result.iloc[2], 4.0)
    np.testing.assert_almost_equal(result.iloc[3], 2.0)

def test_atr():
    high = pd.Series([10.0, 12.0, 15.0, 14.0])
    low = pd.Series([8.0, 9.0, 11.0, 12.0])
    close = pd.Series([9.0, 11.0, 12.0, 13.0])
    
    result = atr(high, low, close, window=3)
    
    # TR: [2, 3, 4, 2]
    # ATR_2: mean(2,3,4) = 3.0
    # ATR_3: 3.0 + 1/3*(2 - 3.0) = 2.6666...
    
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    np.testing.assert_almost_equal(result.iloc[2], 3.0)
    np.testing.assert_almost_equal(result.iloc[3], 2.66666666)

def test_rsi():
    data = pd.Series([10.0, 12.0, 11.0, 14.0, 13.0])
    result = rsi(data, window=3)
    
    # Calculated manually:
    # RS at index 3: 5.0
    # RSI at index 3: 83.33333333
    # RS at index 4: 2.0
    # RSI at index 4: 66.66666666
    
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    assert pd.isna(result.iloc[2])
    np.testing.assert_almost_equal(result.iloc[3], 83.33333333)
    np.testing.assert_almost_equal(result.iloc[4], 66.66666666)

def test_roc():
    data = pd.Series([100.0, 105.0, 110.0, 100.0])
    result = roc(data, window=2)
    
    # idx 2: (110 - 100) / 100 = 10%
    # idx 3: (100 - 105) / 105 = -4.7619%
    
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    np.testing.assert_almost_equal(result.iloc[2], 10.0)
    np.testing.assert_almost_equal(result.iloc[3], -4.76190476)

def test_rolling_min_max():
    data = pd.Series([10.0, 15.0, 8.0, 12.0])
    rmax = rolling_max(data, window=3)
    rmin = rolling_min(data, window=3)
    
    assert pd.isna(rmax.iloc[0])
    assert pd.isna(rmax.iloc[1])
    np.testing.assert_almost_equal(rmax.iloc[2], 15.0)  # max(10, 15, 8)
    np.testing.assert_almost_equal(rmax.iloc[3], 15.0)  # max(15, 8, 12)
    
    assert pd.isna(rmin.iloc[0])
    assert pd.isna(rmin.iloc[1])
    np.testing.assert_almost_equal(rmin.iloc[2], 8.0)   # min(10, 15, 8)
    np.testing.assert_almost_equal(rmin.iloc[3], 8.0)   # min(15, 8, 12)

def test_highest_lowest():
    high = pd.Series([10.0, 15.0, 8.0, 12.0])
    low = pd.Series([5.0, 6.0, 4.0, 7.0])
    
    hh = highest_high(high, window=2)
    ll = lowest_low(low, window=2)
    
    np.testing.assert_almost_equal(hh.iloc[1], 15.0)
    np.testing.assert_almost_equal(hh.iloc[2], 15.0)
    np.testing.assert_almost_equal(hh.iloc[3], 12.0)
    
    np.testing.assert_almost_equal(ll.iloc[1], 5.0)
    np.testing.assert_almost_equal(ll.iloc[2], 4.0)
    np.testing.assert_almost_equal(ll.iloc[3], 4.0)
