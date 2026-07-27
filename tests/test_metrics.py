import numpy as np
import pandas as pd
from qprp.analytics.metrics import (
    total_return,
    cagr,
    annualized_volatility,
    sharpe_ratio,
    sortino_ratio,
    maximum_drawdown,
    calmar_ratio
)

def test_total_return():
    # +10%, -10%, +20%
    # 1.10 * 0.90 * 1.20 = 1.188 => +18.8%
    returns = pd.Series([0.10, -0.10, 0.20])
    tr = total_return(returns)
    np.testing.assert_almost_equal(tr, 0.188)

def test_cagr():
    # 252 periods (1 year) of exactly 0.001 daily return
    # Total return = 1.001^252 - 1
    returns = pd.Series([0.001] * 252)
    result = cagr(returns, periods_per_year=252)
    expected = (1.001 ** 252) - 1.0
    np.testing.assert_almost_equal(result, expected)

def test_annualized_volatility():
    # Vol of [0.01, -0.01, 0.01, -0.01]
    # mean = 0
    # var (ddof=1) = ((0.01)^2 * 4) / 3 = 0.0004 / 3 = 0.0001333...
    # std = sqrt(0.0001333...) = 0.011547...
    # ann_vol = std * sqrt(252) = 0.011547 * 15.8745 = 0.183303...
    returns = pd.Series([0.01, -0.01, 0.01, -0.01])
    vol = annualized_volatility(returns, periods_per_year=252)
    
    std = np.std([0.01, -0.01, 0.01, -0.01], ddof=1)
    expected = std * np.sqrt(252)
    np.testing.assert_almost_equal(vol, expected)

def test_sharpe_ratio():
    returns = pd.Series([0.01, -0.01, 0.02, -0.005])
    # rf = 0
    # mean = 0.00375
    # std (ddof=1) = 0.01314977
    # sharpe = (0.00375 / 0.01314977) * sqrt(252) = 0.28517 * 15.8745 = 4.5269
    result = sharpe_ratio(returns, risk_free_rate=0.0, periods_per_year=252)
    
    mean_ret = np.mean([0.01, -0.01, 0.02, -0.005])
    std_ret = np.std([0.01, -0.01, 0.02, -0.005], ddof=1)
    expected = (mean_ret / std_ret) * np.sqrt(252)
    np.testing.assert_almost_equal(result, expected)

def test_sortino_ratio():
    returns = pd.Series([0.01, -0.01, 0.02, -0.005])
    # downside returns: [-0.01, -0.005]
    # downside variance: ((-0.01)^2 + (-0.005)^2 + 0 + 0) / 4 = (0.0001 + 0.000025) / 4 = 0.00003125
    # downside std = sqrt(0.00003125) = 0.00559017
    # mean return = 0.00375
    # sortino = (0.00375 / 0.00559017) * sqrt(252) = 0.6708 * 15.8745 = 10.6488
    result = sortino_ratio(returns, risk_free_rate=0.0, periods_per_year=252)
    
    downside_returns = np.array([0, -0.01, 0, -0.005])
    downside_std = np.sqrt(np.mean(downside_returns ** 2))
    expected = (np.mean(returns) / downside_std) * np.sqrt(252)
    np.testing.assert_almost_equal(result, expected)

def test_maximum_drawdown():
    # +10%, -20%, +10%
    # cum = 1.1, 0.88, 0.968
    # peak = 1.1, 1.1, 1.1
    # dd = 0, (1.1 - 0.88)/1.1 = 0.22/1.1 = 0.2, (1.1 - 0.968)/1.1 = 0.12
    # max_dd = 0.2 (20%)
    returns = pd.Series([0.10, -0.20, 0.10])
    dd = maximum_drawdown(returns)
    np.testing.assert_almost_equal(dd, 0.20)

def test_calmar_ratio():
    # 252 periods of 0.001 daily return, then one -0.10 drop.
    # Total returns len = 253.
    returns = [0.001] * 252 + [-0.10]
    returns = pd.Series(returns)
    
    # max_dd should be exactly 0.10 since it dropped 10% from the peak at day 252.
    ann_ret = cagr(returns, periods_per_year=252)
    expected_calmar = ann_ret / 0.10
    
    result = calmar_ratio(returns, periods_per_year=252)
    np.testing.assert_almost_equal(result, expected_calmar)
