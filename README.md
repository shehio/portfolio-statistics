# Portfolio Statistics

A small Python library for tracking a stock portfolio and computing its statistics, built for a portfolio-management course (Spring 2020). Market data comes from Yahoo Finance via [yfinance](https://github.com/ranaroussi/yfinance).

## What it computes

- **Portfolio tracking** (`src/portfolio.py`, `src/portfoliohelpers.py`): an immutable portfolio of securities plus cash; valuation at a date, weights, trades, transaction costs, splits, dividend collection, management fees, and pre/post-tax liquidation values.
- **Returns** (`src/returnscalculator.py`, `src/inflationhelpers.py`): nominal and inflation-adjusted (real) returns between two dates.
- **Performance attribution** (`src/performance/`): Brinson-style allocation, selection, and interaction effects per asset (both top-down and bottom-up variants), and Carino logarithmic linking of multi-period attribution effects.
- **I/O** (`src/iohelpers.py`): reading Russell index holdings/returns files and writing holdings and account-summary CSV statements.

The `assignments/` directory contains the weekly course assignments that drive the library (managing a simulated $1M, 20-stock portfolio against a Russell benchmark during March–May 2020), along with pickled portfolio snapshots and CSV statements. `calcSectorWeightsAndReturns.R` is the R counterpart used for sector weights/returns.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the tests

```bash
python -m pytest tests/ -m "not network"
```

Drop `-m "not network"` to include `tests/test_apihelpers.py`, which needs the live Yahoo Finance API.

## Running the assignments

```bash
PYTHONPATH=. python assignments/assignment3.py
```

The scripts read the 2020 files in `assignments/statements/` and `assignments/pkls/`, and write to `assignments/output/`, which git ignores. Scripts that price the whole portfolio stop with an error today, because Yahoo no longer has prices for some of its 2020 tickers.

## Caveats

- Historical price lookups use unadjusted closes (`auto_adjust=False`) to match the values used when the assignments were written.
- The 15 May and 22 May 2020 statements and pickles came from the code before its 2026 fix, which counted Apple's 8 May dividend ($303.40) in two weeks.
