# Files for wdj0558-5408

- `gaia_visits.csv`: Gaia visits.
- `decam_nights.csv`: DECam nights.
- `numbers.json`: Same values as JSON.
- `make_figure.py`: Makes the figure.

Columns of `gaia_visits.csv`: `yr` decimal year; `n` number of measurements; `d` magnitudes fainter than before.
Columns of `decam_nights.csv`: `yr` decimal year; `n` number of measurements; `d` magnitudes fainter than before.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib python make_figure.py`
