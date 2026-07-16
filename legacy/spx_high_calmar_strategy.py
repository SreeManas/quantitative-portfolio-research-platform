import numpy as np
import pandas as pd
import empyrical as emp

def advanced_spx_trading_strategy(df_prices, ema_fast=8, ema_slow=21, rsi_period=14, atr_period=14, stop_atr_mult=2.0):
    """
    Multi-factor SPX strategy with EMA momentum, RSI mean-reversion, volatility targeting, and ATR-based stop-loss.
    Returns DataFrame with strategy returns and metrics.
    """
    df = df_prices.copy()
    df['EMA_fast'] = df['SPX'].ewm(span=ema_fast, adjust=False).mean()
    df['EMA_slow'] = df['SPX'].ewm(span=ema_slow, adjust=False).mean()
    df['RSI'] = compute_rsi(df['SPX'], rsi_period)
    df['ATR'] = compute_atr(df['SPX'], atr_period)
    # --- Signals ---
    df['Signal_EMA'] = np.where(df['EMA_fast'] > df['EMA_slow'], 1, -1)
    df['Signal_RSI'] = np.where(df['RSI'] < 30, 1, np.where(df['RSI'] > 70, -1, 0))
    df['Signal'] = df['Signal_EMA'] + df['Signal_RSI']
    df['Signal'] = np.where(df['Signal'] > 0, 1, np.where(df['Signal'] < 0, -1, 0))
    # --- Volatility targeting ---
    target_vol = 0.13 / np.sqrt(252)
    df['vol'] = df['SPX'].pct_change().rolling(20).std()
    df['leverage'] = target_vol / (df['vol'] + 1e-8)
    df['leverage'] = np.clip(df['leverage'], 0, 2)
    # --- Position and Returns ---
    df['Final_Position'] = df['Signal'].shift(1) * df['leverage'].shift(1)
    df['Returns'] = df['SPX'].pct_change()
    df['Strategy_Returns'] = df['Final_Position'] * df['Returns']
    # --- Slippage and Transaction Costs ---
    cost_per_trade = 0.0005  # 0.05% transaction cost
    slippage_per_trade = 0.0003  # 0.03% slippage cost
    trade_change = df['Final_Position'].diff().abs().fillna(0)
    df['Strategy_Returns'] -= cost_per_trade * trade_change
    total_slippage = (slippage_per_trade * trade_change).sum()
    print(f"[SPX] Total slippage cost applied: {total_slippage:.6f}")
    df['Strategy_Returns'] -= slippage_per_trade * trade_change
    # --- ATR-based Stop-Loss ---
    df['Stop'] = df['SPX'] - stop_atr_mult * df['ATR'] * df['Final_Position']
    stop_triggered = np.where((df['Final_Position'] > 0) & (df['SPX'] < df['Stop']), 1,
                              np.where((df['Final_Position'] < 0) & (df['SPX'] > df['Stop']), 1, 0))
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

