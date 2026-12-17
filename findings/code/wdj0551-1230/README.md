# Files for wdj0551-1230

- `epochs.csv`: All measurements plotted.
- `numbers.json`: Quoted numbers.
- `make_figure.py`: Makes the figure.
- `assemble.py`: How the table was made (needs the raw data).

Columns of `epochs.csv`: `mjd` modified Julian date; `yr` decimal year; `off` magnitudes fainter than the usual level; `err` error (mag); `n` number of measurements; `comps` number of comparison stars.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib python make_figure.py`
