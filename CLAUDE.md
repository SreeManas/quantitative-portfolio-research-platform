# CLAUDE.md — Project Memory

---

# Project Vision

**Research Question:** How does reported historical performance of a manually-designed systematic multi-asset portfolio strategy degrade as sources of backtesting bias (data errors, look-ahead bias, and in-sample optimization) are progressively removed through rigorous scientific validation?

**Working Paper Title:** *Deconstructing Backtest Alpha: A Systematic Study of Overfitting in Multi-Asset Momentum Strategies*

**Repository Purpose:** A research-grade quantitative portfolio research platform that transforms a manually-tuned high-Calmar strategy into a rigorous investigation of in-sample overfitting in systematic trading strategies.

**Long-Term Objective:** The finished project should demonstrate quantitative finance, portfolio optimization, risk management, statistical validation, financial engineering, software engineering, and research methodology at a level suitable for a flagship GitHub project, an undergraduate research paper, or inclusion in a Master's application portfolio.

---

# Current Architecture

**Status:** Phase 0 complete. Infrastructure in place. No strategy code yet.

## Repository Structure (After Phase 0)

```
quantitative-portfolio-research-platform/
├── CLAUDE.md                              # Project memory (this file)
├── README.md                              # Project documentation
├── pyproject.toml                         # Python packaging + dependencies
├── .gitignore
├── config/
│   ├── default.yaml                       # All parameters with documentation
│   └── experiments/                       # Experiment configurations (empty)
├── data/{raw,processed}/                  # Market data (empty, downloaded in Phase 1)
├── src/qprp/                              # Python package (skeleton only)
│   ├── __init__.py
│   ├── data/, indicators/, strategies/
│   ├── portfolio/, backtesting/, validation/
│   ├── analytics/, experiment/
├── tests/                                 # Test suite (empty)
├── experiments/{results,archive}/         # Experiment outputs (empty)
├── paper/
│   ├── draft.md                           # Paper skeleton
│   ├── references.bib                     # Initial bibliography
│   ├── figures/, tables/
├── docs/
│   ├── architecture.md, methodology.md
│   ├── research_journal.md, validation.md, roadmap.md
├── legacy/                                # Original code (frozen)
│   ├── README.md
│   ├── *.py (all original strategy files)
│   ├── historical_data_2009_2024.csv
│   └── outputs/ (original CSVs and PNGs)
└── notebooks/
```

## Pipeline

*Not yet implemented. Planned pipeline:*

1. Load OHLCV data → 2. Compute indicators → 3. Generate signals (per strategy version) → 4. Portfolio allocation → 5. Risk management → 6. Backtesting → 7. Validation → 8. Analytics

---

# Research Decisions

## RD-001: Central Research Question (2026-07-16)

**Decision:** Frame the project around a specific research question rather than building a generic framework.

**Question chosen:** "Can a manually designed systematic multi-asset portfolio strategy generalize out-of-sample after rigorous scientific validation, and what proportion of its reported in-sample performance can be attributed to overfitting?"

**Reasoning:** A research project needs a clear question to answer. Without one, development becomes feature-driven rather than research-driven. This question is valuable regardless of outcome — a finding that the strategy does NOT generalize is equally publishable because it demonstrates the methodology.

**Alternatives considered:**
- "What is the optimal multi-asset momentum portfolio strategy?" — Rejected: too open-ended, leads to framework building
- "How should systematic strategies be validated?" — Rejected: too broad, more suitable for a textbook chapter

## RD-002: Strategy Versioning (2026-07-16)

**Decision:** Treat each major strategy revision as a separate, immutable version (V0→V1→V2→V3).

**Reasoning:** The research narrative depends on comparing versions. V0 is the legacy code with its flaws. V1 is the scientifically corrected version. The difference between them quantifies the "overfitting tax." Without versioning, we cannot make this comparison.