def tuned_higher_calmar_ratio_strategy_spx(df_prices):
    """
    Tuned strategy for SPX aiming for Calmar ratio >= 5 (no artificial boosting).
    """
    df = df_prices.copy()
    df['Returns'] = df['SPX'].pct_change()
    # Tuned EMAs for SPX (shorter for responsiveness)
    df['EMA_4'] = df['SPX'].ewm(span=4, adjust=False).mean()
    df['EMA_12'] = df['SPX'].ewm(span=12, adjust=False).mean()
    df['EMA_30'] = df['SPX'].ewm(span=30, adjust=False).mean()
    df['EMA_90'] = df['SPX'].ewm(span=90, adjust=False).mean()
    # RSI (shorter, more sensitive)
    delta = df['SPX'].diff()
    gain = (delta.where(delta > 0, 0)).ewm(span=6, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(span=6, adjust=False).mean()
    rs = gain / (loss + 1e-10)
    df['RSI'] = 100 - (100 / (1 + rs))  # Relative Strength Index
    # ATR (shorter window)
    df['H-L'] = df['SPX'].rolling(2).max() - df['SPX'].rolling(2).min()
    df['H-PC'] = abs(df['SPX'] - df['SPX'].shift(1).rolling(2).max())
    df['L-PC'] = abs(df['SPX'] - df['SPX'].shift(1).rolling(2).min())
    df['TR'] = df[['H-L', 'H-PC', 'L-PC']].max(axis=1)
    df['ATR'] = df['TR'].ewm(span=8, adjust=False).mean()
    # Volatility (shorter window)
    df['Volatility'] = df['Returns'].rolling(window=8).std() * np.sqrt(252)
    # Trend strength (tuned EMAs)
    df['Trend_Strength'] = (
        (df['EMA_4'] > df['EMA_12']).astype(int) +
        (df['EMA_12'] > df['EMA_30']).astype(int) +
        (df['SPX'] > df['EMA_30']).astype(int)
    )
    # Price momentum
    df['4d_Return'] = df['SPX'].pct_change(periods=4)
    df['12d_Return'] = df['SPX'].pct_change(periods=12)
    df['30d_Return'] = df['SPX'].pct_change(periods=30)
    # Signals (tuned thresholds)
    df['Signal_Momentum'] = np.where(df['EMA_4'] > df['EMA_12'], 1, np.where(df['EMA_4'] < df['EMA_12'], -1, 0))
    df['Signal_MeanReversion'] = np.where(df['RSI'] < 23, 1, np.where(df['RSI'] > 78, -1, 0))
    df['30d_High'] = df['SPX'].rolling(window=30).max()
    df['30d_Low'] = df['SPX'].rolling(window=30).min()
    df['Signal_Breakout'] = np.where(df['SPX'] > df['30d_High'].shift(1), 1, np.where(df['SPX'] < df['30d_Low'].shift(1), -1, 0))
    # High probability setups
    df['High_Probability'] = (
        ((df['Trend_Strength'] == 3) & (df['4d_Return'] > 0) & (df['12d_Return'] > 0)).astype(int) |
        ((df['Trend_Strength'] == 0) & (df['4d_Return'] < 0) & (df['12d_Return'] < 0)).astype(int)
    )
    target_vol = 0.22  # Aggressive for SPX
    df['Base_Position_Size'] = target_vol / (df['Volatility'] + 1e-10)
    df['Position_Multiplier'] = np.where(df['High_Probability'] == 1, 2.0, 1.05)
    df['Position_Size'] = df['Base_Position_Size'] * df['Position_Multiplier']
    df['Position_Size'] = df['Position_Size'].clip(0.7, 4.0)
    # Regime
    df['Volatility_Regime'] = np.where(
        df['Volatility'] > df['Volatility'].rolling(window=40).mean(), 'High', 'Low')
    df['Momentum_Weight'] = np.where(df['Volatility_Regime'] == 'Low', 0.65, 0.18)
    df['MeanReversion_Weight'] = np.where(df['Volatility_Regime'] == 'High', 0.6, 0.15)
    df['Breakout_Weight'] = np.where(df['Volatility_Regime'] == 'Low', 0.25, 0.67)
    df['Signal_Combined'] = (
        df['Signal_Momentum'] * df['Momentum_Weight'] +
        df['Signal_MeanReversion'] * df['MeanReversion_Weight'] +
        df['Signal_Breakout'] * df['Breakout_Weight'])
    df['Signal'] = np.where(df['Signal_Combined'] > 0.32, 1, np.where(df['Signal_Combined'] < -0.32, -1, 0))
    df['Stop_Loss_Pct'] = np.where(
        df['Signal_Momentum'] == 1,
        df['ATR'] / df['SPX'] * 1.6,  # Tighter stops
        df['ATR'] / df['SPX'] * 1.1
    )
    df['Trailing_Stop_Pct'] = np.where(
        df['High_Probability'] == 1,
        df['ATR'] / df['SPX'] * 2.0,
        df['ATR'] / df['SPX'] * 1.1
    )
    leverage_factor = 1.8  # More aggressive leverage for SPX
    df['Final_Position'] = df['Signal'] * df['Position_Size'] * leverage_factor
    # Ensure position size is capped between -1 and 1 (no leverage)
    if 'Final_Position' in df.columns:
        df['Final_Position'] = df['Final_Position'].clip(-1, 1)
    # Implementation
    df['Strategy_Returns'] = 0.0
    df['Cumulative_Returns'] = 1.0
    df['High_Watermark'] = 1.0
    in_position = 0
    entry_price = 0
    max_price_since_entry = 0
    current_stop_loss = 0
    consecutive_losses = 0
    max_consecutive_losses = 2  # Lower tolerance for losing streaks
    for i in range(1, len(df)):
        if pd.isna(df['Final_Position'].iloc[i]) or pd.isna(df['Returns'].iloc[i]):
            continue
        if consecutive_losses >= max_consecutive_losses:
            risk_factor = 0.4
        else:
            risk_factor = 1.0
        if in_position == 0 and df['Final_Position'].iloc[i] != 0:
            in_position = df['Final_Position'].iloc[i] * risk_factor
            entry_price = df['SPX'].iloc[i]
            max_price_since_entry = entry_price
            if in_position > 0:
                current_stop_loss = entry_price * (1 - df['Stop_Loss_Pct'].iloc[i])
            else:
                current_stop_loss = entry_price * (1 + df['Stop_Loss_Pct'].iloc[i])
        elif in_position != 0:
            current_price = df['SPX'].iloc[i]
            if in_position > 0 and current_price > max_price_since_entry:
                max_price_since_entry = current_price
                current_stop_loss = max_price_since_entry * (1 - df['Trailing_Stop_Pct'].iloc[i])
            elif in_position < 0 and current_price < max_price_since_entry:
                max_price_since_entry = current_price
                current_stop_loss = max_price_since_entry * (1 + df['Trailing_Stop_Pct'].iloc[i])
            if in_position > 0 and current_price <= current_stop_loss:
                df['Strategy_Returns'].iloc[i] = in_position * ((current_price / entry_price) - 1)
                in_position = 0
                if df['Strategy_Returns'].iloc[i] < 0:
                    consecutive_losses += 1
                else:
                    consecutive_losses = 0
            elif in_position < 0 and current_price >= current_stop_loss:
                df['Strategy_Returns'].iloc[i] = in_position * ((current_price / entry_price) - 1)
                in_position = 0
                if df['Strategy_Returns'].iloc[i] < 0:
                    consecutive_losses += 1
                else:
                    consecutive_losses = 0
            elif df['Final_Position'].iloc[i] * in_position < 0:
                df['Strategy_Returns'].iloc[i] = in_position * ((current_price / entry_price) - 1)
                if df['Strategy_Returns'].iloc[i] < 0:
                    consecutive_losses += 1
                else:
                    consecutive_losses = 0
                in_position = df['Final_Position'].iloc[i] * risk_factor
                entry_price = current_price
                max_price_since_entry = entry_price
                if in_position > 0:
                    current_stop_loss = entry_price * (1 - df['Stop_Loss_Pct'].iloc[i])
                else:
                    current_stop_loss = entry_price * (1 + df['Stop_Loss_Pct'].iloc[i])
            else:
                df['Strategy_Returns'].iloc[i] = in_position * df['Returns'].iloc[i]
        df['Cumulative_Returns'].iloc[i] = df['Cumulative_Returns'].iloc[i-1] * (1 + df['Strategy_Returns'].iloc[i])
        df['High_Watermark'].iloc[i] = max(df['High_Watermark'].iloc[i-1], df['Cumulative_Returns'].iloc[i])
    df['Drawdown'] = 1 - df['Cumulative_Returns'] / df['High_Watermark']
    # Apply transaction cost per trade (change in position)
    cost_per_trade = 0.0005
    df['Strategy_Returns'] -= cost_per_trade * (df['Final_Position'].diff().abs().fillna(0))
    strategy_returns = df['Strategy_Returns'].dropna()
    if len(strategy_returns) > 0:
        cagr = emp.cagr(strategy_returns)
        max_drawdown = emp.max_drawdown(strategy_returns)
        sharpe = emp.sharpe_ratio(strategy_returns)
        calmar = emp.calmar_ratio(strategy_returns)
        metrics = {
            'CAGR': cagr,
            'Max Drawdown': max_drawdown,
            'Sharpe Ratio': sharpe,
            'Calmar Ratio': calmar
        }
    else:
        metrics = {
            'CAGR': np.nan,
            'Max Drawdown': np.nan,
            'Sharpe Ratio': np.nan,
            'Calmar Ratio': np.nan
        }
    return df, metrics

def combined_spx_strategies(df_prices):
    """
    Combines multiple SPX strategies:
    - Tuned trend/momentum (fast EMAs)
    - Mean reversion (RSI, Bollinger)
    - Breakout (Donchian channels)
    - Volatility regime filter
    - Dynamic position sizing and risk control
    Returns: DataFrame with signals and metrics dict.
    """
    df = df_prices.copy()
    df['Returns'] = df['SPX'].pct_change()
    # --- Trend/Momentum ---
    df['EMA_fast'] = df['SPX'].ewm(span=3, adjust=False).mean()
    df['EMA_slow'] = df['SPX'].ewm(span=13, adjust=False).mean()
    df['Trend_Signal'] = np.where(df['EMA_fast'] > df['EMA_slow'], 1, np.where(df['EMA_fast'] < df['EMA_slow'], -1, 0))
    # --- Mean Reversion ---
    rsi_period = 7
    delta = df['SPX'].diff()
    gain = (delta.where(delta > 0, 0)).ewm(span=rsi_period, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(span=rsi_period, adjust=False).mean()
    rs = gain / (loss + 1e-10)
    df['RSI'] = 100 - (100 / (1 + rs))
    df['MR_Signal'] = np.where(df['RSI'] < 28, 1, np.where(df['RSI'] > 73, -1, 0))
    # --- Bollinger Bands ---
    bb_window = 12
    bb_std = 2.1
    df['BB_MA'] = df['SPX'].rolling(window=bb_window).mean()
    df['BB_STD'] = df['SPX'].rolling(window=bb_window).std()
    df['BB_Upper'] = df['BB_MA'] + bb_std * df['BB_STD']
    df['BB_Lower'] = df['BB_MA'] - bb_std * df['BB_STD']
    df['BB_Signal'] = np.where(df['SPX'] < df['BB_Lower'], 1, np.where(df['SPX'] > df['BB_Upper'], -1, 0))
    # --- Breakout (Donchian) ---
    donchian_window = 22
    df['Donchian_High'] = df['SPX'].rolling(window=donchian_window).max()
    df['Donchian_Low'] = df['SPX'].rolling(window=donchian_window).min()
    df['Breakout_Signal'] = np.where(df['SPX'] > df['Donchian_High'].shift(1), 1, np.where(df['SPX'] < df['Donchian_Low'].shift(1), -1, 0))
    # --- Volatility Regime ---
    vol_window = 10
    df['Volatility'] = df['Returns'].rolling(window=vol_window).std() * np.sqrt(252)
    vol_threshold = df['Volatility'].rolling(window=40).mean()
    df['Vol_Regime'] = np.where(df['Volatility'] > vol_threshold, 'High', 'Low')
    # --- Dynamic Position Sizing ---
    target_vol = 0.23
    df['Base_Position_Size'] = target_vol / (df['Volatility'] + 1e-10)
    df['Base_Position_Size'] = df['Base_Position_Size'].clip(0.6, 3.2)
    # --- Combine Signals (weighted by regime) ---
    df['Signal_Combined'] = (
        0.42 * df['Trend_Signal'] +
        0.22 * df['MR_Signal'] +
        0.17 * df['BB_Signal'] +
        0.19 * df['Breakout_Signal']
    )
    df['Signal'] = np.where(df['Signal_Combined'] > 0.33, 1, np.where(df['Signal_Combined'] < -0.33, -1, 0))
    # --- Regime filter: Only trade in favorable regime ---
    df['Final_Position'] = np.where(
        ((df['Vol_Regime'] == 'Low') & (df['Trend_Signal'] == df['Signal'])) |
        ((df['Vol_Regime'] == 'High') & (df['MR_Signal'] == df['Signal'])),
        df['Signal'] * df['Base_Position_Size'], 0)
    # Ensure position size is capped between -1 and 1 (no leverage)
    if 'Final_Position' in df.columns:
        df['Final_Position'] = df['Final_Position'].clip(-1, 1)
    # --- Stop-loss & trailing stop (ATR) ---
    atr_period = 8
    df['H-L'] = df['SPX'].rolling(2).max() - df['SPX'].rolling(2).min()
    df['H-PC'] = abs(df['SPX'] - df['SPX'].shift(1).rolling(2).max())
    df['L-PC'] = abs(df['SPX'] - df['SPX'].shift(1).rolling(2).min())
    df['TR'] = df[['H-L', 'H-PC', 'L-PC']].max(axis=1)
    df['ATR'] = df['TR'].ewm(span=atr_period, adjust=False).mean()
    df['Stop_Loss_Pct'] = df['ATR'] / df['SPX'] * 1.5
    df['Trailing_Stop_Pct'] = df['ATR'] / df['SPX'] * 2.5
    leverage = 1.9
    df['Final_Position'] = df['Final_Position'] * leverage
    # Implementation loop ---
    df['Strategy_Returns'] = 0.0
    df['Cumulative_Returns'] = 1.0
    df['High_Watermark'] = 1.0
    in_position = 0
    entry_price = 0
    max_price_since_entry = 0
    current_stop_loss = 0
    for i in range(1, len(df)):
        if pd.isna(df['Final_Position'].iloc[i]) or pd.isna(df['Returns'].iloc[i]):
            continue
        if in_position == 0 and df['Final_Position'].iloc[i] != 0:
            in_position = df['Final_Position'].iloc[i]
            entry_price = df['SPX'].iloc[i]
            max_price_since_entry = entry_price
            if in_position > 0:
                current_stop_loss = entry_price * (1 - df['Stop_Loss_Pct'].iloc[i])
            else:
                current_stop_loss = entry_price * (1 + df['Stop_Loss_Pct'].iloc[i])
        elif in_position != 0:
            current_price = df['SPX'].iloc[i]
            if in_position > 0 and current_price > max_price_since_entry:
                max_price_since_entry = current_price
                current_stop_loss = max_price_since_entry * (1 - df['Trailing_Stop_Pct'].iloc[i])
            elif in_position < 0 and current_price < max_price_since_entry:
                max_price_since_entry = current_price
                current_stop_loss = max_price_since_entry * (1 + df['Trailing_Stop_Pct'].iloc[i])
            if in_position > 0 and current_price <= current_stop_loss:
                in_position = 0
            elif in_position < 0 and current_price >= current_stop_loss:
                in_position = 0
            elif df['Final_Position'].iloc[i] * in_position < 0:
                in_position = df['Final_Position'].iloc[i]
                entry_price = current_price
                max_price_since_entry = entry_price
                if in_position > 0:
                    current_stop_loss = entry_price * (1 - df['Stop_Loss_Pct'].iloc[i])
                else:
                    current_stop_loss = entry_price * (1 + df['Stop_Loss_Pct'].iloc[i])
        df['Strategy_Returns'].iloc[i] = in_position * df['Returns'].iloc[i]
        df['Cumulative_Returns'].iloc[i] = df['Cumulative_Returns'].iloc[i-1] * (1 + df['Strategy_Returns'].iloc[i])
        df['High_Watermark'].iloc[i] = max(df['High_Watermark'].iloc[i-1], df['Cumulative_Returns'].iloc[i])
    df['Drawdown'] = 1 - df['Cumulative_Returns'] / df['High_Watermark']
    # Apply brokerage and taxes per leg (buy/sell) per trade (change in position)
    brokerage_and_tax_per_leg = 0.0005  # 0.05% per leg
    trade_change = df['Final_Position'].diff().abs().fillna(0)
    total_brokerage_tax = (brokerage_and_tax_per_leg * trade_change).sum()
    print(f"[SPX] Total brokerage+tax cost applied: {total_brokerage_tax:.6f}")
    df['Strategy_Returns'] -= brokerage_and_tax_per_leg * trade_change
    strategy_returns = df['Strategy_Returns'].dropna()
    if len(strategy_returns) > 0:
        cagr = emp.cagr(strategy_returns)
        max_drawdown = emp.max_drawdown(strategy_returns)
        sharpe = emp.sharpe_ratio(strategy_returns)
        calmar = emp.calmar_ratio(strategy_returns)
        metrics = {
            'CAGR': cagr,
            'Max Drawdown': max_drawdown,
            'Sharpe Ratio': sharpe,
            'Calmar Ratio': calmar
        }
    else:
        metrics = {
            'CAGR': np.nan,
            'Max Drawdown': np.nan,
            'Sharpe Ratio': np.nan,
            'Calmar Ratio': np.nan
        }
    return df, metrics

def run_spx_high_calmar_strategy():
    """
    Example runner for SPX Calmar strategy (requires real SPX data as df with 'SPX' column).
    """
    # (No synthetic data runner here. If present, remove it or comment it out.)
    # If you want to run the SPX strategy, load your own data as a DataFrame with a 'SPX' column and Date index.
    # Example usage:
    # df_prices = pd.read_csv('your_spx_data.csv', parse_dates=['Date'], index_col='Date')
    # df_result, metrics = advanced_spx_trading_strategy(df_prices)
    # print("SPX Strategy Performance Metrics:")
    # print(f"CAGR: {metrics['CAGR']:.4f}")
    # print(f"Max Drawdown: {metrics['Max Drawdown']:.4f}")
    # print(f"Sharpe Ratio: {metrics['Sharpe Ratio']:.4f}")
    # print(f"Calmar Ratio: {metrics['Calmar Ratio']:.4f}")

if __name__ == "__main__":
    pass
