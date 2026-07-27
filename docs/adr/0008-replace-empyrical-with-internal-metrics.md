# ADR-008: Replace empyrical With an Internally Implemented Metrics Library

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
The `empyrical` library is the standard Python package for financial performance metrics, but it has been unmaintained since Quantopian shut down in 2020. It has known edge cases (e.g., in CAGR calculation) and represents a stale, fragile dependency.

## Decision
Write our own metrics module (`src/qprp/analytics/metrics.py`) rather than relying on `empyrical`. The required metrics (CAGR, Sharpe, Calmar, Sortino, max drawdown) are mathematically straightforward and total ~100 lines of code.

## Alternatives Considered
- **Fork and fix empyrical:** Rejected. Too much overhead for just 5-6 metric functions.
- **Use pyfolio:** Rejected. Also largely unmaintained and overly complex for our specific needs.

## Trade-offs
We must write and thoroughly unit-test our own metrics functions to ensure mathematical correctness.

## Consequences
Eliminates a fragile dependency. Provides complete transparency and auditability into how metrics are calculated, which is critical for a paper investigating performance validity.

## Related Experiments
- All

## Related Paper Sections
- Section 4.5: Statistical Tests

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
