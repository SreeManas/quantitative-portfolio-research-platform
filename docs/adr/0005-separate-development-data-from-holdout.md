# ADR-005: Separate Development Data From the Final Holdout

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
Data snooping is a severe risk. Even with walk-forward validation, the researcher implicitly learns the dataset's characteristics during development and tuning.

## Decision
Reserve a true holdout period (2024-01-01 to present) that is completely excluded from development, tuning, and initial walk-forward validation. This data will be used exactly once at the very end of the study.

## Alternatives Considered
- **Standard train/test split:** Rejected. Iterative development on the test set ruins its out-of-sample validity.

## Trade-offs
Reduces the amount of data available for walk-forward validation and parameter sensitivity testing by 1 year.

## Consequences
Provides one final, uncontaminated evaluation of strategy robustness. Increases the scientific integrity of the final paper.

## Related Experiments
- EXP-003: Walk-Forward Validation
- EXP-008: Generalization

## Related Paper Sections
- Section 4.4: Walk-Forward Validation

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
