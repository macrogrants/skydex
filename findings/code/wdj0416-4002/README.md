# Files for wdj0416-4002

- `NOTES.md`: full methods, plate-by-plate results and checks.
- `plates.csv`: our measurement of every Harvard plate cut-out (150 plates). `ratio_to_nb` is the image at the star's position as a
  fraction of the neighbour's image; `snr` uses the mirror position as the halo estimate and `snr3` the median of three control
  positions; `offE`, `offN` are the offsets in arcsec of the image centre from the star's predicted position; `ghost_ratio_med` is the
  double-exposure test (near zero on a clean plate); `wide_field` marks the series that does not separate the two stars; `status` says
  which plates count and why the others do not; `garbage` marks rows where the neighbour was not found; `dasch_mag` is the archive's own value. `mag_est` and `lim3` are rough (few comparison stars on some plates).
- `twin_test.csv`, `twin_test.py`: the double-exposure test with two other 9th-magnitude stars on the same plates (the script needs the plate scans).
- `blind_remeasure.csv`: a second, blind measurement of 40 plates with separate code; `first_measurement` says how we had classed each plate before it.
- `gaia_visits.csv`: Gaia DR4 G, BP and RP at each of the 58 visits (ESA/Gaia/DPAC).
- `ztf_seasons.csv`: ZTF g season medians, scatter and point errors.
- `asassn_monthly.csv`: ASAS-SN monthly medians of nightly medians, V and g, in mJy. The aperture also holds neighbouring stars.
- `asassn_2017_nights.csv`: ASAS-SN V nightly medians either side of the 2017 gap.
- `make_figure.py`: makes the figure from the four tables above.
- `measure.py`: the plate measurement, including the double-exposure test. Needs the plate cut-outs from DASCH, which are not attached.
- `TESS_TEST.md`, `tess_pix.py`: the TESS period search and the rules written before it was run. Needs the TESS cut-outs. Result: no period.
