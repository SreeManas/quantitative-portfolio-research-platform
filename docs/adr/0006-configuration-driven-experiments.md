# ADR-006: Configuration-Driven Experiments

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
Magic numbers scattered in source code make reproducibility impossible. Parameter changes cannot be tracked easily, and experiments become un-auditable.

## Decision
All parameters (assets, dates, indicator periods, strategy logic flags) must be extracted into a centralized configuration system (`config/default.yaml`). Experiments will be defined by YAML configuration files that override defaults.

## Alternatives Considered
- **Hardcoding parameters in strategy files:** Rejected. Unscientific and error-prone.
- **CLI arguments:** Rejected. Hard to track and reproduce complex multi-asset parameter sets.

## Trade-offs
Requires building a configuration loader and passing config objects through the entire pipeline.

## Consequences
100% reproducible experiments. The configuration file serves as a complete record of the experiment's assumptions.

## Related Experiments
- All

## Related Paper Sections
- Appendix A: Complete Parameter Tables

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
