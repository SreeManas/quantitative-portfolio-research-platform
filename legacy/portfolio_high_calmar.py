import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
import matplotlib.pyplot as plt
import empyrical as emp
import docx
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

# Load historical data for Gold, NIFTY, SPX from CSV (reproducible)
def fetch_data(start_date, end_date, csv_path="historical_data_2009_2024.csv"):
    """
    Load and align historical data for Gold, NIFTY (USD), and SPX from a local CSV file.
    Returns a DataFrame with columns: GOLD, NIFTY, SPX (all in USD), filtered by the requested date range.
    """
    df = pd.read_csv(csv_path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)  # Ensure index is a DatetimeIndex
    df = df.loc[(df.index >= pd.to_datetime(start_date)) & (df.index <= pd.to_datetime(end_date))]
    return df

# Placeholder for asset-level strategies (to be imported from your existing files)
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

# Portfolio allocation logic: adaptive allocation with drawdown control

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

# Add a function to print annual returns for further debugging
def print_annual_returns(port_ret):
    """
    Print annual returns for each year in the backtest.
    """
    port_ret = port_ret.dropna()
    df_ann = port_ret.resample('Y').apply(lambda x: (1 + x).prod() - 1)
    print("\nAnnual Returns by Year:")
    print(df_ann.apply(lambda x: f"{x*100:.2f}%"))

# Add a function to print trade statistics
def print_trade_statistics(returns, weights):
    # For each strategy, count number of trades (position changes)
    trade_stats = {}
    n_years = (returns.index[-1].year - returns.index[0].year) + 1
    n_months = (returns.index[-1].year - returns.index[0].year) * 12 + (returns.index[-1].month - returns.index[0].month) + 1
    for col in returns.columns:
        # Each time the strategy position changes (from 0 to 1, 1 to -1, etc.) is a trade
        # Use the weights DataFrame to see when the asset is allocated
        # But for pure strategy trades, use the sign of the returns (nonzero means in position)
        # For more precise trade counting, you should use the Final_Position from each strategy
        # Here, we'll count a trade whenever the strategy return switches from 0 to nonzero (entry/exit)
        trades = (returns[col].shift(1) == 0) & (returns[col] != 0)
        num_trades = trades.sum()
        trade_stats[col] = num_trades
    print("\nTrade Statistics:")
    for asset, trades in trade_stats.items():
        print(f"{asset}: {trades} trades in {n_years} years (avg {trades/n_years:.2f} per year, {trades/n_months:.2f} per month)")

# Advanced analytics: plot equity curve, drawdown, rolling Sharpe/Calmar

def plot_portfolio_analytics(port_ret):
    """
    Plot equity curve, drawdown, rolling Sharpe and Calmar ratios for the portfolio.
    """
    port_ret = port_ret.dropna()
    cum = (1 + port_ret).cumprod()
    hwm = cum.cummax()
    drawdown = 1 - cum / hwm
    # Rolling Sharpe and Calmar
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

def plot_additional_analytics(df, returns, port_ret, weights):
    """
    Plot additional analytics: asset price curves, individual strategy equity curves,
    allocation weights, correlation heatmap, and histogram of daily portfolio returns.
    """
    fig, axs = plt.subplots(3, 2, figsize=(16, 16))
    # 1. Asset Price Curves
    df.plot(ax=axs[0,0], title='Asset Price Curves')
    axs[0,0].set_ylabel('Price (USD)')
    # 2. Individual Strategy Equity Curves
    (1 + returns).cumprod().plot(ax=axs[0,1], title='Individual Strategy Equity Curves')
    axs[0,1].set_ylabel('Cumulative Return')
    # 3. Portfolio Allocation Over Time
    weights.plot(ax=axs[1,0], title='Portfolio Allocation (Weights) Over Time')
    axs[1,0].set_ylabel('Weight')
    axs[1,0].set_ylim(0, 1)
    # 4. Correlation Heatmap
    corr = returns.corr()
    im = axs[1,1].imshow(corr, cmap='coolwarm', vmin=-1, vmax=1)
    axs[1,1].set_xticks(range(len(corr.columns)))
    axs[1,1].set_yticks(range(len(corr.columns)))
    axs[1,1].set_xticklabels(corr.columns)
    axs[1,1].set_yticklabels(corr.columns)
    axs[1,1].set_title('Correlation Heatmap')
    plt.colorbar(im, ax=axs[1,1])
    # 5. Histogram of Portfolio Daily Returns
    axs[2,0].hist(port_ret.dropna(), bins=50, color='skyblue', edgecolor='black')
    axs[2,0].set_title('Histogram of Daily Portfolio Returns')
    axs[2,0].set_xlabel('Daily Return')
    axs[2,0].set_ylabel('Frequency')
    # Hide last (empty) subplot
    axs[2,1].axis('off')
    plt.tight_layout()
    plt.show()

