# Files for wdj2043-0705

- `epochs.csv`: All measurements, barycentric times.
- `numbers.json`: Quoted numbers.
- `fit_cycle.py`: Period check, each survey on its own.
- `assemble.py`: How the table and figure were made (needs the raw data).

Columns of `epochs.csv`: `bmjd` barycentric modified Julian date; `mag` magnitude; `err` error (mag); `d` magnitudes fainter than before; `phase` phase of the fitted cycle; `dm` magnitude minus the band's fitted mean.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.

Run in this folder: `uv run --with numpy --with pandas python fit_cycle.py`
