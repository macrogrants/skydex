# Files for wdj0152-2326

- `epochs.csv`: All measurements plotted.
- `gaia_visits.csv`: Gaia visits, recorded or not.
- `ztf_controls.csv`: ZTF season averages at the star and at five control positions.
- `plates.csv`: Plate measurements.
- `make_figure.py`: Makes the light-curve figure.
- `atlas_seasons.csv`: ATLAS season averages.
- `skymapper_images.csv`: SkyMapper measurements, image by image.
- `skymapper_runs.csv`: SkyMapper averages per observing run.
- `galex_mast.csv`: The GALEX catalogue row (MAST).
- `smss_phot.py`: SkyMapper photometry (needs the raw data).
- `plate_phot.py`: Plate photometry (needs the raw data).
- `atlas_seasons.py`: ATLAS season averages (needs the raw data).

Scripts marked "needs the raw data" read local copies of the public survey images and tables, which are not attached; they are here to show the method. Plate images are not attached (Digitized Sky Survey scans may not be redistributed here); `plates.csv` holds our measurements.

Magnitudes in `epochs.csv` are in the band named in the `band` column; `kind` says whether a row is a measurement or a limit.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib --with pillow python make_figure.py . "WDJ0152-2326: steady from 2010, fainter than 22.5 in 2020-21, back at its old brightness since 2024"`
