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

## Phase 0: Research Infrastructure *(Current)*

**Status:** In progress

No strategy code. Only documentation, configuration, and scaffolding.

**Deliverables:** Repository structure, legacy preservation, pyproject.toml, config/default.yaml, docs/ infrastructure, paper/ skeleton, CLAUDE.md.

---

## Phase 1: Data, Indicators, and V0 Reproduction

**Experiment:** EXP-001 (Baseline Reproduction)

Build the data layer (OHLCV), unified indicator library, strategy framework, and port legacy code as Strategy V0. Verify V0 reproduces legacy metrics exactly.

---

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
