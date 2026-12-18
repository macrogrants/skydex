# Files for wdj0830-2453

- `epochs.csv`: All measurements plotted.
- `gaia_visits.csv`: Gaia visits, recorded or not.
- `ztf_controls.csv`: ZTF season averages at the star and at five control positions.
- `plates.csv`: Plate measurements.
- `make_figure.py`: Makes the light-curve figure.
- `atlas_diff.csv`: ATLAS difference fluxes at the star.
- `atlas_diff_era2_bins.csv`: ATLAS averages between the two reference changes.
- `atlas_ctrlA_diff.csv`: ATLAS difference fluxes at the empty control position.
- `atlas_ctrlA_era2_bins.csv`: ATLAS averages at the control position.
- `xp_bump.csv`: H-alpha measure for the star, the known variables and every comparison star.
- `stacks.csv`: Median-stacked red spectra.
- `wdj0830_vs_template.csv`: The star against the line-free template, sample by sample.
- `comparison.csv`: The random comparison sample.
- `neighbours.csv`: Stars within 150 arcsec used as a local check.
- `gaia_xp_visits.csv`: The star's per-visit Gaia spectra (ESA/Gaia/DPAC).
- `XP_TEST.md`: The H-alpha test as written down before the comparison stars were downloaded.
- `xp_fig.py`: Makes the spectrum figure.
- `xp_bump.py`: Computes the H-alpha measure (needs the raw data).
- `xp_checks.py`: Checks of the H-alpha result (needs the raw data).
- `xp_lib.py`: Shared functions for the spectra.
- `plate_phot.py`: Plate photometry (needs the raw data).
- `atlas_diff_eras.py`: ATLAS averages per reference era (needs the raw data).

Scripts marked "needs the raw data" read local copies of the public survey images and tables, which are not attached; they are here to show the method. Plate images are not attached (Digitized Sky Survey scans may not be redistributed here); `plates.csv` holds our measurements.

Magnitudes in `epochs.csv` are in the band named in the `band` column; `kind` says whether a row is a measurement or a limit.

Run in this folder: `uv run --with numpy --with pandas --with matplotlib --with pillow python make_figure.py . "WDJ0830-2453: not recorded by Gaia from July 2017 to May 2019, 1.7 mag down in January 2019" --skip=ZTF:g "--vline=2019.21:ATLAS: back between 9 and 25 March 2019" && uv run --with numpy --with pandas --with matplotlib --with pillow python xp_fig.py`
