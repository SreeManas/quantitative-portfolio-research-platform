# Development Roadmap

*This is a living document. If a better approach is discovered during implementation, the roadmap will be updated before proceeding.*

---

## Research Question

> Can a manually designed systematic multi-asset portfolio strategy generalize out-of-sample after rigorous scientific validation, and what proportion of its reported in-sample performance can be attributed to overfitting?

## Strategy Version Plan

| Version | Purpose | Key Question |
|---------|---------|-------------|
| V0 | Legacy reproduction | Can we reproduce the reported metrics? |
| V1 | Scientific correction | How much performance was due to data errors and look-ahead bias? |
| V2 | Out-of-sample validation | Does any alpha survive walk-forward testing? |
| V3 | Statistical quantification | How confident are we in the remaining performance? |

---

## Phase 0: Research Infrastructure *(Complete)*

**Status:** Complete (2026-07-16)

No strategy code. Only documentation, configuration, and scaffolding.

**Deliverables:** Repository structure, legacy preservation, pyproject.toml, config/default.yaml, docs/ infrastructure, paper/ skeleton, CLAUDE.md.

**Audit:** Self-reviewed 2026-07-27. Score 93/100 after fixes.

---

## Phase 1A: Data Layer and Indicator Library

**Objectives:** Data acquisition, Data loading, Indicator implementations, Unit validation.
Build the foundational data layer (OHLCV via yfinance) and unified indicator library (RSI, ATR, MA). Write comprehensive unit tests against known mathematical references.

---

## Phase 1B: Research Infrastructure

**Objectives:** Analytics, Metrics, Configuration, Testing, Strategy framework.
Build the infrastructure that future experiments rely on. This includes the abstract strategy framework, the configuration loader, and the custom metrics library (replacing empyrical).

---

## Phase 1C: Baseline Reproduction (EXP-001)

**Objectives:** Port Strategy V0, Reproduce original results, Compare against legacy implementation, Verify reproducibility.
Port the legacy code strictly as Strategy V0. Validate that the reproduced metrics match the frozen legacy implementation outputs within an acceptable tolerance.

## Phase 2: Scientific Correction → V1

**Experiment:** EXP-002 (Scientific Correction Impact)

Fix ATR (use real OHLCV), remove look-ahead bias, unify transaction costs. Measure the V0→V1 performance difference — this is the paper's central finding.

---

## Phase 3: Validation → V2

**Experiments:** EXP-003 (Walk-Forward), EXP-004 (Benchmarks)

Build walk-forward validation engine and benchmark strategies. Determine whether the strategy produces genuine out-of-sample alpha.

---

## Phase 4: Statistical Validation → V3

**Experiments:** EXP-005 (Sensitivity), EXP-006 (Monte Carlo), EXP-007 (Significance)

Bootstrap confidence intervals, parameter sensitivity heatmaps, Monte Carlo drawdown analysis, Sharpe significance testing.

---

## Phase 5: Dashboard and Paper

**Experiment:** EXP-008 (Generalization, optional)

Streamlit dashboard, experiment tracking, paper finalization.

---

## Phase 6: CI/CD and Release

GitHub Actions, linting, type checking, public release preparation.

---

*Last updated: 2026-07-16*
