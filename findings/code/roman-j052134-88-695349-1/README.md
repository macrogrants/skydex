# Roman J052134.88-695349.1

This package tests the reported variation at a specific position. It is not a full survey release. It includes the selected measurements and all the image extraction inputs for this object. It omits the much larger search population, all-sky catalog queries and the full comparison ensemble for the initial catalog tests.

## Quick replay

In this directory with Python 3.12, NumPy 2, pandas 2.2 or newer and SciPy 1.14 or newer, run

```sh
python3 check.py
```

This runs offline. It recomputes fits to the measured series with and without the comparison-star correction, the candidate timing solutions, amplitude intervals, the block tests, the two image fits per visit and the centers of the variation maps. The tests use sums of squared residuals. F is the improvement per added coefficient divided by residual variance after adding a sine and cosine. Times use UTC days from MJD 61361.67598699074. Phase gives the time of maximum, in cycles from this origin modulo one. A semi-amplitude of 0.02 means a rise of 2 percent above the fitted baseline. Raw target fits use the same selected times as the corrected fits.

## Selection history

We recorded these rules locally on December 14, 2026 UTC. This was an exploratory search in previously studied fields. These were internal records, not an external preregistration.

1. Before scoring (02:17:07), we chose 13 patches around earlier candidates. Starting with 160,386 positions, we removed cross-field repeats within 0.13 arcsec, favoring longer series. Of 152,492 positions we retained 47,720 with at least 180 observations, coverage at least 65%, magnitude 16 to 23.5 and nearest retained neighbor at least 0.40 arcsec away. We reserved 4,260 positions within two arcsec of Cao and colleagues' lists as comparisons.
2. On program 1006 we used positive fitted flux with flag mask 4098 clear. We removed exposure offsets, limited outliers to five robust standard deviations and scaled scatter per filter. We required at least 140 samples and five filters. The peak over 881 rates had to reach F of 30 with separate means by filter. At that rate each time half and a circular aperture had to reach 6 and the fit omitting the most frequent detector had to reach 8. Each needed at least 60 readings, two filters and phase within 0.15 turn. This source scored 40.68 overall, 9.24 and 33.05 in halves, 24.75 in aperture and 23.60 after removing the dominant detector. A competing peak at 39.7 cycles/day scored 9.60.
3. Among 145 known short pulsators within 0.12 arcsec and in band, 86 peaked within 0.5 cycle/day of the published rate and 32 passed at the right rate. We also reversed signs in groups of 6, 12 or 24 exposures in 15,600 comparison series. We added waves of random phase and uniform frequency. At semi-amplitudes of 1%, 3% and 6%, respectively, 332, 3,572 and 3,881 of 3,900 per group passed at the right rate. None of the 3,900 with no injection passed. These tests do not model all sky or detector errors. Of 44 real leads, 34 clustered near 14.9 to 16.1 cycles/day, an interval noticed after scoring. We kept them in the trial count.
4. We froze 44 predictions at 02:22:46 and the later selection rules at 02:25:10, before measuring these predictions in program 1018. We rejected ambiguous matches, separations over 0.12 arcsec after alignment, bad fitted flux and flags under mask 4098. We required 120 and 360 good readings respectively spanning at least half the scheduled time. Each date needed nominal F tail probability times 44 × 21 × 2 below 0.01, aperture F at least 8 with phase within 0.12 cycle, and rank probability at most 0.01 among at least 200 controls selected by brightness. These are selection cuts. The nominal probabilities may be too small for correlated errors.
5. Before opening the last series we specified a timing grid of 22.30 to 23.30 cycles/day by 0.0005, at least half of each visit's best F and phase differences strictly below 0.12 turn relative to November 17. The last series also had to pass both block tests at adjusted upper bound below 0.01 each. At 02:49:12 we fixed the image test at 22.8155 cycles/day and phase 0.697 before opening the calibrated images. For each measure on each date we required 120 readings, 30 comparison stars, F above 10, positive projection on the predicted wave, and phase within 0.12 turn. Position and contamination checks were also required.

## Files and units

- The public observation URL is `https://stpubdata.s3.amazonaws.com/` followed by the exact key. D is November 9 to 10, A is November 17 and B is November 29 to 30. The integer i counts scheduled exposures from zero within a visit. The t values are relative days, mjd is the absolute midpoint. Angles are in degrees unless stated otherwise. Numeric source identifiers are local to this analysis. The target is 63341.
- light.csv gives the catalog series, including blank measurements. The original flux columns psf_flux and aper02_flux are in nJy. Blank raw entries can reflect rejection or missing data. Fitted and aperture fractional departures are flux and aper. Divide by the median within each visit and filter, subtract one and then the median fractional change in comparison stars on each exposure. For D keep filters with at least twelve detections and use these fractional values for timing without the search scaling. For A and B recenter on the median and clip to five times 1.4826 times the median absolute departure, with a floor of 0.003 on the scatter. We include the common correction in the reduced series. The target-only replay bypasses it.
- october.csv lists all 64 public October 24 catalog keys in our area. None has a measured source within the matching radius. Blank values are missing.
- neighbors.csv gives the individual later catalog fits at the target's visit-specific peak rate. Separation is in arcseconds. The med and abs_amp columns use nJy. Missing data do not count as a null detection.
- frame.csv and stars.csv define the selected exposure keys and positions for the independent image measurements. The last visit uses one of every three consecutive frames chosen using NumPy default_rng with seed 2026121401. We chose the nearest eligible comparison stars beyond 4.5 arcsec with catalog coverage at least 76%, 26 brighter and 38 closer to target brightness.
- pixels.csv gives projected detector positions in pixels, sky in calibrated image units, weighted sums before fractional normalization, frame corrections and alternative pixel masks. The uncut values are median-centered fractions. The main test accepts otherwise valid pixels with either or both of the jump and warm flags, then repeats without each and without either. It requires a usable central radius of 1.5 pixels, no more than 8% missing weight and at least 80 usable pixels in a sky annulus of radii 5 to 9 pixels. The two measurements use Gaussian weighting with width 1.15 pixels out to 4 pixels and a circle of radius 2 with 9 × 9 subdivisions. Fits include a trend and two harmonics of each subpixel coordinate. See [Roman data quality](https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products/data-quality-information).
- measure.csv and comparison.csv give the resulting statistics. maps.csv gives the signed fitted intensity change for each grid point after smoothing. location.csv gives fitted offsets in pixels and sky offsets in arcseconds. We used 600 resamples of groups of exposures for the main centering check. This estimates scatter conditional on the adopted frequency, phase and position model.

