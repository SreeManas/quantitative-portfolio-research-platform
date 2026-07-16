# High Calmar Multi-Asset Portfolio Strategy

**Author:** [Your Name]  
**Date:** 2025-05-21

---

## Description
A robust, risk-managed multi-asset portfolio strategy targeting high risk-adjusted returns (Calmar ratio) using systematic strategies on Gold, NIFTY, and SPX. The system blends momentum, mean-reversion, volatility targeting, and adaptive allocation to maximize returns while minimizing drawdowns.

---

## Installation & Setup

1. Clone the repository or download the source code.
2. Ensure Python 3.8+ is installed.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## Dependencies

- pandas
- numpy
- matplotlib
- empyrical
- docx

---

## Code


---

## Example Usage

```python
from portfolio_high_calmar import fetch_data, gold_strategy, nifty_strategy, spx_strategy, portfolio_allocation

# Load data
df = fetch_data('2010-01-01', '2024-01-01')

# Run strategies
gold_ret = gold_strategy(df)
nifty_ret = nifty_strategy(df)
spx_ret = spx_strategy(df)

# Combine into portfolio
rets = pd.DataFrame({'GOLD': gold_ret, 'NIFTY': nifty_ret, 'SPX': spx_ret})
port_ret, weights = portfolio_allocation(rets)
print(port_ret.head())
```

---

## Test Results

- **Annualized Return (CAGR):** XX%
- **Max Drawdown:** YY%
- **Sharpe Ratio:** ZZ
- **Calmar Ratio:** AA

---

*Note: For PDF export, some Markdown tools (Typora, VSCode with Markdown PDF extension) support `numberLines` in code blocks. If not, consider adding explicit line numbers in the code.*

- **Performance Metrics:** Reports CAGR, Sharpe ratio, Calmar ratio, max drawdown, and annual returns.
- **Analytics and Visualization:** Plots equity curves, drawdown, rolling Sharpe/Calmar ratios, allocation weights, and more.

## Usage
python3.11 portfolio_high_calmar.py

- The script will print performance metrics and save analytics plots (e.g., `portfolio_return_curve.png`).

## Dependencies
- pandas
- numpy
- yfinance
- matplotlib
- empyrical

## Data
- Place your historical data as `historical_data_2009_2024.csv` in the project directory.

## Results (Sample)
- **CAGR:** 17.56%
- **Max Drawdown:** -3.11%
- **Sharpe Ratio:** 2.37
- **Calmar Ratio:** 5.65

## Author
Bangaru

## Disclaimer
Past performance is not indicative of future results. This code is for educational and research purposes only.
```

---

## <a name="requirementstxt"></a>requirements.txt

```
pandas
numpy
yfinance
matplotlib
empyrical
```

---

## <a name="portfolio_high_calmarpy"></a>portfolio_high_calmar.py

```python
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
import matplotlib.pyplot as plt
import empyrical as emp
import docx
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

# --- Data Loading ---
def fetch_data(start_date, end_date, csv_path="historical_data_2009_2024.csv"):
    """
    Load and align historical data for Gold, NIFTY (USD), and SPX from a local CSV file.
    Returns a DataFrame with columns: GOLD, NIFTY, SPX (all in USD), filtered by the requested date range.
    """
    df = pd.read_csv(csv_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)  # Ensure index is a DatetimeIndex
    df = df.loc[(df.index >= pd.to_datetime(start_date)) & (df.index <= pd.to_datetime(end_date))]
    return df

# --- Asset-level Strategies (delegated to separate files for modularity) ---
def gold_strategy(df):
    """
    Compute Gold strategy returns using logic in high_calmar_strategy.py.
    Returns a Series of daily returns for Gold.
    """
    from high_calmar_strategy import advanced_gold_trading_strategy
    df_gold, _ = advanced_gold_trading_strategy(df[['GOLD']].copy())
    return df_gold['Strategy_Returns'].fillna(0)