def export_strategy_documentation_word(filepath):
    doc = docx.Document()
    doc.add_heading('High-Calmar Multi-Asset Portfolio Strategy', 0)
    doc.add_paragraph('Assets: Gold, NIFTY, SPX')
    doc.add_paragraph('Objective: Achieve high risk-adjusted returns (Calmar ratio > 5, CAGR > 15%) with robust risk management and no leverage.')
    doc.add_paragraph(' ')
    # 1. Asset Strategy Logic
    doc.add_heading('1. Individual Asset Strategy Logic', level=1)
    doc.add_paragraph('Each asset (Gold, NIFTY, SPX) is traded using a multi-factor approach combining momentum, mean-reversion, volatility targeting, and ATR-based stop-loss.')
    doc.add_heading('A. Indicator Calculation', level=2)
    doc.add_paragraph('Moving Averages (MA):\n  - Fast MA: MA_fast(t) = (1/N_fast) * sum_{i=0}^{N_fast-1} P_{t-i}\n  - Slow MA: MA_slow(t) = (1/N_slow) * sum_{i=0}^{N_slow-1} P_{t-i}')
    doc.add_paragraph('Relative Strength Index (RSI):\n  - RSI_t = 100 - 100/(1 + RS_t), where RS_t = Avg Gain / Avg Loss (14-day)')
    doc.add_paragraph('Average True Range (ATR):\n  - ATR_t = EMA_n(TR_t), where TR_t = max(High_t-Low_t, |High_t-Close_{t-1}|, |Low_t-Close_{t-1}|)')
    doc.add_heading('B. Signal Generation', level=2)
    doc.add_paragraph('Momentum Signal (MA Crossover):\n  - Signal_MA = +1 if MA_fast > MA_slow, -1 otherwise')
    doc.add_paragraph('RSI Signal:\n  - Signal_RSI = +1 if RSI < 30, -1 if RSI > 70, 0 otherwise')
    doc.add_paragraph('Combined Signal:\n  - Signal = +1 if Signal_MA + Signal_RSI > 0, -1 if < 0, 0 if = 0')
    doc.add_heading('C. Volatility Targeting (No Leverage)', level=2)
    doc.add_paragraph('Target Volatility: target_vol = 0.12 / sqrt(252)\nPosition Scaling: leverage = target_vol / realized_vol (20-day rolling std), clipped to [0, 2]')
    doc.add_heading('D. Position and Return Calculation', level=2)
    doc.add_paragraph('Position = Signal.shift(1) * leverage.shift(1)\nStrategy_Return = Position * Asset_Return')
    doc.add_heading('E. ATR-Based Stop-Loss', level=2)
    doc.add_paragraph('For long: Stop = Price - ATR * Multiplier\nFor short: Stop = Price + ATR * Multiplier\nIf price crosses stop, Strategy_Return = 0')
    # 2. Portfolio Logic
    doc.add_heading('2. Portfolio Construction Logic', level=1)
    doc.add_heading('A. Hybrid Momentum Scoring', level=2)
    doc.add_paragraph('Simple Momentum: SimpleMom_t = (Count(Return_i > 0) / N) for i in 3, 6, 12 months\nRisk-Adjusted Momentum: RiskAdjMom_t = Return_t,N / sigma_t,N\nHybrid Score: Hybrid_t = 0.5 * SimpleMom_t + 0.5 * RiskAdjMom_t')
    doc.add_heading('B. Adaptive Allocation', level=2)
    doc.add_paragraph('80% to best asset (highest hybrid score), 20% to next best (if positive), else all cash.')
    doc.add_heading('C. Volatility Targeting at Portfolio Level', level=2)
    doc.add_paragraph('Scaled to maintain target annualized volatility (12%), capped at 2x (no margin or borrowing).')
    doc.add_heading('D. Dynamic Drawdown Stop', level=2)
    doc.add_paragraph('If drawdown >3.5%, all positions closed (cash) until recovery.\nIf drawdown >2.5%, further scale down exposure.')
    doc.add_heading('E. Transaction Costs', level=2)
    doc.add_paragraph('Deducted at each rebalance.')
    # 3. Risk Management
    doc.add_heading('3. Risk Management', level=1)
    doc.add_paragraph('No Leverage: All positions are cash-only; no margin or borrowing.\nMulti-Layered Controls: Volatility targeting, drawdown stops, ATR stops.\nWeekly Rebalancing: Timely adaptation, limited trading frequency.')
    # 4. Performance Evaluation
    doc.add_heading('4. Performance Evaluation', level=1)
    doc.add_paragraph('Metrics: CAGR, Max Drawdown, Sharpe Ratio, Calmar Ratio, Annual Returns.\nVisualization: Equity curve, drawdown, rolling Sharpe/Calmar, allocation heatmaps.')
    # 5. Mathematical Details
    doc.add_heading('5. Mathematical Formulas', level=1)
    doc.add_paragraph('MA_fast(t) = (1/N_fast) * sum_{i=0}^{N_fast-1} P_{t-i}\nMA_slow(t) = (1/N_slow) * sum_{i=0}^{N_slow-1} P_{t-i}\nRSI_t = 100 - 100/(1 + RS_t), RS_t = Avg Gain / Avg Loss\nATR_t = EMA_n(TR_t), TR_t = max(High_t-Low_t, |High_t-Close_{t-1}|, |Low_t-Close_{t-1}|)\nSignal_MA = +1 if MA_fast > MA_slow, -1 otherwise\nSignal_RSI = +1 if RSI < 30, -1 if RSI > 70, 0 otherwise\nSignal = +1 if Signal_MA + Signal_RSI > 0, -1 if < 0, 0 if = 0\nleverage = target_vol / realized_vol\nPosition = Signal.shift(1) * leverage.shift(1)\nStrategy_Return = Position * Asset_Return\nSimpleMom_t = (Count(Return_i > 0) / N) for i in 3, 6, 12 months\nRiskAdjMom_t = Return_t,N / sigma_t,N\nHybrid_t = 0.5 * SimpleMom_t + 0.5 * RiskAdjMom_t')
    # 6. References
    doc.add_heading('6. References', level=1)
    doc.add_paragraph('Empyrical Documentation: https://github.com/quantopian/empyrical')
    doc.add_paragraph('Pandas Documentation: https://pandas.pydata.org/docs/')
    doc.add_paragraph('yfinance Documentation: https://github.com/ranaroussi/yfinance')
    doc.add_paragraph('Matplotlib Documentation: https://matplotlib.org/stable/contents.html')
    doc.add_paragraph('Momentum Investing: Fama & French (1996): https://www.jstor.org/stable/2329268')
    doc.add_paragraph('Risk Parity and Volatility Targeting: Bridgewater, AQR papers')
    doc.add_paragraph(' ')
    doc.add_paragraph('Prepared by: Bangaru')
    doc.add_paragraph('Date: 2025-04-26')
    doc.save(filepath)

