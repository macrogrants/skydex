# Files for wdj2044-0713

Run in this folder: `uv run --with numpy --with pandas python check_numbers.py` (seconds) and `uv run --with numpy python field_fit.py` (a few minutes).

**The brightening**
- `epochs.csv`: Measurements plotted. `yr` decimal year; `mag` magnitude; `err` error (mag); `n` number of measurements.
- `decam_control.csv`: DECam: the star and nearby stars. `n` number of measurements. `decam.csv`: the star's single exposures. In r these are about 0.1 fainter than ZTF on the Pan-STARRS scale in the same years: 19.58 against 19.48 in 2018, 19.53 against 19.44 in 2019 (ZTF: medians of `ztf_nights.csv`).
- `numbers.json`: Quoted numbers, from `make_figure.py`.
- `ztf_nights.csv`: ZTF nightly medians from a second, separate reduction (26 December 2026). `mag` corrected with the comparison stars and put on the Pan-STARRS colour system, `mag_uncorrected` as published.
- `ztf_ps1_neighbours.csv`: 34 nearby entries (g and r) in ZTF and Pan-STARRS DR2, to compare the two zero points.
- `check_numbers.py`: recomputes the quoted numbers from these tables. The rise in ZTF from 2018 to 2023-25 comes out as 0.14 ± 0.02 in g and 0.13 ± 0.02 in r; the first reduction gave 0.16 and 0.14, each ± 0.02, and the page gives both as a range. With five sets of comparison stars and four kinds of average (raw data, not attached) we get 0.12 to 0.16 in g and 0.12 to 0.17 in r; a separate check gave 0.12 to 0.15 and 0.10 to 0.15. The exception is an error-weighted mean in r with bright comparison stars: 0.07, or 0.13 without the three exposures of MJD 58483, taken at airmass 2.3 to 2.6. In 2025 the star was 0.03 ± 0.01 fainter in r than in 2023-24 and unchanged in g; the comparison stars scatter by 0.03 over the same step in r. The script also tests a slow cycle (20 to 29 years, best near 24; our first fit gave 22 to 30, best 25) against a single smooth rise, which is worse by 6 to 9 in chi-square with the same number of free values.
- `decam_control.py`: DECam test (needs the raw data).
- `make_figure.py`: How the numbers and figure were made (needs the raw data).

**The spectrum**
- `spectrum.csv`: SDSS DR20, field 101033, MJD 60123, one exposure of 900 s. `wave` in vacuum (angstrom), `flux`, `ivar` inverse variance (0 = not used).
- `dips.csv`: mean depth (`d`, negative = dip) and error (`e`) at 4,180-4,320, 5,400-5,620 and 6,250-6,450 angstrom, for smooth curves of degree 3, 5 and 7, in this star, in WDJ2043+0705 and in 31 other stars of the same exposure bluer than BP-RP 0.45.
- `hydrogen_lines.csv`: hydrogen lines from the n=2 states in a uniform field, computed by us (weak lines left out).
- `field_fit.py`, `field_fit.csv`: a centred dipole with hydrogen lines, for three wavelength ranges and five smooth curves, and the same fit to shifted and mirrored copies of the star's own spectrum. Copies fit as well in 0 to 9% of trials here. If the field grid stops at 1,000 instead of 1,300 million gauss, this rises to 39% for one set-up (3,830 to 9,000 angstrom, degree 5).

**Three other analyses of ours** (separate codes, not attached) gave: 992 million gauss, copies as good in 29% of trials; 988 (93 when cut at 7,600 angstrom), copies 6 or 30% depending on how the noise is treated; 92, copies 11 to 25%, or 1,000 with a stiffer smooth curve (copies 21 to 33%) and 89 with freer ones (copies 0 to 2%). The high value lies at or near the end of the grid in two of the four.

Not attached: the test of Gaia's low-resolution spectra. The dip near 4,250 angstrom is 10 to 14% deep there, ± 3%. The star's whole SDSS pattern, fitted to the Gaia spectra, comes out at 1.4, 2.4 or 4.4 sigma for three smooth curves.

Scripts marked "needs the raw data" read local copies of the public survey tables, which are not attached; they are here to show the method.