## Optional replay from calibrated images

This downloads over 80 GiB of public observations. Allow memory for several images at once or reduce the worker count. Use a fresh directory for outputs. Install pandas, Pillow, and these additional dependencies

```text
numpy>=2.0
scipy>=1.14
pyarrow>=18.0
astropy>=6.1
asdf>=4.0
asdf-astropy>=0.7
asdf-compression>=0.1
gwcs>=0.22
roman-datamodels>=0.23
rad>=0.23
lz4>=4.3
numcodecs>=0.13
```

```sh
python3 get.py frame.csv stars.csv results --workers 4 --max-gib 128
python3 direct.py results analysis
python3 spatial.py results analysis
python3 field.py results field.webp
```

Check log.csv for successful reads before using the results. The display is a stack of sky-subtracted November 17 intensities at unflagged pixels projected to the local sky plane. It uses smoothing and a fixed inverse hyperbolic sine stretch. It is not the variation map.

## Credit

NASA's Science Mission Directorate supports the Nancy Grace Roman Space Telescope. We used Roman commissioning programs 1006 and 1018 and examined programs 1008 and 1035 separately. The Mikulski Archive for Space Telescopes at STScI provides the observations. AURA operates STScI under NASA contract NAS5-26555. See the [Roman citation guidance](https://roman-docs.stsci.edu/roman-acknowledgements-and-citation-guidelines). We also used ESA Gaia data processed by the Data Processing and Analysis Consortium with support from national institutions participating in the Gaia Multilateral Agreement. The comparison work used the OGLE team's published tables, CDS SIMBAD and VizieR, AAVSO VSX and the Cao team's Roman candidate tables. The authors of those surveys have not evaluated this candidate.


## Additional pointings

The earlier.csv file gives fixed-position measurements on 128 distinct calibrated frames using the same two image methods and masks as above. The groups are O for October 24 in program 1008, N for additional program 1006 exposures on detector 17, R for 16 reference exposures from the original 304, and T for eight earlier single-filter exposures in program 1035. Group R compares count levels for the same detectors, filters and similar distance to the field edge. We do not fit it. For N we took 40 of 56 extra archive keys that fell inside the nominal footprints. These do not extend the original visit.

We fixed these checks before opening the additional images at 03:33:32 UTC on December 14. Divide each time series by its median per group and filter and subtract one. Require three usable measurements per filter and at least 30 comparisons per exposure. Subtract the median change of those comparisons. Fit the resulting fractional change against the fixed cosine, with separate filter means. The signed coefficient is positive if the light rises at the predicted phase. The error is the ordinary least squares standard error assuming independent errors of equal variance. Power here denotes the sum of squares of the cosine after projecting out the baselines. Test separate detector baselines and omit each individual filter and detector in turn. The exploratory comparison ranks require at least three filters, 75% of the target sample and half the target predictor power. Omit the tested comparison from its own correction. We did not optimize the rate, peak or exclusions on these images.

Run `python3 -c "import pandas as pd, earlier_check as e; print(e.report(pd.read_csv('earlier.csv')).to_string(index=False))"` from the code directory for the sensitivity table. The optional bulk download for the additional checks transfers about 25 GiB. Keep the extra files separate from the main measurements. Run in a fresh copy of the code directory. On systems with different numeric libraries the results may differ slightly.

```sh
python3 get_earlier.py selection.csv earlier_stars.csv earlier_results --workers 4 --max-gib 35
python3 earlier_check.py
python3 earlier_controls.py
```

Check for 128 successful exposures and compare remeasured.csv with earlier.csv. The comparison ranks use the archived time and filter columns and remeasure the image fluxes. The counts column is the sky-subtracted sum in calibrated image units. Bright and similar are medians for the two reference groups. Blank cells are missing, including corrections for the reference group R.

## Nearby stars

The blend.csv table gives simultaneous fractional light changes for the target and the Roman positions matching Gaia DR4 4657952093346943872 (43033), 4657952093393732608 (43110) and 4657952093394524416 (43135). The additional columns give fitted flux divided by the median over common data, minus one and the field correction. This diagnostic uses no clipping for these three regressors. The offline check adds them as linear terms before testing the fixed wave. On the first visit the two VSX positions flagged by the automated check match different Roman sources at (80.390430, −69.896983) and (80.384006, −69.897507) degrees.
