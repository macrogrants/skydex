# Files for wdj0811-6151

- `epochs.csv`: Every brightness measurement used.
- `gaia_visits.csv`: Gaia visits, star recorded or not.
- `decam_exposures.csv`: DECam exposures, with archive file names.
- `phot.py`: Aperture photometry (needs the DECam images).
- `make_figure.py`: Makes the figure.

Columns of `epochs.csv`: `year` year; `mag` magnitude; `err` error (mag); `comp_scatter` scatter of the comparison stars (mag); `n_comp` number of comparison stars.
Columns of `gaia_visits.csv`: `year` year; `recorded` 1 = star recorded on that visit.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib python make_figure.py`

DECam photometry: apertures of 3 to 6 pixels radius following the image quality, sky from a ring around the star; zero points from Gaia stars in the same image, with Gaia G and BP-RP turned into g and r by published colour relations.
