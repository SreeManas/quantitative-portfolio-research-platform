# ADR-004: Experiment-Driven Development

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
Development must follow a scientific process to answer the core research question. Feature-driven development (e.g., "build an options pricing module") distracts from the goal.

## Decision
Development is structured strictly around discrete experiments (EXP-001 to EXP-007). We only build the software features required to execute the next experiment.

## Alternatives Considered
- **Feature-driven framework development:** Rejected. We are not building a generic backtesting platform; we are conducting a specific study on overfitting.

## Trade-offs
Limits the scope and generalization of the software platform in the short term.

## Consequences
A linear, focused development roadmap. Progress is measured by experiments completed rather than features shipped.

## Related Experiments
- All

## Related Paper Sections
- Section 4: Methodology
- Section 5: Results

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
