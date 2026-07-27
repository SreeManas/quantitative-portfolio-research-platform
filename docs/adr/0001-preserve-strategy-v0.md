# ADR-001: Preserve Strategy V0 Unchanged

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
The project began by auditing a legacy trading script that reported exceptional historical performance (Calmar > 5). The audit revealed severe data errors (e.g., using close-to-close prices for ATR) and look-ahead bias (global max normalization). We must decide how to handle these errors in the research platform.

## Decision
Strategy V0 must faithfully reproduce the legacy code, including all incorrect mathematical logic, look-ahead bias, and magic numbers. We will not "fix" V0.

## Alternatives Considered
- **Fix the errors immediately:** Rejected. If we fix the errors without preserving the original state, we cannot measure the impact of those errors on reported performance.

## Trade-offs
We are intentionally writing mathematically incorrect code in `v0_legacy.py` and must maintain it indefinitely.

## Consequences
We establish a baseline. The difference between V0 and V1 (which contains the scientific corrections) will allow us to quantify the "overfitting tax" or bias inflation in the original strategy.

## Related Experiments
- EXP-001: Baseline Reproduction
- EXP-002: Scientific Correction Impact

## Related Paper Sections
- Section 3: The Original Strategy
- Section 5.1: Baseline Reproduction

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
