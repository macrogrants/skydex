# Files for wdj0357-3322

- `epochs.csv`: All measurements plotted.
- `atlas_rise_nights.csv`: ATLAS night by night around the rise.
- `numbers.json`: Quoted numbers.
- `make_figure.py`: Makes the figure.
- `assemble.py`: How the table was made (needs the raw data).

Columns of `epochs.csv`: `mjd` modified Julian date; `brighter` magnitudes brighter than the 2018-2022 level; `err` error (mag); `n` number of measurements; `comps` number of comparison stars; `comp_sd` scatter of the comparison stars (mag); `yr` decimal year.
Columns of `atlas_rise_nights.csv`: `mjd` modified Julian date; `brighter` magnitudes brighter than the 2018-2022 level; `n` number of measurements.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib python make_figure.py`
