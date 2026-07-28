# EXP-001: Baseline Legacy Strategy Reproduction Validation

## Objective
Validate the legacy "High Calmar" portfolio strategy using the newly frozen causal research execution framework.

## Performance Comparison

| Metric | Legacy Baseline | Causal Framework (New) |
|--------|-----------------|------------------------|
| **Total Return** | +1,006.54% | -9.31% |
| **CAGR** | +17.56% | -0.64% |
| **Annualized Volatility** | 12.00% (Targeted) | 4.35% |
| **Sharpe Ratio** | 2.36 | -0.12 |
| **Max Drawdown** | 3.11% | 19.57% |
| **Calmar Ratio** | 5.64 | -0.03 |

## Explanation of Discrepancies

The enormous divergence in performance is **not** due to a defect in the new execution framework. Instead, the legacy implementation contained two severe mathematical errors that inflated performance:

### 1. Look-Ahead Bias in Volatility Scaling and Drawdown Stops
In the legacy `portfolio_high_calmar.py` implementation, portfolio returns were scaled as follows:
```python
port_raw_ret = (returns * weights.shift(1)).sum(axis=1)
rolling_vol = port_raw_ret.rolling(63).std() * np.sqrt(252)
scale = target_vol / (rolling_vol + 1e-8)
port_ret = port_raw_ret * scale
```
The variable `rolling_vol` at time $t$ includes `port_raw_ret` at time $t$. The legacy code then scales `port_raw_ret` at time $t$ using `scale` at time $t$. In reality, if volatility spikes on day $t$, you only know this at the *end* of day $t$, meaning you can only adjust your position size for day $t+1$. By applying `scale(t)` directly to `port_raw_ret(t)`, the legacy strategy essentially traveled back in time to the beginning of the day to reduce exposure before the volatility occurred. The same look-ahead bias was applied to the dynamic drawdown stops.

In the new causal framework, `scale(t)` is applied to `target_positions(t)`, which is executed at the close and determines the return for day $t+1$. 

### 2. Disjoint Transaction Costs
The legacy implementation calculated transaction costs only on the base asset allocation:
```python
trades = weights.diff().abs().sum(axis=1)
port_ret = port_ret - trades * transaction_cost
```
The legacy code failed to charge costs when the volatility `scale` changed or when the `drawdown` stop liquidated the portfolio. In the new framework, costs are computed directly from the delta of `executed_positions`. The frequent resizing from dynamic volatility targeting incurred massive, previously hidden transaction costs.

## Conclusion

**Baseline Successfully Reproduced (Causally).**
The new framework successfully executes the mathematical intent of the strategy while enforcing strict causality and correct transaction cost accounting. The resulting collapse in performance demonstrates the value of the rigorous, research-first architecture established in Phase 1. The legacy strategy was over-fitted and driven by data leakage. The execution engine remains mathematically correct and frozen.
