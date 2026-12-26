# Files for wdj0923-1544

**The cycle**
- `epochs.csv`: the measurements of Gaia, ZTF and Pan-STARRS. `band` (for ZTF with the field number), `bmjd_tdb` barycentric modified Julian date, `mag`, `err`.
- `atlas.csv`: ATLAS forced photometry on difference images, 2015 to 2026: `band` (o = orange, c = cyan), `bmjd_tdb` of the middle of the exposure, flux difference `ujy` and its error `err` in microjansky. Kept: no error flag, chi/N below 3, error below 40.
- `fit_cycle.py`, `cycle.json`: searches all periods from 2 to 72 minutes in Gaia alone and in ZTF alone, with shuffled data as control; fits one wave to both; asks whether that wave predicts ATLAS and Pan-STARRS and whether the true cycle is twice as long (no sign of it); gives the point of the cycle of each spectrum. A few minutes. `uv run --with numpy --with numba python fit_cycle.py`

**The spectra**
- `spectra.csv`: single exposures, around the hydrogen lines and He I 5877 (3,850 to 5,300, 5,780 to 5,980 and 6,300 to 7,200 angstrom, vacuum). `2012-1` to `2012-4`: SDSS DR17, plate 5310, MJD 55983, fibre 560, exposures 140496 to 140499. `2012-coadd`: their average, made by SDSS. `2024`: SDSS DR20, field 102037, MJD 60374. `ivar` is the inverse variance (0 = not used), `counts` the raw counts (flux divided by the calibration; 2012 only).
- `exposures.csv`: middle of each exposure, barycentric, and its length.
- `measure_lines.py`, `lines.json`: line strengths by three methods, where in the lines the change sits, helium limits, line shifts, and the repeated point of the cycle. Run `fit_cycle.py` first. A few seconds. `uv run --with numpy --with scipy python measure_lines.py`
- `comparison_stars.py`, `comparison_stars.csv`, `comparison_summary.json`: methods A and B and the raw counts beside the lines for the 37 other stars of the plate with hydrogen lines and enough signal. Needs the raw spectra. Fibre 560 is WDJ0923+1544. `blue` is Hbeta, Hgamma and Hdelta together by method A, `ha` is Halpha, `B` is method B.
- `template_noise.py`, `template_noise.json`: see "The 2024 exposure" below.

**Making of**
- `assemble.py`: how the tables were made from the public files (not attached).
- `make_figure.py`: draws the figure. `uv run --with numpy,matplotlib,pillow python make_figure.py`

**Second exposure of 2012 over the other three** (Hbeta, Hgamma and Hdelta together). All methods use the same four exposures.

| Method | Second over the others | 2024 exposure |
|---|---|---|
| A: line shape of two Gaussians, own smooth curve under each line | 0.55 +- 0.06 | 1.09 +- 0.09 (1 = 2012 average) |
| B: one smooth curve under all blue lines, measured line shape | 0.47 to 0.49, +- 0.05 | 0.97 to 1.01, +- 0.06 (1 = the three strong exposures) |
| C: plain equivalent widths, added | 0.54 +- 0.07 | 32.6 +- 3.0 A (2012: 27.6, 17.3, 35.1, 33.3, each +- 2.2) |

Method A was written twice; the second version, made without seeing any other result, gives 0.56 +- 0.06. Single lines scatter more: 0.68 +- 0.09 (Hbeta), 0.41 +- 0.10 (Hgamma), 0.47 +- 0.15 (Hdelta) by method A.

**Single lines.** Plain widths (method C) in exposures 1 to 4: Hbeta 9.4, 8.2, 15.1, 16.3 (each +- 1.2 to 1.3) angstrom, Hgamma 11.9, 4.2, 13.4, 10.9 (each +- 1.2) angstrom. Exposure 2 is the weakest for the three lines together by every method (3 to 7 sigma below exposure 1, more below the others), but in Hbeta alone the answer depends on the window: with the side windows used here (80 to 120 angstrom from the line) exposure 2 is not weaker than exposure 1 (0.6 sigma); with side windows at 100 to 200 angstrom, `width(exposure, 'Hb', 60, 100, 200)` in measure_lines.py gives 13.3, 7.1, 15.7, 17.3 (each +- 0.9 to 1.0), and exposure 2 is weaker by 4 sigma.

