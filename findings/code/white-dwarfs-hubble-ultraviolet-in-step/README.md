# Two spinning white dwarfs in the ultraviolet

Run `uv run --with numpy python check.py` (under a minute). It rebuilds every number of the entry and writes `numbers.json`.

| File | What it is |
|---|---|
| `hubble_wdj0412.csv`, `hubble_j1529.csv`, `hubble_gd356.csv` | Hubble counts per second in steps of about 100 seconds: star, error, background under the star. Times are barycentric (MJD, TDB). |
| `optical_wdj0412.csv`, `optical_j1529.csv`, `optical_gd356.csv` | ZTF magnitudes minus the median of each light curve, and Gaia DR4 G for SDSS J1529+2928. Times in TDB. |
| `archive_fluxes.csv` | Mean flux of WDJ0412+7549 in the archive's own calibrated spectra (erg/s/cm2/angstrom). |
| `model_bands.csv` | Band averages of Koester (2010) hydrogen models, log g 8.25, from the SVO theory server. |
| `pointing_wdj0412.csv` | Hubble's pointing record: offset of WDJ0412+7549 from its commanded place, every 3 seconds. |
| `extract_hubble.py`, `extract_optical.py`, `extract_pointing.py` | How the tables were made (need the public files from MAST, SNAD and Gaia). |
| `check.py`, `make_figure.py`, `numbers.json` | Analysis, figure, results. |

## Data
- **WDJ0412+7549:** STIS G230L, programme 18100 (PI Elms), exposures ofo501030, ofo502020, ofo502030, 2026-04-01.
- **SDSS J1529+2928:** COS G230L, programme 14736 (PI Kilic), eight exposures ld5301r7q to ld5301rtq, 2017-07-13. Only the stripe at 2,455 to 2,899 angstroms is used; the two others are too faint to settle anything: a second extraction gives 4.9 ± 1.9 % at 1,550 to 1,808 angstroms.
- **GD 356 (third star, no published value to compare with):** STIS G230L, programme 16719 (PI Walters), ten exposures of January and April 2023.

## Quality flags in the archive
- WDJ0412+7549 was planned for six orbits. Three (ofo501010, ofo501020, ofo502010) hold no counts and no pointing samples. The three used here are marked GSFAIL: "Guide star acquisition failed. Actual guide mode is gyro." They also carry the remarks "aperture door shut" and "no counts in exposure". That cannot describe them: each holds the star's spectrum over the full 2,744 seconds. We think the remarks were written for the empty exposures of the same visits.
- The STScI visit page (read 2026-12-26) lists visits 01 and 02 as failed. Their repeats, visits 03 and 04, are "Flight Ready", with plan windows from 28 December 2026.
- Did the star drift in the 0.2 arcsecond slit? Two checks say no. The pointing files (`_jit.fits`) hold 915 samples per exposure; the largest distance from the commanded place is 5.9, 4.9 and 7.3 milliarcseconds, and the guide-star positions are filled in throughout. On the detector the spectrum moved along the slit by less than 0.1 pixel (2.5 milliarcseconds) in each exposure; a planted shift of 0.5 pixel came back as 0.46.
- Tests with the light curve alone: the wave is there when every orbit gets its own free level, with a drift shared by all orbits on top, and with a separate straight drift for each orbit. A separate curved drift for each orbit would absorb any wave of this length (4.7 ± 6.1 %), so there the pointing record decides. The background under the star, folded the same way, has a wave below 0.5 % of the star's light (both stars).
- Mean brightness: the archive's fluxes are 1.24, 1.12, 1.06, 1.03 and 1.02 times (from 1,875 to 3,000 angstroms) those of an 8,546 K model scaled to the ZTF g brightness. A model of about 8,700 K would remove most of the excess at short wavelengths. So the star was in the slit.
- For GD 356, the four exposures of January 2023 are marked GSFAIL and the six of April 2023 are marked EXPSHORT, LOCKLOST and TDF-DOWN. They hold the spectrum of the star as well.

## Choices that change the numbers
Size of the ultraviolet wave of WDJ0412+7549 (1,750 to 3,100 angstroms) and the place of its maximum after the visible one:

| Treatment | Size | Maximum (cycle) |
|---|---|---|
| One level for all three orbits (used in the entry) | 4.83 ± 0.13 % | +0.010 ± 0.006 |
| Each orbit its own level | 4.97 ± 0.28 % | +0.017 ± 0.005 |
| Own levels, and a drift common to every orbit | 3.78 ± 0.50 % | +0.043 ± 0.013 |
| Own level and own slope for each orbit | 3.49 ± 0.57 % | +0.010 ± 0.049 |