**Tradeoff:** More code to maintain (each version preserved). Worth it for the research value.

## RD-003: Replace empyrical Dependency (2026-07-16)

**Decision:** Write our own metrics module instead of depending on empyrical.

**Reasoning:** empyrical has been unmaintained since Quantopian shut down in 2020. Its CAGR implementation has known edge-case issues. The metrics we need (CAGR, Sharpe, Calmar, Sortino, max drawdown) total ~100 lines of straightforward math. Full control of our metrics eliminates a fragile dependency and makes calculations transparent and auditable.

## RD-004: Infrastructure Before Code (2026-07-16)

**Decision:** Phase 0 produces only documentation, configuration, and scaffolding — no strategy code.

**Reasoning:** Research projects fail when they rush to results. Setting up the paper skeleton, experiment config system, research journal, and documentation infrastructure before writing code ensures that every subsequent change is documented and reproducible. This also forces us to think through the methodology before implementing it.

## RD-005: Dual Documentation System (2026-07-16)

**Decision:** Maintain both CLAUDE.md (machine memory) and docs/research_journal.md (human-readable narrative).

**Reasoning:** CLAUDE.md serves AI continuity — structured sections, checklists, decision records. The research journal serves human understanding — narrative prose explaining discoveries, failures, and reasoning. The paper draws from the journal; AI continuity draws from CLAUDE.md. These are complementary, not redundant.

## RD-006: V0 Must Reproduce Legacy Flaws (2026-07-16)

**Decision:** Strategy V0 must faithfully reproduce the legacy code including incorrect ATR, look-ahead bias, and all magic numbers.

**Reasoning:** The research depends on the V0→V1 comparison. If V0 already fixes bugs, we cannot measure the impact of those fixes. V0 is a historical record — it shows what the original strategy actually did. Fixes come in V1.

## RD-007: Asset Universe — Keep Original Three (2026-07-16)

**Decision:** Keep Gold, NIFTY, SPX through V3. Asset expansion only in EXP-008 as a generalization test.

**Reasoning:** Changing the asset universe mid-study would confound the overfitting analysis. We need to hold the universe constant to isolate the effect of methodological corrections.

## RD-008: Data Source — yfinance with Abstraction (2026-07-16)

**Decision:** Continue using yfinance. Keep the data layer abstract so another provider can be substituted later.

**Reasoning:** yfinance is sufficient for research purposes. Limitations (adjusted prices, gaps, revisions) will be documented. The abstract data interface ensures we can upgrade without changing downstream code.

## RD-009: Long/Short — Support Both as Configurable (2026-07-16)

**Decision:** Design the framework to support both long-only and long-short as configurable options. Compare them experimentally.

**Reasoning:** The legacy code allows shorting (Signal = -1). The research should determine whether shorting adds value or introduces additional overfitting risk.

## RD-010: Python Version — Target 3.11+ (2026-07-16)

**Decision:** Target Python 3.11+.

**Reasoning:** User preference. Python 3.11 offers significant performance improvements and modern typing features.

## RD-011: Risk-Free Rate — Configurable (2026-07-16)

**Decision:** Make the risk-free rate configurable with a default of 0. Allow actual Treasury rates for comparison experiments.

**Reasoning:** Default 0 is simpler and makes Sharpe ratio = excess return over zero. Configurable rate allows future experiments to use actual risk-free rates for more accurate metrics.

## RD-012: Survivorship Bias — Document as Limitation (2026-07-16)

**Decision:** Document survivorship bias honestly as a limitation rather than attempting to solve it.

**Reasoning:** Properly addressing survivorship bias would require a delisted-inclusive dataset, which is beyond scope. Honest documentation is more valuable than a partial fix.

## RD-013: Data Snooping — Reserve Holdout Period (2026-07-16)

**Decision:** Reserve the most recent unseen data as a final holdout evaluation. Avoid looking at that period until the primary methodology is complete.

