# Amendment 3 (2026-12-12, after measurement, before entry writing): unit correction.

The frozen surface-brightness conversion omitted the per-frame
conversion_megajanskys factor. L2 cal data are in DN/s per pixel; the
project-standard conversion (code/transients/06_forced.py:
nJy per (DN/s) per pixel = conversion_megajanskys * pixel_area * 1e15)
gives SB [nJy/arcsec^2] = data * conversion_megajanskys * 1e15 / 206264.806^2.
Validation (05_unit_check.py, 139 isolated sources in 4 frames spanning
programs 1018/1049/1062/1084): pixel aperture sums in a 0.8 arcsec radius,
converted with the factor, divided by catalogue psf_flux have medians
0.96-1.00 per frame. Without the factor the ratios are larger and
filter-dependent, which ruled the frozen conversion out.

Action: no re-measurement. The raw cal-unit medians in frames.csv are
unchanged; every converted quantity in the summaries scales by the
per-frame conversion_megajanskys already stored in frames.csv
(crowded frames included). All previously quoted converted values in
working logs are superseded.

Also withdrawn: the frozen aper_bkg_flux ratio test. aper_bkg_flux is
measured on the background-subtracted catalogue image, so its per-frame
median (-17 to -1 nJy/arcsec^2) is a residual near zero, not the sky
level; dividing the sky by it is meaningless. The residual itself is
reported in the entry; the aperture test above replaces it as the unit
validation.
