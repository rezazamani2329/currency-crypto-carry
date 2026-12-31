# Fragile Coins: Extreme Funding Rates and Crash Risk in Cryptocurrency Markets

Reza Zamani and Paraj Goyal, 2026.

- `extreme_funding_crash_risk.pdf` / `.tex`: the paper (the LaTeX needs `refs.tex`, `figures/`, `tables/tex/`, and the CJKutf8 package for three coins with Chinese tickers).
- `code/`: run in order. `00_download.py` (optional, downloads from Binance), `01_analysis.py`, `02_robustness.py`, `03_carry.py`, `04_figures.py`, `05_tables.py`. Needs pandas, numpy, scipy, statsmodels and matplotlib.
- `data/`: Binance funding payments (`funding.csv.xz`), daily candles (`klines.csv.xz`), the weekly panel (`main_panel.csv.xz`), and the 186 contracts that are not cryptocurrencies (`excluded_contracts.txt`).
- `tables/`: results as CSV and, in `tables/tex/`, as LaTeX. `coin_list.csv` lists all 668 coins with first and last day, weeks in the sample, crashes and jumps.
- `figures/`: the 14 figures as PDF and PNG.

All results can be rebuilt from the files in `data/` in about two minutes, without a download.