The clock error, 0.008 cycle, comes on top: +0.010 ± 0.010 and, with the common drift, +0.043 ± 0.015, nearly 3 sigma from zero. There a wave exactly in step fits with chi-square 80, no wave with 200. With own slopes it is 58 against 95. In every fit of an opposite wave the size goes to zero, so its chi-square is that of a star that does not vary.

Four extractions, each with its own code but not blind to one another, give 4.75 ± 0.19, 4.85 ± 0.16, 4.83 ± 0.13 and 4.81 ± 0.14 %. The entry quotes 4.8 ± 0.2 %, an error widened to cover all of them. For SDSS J1529+2928 they give 3.94 ± 0.44, 4.02 ± 0.44, 4.02 ± 0.54 and 4.08 ± 0.53 %. A first version of our extraction cut off part of the tilted STIS spectrum. A bad fit of GD 356 showed this, and it was replaced.

For GD 356 the published Hubble curves (thesis of N. Walters, 2023) were not available to us, so no comparison with them was made. This code gives 3.19 ± 0.06 %, maximum 0.018 ± 0.003 cycle before the visible one (clock error 0.007). An agent that knew none of our results, starting from the raw files, found 3.15 ± 0.06 % and 0.016 cycle.

VSX lists WDJ0412+7549 as NGCA-V30 with a period of 0.117899 days. That is two cycles a day away from the spin of 0.095380 days (Elms et al. 2023), a common alias of ground-based data.

## Shape of the light curves
SDSS J1529+2928 shows a dip, not a sine wave; Kilic et al. (2015) call it eclipse-like. We therefore add a second wave at twice the spin rate:

| Light | Lowest point | Phase of it | Chi-square, one wave and two |
|---|---|---|---|
| Ultraviolet | -6.1 ± 0.6 % | 0.479 ± 0.011 | 118, 89 (96 degrees of freedom) |
| Gaia G | -4.1 ± 0.1 % | 0.478 ± 0.004 | 379, 126 (131) |
| ZTF g | -4.4 ± 0.2 % | 0.480 ± 0.005 | 923, 730 (669) |

Phase 0 is the maximum of a sine fitted to visible light. The curve is nearly flat between dips, so the dip is the better mark for "in step". The fitted sine of 2.99 ± 0.12 % in ZTF g agrees with the 2.95 ± 0.04 % that Kilic et al. published for their blue filter (BG40).

For WDJ0412+7549 the second wave is small: -0.5 ± 0.2 % in the ultraviolet and -0.4 ± 0.1 % in g. Its lowest points are at 0.506 ± 0.014 and 0.505 ± 0.007.

## Colours of WDJ0412+7549
Seven sizes (five ultraviolet bands, g and r) against one region of another temperature on an otherwise even hydrogen star, log g 8.25, 5 degrees of freedom. The region's visible share of the disc goes from nothing to the share given. No extra error is added; an earlier version allowed 5 % on every size.

| Star | Cooler region | Hotter region |
|---|---|---|
| 8,546 K (Elms et al. 2023, ± 87 K) | chi-square 5.0, 8,030 K, 26 % | 7.1, 8,680 K, 98 % |
| 8,633 K | 6.0, 8,190 K, 31 % | 7.1, 8,770 K, 96 % |
| 8,720 K | 6.9, 8,400 K, 42 % | 7.7, 9,000 K (edge of the table), 48 % |

The colours do not decide between the two. Darkening towards the star's edge is left out, so the temperatures are not measurements.

## Metals on SDSS J1529+2928
The opposite-phase prediction of Dupuis et al. (2000), which we know through Kilic et al. (2015) and Wilson et al. (2019), was made for GD 394 (about 39,000 K), whose light is blocked in the extreme ultraviolet. If metals block light mainly below about 2,400 angstroms, the light that comes out again elsewhere might brighten both the range measured here and visible light, and would look in step. This is an argument, not a calculation. Krticka et al. (arXiv:2104.04117) model light changes from such spots on white dwarfs; we read only the abstract.

## What was written down before looking
- SDSS J1529+2928: in step if the maxima agree within 0.15 cycle and the wave is above 5 sigma. Met.
- WDJ0412+7549: in step, and 3 to 5 times as large as in g. The first part was met, the second was not (1.8 times).

## Not used
We also looked at ultraviolet data of other white dwarfs from the GALEX satellite. The timing in that work has an error of about 30 seconds that we have not yet corrected, so no result from it is given here.

Zwicky Transient Facility times from the SNAD viewer are already corrected to the Sun. The step from the Sun to the barycentre (up to 4 seconds, 0.002 cycle of the faster star) is left out.
