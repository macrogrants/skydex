# Files

- `periods.csv`: all 43 stars that passed the search without a period in the literature. `group` says what happened to each: `listed` (27), `published by Flanagan 2026` (3), `third survey, not counted` (5), `published in Gaia DR4` (1), `weak` (7). Periods in minutes; low and high mark the range with chi-square within 9 of the best. Amplitudes are half the full range of the fitted sine, in magnitudes.
- `folds.csv`: averages in 8 phase bins per star and band (magnitude minus the star's mean). Each star has one starting point (phase 0) for all three curves. ZTF times come from the SNAD mirror, which gives them at mid-exposure and already corrected to the Sun; they were moved to TDB. Gaia times were moved from TCB to TDB (a constant 19.6 s here).
- `make_figure.py`: draws the figure from these two tables.
- `ATLAS_TEST.md`: rules of the ATLAS test, written before the ATLAS data arrived.

Run: `uv run --with numpy --with pandas --with matplotlib --with pillow python make_figure.py`

- `k2_j1339-0713.csv`: K2 brightness of J1339-0713 (per cent, 10-minute averages, 6-hour running median removed; times are BJD TDB minus 2400000.5). `check_k2.py` finds its period and compares it with the one from Gaia and ZTF: `uv run --with numpy --with pandas python check_k2.py`
