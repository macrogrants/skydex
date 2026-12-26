# J0750-0828: what each file is, and details left out of the page

| file | content |
|---|---|
| `epochs.csv`, `atlas.csv` | Gaia, ZTF, Pan-STARRS1 and ATLAS measurements, barycentric times |
| `check_pulse.py`, `check_atlas.py` | the 826.6-second pulse and its lengthening, from those two tables |
| `tess_s61.csv`, `tess_s88.csv`, `tess_s111.csv` | our TESS light curves: MJD (TDB, at the solar system's centre, for the star itself) and flux in arbitrary units, one sector each |
| `velocities.csv` | velocities of the hydrogen emission lines, one row per Keck exposure and line group, barycentric; two separate reductions |
| `check_orbit.py` | every number about the orbit on the page, and the pulse times of all surveys with TESS |
| `make_figure.py` | the figure |
| `keck_spectra.csv`, `measure_emission.py` | blue-arm spectra and the strength of four emission lines (first, rough reduction; do not read velocities from it) |

## The orbit

**TESS.** Full-frame images of sectors 61 (January 2023), 88 (January 2025) and 111 (November to December 2026), 200-second frames, 15 x 15 pixels cut from the public cubes at STScI. Pixels were weighted by the size of the known pulse in them; trends shared with pixels away from the star and everything slower than about a day were taken out. The pulse is still in the attached light curves, at 29 to 35 sigma. The frame headers give times for the middle of the detector chip; we corrected them for the star's own direction (by -15.5, -12.9 and +1.0 seconds on average). A separate reduction with a fixed small aperture gives 0.19 and 0.17 (+- 0.04) of the pulse at the orbit and at pulse minus orbit in sector 111, a strength of 52 (highest of 500 controls 39), and at most 9 at twelve places four or more pixels away from the star, against 50 there. In sectors 61 and 88 it sees nothing certain at the orbital period.

**Pulse phase.** Everywhere here the pulse phase is 104.523860 d - 4.75e-8 d^2, with d the days since MJD 58200 (TDB).

**Chance.** The control in `check_orbit.py` gives 6-hour blocks of the light curve random signs, 1,000 times. The highest value depends a little on the random numbers used: 36 to 40 for the five groups of 200, against 70 for the star.

**Exact period.** TESS alone cannot say which of several periods is right to four decimals: a small change of period gives one whole extra orbit between two sectors. ATLAS bridges the gaps, although on its own it prefers 4.2920 h (strength 30, against 25 at 4.2912 h). The strengths in this part of the script are divided by the local noise of each light curve. Without that step (a separate check, not printed by the script) ATLAS alone gives 42 against 28, and TESS and ATLAS joined still choose 4.2913 h: 95, against 72 at 4.2891 h, 65 at 4.2923 h and 45 at 4.2920 h. The H-alpha velocities, not used for this choice, reject 4.2920 and 4.2892 h (chi2 453 and 349, against 71), and 4.2923 h (168). In the second H-beta to H-delta reduction 4.2923 h is hardly worse than 4.2913 h (45 against 40). A separate analysis with other code gave 4.29129 h with TESS and ATLAS, and 4.2918 +- 0.0060, 4.2934 +- 0.0094 and 4.2980 +- 0.0034 h from the three sectors alone.

**Velocities.** Keck LRIS, 2023-10-08, 2023-11-07, 2025-01-29, 2025-03-04 and 2025-05-20. Wavelengths from arc lamps, zero point from night-sky lines in each exposure, Gaussian fits with one velocity for the group of lines.
- Reduction 1: both arms, all five nights.
- Reduction 2: made separately. H-beta to H-delta by an analysis that did not see the first one, from the 58 blue exposures it had at hand; H-alpha by a third script. In reduction 2 the blue wavelength scale of 2025-01-29 is off by some 160 km/s, so `check_orbit.py` leaves that night out there.
- The two reductions differ by up to about 50 km/s in the mean velocity, so we quote no mean velocity.
- Another measurement of the same exposures (each line shifted against the mean line shape) gives 68 to 76 km/s for H-beta, H-gamma and H-delta and 91 +- 10 for H-alpha; there up to 2.6 per cent of random periods fit as well.
- Every fit also has a wave at the pulse period, 19 to 36 km/s in three of the four sets (see "Spin or beat").
- There are no spectra between orbital phases 0.79 and 1.07 (the empty right edge of the figure's velocity panel).
- `extra scatter` in the output is chosen so that chi2 per point is 1. The chi2 values are therefore only good for comparing periods with each other.
- Predicting each night of reduction 1 from the other four misses by 11 to 53 km/s, more than the errors: the lines do not follow one clean wave.

**The 8.58-hour alternative.** Twice the period fits the velocities as well. Light that rises and falls twice per orbit would then be the 4.29-hour signal. We hold it less likely because no light is seen at 8.58 h itself, and because the light maximum falls where a heated companion would face us on the 4.29-hour orbit (phase 0.03, counted from the moment the lines move through their middle velocity towards the red), but does not fit the usual two-hump pattern on an 8.58-hour orbit (0.16 and 0.66 instead of 0.25 and 0.75).

We did not search the spectra for lines of the companion, which might settle this.

**Spin or beat.** Light at pulse minus orbit (873 s) would also appear if 826.6 s were the beat between the orbit and a spin of 784.6 s. Two things favour 826.6 s as the spin, and neither proves it:
- No light is seen at 784.6 s (0.03 to 0.04 +- 0.03 of the pulse in the three sectors). But V2400 Oph, for example, shows the beat in visible light and the spin in circular polarisation (Buckley et al. 1995).
- The velocities wobble at 826.6 s and not at 873 or 784.6 s. In three of the four sets the half range is 19 to 36 km/s and the gain in chi2 36 to 57, which about 0.1 per cent of random periods between 500 and 1500 s reach (the highest of 3,000 reach 38 to 64, so the margin is small). The noisy second H-alpha set shows nothing. Gas lit by a beating light source could do the same, so the page does not use this as evidence.

## Pulse times

`check_orbit.py`, part 4, measures the time of the pulse once per season in every survey, from the attached tables. All 25 times together give a period of 826.6057 s on 2018-03-23 and a lengthening of 7.2 +- 0.5 x 10^-12 s per s, with 15 seconds of extra scatter. Without Pan-STARRS1 (2010 to 2014) the lengthening is 9.0 +- 0.6, with 9 seconds of extra scatter; without TESS 6.9 +- 0.5. The page keeps 7 +- 1.

## The red neighbour and the infrared excess

Distances from the Gaia star, from the catalogue positions (VizieR copies, read on 2026-12-26 and 2026-12-22):

| source | arcsec | note |
|---|---|---|
| VHS J075052.55-082854.1 | 0.05 | the star: J 17.48 +- 0.04, Ks 17.27 +- 0.18 |
| VHS J075052.69-082850.7 | 3.9 | seen in Ks only (17.25 +- 0.24), classed as a galaxy |
| AllWISE J075052.62-082852.0 | 2.3 | W1 15.88, W2 15.18; position error 0.14 |
| CatWISE J075052.62-082851.8 | 2.5 | W1 15.74, W2 15.24; position error 0.06 |
| 1eRASS J075052.6-082852 (X-rays) | 1.4 | 2.5 from the red neighbour |
| LSXPS J075052.6-082854 (X-rays) | 1.8 | 3.5 from the red neighbour; error radius 3.9 |

The WISE source lies between the star and the red neighbour, far outside its own position error from either: WISE, with its 6-arcsec beam, blends the two. Lin et al. (2026) warned of such blending. So the red WISE colour is not evidence about the star.