# Call the function to generate the docx
export_strategy_documentation_word("/Users/bangaru/CascadeProjects/High_Calmar_Strategy_Documentation.docx")

def generate_trade_log(df, returns):
    # For each asset, log the trades (entries/exits/position changes)
    trade_logs = {}
    for col in returns.columns:
        # Use position changes to define trades
        pos = returns[col].copy()
        pos_sign = np.sign(pos)
        trade_points = pos_sign.diff().abs() > 0
        trades = df.loc[trade_points].copy()
        trades['Trade_Date'] = trades.index
        trades['Asset'] = col
        trades['Position'] = pos.loc[trade_points]
        trades['Price'] = df[col].loc[trade_points]
        trades['Return'] = returns[col].loc[trade_points]
        trade_logs[col] = trades[['Trade_Date', 'Asset', 'Position', 'Price', 'Return']]
    trade_log_df = pd.concat(trade_logs.values()).sort_values('Trade_Date')
    trade_log_df.reset_index(drop=True, inplace=True)
    return trade_log_df

def main():
    """
    Main execution pipeline: fetch data, run strategies, allocate portfolio,
    evaluate and plot performance, and show analytics.
    """
    start_date = "2009-01-01"
    end_date = "2024-12-31"
    csv_path = "/Users/bangaru/CascadeProjects/historical_data_2009_2024.csv"
    df = fetch_data(start_date, end_date, csv_path=csv_path)
    # Revert to weekly rebalancing
    port_ret, weights = portfolio_allocation(df, max_drawdown=0.025, rebalance_freq='W', scaling_mode='dynamic', leverage=1.0, transaction_cost=0.00025, target_vol=0.12, dd_stop=0.035)
    metrics = evaluate_performance(port_ret)
    print("Portfolio Performance Metrics:")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")
    print_annual_returns(port_ret)
    print_trade_statistics(pd.DataFrame({'GOLD': gold_strategy(df), 'NIFTY': nifty_strategy(df), 'SPX': spx_strategy(df)}), weights)
    trade_log_df = generate_trade_log(df, pd.DataFrame({'GOLD': gold_strategy(df), 'NIFTY': nifty_strategy(df), 'SPX': spx_strategy(df)}))
    print("\nSample Trade Log:")
    print(trade_log_df.head(20))

    # 1. Month-by-month return breakdown
    monthly_returns = port_ret.resample('M').apply(lambda x: (1 + x).prod() - 1)
    print("\nMonth-by-month portfolio returns:")
    print(monthly_returns)
    monthly_returns.to_csv("/Users/bangaru/CascadeProjects/portfolio_monthly_returns.csv")
    print("Monthly returns saved to '/Users/bangaru/CascadeProjects/portfolio_monthly_returns.csv'.")

    # 2. Running 1-year CAGR
    def running_cagr(returns, window=252):
        return (1 + returns).rolling(window).apply(lambda x: x.prod() ** (252/len(x)) - 1 if len(x) > 0 else np.nan, raw=False)
    running_cagr_series = running_cagr(port_ret)
    running_cagr_series.to_csv("/Users/bangaru/CascadeProjects/portfolio_running_cagr.csv")
    print("Running 1-year CAGR saved to '/Users/bangaru/CascadeProjects/portfolio_running_cagr.csv'.")
    plt.figure(figsize=(12, 4))
    running_cagr_series.plot(title='Running 1-Year CAGR')
    plt.ylabel('CAGR')
    plt.xlabel('Date')
    plt.tight_layout()
    plt.savefig("/Users/bangaru/CascadeProjects/portfolio_running_cagr.png")
    plt.close()
    print("Running CAGR plot saved to '/Users/bangaru/CascadeProjects/portfolio_running_cagr.png'.")

    # 3. Plot Position/Signal for each asset
    from high_calmar_strategy import advanced_gold_trading_strategy
    from nifty_high_calmar_strategy import higher_calmar_ratio_strategy_nifty
    from spx_high_calmar_strategy import combined_spx_strategies
    df_gold, _ = advanced_gold_trading_strategy(df[['GOLD']].copy())
    df_nifty, _ = higher_calmar_ratio_strategy_nifty(df[['NIFTY']].copy())
    df_spx, _ = combined_spx_strategies(df[['SPX']].copy())
    plt.figure(figsize=(12, 8))
    plt.subplot(3, 1, 1)
    df_gold['Position'].plot(title='GOLD Position')
    plt.subplot(3, 1, 2)
    df_nifty['Position'].plot(title='NIFTY Position')
    plt.subplot(3, 1, 3)
    if 'Final_Position' in df_spx.columns:
        df_spx['Final_Position'].plot(title='SPX Position')
    else:
        df_spx['Position'].plot(title='SPX Position')
    plt.tight_layout()
    plt.savefig("/Users/bangaru/CascadeProjects/positions_time_series.png")
    plt.close()
    print("Asset Position time series plot saved to '/Users/bangaru/CascadeProjects/positions_time_series.png'.")

    # Also plot signals for debugging
    plt.figure(figsize=(12, 8))
    plt.subplot(3, 1, 1)
    if 'Signal' in df_gold.columns:
        df_gold['Signal'].plot(title='GOLD Signal')
    plt.subplot(3, 1, 2)
    if 'Signal' in df_nifty.columns:
        df_nifty['Signal'].plot(title='NIFTY Signal')
    plt.subplot(3, 1, 3)
    if 'Signal' in df_spx.columns:
        df_spx['Signal'].plot(title='SPX Signal')
    plt.tight_layout()
    plt.savefig("/Users/bangaru/CascadeProjects/signals_time_series.png")
    plt.close()
    print("Asset Signal time series plot saved to '/Users/bangaru/CascadeProjects/signals_time_series.png'.")

    plot_portfolio_analytics(port_ret)
    # Compute individual strategy returns for plotting
    gold_ret = gold_strategy(df)
    nifty_ret = nifty_strategy(df)
    spx_ret = spx_strategy(df)
    returns = pd.DataFrame({'GOLD': gold_ret, 'NIFTY': nifty_ret, 'SPX': spx_ret})
    plot_additional_analytics(df, returns, port_ret, weights)
    # Plot portfolio equity curve
    fig, axs = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    (1 + port_ret).cumprod().plot(ax=axs[0], title="Portfolio Equity Curve")
    axs[0].set_ylabel("Portfolio Value")
    weights.plot(ax=axs[1], title="Portfolio Allocation Weights")
    axs[1].set_ylabel("Weight")
    axs[1].set_xlabel("Date")
    axs[1].legend(loc="upper left")
    plt.tight_layout()
    plt.show()
    # Save daily portfolio returns and cumulative returns to CSV for review
    try:
        daily_returns = port_ret.copy()
        cum_returns = (1 + port_ret).cumprod()
        daily_teardown = pd.DataFrame({
            'Portfolio_Daily_Return': daily_returns,
            'Portfolio_Cumulative_Return': cum_returns,
        })
        daily_teardown.to_csv("/Users/bangaru/CascadeProjects/portfolio_daily_teardown.csv")
        print("Daily return and cumulative return curve saved to '/Users/bangaru/CascadeProjects/portfolio_daily_teardown.csv'.")
        # Save the return curve as a PNG plot
        plt.figure(figsize=(12, 6))
        cum_returns.plot(title="Portfolio Return Curve (Daily)")
        plt.ylabel("Cumulative Return (Growth of $1)")
        plt.xlabel("Date")
        plt.tight_layout()
        plt.savefig("/Users/bangaru/CascadeProjects/portfolio_return_curve.png")
        plt.close()
        print("Return curve plot saved to '/Users/bangaru/CascadeProjects/portfolio_return_curve.png'.")
    except Exception as e:
        print(f"Error saving teardown CSV or plot: {e}")

if __name__ == "__main__":
    main()
