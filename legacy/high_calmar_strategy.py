import numpy as np
import pandas as pd
import empyrical as emp

def advanced_gold_trading_strategy(df_prices, lookback_periods=[20, 50, 200], rsi_period=14, atr_period=14, stop_atr_mult=2.0):
    """
    Multi-factor Gold strategy with momentum, mean-reversion, volatility targeting, and ATR-based stop-loss.
    Returns DataFrame with strategy returns and metrics.
    """
    df = df_prices.copy()
    # --- Indicators ---
    df['MA_fast'] = df['GOLD'].rolling(lookback_periods[0]).mean()
    df['MA_slow'] = df['GOLD'].rolling(lookback_periods[2]).mean()
    df['RSI'] = compute_rsi(df['GOLD'], rsi_period)
    df['ATR'] = compute_atr(df['GOLD'], atr_period)
    # --- Signals ---
    df['Signal_MA'] = np.where(df['MA_fast'] > df['MA_slow'], 1, -1)
    df['Signal_RSI'] = np.where(df['RSI'] < 30, 1, np.where(df['RSI'] > 70, -1, 0))
    df['Signal'] = df['Signal_MA'] + df['Signal_RSI']
    df['Signal'] = np.where(df['Signal'] > 0, 1, np.where(df['Signal'] < 0, -1, 0))
    # --- Volatility targeting ---
    target_vol = 0.12 / np.sqrt(252)
    df['vol'] = df['GOLD'].pct_change().rolling(20).std()
    df['leverage'] = target_vol / (df['vol'] + 1e-8)
    df['leverage'] = np.clip(df['leverage'], 0, 2)
    # --- Position and Returns ---
    df['Position'] = df['Signal'].shift(1) * df['leverage'].shift(1)
    df['Returns'] = df['GOLD'].pct_change()
    df['Strategy_Returns'] = df['Position'] * df['Returns']
    # --- Slippage and Transaction Costs ---
    brokerage_and_tax_per_leg = 0.0005  # 0.05% per leg (buy/sell)
    trade_change = df['Position'].diff().abs().fillna(0)
    total_brokerage_tax = (brokerage_and_tax_per_leg * trade_change).sum()
    print(f"[GOLD] Total brokerage+tax cost applied: {total_brokerage_tax:.6f}")
    df['Strategy_Returns'] -= brokerage_and_tax_per_leg * trade_change
    # --- ATR-based Stop-Loss ---
    df['Stop'] = df['GOLD'] - stop_atr_mult * df['ATR'] * df['Position']
    stop_triggered = np.where((df['Position'] > 0) & (df['GOLD'] < df['Stop']), 1,
                              np.where((df['Position'] < 0) & (df['GOLD'] > df['Stop']), 1, 0))
    df['Strategy_Returns'] = np.where(stop_triggered, 0, df['Strategy_Returns'])
    # --- Metrics ---
    metrics = {
        'CAGR': emp.cagr(df['Strategy_Returns'].dropna()),
        'Max Drawdown': emp.max_drawdown(df['Strategy_Returns'].dropna()),
        'Sharpe Ratio': emp.sharpe_ratio(df['Strategy_Returns'].dropna()),
        'Calmar Ratio': emp.calmar_ratio(df['Strategy_Returns'].dropna())
    }
    return df, metrics

def compute_rsi(series, period=14):
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    roll_up = up.rolling(period).mean()
    roll_down = down.rolling(period).mean()
    rs = roll_up / (roll_down + 1e-8)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def compute_atr(series, period=14):
    high = series.rolling(2).max()
    low = series.rolling(2).min()
    close = series
    tr = np.maximum(high - low, np.abs(high - close.shift()), np.abs(low - close.shift()))
    atr = tr.rolling(period).mean()
    return atr
