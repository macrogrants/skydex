# J0610-4403 (Gaia DR4 5568058450791837312): files

- `exposures.csv`: the four 15-minute exposures of the public SDSS DR20 file `spec-105781-60703-63050395962615205.fits` (28 January 2025, Las Campanas). Vacuum wavelength, flux and error in 1e-17 erg/s/cm2/A, as delivered. All line names here are vacuum wavelengths.
- `measure.py`: rebuilds the numbers and writes `numbers.json`. `check.py`: the main number a second way, with sums instead of fitted lines (needs only numpy; prints its results). `make_figure.py`: draws the figure. `make_data.py`: makes the table from the SDSS file.

## Why only line strengths are compared

The SDSS pipeline multiplies each exposure by a smooth curve to match the best exposure of the same fibre. Brightness between exposures is therefore not a measurement of the star, and neither is the flux of a line. The strength of a line relative to the light beside it does not change under such a curve.

The delivered light near 5600 A is 15.7, 21.8, 20.7 and 47.6 in exposures 1 to 4. That agrees with more light from the bright star in exposure 4, but because of the rescaling it is no proof. The seeing in the file headers (median 1.23, 1.52, 1.49, 1.91 arcsec; 80 percent value 1.42, 1.69, 1.73, 2.68) points the same way: the bright star is only 4.8 arcsec from the middle of the fibre. The measured rise of that star's share rests on its absorption lines (1.38 +- 0.13).

SDSS marks the field as "bad" (FIELDQUALITY; FIELDSN2 6.6) but each of the four exposures as "excellent". The arc and flat lamps were off in all four.

## The search

The search that found this star, helium emission in SDSS DR20 white dwarf files, also returned a known AM CVn star, SDSS J0903-0133.

## Four measurements

| | `measure.py` | `check.py`, sums | separate code | second agent, not told the result |
| --- | --- | --- | --- | --- |
| Helium, exposure 4 over 1 to 3 | 3890, 4027, 4473: 0.56 +- 0.10; 5877, 6680, 7067: 0.43 +- 0.06 | the same groups: 0.61 +- 0.10; 0.47 +- 0.06; all six 0.51 +- 0.05 | 3890, 4027, 4473, 5877: 0.55 +- 0.07; 6680, 7067: 0.35 +- 0.07 | four lines together: 17.5, 14.8, 15.8, then 7.3 A (errors 0.8 to 1.1) |
| Bright star's lines, same comparison | 1.38 +- 0.13 | 1.60 +- 0.23 | not weaker | not measured |
| Helium shift (km/s) | +104 to +183, line by line | - | +108 to +184 | +121 +- 9, one value for four lines |
| Helium sigma (km/s) | 168 to 200 | - | 165 to 193 | 188 +- 9 |
| H-alpha emission | none | - | none | none (0 +- 5; helium 5877: 85 +- 5) |

The separate code (not in this folder) reads the same SDSS file with nearly the same method, so it tests the program, not the data. It groups the lines by spectrograph arm; with its grouping `measure.py` gives 0.52 +- 0.06 and 0.37 +- 0.08.

The bright star's sodium lines lie beside helium 5877 and are left out of the line fits. Sigma includes the blur of the spectrograph. The second agent also saw weaker helium lines at 4923 and 5017 A, and no motion between exposures (+118 +- 12, +134 +- 15, +124 +- 15, +90 +- 29 km/s). It took out the bright star with real spectra of cool giants from the same spectrograph, and compared 25 other spectra of the same field (19 of white dwarf targets, 1 of a compact-binary candidate, 4 of active-galaxy candidates, 1 of blank sky) at the same wavelengths.

In `measure.py` the bright star is taken out without a model: exposures 1 to 3 are fitted as a smooth factor times exposure 4, plus smooth light, plus a line. What is left of a line of the faint star is less than its full flux, by the same share for every line nearby, so only the comparison between lines counts: H-alpha -13 +- 7, helium 5877 +78 +- 10. Ionised helium at 4687 A: 11 +- 6, not a detection.

A separate fit with real spectra of 18 cool giants in place of the bright star (code not in this folder) gives H-alpha -2 +- 5 against helium 5877 104 +- 6, so H-alpha is under a fifth of that line at three sigma; H-beta 6 +- 5, helium 4923 25 +- 5, helium 5017 29 +- 5, ionised helium 4687 14 +- 5.

The same four windows (4473, 5877, 6680, 7067) in the same 25 other spectra, sums as in `check.py`, all exposures added: 26 sigma of emission in this star, at most 1.8 sigma in any other (two of them show helium in absorption instead).

The bright star's Ca K line is not seen for certain in exposures 1 to 3, so it is left out of the comparison (it is in `numbers.json`).

## Shape of the lines

