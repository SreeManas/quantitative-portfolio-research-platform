# ADR-003: Paper Evolves Alongside the Code

**Decision Date:** 2026-07-16
**Owner:** Bangaru
**Status:** Accepted

## Context
In many computational projects, the research paper is written at the very end, leading to disjointed narratives, forgotten assumptions, and retrofitted hypotheses.

## Decision
The research paper (`paper/draft.md`) must be scaffolded during Phase 0 and evolve iteratively as code is implemented and experiments are run. Every section of the paper must map directly to an experiment or methodological component in the codebase.

## Alternatives Considered
- **Write code first, paper last:** Rejected. Leads to "research by wandering around" and loss of methodological rigor.

## Trade-offs
Requires constant context-switching between software engineering and academic writing. 

## Consequences
The research question remains central to all development. If a piece of code doesn't contribute to a section of the paper, it shouldn't be written.

## Related Experiments
- All

## Related Paper Sections
- All

## Revision History
| Date | Author | Description |
|------|--------|-------------|
| 2026-07-27 | Agent | Initial ADR creation |
