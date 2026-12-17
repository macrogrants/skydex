# Files for wdj2044-0713

- `epochs.csv`: Measurements plotted.
- `decam_control.csv`: DECam: the star and nearby stars.
- `numbers.json`: Quoted numbers.
- `decam_control.py`: DECam test (needs the raw data).
- `make_figure.py`: How the numbers and figure were made (needs the raw data).

Columns of `epochs.csv`: `yr` decimal year; `mag` magnitude; `err` error (mag); `n` number of measurements.
Columns of `decam_control.csv`: `n` number of measurements.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.