Exposures 1 to 3, lines 4473, 5877, 6680 and 7067 fitted together (`shape` in `measure.py`): one peak of sigma 189 km/s gives chi-square 289 for 333 pixels. Two equal peaks fit no better at any distance, and are worse by 9 in chi-square when they are 257 km/s apart. Light in two wings at +-559 km/s, where V396 Hya has its disc peaks, is 0.00 +- 0.08 of the light in the peak.

Kupfer et al. 2016 (arXiv:1601.02841) measured V396 Hya (65.1 min) and GP Com (46.6 min): a narrow central peak plus two disc peaks, 1111 to 1124 km/s apart in V396 Hya and 1379 to 1414 in GP Com (optical lines). If our star had the orbit and masses of V396 Hya, 257 against 1118 km/s means a tilt below about 13 degrees from face-on; other masses and periods move this by a few degrees. A random tilt is that small in at most about 3 of 100 cases. This is our own estimate, and it takes V396 Hya as seen edge-on; Kupfer et al. allow 25 to 79 degrees for it, which would make our limit smaller still. The alternative is that the light comes from near the white dwarf and not from a disc, as the central peak does in those two stars, but there it comes with a disc. SDSS J1730+5545 (35 min) is an AM CVn star with very narrow lines, tilt at most 11 degrees, but even its lines have two peaks, about 320 km/s apart (Carter et al. 2014, arXiv:1311.0008). That is wider than the limit found here.

## Shift of the lines

| | 4473 | 5877 | 6680 | 7067 |
| --- | --- | --- | --- | --- |
| This star (km/s) | +183 +- 20 | +104 +- 13 | +135 +- 20 | +134 +- 15 |
| GP Com, central peak | +42 | 0 | +18 | +23 |
| V396 Hya, central peak | +39 | +3 | +11 | +16 |

One shift for all four lines gives chi-square 11.2 (3 degrees of freedom). After taking out the pattern of GP Com or V396 Hya it is 2.5 or 3.3, with a common shift of +114 or +117 (+- 8). We made this comparison after seeing the shifts. Kupfer et al. explain the pattern by the Stark effect in dense helium gas and need only about +15 km/s in common. Kupfer et al. read those 15 km/s as the star's own motion plus the pull of the white dwarf's gravity on the light. For +115 km/s one of the two must be much larger here: a fast star (across the sky it moves at only 25 km/s) or a heavy white dwarf, between 1.1 and 1.2 solar masses if gravity did all of it (our rough estimate). Other causes are possible. The wavelength scale is sound: for the bright star the SDSS pipeline finds +29 km/s in the same spectrum, and Gaia +28 km/s. The central peaks of GP Com and V396 Hya move by 11.7 and 5.8 km/s along the orbit, less than the errors per exposure given above.

## The two stars (Gaia DR4)

| | faint star | bright star |
| --- | --- | --- |
| Number | 5568058450791837312 | 5568058450792795904 |
| G | 19.42 | 11.61 |
| Parallax (mas) | 5.12 +- 0.21 | 0.572 +- 0.005 |
| Proper motion (mas/yr) | +1.7, -26.7 | +4.6, -3.9 |

The distance is safe although the bright star is so near: Gaia's fit is clean (RUWE 1.05), and the earlier release DR3 gave the same parallax (5.27) and motion (+1.5, -27.0). They are not a pair. Absolute G of the faint star is not corrected for dust. The next Gaia source is 17.3 arcsec away; Gaia can miss a faint star closer to one of G 11.6.

Gaia light curve of the faint star: 59 visits, median G 19.41, typical scatter 0.04 mag. One visit is 0.55 mag brighter (G 18.86) and the one 1.8 hours before it 0.14 mag. In both, the red and blue brightness (RP 16.4 and 16.6, BP 17.6) is far above what the star has by itself, so light of the bright star was in the window. One other visit is 0.42 mag fainter (G 19.83); Gaia left it out of its own variability numbers.

## Comparison with known stars

Absolute G from the G magnitudes and parallaxes in the catalogue of Green et al. 2025 (version of 2 March 2026, Zenodo 10.5281/zenodo.18842123): V396 Hya 12.7 (65.1 min), SDSS J1319+5915 12.6 (65.6 min), SDSS J1505+0659 13.1 (68.4 min). That catalogue marks 103 objects as AM CVn stars; of the 83 with a distance, four are nearer than 195 pc (GP Com, V396 Hya, 1eRASS J1013-2028, SDSS J1505+0659); the next lie at 204 to 211 pc.

## X-rays

3eRASS J061015.3-440311 (eROSITA DR2, Ramos-Ceja et al. 2026): 1.5 arcsec from the bright star, 3.8 arcsec from the faint one, position error 2.1 arcsec. The catalogue prefers the faint star as its counterpart but gives a low chance (0.17) that either match is right. We do not use it.