**The control stars.** 32 of the 37 are F stars, 3 A stars, 1 a G star, and 1 (fibre 920) a hot white dwarf. F stars have narrow lines and test broad white dwarf lines poorly, so fibre 920 is the control that counts: 1.00 +- 0.02 by both methods. It sits on the same spectrograph as our star, as do 17 of the others. With method B the 37 stars give 0.91 to 1.32 (scatter 0.11); the largest chi-square is 25 (fibre 942, an A star) against 153 for our star. Halpha alone would not stand out: chi-square 6 to 8 for 3 degrees of freedom, and one F star reaches 10.

**The 2024 exposure.** Our first measurement gave 0.77 +- 0.04 (Halpha included; 0.83 +- 0.05 without it). It used the raw 2012 average as line shape. The noise of that average is shared by the 2012 exposures but not by the one of 2024, so 2024 was read too low: simulated exposures of true strength 1 come out at 0.68 +- 0.07 (0.72 +- 0.08). With the shape smoothed by 6 angstrom the same measure gives 1.05 +- 0.05 (1.08 +- 0.05), and reads the simulated exposures as 0.90 +- 0.08 (0.92 +- 0.09). The same fault gave 0.60 for the second exposure of 2012 over the others; smoothed, 0.52. The exposure is noisier than those of 2012 (signal-to-noise 10 against 14 per pixel at 4,450 to 4,800 angstrom), and no comparison stars were measured. The raised part near 6,450 to 6,500 angstrom in the figure is 5 +- 2.5 % of the continuum.

**The same point of the cycle twice.** Exposures 1 and 4 of 2012 fall at phases 0.64 and 0.59. Method A gives 0.99 +- 0.07 and 1.21 +- 0.06, method B 0.85 +- 0.04 and 1.05 +- 0.04. In method B the three strong exposures are not equal (chi-square 17.5 for 2 degrees of freedom). One wave through all four exposures leaves chi-square 1.9 (A) and 2.9 (B) for 1 degree of freedom.

**Helium**, equivalent width in the second exposure, within 30 angstrom of the line: He I 4473 0.5 +- 1.2, He I 4027 0.1 +- 1.4, He I 5877 -2.1 +- 2.0, He II 4687 -1.8 +- 1.3 angstrom. No helium line reaches 2.5 sigma in any single exposure.

**Line shift** (Hbeta, Hgamma, Hdelta; km/s, 1 sigma range): 290 (210 to 360), 100 (-40 to 240), 340 (280 to 410), 340 (290 to 390) in 2012, 130 (20 to 250) in 2024. From the averaged spectrum Kepler et al. 2019 and Anguiano et al. 2017 list 260; the latter expect 84 from gravity.

**Half-size of the wave** (millimagnitudes): Gaia G 25 +- 4, ZTF red 27 +- 3, ZTF green 14 +- 3, ATLAS orange 30 +- 5, ATLAS cyan 18 +- 5, Pan-STARRS (all bands) 18 +- 7. Red minus green: 13.1 +- 4.7 in ZTF, 11.8 +- 6.9 in ATLAS, 12.8 +- 3.9 together. ATLAS measures flux; it was turned into millimagnitudes with a mean flux of 107 (orange) and 144 (cyan) microjansky, estimated from the star's Pan-STARRS g, r and i magnitudes.

**Surveys not used in the search.** ATLAS (3,990 points) holds 1.13 +- 0.16 of the wave predicted from Gaia and ZTF (0 = none, 1 = all), 7 sigma; its own brightest moment differs from the predicted one by 0.01 +- 0.02 of a cycle, and the best of 5,000 random periods and moments reaches 4.1 sigma. The cuts for ATLAS were written down before its data were opened. Pan-STARRS (38 points) holds 0.86 +- 0.34; random periods and moments do as well in about 1 of 100 trials.

**Published parameters**: from colours 23,000 K (Jimenez-Esteban et al. 2018), 24,400 K (Gentile Fusillo et al. 2021), 25,400 K (Vincent et al. 2024), 26,800 K (Torres et al. 2023), 30,300 K (Gentile Fusillo et al. 2019), all for hydrogen; from the averaged 2012 spectrum 41,650 K (Kepler et al. 2019), 42,848 K (Bedard et al. 2020), 43,658 K (Tremblay et al. 2019), 45,635 K (Kepler et al. 2015), 48,212 K (Anguiano et al. 2017). Masses 0.99 to 1.28 Suns.