def nifty_strategy(df):
    """
    Compute NIFTY strategy returns using logic in nifty_high_calmar_strategy.py.
    Returns a Series of daily returns for NIFTY.
    """
    from nifty_high_calmar_strategy import higher_calmar_ratio_strategy_nifty
    df_nifty, _ = higher_calmar_ratio_strategy_nifty(df[['NIFTY']].copy())
    return df_nifty['Strategy_Returns'].fillna(0)

def spx_strategy(df):
    """
    Compute SPX strategy returns using logic in spx_high_calmar_strategy.py.
    Returns a Series of daily returns for SPX.
    """
    from spx_high_calmar_strategy import combined_spx_strategies
    df_spx, _ = combined_spx_strategies(df[['SPX']].copy())
    return df_spx['Strategy_Returns'].fillna(0)

# --- Portfolio Allocation Logic ---
def portfolio_allocation(df, max_drawdown=0.025, rebalance_freq='W', scaling_mode='dynamic', leverage=1.0, transaction_cost=0.00025, target_vol=0.12, dd_stop=0.035):
    """
    Adaptive, hybrid momentum (simple + risk-adjusted) allocation with 80/20 allocation, relaxed drawdown stop, volatility targeting, and drawdown control.
    Returns portfolio returns and weights DataFrame.
    """
    returns = df.pct_change().dropna()

    # 1. Simple momentum (3/6/12 month positive returns)
    mom_3m = (df.pct_change(periods=63) > 0).astype(int)
    mom_6m = (df.pct_change(periods=126) > 0).astype(int)
    mom_12m = (df.pct_change(periods=252) > 0).astype(int)
    simple_mom = (mom_3m + mom_6m + mom_12m) / 3
    simple_mom = simple_mom.shift(1).reindex(returns.index).fillna(0)

    # 2. Risk-adjusted momentum (3/6/12 month lookback, annualized volatility)
    def risk_adj_mom(prices, lookback):
        ret = prices.pct_change(periods=lookback)
        vol = prices.pct_change().rolling(lookback).std() * np.sqrt(252)
        return ret / (vol + 1e-8)
    ram_3m = risk_adj_mom(df, 63)
    ram_6m = risk_adj_mom(df, 126)
    ram_12m = risk_adj_mom(df, 252)
    ram_avg = (ram_3m + ram_6m + ram_12m) / 3
    ram_avg = ram_avg.shift(1).reindex(returns.index).fillna(0)

    # 3. Hybrid momentum score: blend simple and risk-adjusted
    hybrid_score = 0.5 * simple_mom + 0.5 * (ram_avg / ram_avg.abs().max())

    # 4. 80/20 allocation: 80% to best, 20% to next best (if positive)
    weights = pd.DataFrame(0, index=returns.index, columns=returns.columns)
    for t in returns.index:
        row = hybrid_score.loc[t]
        if (row <= 0).all():
            continue  # go to cash if all scores are negative or zero
        max_score = row.max()
        best_assets = row[row == max_score].index
        if len(best_assets) == 1:
            weights.loc[t, best_assets[0]] = 0.8
            others = row[(row > 0) & (row.index != best_assets[0])].sort_values(ascending=False).index
            if len(others) > 0:
                weights.loc[t, others[0]] = 0.2
        else:
            weights.loc[t, best_assets] = 1.0 / len(best_assets)

    # 5. Rebalance at specified frequency (weekly)
    weights = weights.resample(rebalance_freq).first().reindex(returns.index, method='ffill')

    # 6. Portfolio volatility targeting: scale exposure to maintain higher target volatility
    port_raw_ret = (returns * weights.shift(1)).sum(axis=1)
    rolling_vol = port_raw_ret.rolling(63).std() * np.sqrt(252)
    scale = target_vol / (rolling_vol + 1e-8)
    scale = scale.clip(upper=2.0)
    port_ret = port_raw_ret * scale

    # 7. Dynamic drawdown stop: go to cash if drawdown exceeds dd_stop
    cum = (1 + port_ret).cumprod()
    hwm = cum.cummax()
    drawdown = 1 - cum / hwm
    in_market = (drawdown <= dd_stop).astype(int)
    in_market = in_market.reindex(port_ret.index).fillna(1)
    port_ret = port_ret * in_market

    # 8. Portfolio-level transaction costs
    trades = weights.diff().abs().sum(axis=1)
    port_ret = port_ret - trades * transaction_cost

    # 9. Enhanced drawdown control (scaling)
    cum = (1 + port_ret).cumprod()
    hwm = cum.cummax()
    drawdown = 1 - cum / hwm
    dd_scale = np.where(drawdown > max_drawdown, 1 - (drawdown - max_drawdown) * 40, 1.0)
    dd_scale = np.clip(dd_scale, 0, 1)
    port_ret = port_ret * dd_scale
    return port_ret, weights

