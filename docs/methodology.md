# Mathematical Methodology

## Overview

This document describes the mathematical methodology used in the Quantitative Portfolio Research Platform. All formulas correspond to implementations in `src/qprp/`. Where legacy implementations deviate from correct formulas, the deviation is noted.

---

## 1. Technical Indicators

### 1.1 Simple Moving Average (SMA)

$$SMA_t(N) = \frac{1}{N} \sum_{i=0}^{N-1} P_{t-i}$$

Where $P_t$ is the price at time $t$ and $N$ is the lookback period.

### 1.2 Exponential Moving Average (EMA)

$$EMA_t = \alpha \cdot P_t + (1 - \alpha) \cdot EMA_{t-1}$$

Where $\alpha = \frac{2}{N + 1}$ is the smoothing factor.

### 1.3 Relative Strength Index (RSI)

$$RSI_t = 100 - \frac{100}{1 + RS_t}$$

Where:
$$RS_t = \frac{\text{Average Gain}_t}{\text{Average Loss}_t}$$

**Wilder's smoothing (correct):**
$$\text{Avg Gain}_t = \frac{(N-1) \cdot \text{Avg Gain}_{t-1} + \text{Gain}_t}{N}$$

**Simple moving average (legacy approximation):**
$$\text{Avg Gain}_t = \frac{1}{N} \sum_{i=0}^{N-1} \text{Gain}_{t-i}$$

> **Note:** The legacy code uses SMA-based RSI (via `rolling(period).mean()`). Wilder's original RSI uses exponential smoothing, which gives different values — particularly during strong trends. The correct implementation (V1+) uses Wilder's smoothing.

### 1.4 Average True Range (ATR)

$$TR_t = \max(H_t - L_t, \; |H_t - C_{t-1}|, \; |L_t - C_{t-1}|)$$

$$ATR_t = \frac{1}{N} \sum_{i=0}^{N-1} TR_{t-i} \quad \text{(SMA variant)}$$

or