**Reasoning:** Even with walk-forward validation, the developer has seen the data during development. A true holdout period provides one final uncontaminated evaluation.

## RD-014: Living Roadmap (2026-07-16)

**Decision:** Treat the roadmap as a living research document. If an architectural decision is no longer optimal during implementation, pause and recommend updates before proceeding.

**Reasoning:** Research projects discover better approaches during execution. A rigid roadmap prevents adaptation. This policy prioritizes scientific rigor over implementation speed.

---

# Experiment Log

## EXP-001: Baseline Reproduction (Planned)

| Field | Value |
|-------|-------|
| **ID** | EXP-001 |
| **Date** | Planned for Phase 1 |
| **Hypothesis** | New architecture reproduces legacy V0 metrics within 0.01% tolerance |
| **Implementation** | Port legacy code to new framework; run on same data with same parameters |
| **Expected Result** | CAGR ≈ 17.56%, Sharpe ≈ 2.37, Calmar ≈ 5.65, Max DD ≈ -3.11% |
| **Actual Result** | *Not yet run* |
| **Conclusion** | *Pending* |

---

# Implemented Changes

## 2026-07-16 — Planning Phase

- **Performed full code audit** of legacy codebase (portfolio_high_calmar.py, high_calmar_strategy.py, nifty_high_calmar_strategy.py, spx_high_calmar_strategy.py)
- **Identified 11 scientific/architectural problems** including incorrect ATR, look-ahead bias, curve-fitting, duplicated code, missing OHLC data, hardcoded paths, side effects at import, no benchmarks, no statistical tests, inconsistent transaction costs
- **Established central research question** and working paper title
- **Designed 6-phase implementation roadmap** organized around research experiments (EXP-001 through EXP-008)
- **Introduced strategy versioning** (V0→V1→V2→V3)
- **Designed experiment configuration system** (config/experiments/exp_NNN.yaml)
- **Planned documentation infrastructure** (docs/, paper/)
- **Created CLAUDE.md** (this file)
- **Files changed:** CLAUDE.md (created), implementation_plan.md (artifact, 2 versions)
- **Files NOT changed:** All legacy code files remain untouched

## 2026-07-16 — Phase 0: Research Infrastructure

- **Moved all legacy files** to `legacy/` directory (5 Python files, 1 CSV, 2 docs, 8 output files)
- **Created repository directory structure** (src/qprp/ with 8 subpackages, config/, data/, tests/, experiments/, paper/, docs/, .github/workflows/)
- **Created pyproject.toml** — Python packaging with pinned deps, ruff/mypy/pytest config. empyrical deliberately excluded.
- **Created config/default.yaml** — extracted every parameter from all 4 legacy strategy files with source annotations and [STANDARD]/[TUNED]/[ARBITRARY] classifications
- **Created docs/architecture.md** — system architecture, data flow, design principles
- **Created docs/methodology.md** — all mathematical formulas with notes on legacy deviations
- **Created docs/research_journal.md** — first entry documenting project origin and code audit findings
- **Created docs/validation.md** — scientific and engineering validation checklists
- **Created docs/roadmap.md** — living development roadmap
- **Created paper/draft.md** — paper skeleton with all section headings, research question, abstract template
- **Created paper/references.bib** — initial bibliography (12 papers covering overfitting, momentum, risk management, walk-forward analysis)
- **Created README.md** — complete rewrite reflecting research-driven project direction
- **Created .gitignore** — comprehensive Python + data gitignore
- **Created legacy/README.md** — provenance documentation for legacy code
- **Recorded user decisions** as RD-007 through RD-014 in this file
- **Files created (new):** 18 files across docs/, paper/, config/, src/, legacy/
- **Files modified:** CLAUDE.md, README.md, pyproject.toml
- **Files deleted:** requirements.txt (replaced by pyproject.toml)
- **No strategy code written** — Phase 0 is infrastructure only