# --- Reporting and Analytics Functions ---
def print_annual_returns(port_ret):
    """
    Print annual returns for each year in the backtest.
    """
    port_ret = port_ret.dropna()
    df_ann = port_ret.resample('Y').apply(lambda x: (1 + x).prod() - 1)
    print("\nAnnual Returns by Year:")
    print(df_ann.apply(lambda x: f"{x*100:.2f}%"))

def print_trade_statistics(returns, weights):
    # For each strategy, count number of trades (position changes)
    trade_stats = {}
    n_years = (returns.index[-1].year - returns.index[0].year) + 1
    n_months = (returns.index[-1].year - returns.index[0].year) * 12 + (returns.index[-1].month - returns.index[0].month) + 1
    for col in returns.columns:
        # Each time the strategy position changes (from 0 to 1, 1 to -1, etc.) is a trade
        trades = (returns[col].shift(1) == 0) & (returns[col] != 0)
        num_trades = trades.sum()
        trade_stats[col] = num_trades
    print("\nTrade Statistics:")
    for asset, trades in trade_stats.items():
        print(f"{asset}: {trades} trades in {n_years} years (avg {trades/n_years:.2f} per year, {trades/n_months:.2f} per month)")

def plot_portfolio_analytics(port_ret):
    """
    Plot equity curve, drawdown, rolling Sharpe and Calmar ratios for the portfolio.
    """
    port_ret = port_ret.dropna()
    cum = (1 + port_ret).cumprod()
    hwm = cum.cummax()
    drawdown = 1 - cum / hwm
    window = 252
    rolling_sharpe = port_ret.rolling(window).mean() / (port_ret.rolling(window).std() + 1e-8) * np.sqrt(252)
    rolling_cum = (1 + port_ret).rolling(window).apply(np.prod, raw=True)
    rolling_hwm = rolling_cum.cummax()
    rolling_drawdown = 1 - rolling_cum / rolling_hwm
    rolling_max_dd = rolling_drawdown.rolling(window).max()
    rolling_calmar = (rolling_cum ** (252 / window) - 1) / (rolling_max_dd + 1e-8)
    fig, axs = plt.subplots(4, 1, figsize=(12, 16), sharex=True)
    axs[0].plot(cum, label='Equity Curve')
    axs[0].set_title('Portfolio Equity Curve')
    axs[0].legend()
    axs[1].plot(drawdown, color='red', label='Drawdown')
    axs[1].set_title('Drawdown')
    axs[1].legend()
    axs[2].plot(rolling_sharpe, color='purple', label='Rolling Sharpe (252d)')
    axs[2].set_title('Rolling Sharpe Ratio (252d)')
    axs[2].legend()
    axs[3].plot(rolling_calmar, color='green', label='Rolling Calmar (252d)')
    axs[3].set_title('Rolling Calmar Ratio (252d)')
    axs[3].legend()
    plt.tight_layout()
    plt.show()

