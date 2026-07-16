import numpy as np
import pandas as pd
import empyrical as emp

def higher_calmar_ratio_strategy_nifty(df_prices, ema_fast=8, ema_slow=21, rsi_period=14, atr_period=14, stop_atr_mult=2.0):
    """
    Multi-factor NIFTY strategy with EMA momentum, RSI mean-reversion, volatility targeting, and ATR-based stop-loss.
    Returns DataFrame with strategy returns and metrics.
    """
    df = df_prices.copy()
    df['EMA_fast'] = df['NIFTY'].ewm(span=ema_fast, adjust=False).mean()
    df['EMA_slow'] = df['NIFTY'].ewm(span=ema_slow, adjust=False).mean()
    df['RSI'] = compute_rsi(df['NIFTY'], rsi_period)
    df['ATR'] = compute_atr(df['NIFTY'], atr_period)
    # --- Signals ---
    df['Signal_EMA'] = np.where(df['EMA_fast'] > df['EMA_slow'], 1, -1)
    df['Signal_RSI'] = np.where(df['RSI'] < 30, 1, np.where(df['RSI'] > 70, -1, 0))
    df['Signal'] = df['Signal_EMA'] + df['Signal_RSI']
    df['Signal'] = np.where(df['Signal'] > 0, 1, np.where(df['Signal'] < 0, -1, 0))
    # --- Volatility targeting ---
    target_vol = 0.13 / np.sqrt(252)
    df['vol'] = df['NIFTY'].pct_change().rolling(20).std()
    df['leverage'] = target_vol / (df['vol'] + 1e-8)
    df['leverage'] = np.clip(df['leverage'], 0, 2)
    # --- Position and Returns ---
    df['Position'] = df['Signal'].shift(1) * df['leverage'].shift(1)
    df['Returns'] = df['NIFTY'].pct_change()
    df['Strategy_Returns'] = df['Position'] * df['Returns']
    # --- Slippage and Transaction Costs ---
    brokerage_and_tax_per_leg = 0.0005  # 0.05% per leg (buy/sell)
    trade_change = df['Position'].diff().abs().fillna(0)
    total_brokerage_tax = (brokerage_and_tax_per_leg * trade_change).sum()
    print(f"[NIFTY] Total brokerage+tax cost applied: {total_brokerage_tax:.6f}")
    df['Strategy_Returns'] -= brokerage_and_tax_per_leg * trade_change
    # --- ATR-based Stop-Loss ---
    df['Stop'] = df['NIFTY'] - stop_atr_mult * df['ATR'] * df['Position']
    stop_triggered = np.where((df['Position'] > 0) & (df['NIFTY'] < df['Stop']), 1,
                              np.where((df['Position'] < 0) & (df['NIFTY'] > df['Stop']), 1, 0))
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

def run_nifty_high_calmar_strategy():
    """
    Example runner for Nifty Calmar strategy.
    Usage: Load your own Nifty data as a DataFrame with a 'NIFTY' column and Date index.
    """
    # Example usage (uncomment and replace with your data):
    # df_prices = pd.read_csv('your_nifty_data.csv', parse_dates=['Date'], index_col='Date')
    # df_result, metrics = higher_calmar_ratio_strategy_nifty(df_prices)
    # print("Nifty Strategy Performance Metrics:")
    # print(f"CAGR: {metrics['CAGR']:.4f}")
    # print(f"Max Drawdown: {metrics['Max Drawdown']:.4f}")
    # print(f"Sharpe Ratio: {metrics['Sharpe Ratio']:.4f}")
    # print(f"Calmar Ratio: {metrics['Calmar Ratio']:.4f}")
    pass

if __name__ == "__main__":
    run_nifty_high_calmar_strategy()