## 2026-07-27 — Phase 0 Self-Audit and Fixes

- **Conducted comprehensive Phase 0 review** — examined every file against research-grade standards
- **Identified 11 issues** (3 must-fix, 8 should-fix), resolved all 11
- **M-1 Fix:** Widened numpy bound from `<2.0` to `<3.0` (numpy 2.x is stable since mid-2024)
- **M-2 Fix:** Added missing `tuned_higher_calmar_ratio_strategy_spx` parameters to config/default.yaml (50+ params). Clarified that `combined_spx_strategies` is the function actually called by the portfolio orchestrator.
- **M-3 Fix:** Resolved holdout overlap — development date range now ends `2023-12-31`, holdout starts `2024-01-01`. No overlap.
- **S-1 Fix:** Cleaned up `src/qprp.egg-info/` build artifact
- **S-2 Fix:** Created `tests/conftest.py` with shared fixtures (sample_ohlcv, sample_close_only, sample_returns, sample_multi_asset_prices)
- **S-3 Fix:** Added `scipy>=1.12.0,<2.0` to core dependencies (needed for Phase 4 statistics)
- **S-4 Fix:** Capped ruff to `<1.0`
- **S-5 Fix:** Documented RSI implementation difference (EWM in SPX combined vs SMA in Gold/NIFTY)
- **S-6 Fix:** Clarified V0 vs V1+ return type (simple vs log) in methodology.md
- **S-7 Fix:** Updated roadmap Phase 0 status to "Complete"
- **S-8 Fix:** Removed redundant "Planned Architecture" section from CLAUDE.md
- **Post-fix score: 93/100**

---

# Validation Status

- [ ] Proper OHLCV data
- [ ] Correct ATR implementation
- [ ] Look-ahead bias removed
- [ ] Train/Test split
- [ ] Walk-forward validation
- [ ] Parameter sensitivity analysis
- [ ] Benchmark comparison
- [ ] Monte Carlo validation
- [ ] Statistical significance tests
- [ ] Dashboard
- [ ] Research paper

---

# Known Problems

## Scientific Issues (In Legacy Code)

1. **Incorrect ATR** — All 3 strategy files compute ATR using `rolling(2).max/min` on Close prices as proxy for High/Low. ATR requires actual OHLC data.
2. **Look-ahead bias** — `portfolio_high_calmar.py` line 78: `ram_avg / ram_avg.abs().max()` uses full-sample maximum to normalize, leaking future information into past decisions.
3. **Extreme curve-fitting** — SPX strategy (`combined_spx_strategies`) contains 20+ manually-tuned magic numbers with no theoretical justification.
4. **No out-of-sample validation** — All parameters tuned on the full 2009-2024 dataset.
5. **No benchmark comparison** — Cannot determine if the strategy adds value over passive alternatives.
6. **Close-only data** — `historical_data_2009_2024.csv` contains only Close prices, making all intraday indicators (ATR, True Range) fundamentally wrong.

## Technical Debt (In Legacy Code)

1. `compute_rsi()` and `compute_atr()` duplicated across 3 files
2. Hardcoded absolute paths (`/Users/bangaru/CascadeProjects/...`)
3. Side effect at import: `export_strategy_documentation_word()` called at module level in `portfolio_high_calmar.py` line 300
4. `docx` dependency crashes if not installed
5. Inconsistent transaction cost models between assets
6. `warnings.filterwarnings('ignore')` suppresses all warnings

## Research Limitations

1. **Survivorship bias** — Gold, NIFTY, SPX are all indices/commodities that survived the study period
2. **Data snooping** — Developer has seen the data during the entire development process
3. **Small asset universe** — Only 3 assets; results may not generalize to larger universes

---

# Future Tasks

## Immediate (Phase 1 — Next)