def evaluate_performance(port_ret):
    """
    Compute and return key performance metrics for the portfolio.
    Returns a dict with CAGR, Max Drawdown, Sharpe, Calmar.
    """
    port_ret = port_ret.dropna()
    cagr = emp.cagr(port_ret)
    max_drawdown = emp.max_drawdown(port_ret)
    sharpe = emp.sharpe_ratio(port_ret)
    calmar = emp.calmar_ratio(port_ret)
    return {
        'CAGR': cagr,
        'Max Drawdown': max_drawdown,
        'Sharpe Ratio': sharpe,
        'Calmar Ratio': calmar
    }
```

---

## <a name="high_calmar_strategypy"></a>high_calmar_strategy.py

```python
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
    df['MA_fast'] = df['GOLD'].rolling(lookback_periods[0]).mean()  # Fast moving average
    df['MA_slow'] = df['GOLD'].rolling(lookback_periods[2]).mean()  # Slow moving average
    df['RSI'] = compute_rsi(df['GOLD'], rsi_period)  # Relative Strength Index
    df['ATR'] = compute_atr(df['GOLD'], atr_period)  # Average True Range
    # --- Signals ---
    df['Signal_MA'] = np.where(df['MA_fast'] > df['MA_slow'], 1, -1)  # Trend signal
    df['Signal_RSI'] = np.where(df['RSI'] < 30, 1, np.where(df['RSI'] > 70, -1, 0))  # Mean-reversion signal
    df['Signal'] = df['Signal_MA'] + df['Signal_RSI']
    df['Signal'] = np.where(df['Signal'] > 0, 1, np.where(df['Signal'] < 0, -1, 0))  # Final signal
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
    """Compute Relative Strength Index (RSI) for a given series."""
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    roll_up = up.rolling(period).mean()
    roll_down = down.rolling(period).mean()
    rs = roll_up / (roll_down + 1e-8)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def compute_atr(series, period=14):
    """Compute Average True Range (ATR) for a given series."""
    high = series.rolling(2).max()
    low = series.rolling(2).min()
    close = series
    tr = np.maximum(high - low, np.abs(high - close.shift()), np.abs(low - close.shift()))
    atr = tr.rolling(period).mean()
    return atr
```

---

## <a name="nifty_high_calmar_strategypy"></a>nifty_high_calmar_strategy.py

```python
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
    """Compute Relative Strength Index (RSI) for a given series."""
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    roll_up = up.rolling(period).mean()
    roll_down = down.rolling(period).mean()
    rs = roll_up / (roll_down + 1e-8)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def compute_atr(series, period=14):
    """Compute Average True Range (ATR) for a given series."""
    high = series.rolling(2).max()
    low = series.rolling(2).min()
    close = series
    tr = np.maximum(high - low, np.abs(high - close.shift()), np.abs(low - close.shift()))
    atr = tr.rolling(period).mean()
    return atr
```

---

## <a name="spx_high_calmar_strategypy"></a>spx_high_calmar_strategy.py

```python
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
    """Compute Relative Strength Index (RSI) for a given series."""
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    roll_up = up.rolling(period).mean()
    roll_down = down.rolling(period).mean()
    rs = roll_up / (roll_down + 1e-8)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def compute_atr(series, period=14):
    """Compute Average True Range (ATR) for a given series."""
    high = series.rolling(2).max()
    low = series.rolling(2).min()
    close = series
    tr = np.maximum(high - low, np.abs(high - close.shift()), np.abs(low - close.shift()))
    atr = tr.rolling(period).mean()
    return atr
```

---

# Instructions
- This documentation is ready for conversion to PDF (e.g., with VSCode Markdown PDF extension, or by opening in a Markdown editor and exporting as PDF).
- All code is presented in a readable, well-commented, and reviewer-friendly format.
- For any further customization or a polished Word/PDF export, let me know!
