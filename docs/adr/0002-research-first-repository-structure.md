# ADR-002: Research-First Repository Structure

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
The repository needs to support quantitative research, code development, and paper authoring simultaneously. A standard software engineering layout (just `src/` and `tests/`) does not accommodate the rigorous documentation, experiment tracking, and manuscript generation required.

## Decision
Adopt a research-first repository structure where `docs/`, `paper/`, `experiments/`, and `config/` sit as first-class peers to `src/` and `tests/`.

## Alternatives Considered
- **Standard python package layout:** Rejected. Hides the research focus and makes it harder to map experiments to code.
- **Jupyter Notebook-centric layout:** Rejected. Notebooks are poor for maintaining complex, versioned software architectures and testing.

## Trade-offs
Increases initial scaffolding overhead (Phase 0) before any functional code is written.

## Consequences
The repository functions as a complete, self-contained research laboratory. It signals to reviewers that this is a scientific endeavor, not just a software project.

## Related Experiments
- All

## Related Paper Sections
- All

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