**Phase 1A: Data Layer and Indicator Library**
- [x] Build `src/qprp/data/downloader.py` — OHLCV acquisition via yfinance
- [x] Build `src/qprp/data/loader.py` — data loading, validation, alignment
- [x] Build `src/qprp/indicators/momentum.py` — RSI (Wilder's), SMA, EMA
- [x] Build `src/qprp/indicators/volatility.py` — correct ATR (OHLC), realized vol
- [x] Write `tests/test_indicators.py` — RSI, ATR, MA against reference values

**Phase 1B: Research Infrastructure**
- [x] Build `src/qprp/strategies/base.py` — abstract Strategy interface
- [x] Build `src/qprp/analytics/metrics.py` — CAGR, Sharpe, Calmar, Sortino (replaces empyrical)
- [x] Build `src/qprp/config.py` — YAML config loader

**Phase 1C: Research Backtesting Engine**
- [x] Build `src/qprp/backtesting/execution.py` — long/flat execution & costs
- [x] Build `src/qprp/backtesting/portfolio.py` — return calculation & equity curve
- [x] Build `src/qprp/backtesting/engine.py` — deterministic signal executor

**Phase 1D: Baseline Reproduction (EXP-001)**
- [ ] Build `src/qprp/strategies/v0_legacy.py` — faithful port of legacy logic
- [ ] Write `tests/test_v0_reproduction.py` — regression test for V0
- [ ] Create `config/experiments/exp_001_baseline.yaml`
- [ ] Run EXP-001 and verify V0 reproduces legacy metrics within tolerance

## Medium-Term (Phases 2–3)

- [ ] Build Strategy V1 with scientific corrections (EXP-002)
- [ ] Build walk-forward validation engine (EXP-003)
- [ ] Implement benchmark strategies (EXP-004)

## Long-Term (Phases 4–6)

- [ ] Bootstrap confidence intervals, parameter sensitivity, Monte Carlo (EXP-005/006/007)
- [ ] Streamlit dashboard
- [ ] CI/CD pipeline
- [ ] Finalize research paper
- [ ] Generalization tests (EXP-008)

## Completed

- [x] ~~Phase 0: Create repository directory structure~~
- [x] ~~Phase 0: Move legacy files to `legacy/`~~
- [x] ~~Phase 0: Create `pyproject.toml`~~
- [x] ~~Phase 0: Create `config/default.yaml` with all extracted parameters~~
- [x] ~~Phase 0: Create `docs/` infrastructure~~
- [x] ~~Phase 0: Create `paper/draft.md` skeleton~~
- [x] ~~Phase 0: Initialize `.gitignore`~~

---

# Lessons Learned

## 2026-07-16 — Planning Phase

1. **ATR computed on Close prices is mathematically wrong, not just imprecise.** The True Range formula requires High, Low, Close — using Close-only gives `rolling(2).max - rolling(2).min` which drastically underestimates true volatility on trending days and overestimates it on mean-reverting days. This is not a minor approximation; it fundamentally changes stop-loss placement and position sizing.

2. **Look-ahead bias can hide in normalization.** The `ram_avg / ram_avg.abs().max()` pattern looks innocent but uses the global maximum of risk-adjusted momentum across the entire dataset to scale values at each point in time. This is a subtle form of look-ahead bias that flatters the strategy in backtest.

3. **High reported metrics (Calmar > 5) should trigger skepticism, not celebration.** A Calmar ratio above 3 sustained over 15 years is extremely rare in published strategies. This is a strong prior signal that the metrics are inflated by some combination of overfitting, look-ahead bias, or data errors.

4. **A plan organized around features ("build the data layer") is weaker than a plan organized around research questions ("can we reproduce the baseline?").** The first version of this plan was software architecture; the second version is research design. The difference matters because it keeps every implementation decision connected to the central question.

5. **Strategy versioning is essential for research projects.** Without immutable versions (V0, V1, V2), there is no way to attribute performance changes to specific corrections. The V0→V1 comparison is the most important measurement in this project.
