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

## Conclusion

**HYPOTHESIS NOT SUPPORTED.**

### What this experiment demonstrated

In this specific experiment — three assets (GOLD, NIFTY, SPX), a 2009–2024 daily
dataset, weekly rebalancing, 25 bps transaction costs, and an equal-weight
buy-and-hold benchmark with no rebalancing costs — all three momentum scoring
variants produced lower returns and worse risk-adjusted metrics than the benchmark
across every measured dimension.

All three t-statistics are negative. This means momentum rotation produced negative
average weekly excess returns relative to equal-weight over the 836-week test period.
After Bonferroni correction, no variant rejects the null (H₀: mean excess = 0) at
α = 0.0167. Variant B reaches raw significance (p = 0.037), but in the direction of
underperformance, not outperformance.

Under these specific conditions, the momentum scoring mechanism did not produce
positive excess returns over the equal-weight benchmark after transaction costs.

### What this experiment did not demonstrate

This experiment does not establish that momentum signals are without value in general.
The test was limited to three assets, one 15-year window, one rebalance frequency,
and one benchmark construction. The result cannot be generalised beyond these
conditions.

Specifically, this experiment did not test:

- A larger or more diverse asset universe with greater cross-sectional return dispersion.
- Alternative rebalance frequencies (monthly, quarterly).
- A rebalanced equal-weight benchmark (which would have incurred its own costs).
- Sub-period performance across distinct market regimes.

### Limitations

1. **Asset universe size.** Three assets provide limited cross-sectional opportunity
   for signal-driven selection. Equal-weight may represent a structurally stronger
   baseline in a small-universe setting regardless of signal quality.

2. **Benchmark asymmetry.** The equal-weight benchmark never rebalances and incurs
   zero transaction costs. This construction favours the benchmark when active
   strategies generate frequent weekly turnover.

3. **Single time period.** The 2009–2024 window includes a persistent US equity
   bull market. Performance of the benchmark or the strategies may differ materially
   over other time periods.

### Next Steps

A well-scoped follow-on experiment would vary one condition at a time: either
expanding the asset universe to test whether greater cross-sectional dispersion
changes the result, or using a rebalanced equal-weight benchmark to equalise
transaction cost treatment between the benchmark and the strategies under test.
