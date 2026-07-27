# ADR-007: Versioned Strategy Evolution (V0 → V1 → V2)

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
As we discover errors or implement better methodologies (e.g., removing look-ahead bias), we need to track how these changes impact performance. Overwriting the strategy logic destroys the baseline.

## Decision
Treat each major strategy revision as a separate, immutable module. 
- V0: Legacy reproduction
- V1: Scientific corrections
- V2: Out-of-sample ready
- V3: Statistically validated

## Alternatives Considered
- **Git branches/commits:** Rejected. Hard to run side-by-side comparisons of different versions in a single experiment script.

## Trade-offs
Code duplication across strategy versions.

## Consequences
We can run `V0` and `V1` simultaneously in an experiment script to mathematically isolate the exact performance delta caused by a specific scientific correction.

## Related Experiments
- EXP-002: Scientific Correction Impact

## Related Paper Sections
- Section 4.1: Strategy Versioning

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
