import numpy as np
import pandas as pd
import warnings

def _clean_returns(returns: pd.Series) -> pd.Series:
    """Removes NaNs from returns for metric calculations."""
    return returns.dropna()

def total_return(returns: pd.Series) -> float:
    """
    Calculates the total return from a series of periodic returns.
    Formula: product(1 + r) - 1
    """
    ret = _clean_returns(returns)
    if len(ret) == 0:
        return 0.0
    return float(np.prod(1.0 + ret) - 1.0)

def cagr(returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Compound Annual Growth Rate (CAGR).
    Formula: (Final Value / Initial Value)^(1 / Years) - 1
    where Final / Initial = 1 + total_return, Years = N / periods_per_year.
    """
    ret = _clean_returns(returns)
    if len(ret) == 0:
        return 0.0
    total = total_return(ret)
    years = len(ret) / periods_per_year
    return float((1.0 + total) ** (1.0 / years) - 1.0)

annualized_return = cagr  # Alias for CAGR

def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Annualized Volatility.
    Formula: std(returns) * sqrt(periods_per_year)
    Uses sample standard deviation (ddof=1).
    """
    ret = _clean_returns(returns)
    if len(ret) < 2:
        return 0.0
    return float(ret.std(ddof=1) * np.sqrt(periods_per_year))

def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
    """
    Sharpe Ratio.
    Formula: mean(excess_returns) / std(excess_returns) * sqrt(periods_per_year)
    """
    ret = _clean_returns(returns)
    if len(ret) < 2:
        return np.nan
        
    # Adjust risk-free rate to the period frequency for exactness
    # (1 + r_annual)^(1/periods) - 1
    rf_period = (1.0 + risk_free_rate) ** (1.0 / periods_per_year) - 1.0
    excess_returns = ret - rf_period
    
    std_excess = excess_returns.std(ddof=1)
    if std_excess == 0:
        return np.nan
        
    return float(np.mean(excess_returns) / std_excess * np.sqrt(periods_per_year))

def sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
    """
    Sortino Ratio.
    Formula: mean(excess_returns) / downside_std * sqrt(periods_per_year)
    Downside std is calculated as sqrt(mean(min(excess_returns, 0)^2)).
    """
    ret = _clean_returns(returns)
    if len(ret) < 2:
        return np.nan
        
    rf_period = (1.0 + risk_free_rate) ** (1.0 / periods_per_year) - 1.0
    excess_returns = ret - rf_period
    
    downside_returns = excess_returns.clip(upper=0.0)
    downside_std = np.sqrt(np.mean(downside_returns ** 2))
    
    if downside_std == 0:
        return np.nan
        
    return float(np.mean(excess_returns) / downside_std * np.sqrt(periods_per_year))

def maximum_drawdown(returns: pd.Series) -> float:
    """
    Maximum Drawdown.
    Formula: max((peak - current) / peak)
    where peak is the cumulative maximum of the cumulative return series.
    Returns a positive float (e.g., 0.20 for a 20% drawdown).
    """
    ret = _clean_returns(returns)
    if len(ret) == 0:
        return 0.0
        
    cum_returns = (1.0 + ret).cumprod()
    peak = cum_returns.cummax()
    drawdown = (peak - cum_returns) / peak
    return float(drawdown.max())

def calmar_ratio(returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Calmar Ratio.
    Formula: annualized_return / maximum_drawdown
    """
    ann_ret = cagr(returns, periods_per_year)
    max_dd = maximum_drawdown(returns)
    
    if max_dd == 0:
        return np.nan
        
    return float(ann_ret / max_dd)
