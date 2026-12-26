# Files

- `periods.csv`: all 43 stars that passed the search and had no published period known to us then (found later: J1603+1409, Scholz et al. 2018; J2218-0000 and, roughly, J0142+1315 and J1333+0016, Lawrie 2013; J0006+0755, J1532+1535, J1716+2850 and J0804+1827, tables of Bustabad Alonso 2026, Zenodo 25522074 and 25522086). `group` says what happened to each: `listed` (27), `published by Flanagan 2026` (3), `third survey, not counted` (5), `published in Gaia DR4` (1), `weak` (7). Periods in minutes; low and high mark the range with chi-square within 9 of the best. Amplitudes are half the full range of the fitted sine, in magnitudes.
- `folds.csv`: averages in 8 phase bins per star and band (magnitude minus the star's mean). Each star has one starting point (phase 0) for all three curves. ZTF times come from the SNAD mirror, which gives them at mid-exposure and already corrected to the Sun; they were moved to TDB. Gaia times were moved from TCB to TDB (a constant 19.6 s here).
- `make_figure.py`: draws the figure from these two tables and `longer_cycles_epochs.csv` (last row).
- `ATLAS_TEST.md`: rules of the ATLAS test, written before the ATLAS data arrived.

Run: `uv run --with numpy --with pandas --with matplotlib --with pillow python make_figure.py`

- `k2.csv`: K2 brightness of J1339-0713 (10-minute averages) and J2314-0642 (every 30 minutes), change in per cent, slow trends removed; times are BJD TDB minus 2400000.5. `check_k2.py` finds their periods.
- `longer_cycles_epochs.csv`: Gaia and ZTF measurements of J0006+0755, J2314-0642, J1446+2826, J1133+7906, J1754+3846 and J1841+5249 (`set` separates the ZTF fields; magnitudes minus the median of each set). `check_longer_cycles.py` tests whether their light repeats only after two or three listed periods (seconds).
- `j0803+1229_epochs.csv`: Gaia, ZTF (g, r, i) and ATLAS (o, c) measurements of WDJ0803+1229, barycentric times. `check_j0803.py` finds its 26.647-minute cycle and gives size and moment in each colour (seconds).
- `j2314-0642_epochs.csv`: Gaia and ZTF measurements of J2314-0642. `check_j2314.py` shows that its period is 727.1 minutes, three times the listed one.

Run any check with `uv run --with numpy --with pandas python <script>`.
