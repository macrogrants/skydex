# Files for 2qz-j1302-0149

- `epochs.csv`: All 1,387 measurements, barycentric times.
- `fit_cycle.py`: Period check, each survey on its own.
- `make_figure.py`: Makes the figure.

Columns of `epochs.csv`: `bmjd` barycentric modified Julian date; `dmag` magnitude minus the band's mean; `err` error (mag).

Run in this folder: `uv run --with numpy --with pandas python fit_cycle.py`
