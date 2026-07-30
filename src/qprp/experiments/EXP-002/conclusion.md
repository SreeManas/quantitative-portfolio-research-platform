# EXP-002: Momentum Signal Isolation — Scientific Conclusion

## Research Question

Does the hybrid momentum scoring mechanism produce a statistically significant
asset selection signal when evaluated in isolation from volatility scaling and
drawdown stops?

## Hypothesis

The hybrid momentum scoring mechanism produces positive excess returns over an
equal-weight benchmark after transaction costs, indicating that the signal contains
genuine predictive information for relative asset ranking independent of downstream
execution mechanics.

## Results

### Metrics Table

| Metric            | Benchmark  | A: Simple  | B: RiskAdj | C: Hybrid  |
|-------------------|------------|------------|------------|------------|
| Total Return      | 410.16%    | 265.93%    | 113.94%    | 157.20%    |
| CAGR              | 11.39%     | 8.97%      | 5.16%      | 6.45%      |
| Ann Volatility    | 12.44%     | 13.70%     | 12.68%     | 13.75%     |
| Sharpe Ratio      | 0.930      | 0.696      | 0.461      | 0.524      |
| Sortino Ratio     | 1.340      | 0.979      | 0.631      | 0.727      |
| Max Drawdown      | 26.61%     | 29.52%     | 26.30%     | 31.60%     |
| Calmar Ratio      | 0.428      | 0.304      | 0.196      | 0.204      |

### Statistical Tests

One-sample t-test on weekly excess returns (H₀: mean excess = 0).
Bonferroni correction applied: αᵢ = 0.05 / 3 = 0.0167.

| Variant     | t-stat  | p-value | p < 0.05 | p < 0.0167 (Bonf) | N weeks | Hit Rate |
|-------------|---------|---------|----------|-------------------|---------|----------|
| A: Simple   | -0.8301 | 0.4067  | NO       | NO                | 836     | 47.5%    |
| B: RiskAdj  | -2.0884 | 0.0371  | YES      | NO                | 836     | 46.7%    |
| C: Hybrid   | -1.7731 | 0.0766  | NO       | NO                | 836     | 47.4%    |

The negative t-statistics for all three variants indicate that momentum rotation
strategies on average *underperformed* the equal-weight benchmark on a weekly basis.

## Conclusion

**HYPOTHESIS NOT SUPPORTED.**

All three momentum variants delivered lower absolute returns and worse risk-adjusted
metrics than the equal-weight buy-and-hold benchmark across 2009–2024.

The t-tests confirm this: all t-statistics are negative, meaning momentum rotation
produced negative *average* excess returns relative to equal-weight in every variant.
Variant B (risk-adjusted) reaches raw significance (p = 0.037) but in the wrong
direction—it significantly *underperformed* the benchmark. After Bonferroni
correction, no variant rejects the null at α = 0.0167.

The momentum signal, in isolation, lacks demonstrable positive predictive power for
relative asset selection in this three-asset universe (GOLD, NIFTY, SPX) over the
full 2009–2024 period.

## Root Cause Analysis

Three possible explanations:

1. **Asset Universe Too Small / Low Dispersion.** Cross-sectional momentum requires
   sufficient dispersion in asset returns to add value over equal-weight. With three
   assets spanning very different regimes (commodities, EM equities, US equities),
   equal-weight naturally captures diversification premium that momentum often misses
   by concentrating in the recent winner.

2. **Strong US Equity Bull Market.** SPX dominated 2009–2024. An equal-weight
   portfolio continuously captured ~33% of this outperformance. Momentum rotation
   frequently over-allocated to GOLD or NIFTY based on lagged signals, missing SPX
   upside in persistent trending regimes.

3. **Transaction Costs Erode Already-Thin Alpha.** Weekly rebalancing with a 25 bps
   round-trip cost on a three-asset portfolio with frequent regime changes depletes
   any potential alpha from signal-driven allocation.

## Implication for Future Experiments

The finding that the momentum signal adds no value in isolation rules out the signal
quality as a sufficient condition for strategy performance. Future experiments should
investigate whether extending the asset universe increases cross-sectional dispersion
sufficient for momentum to outperform, or whether alternative signal formulations
produce positive excess returns.
