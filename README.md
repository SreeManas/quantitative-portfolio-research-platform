# Quantitative Portfolio Research Platform

## Deconstructing Backtest Alpha: A Systematic Study of Overfitting in Multi-Asset Momentum Strategies

### Research Question

> Can a manually designed systematic multi-asset portfolio strategy generalize out-of-sample after rigorous scientific validation, and what proportion of its reported in-sample performance can be attributed to overfitting?

### Overview

This project transforms a manually-tuned multi-asset portfolio strategy — originally reporting a Calmar ratio of 5.65 and Sharpe ratio of 2.37 — into a rigorous investigation of in-sample overfitting. Rather than presenting impressive backtest metrics as evidence of strategy quality, we systematically decompose reported performance into genuine and illusory components.

The research proceeds through four strategy versions:

| Version | Purpose | Status |
|---------|---------|--------|
| **V0** | Reproduce legacy results exactly (including known errors) | Planned |
| **V1** | Fix data errors and look-ahead bias; measure the impact | Planned |
| **V2** | Apply walk-forward validation and benchmark comparisons | Planned |
| **V3** | Quantify uncertainty with bootstrap CI, Monte Carlo, sensitivity | Planned |

### Repository Structure

```
├── src/qprp/          Python package (data, indicators, strategies, portfolio, backtesting, validation, analytics)
├── config/             Parameter configurations and experiment definitions
├── data/               Raw and processed market data
├── tests/              Unit and integration tests
├── experiments/        Experiment results and reports
├── paper/              Research paper draft, figures, and bibliography
├── docs/               Architecture, methodology, research journal, validation record
├── legacy/             Original code preserved for baseline reproduction
└── notebooks/          Exploratory research notebooks
```

### Installation

```bash
# Clone the repository
git clone https://github.com/bangaru/quantitative-portfolio-research-platform.git
cd quantitative-portfolio-research-platform

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest
```

### Key Documents

- [Research Journal](docs/research_journal.md) — Engineering notebook with discoveries and reasoning
- [Methodology](docs/methodology.md) — Mathematical formulas and assumptions
- [Architecture](docs/architecture.md) — System design documentation
- [Validation](docs/validation.md) — Scientific and engineering validation status
- [Roadmap](docs/roadmap.md) — Development phases and experiment plan
- [Paper Draft](paper/draft.md) — Working research paper

### Assets

- **Gold** (GC=F) — Commodity / safe haven
- **NIFTY 50** (^NSEI) — Indian equity index (converted to USD)
- **S&P 500** (^GSPC) — US equity index

### Author

Bangaru

### License

MIT

### Disclaimer

This project is for educational and research purposes only. Past performance is not indicative of future results. The research explicitly investigates whether reported backtest performance is inflated by overfitting.
