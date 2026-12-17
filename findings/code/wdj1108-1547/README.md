# Files for wdj1108-1547

- `epochs.csv`: All measurements plotted.
- `ps1_control.csv`: Pan-STARRS comparison stars, night by night.
- `numbers.json`: Quoted numbers.
- `make_figure.py`: Makes the figure.
- `assemble.py`: How the table was made (needs the raw data).

Columns of `epochs.csv`: `mjd` modified Julian date; `mag` magnitude; `err` error (mag); `n` number of measurements; `yr` decimal year; `delta` magnitudes fainter than the normal level.
Columns of `ps1_control.csv`: `yr` decimal year; `comp_sd` scatter of the comparison stars (mag); `n_comp` number of comparison stars.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib python make_figure.py`