$$ATR_t = \frac{(N-1) \cdot ATR_{t-1} + TR_t}{N} \quad \text{(Wilder's smoothing variant)}$$

Where $H_t$, $L_t$, $C_t$ are the High, Low, and Close prices at time $t$.

> **Critical Note — Legacy Error:** The legacy code does NOT have access to High and Low prices. Instead, it approximates:
> - $H_t \approx \max(C_t, C_{t-1})$ via `series.rolling(2).max()`
> - $L_t \approx \min(C_t, C_{t-1})$ via `series.rolling(2).min()`
>
> This is mathematically incorrect. The True Range computed this way underestimates actual True Range on days where the intraday range exceeds the close-to-close range (which is common). This error affects all stop-loss calculations and position sizing in V0.

### 1.5 Realized Volatility

$$\sigma_t = \sqrt{\frac{252}{N} \sum_{i=0}^{N-1} r_{t-i}^2}$$

Where $r_t = \ln(P_t / P_{t-1})$ is the log return.

> **V0 vs V1+ implementation note:** The legacy code uses simple returns ($r_t = P_t / P_{t-1} - 1$) via `pct_change()` for volatility estimation. V0 preserves this. V1+ switches to log returns, which are more appropriate for annualization (log returns are additive over time, simple returns are not). The difference is small for daily returns but matters for multi-day aggregations.

---

## 2. Signal Generation

### 2.1 Momentum Signal (MA Crossover)

$$\text{Signal}^{MA}_t = \begin{cases} +1 & \text{if } MA^{fast}_t > MA^{slow}_t \\ -1 & \text{otherwise} \end{cases}$$

### 2.2 Mean-Reversion Signal (RSI)

$$\text{Signal}^{RSI}_t = \begin{cases} +1 & \text{if } RSI_t < \theta_{oversold} \\ -1 & \text{if } RSI_t > \theta_{overbought} \\ 0 & \text{otherwise} \end{cases}$$

### 2.3 Combined Signal

$$\text{Signal}_t = \text{sgn}(\text{Signal}^{MA}_t + \text{Signal}^{RSI}_t)$$

---

## 3. Position Sizing

### 3.1 Volatility Targeting

$$\text{Position Scale}_t = \frac{\sigma_{target}}{\hat{\sigma}_t}$$

Where $\sigma_{target}$ is the target annualized volatility and $\hat{\sigma}_t$ is the estimated realized volatility.

The scale is clipped: $\text{Position Scale}_t \in [0, \text{max\_leverage}]$

### 3.2 Final Position

$$\text{Position}_t = \text{Signal}_{t-1} \cdot \text{Position Scale}_{t-1}$$

The one-period shift prevents look-ahead bias in signal application.

---

## 4. Portfolio Construction

### 4.1 Momentum Scoring

**Simple Momentum:**
$$\text{SimpleMom}_{t,i} = \frac{1}{3} \sum_{k \in \{63, 126, 252\}} \mathbb{1}[r_{t,i}(k) > 0]$$

**Risk-Adjusted Momentum:**
$$\text{RAMom}_{t,i}(k) = \frac{r_{t,i}(k)}{\hat{\sigma}_{t,i}(k)}$$

**Hybrid Score:**
$$H_{t,i} = 0.5 \cdot \text{SimpleMom}_{t,i} + 0.5 \cdot \frac{\text{RAMom}_{t,i}}{\max_j |\text{RAMom}_{t,j}|}$$

> **Look-Ahead Bias (Legacy):** The normalization $\max_j |\text{RAMom}_{t,j}|$ in the legacy code uses the global maximum across all time periods, not an expanding window. This introduces look-ahead bias. V1 corrects this to use expanding-window normalization.

### 4.2 Allocation Rule

The portfolio allocates 80% to the highest-scoring asset and 20% to the second-highest (if its score is positive). If all scores are non-positive, the portfolio is 100% cash.

### 4.3 Portfolio Volatility Targeting

$$r^{portfolio}_t = r^{raw}_t \cdot \min\left(\frac{\sigma_{target}}{\hat{\sigma}^{portfolio}_t}, \; 2.0\right)$$

### 4.4 Drawdown Control

**Hard stop:** If drawdown exceeds $\theta_{stop}$ (3.5%), the portfolio moves to cash.

**Gradual scaling:** If drawdown exceeds $\theta_{scale}$ (2.5%):
$$\text{Scale}_t = \max\left(0, \; 1 - (\text{DD}_t - \theta_{scale}) \cdot \lambda\right)$$

Where $\lambda = 40$ is a sensitivity parameter.

---

## 5. Performance Metrics

### 5.1 CAGR (Compound Annual Growth Rate)

$$CAGR = \left(\frac{V_{final}}{V_{initial}}\right)^{252/N} - 1$$

Where $N$ is the number of trading days.

### 5.2 Sharpe Ratio

$$SR = \frac{\bar{r} - r_f}{\hat{\sigma}_r} \cdot \sqrt{252}$$

Where $\bar{r}$ is the mean daily return, $r_f$ is the daily risk-free rate, and $\hat{\sigma}_r$ is the standard deviation of daily returns.

### 5.3 Maximum Drawdown

$$\text{MaxDD} = \max_t \left(1 - \frac{V_t}{\max_{\tau \leq t} V_\tau}\right)$$

### 5.4 Calmar Ratio

$$\text{Calmar} = \frac{CAGR}{|\text{MaxDD}|}$$

### 5.5 Sortino Ratio

$$\text{Sortino} = \frac{\bar{r} - r_f}{\sigma_d} \cdot \sqrt{252}$$

Where $\sigma_d$ is the downside deviation (standard deviation of negative returns only).

---

## 6. Validation Methods

### 6.1 Walk-Forward Validation

Train on $[t_0, t_0 + W_{train})$, test on $[t_0 + W_{train}, t_0 + W_{train} + W_{test})$, then advance by $\Delta$ and repeat.

### 6.2 Bootstrap Confidence Intervals

Resample $B$ bootstrap samples (with replacement) of daily returns. Compute the statistic of interest for each sample. Report the $[\alpha/2, 1-\alpha/2]$ quantiles as the confidence interval.

### 6.3 Monte Carlo Drawdown Simulation

Generate $M$ synthetic return paths by block-bootstrapping daily returns (block size $\approx$ 21 days to preserve autocorrelation). Compute maximum drawdown for each path. Report the distribution.

---

## References

- Wilder, J.W. (1978). *New Concepts in Technical Trading Systems*. Trend Research.
- Sharpe, W.F. (1966). Mutual Fund Performance. *Journal of Business*, 39(1), 119-138.
- Jegadeesh, N. & Titman, S. (1993). Returns to Buying Winners and Selling Losers. *Journal of Finance*, 48(1), 65-91.
- Ledoit, O. & Wolf, M. (2008). Robust Performance Hypothesis Testing with the Sharpe Ratio. *Journal of Empirical Finance*, 15(5), 850-859.
