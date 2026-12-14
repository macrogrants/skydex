# Three variable regions in Roman commissioning images

Use the whole directory and keep the subfolders. The root catalog.csv lists the three regions, extraction positions, candidate rates, phase reference and counts. Local search numbers are not permanent star designations. An extra digit in a position is for reproducibility, not a measure of accuracy. For 12491 W the catalog counts and timing come from the original blended location. The catalog entry at that location failed the image test. Only the western follow-up is proposed.

## Fast check without network access

Use Python 3.12 or 3.13 with NumPy 2, pandas 2.2 or newer and SciPy 1.14 or newer. From this directory use

```sh
python3 -B check_all.py
```

This remeasures the timing, checks the comparison scores on the images, refits map centers, runs the correlated-noise simulations, checks the separate exposures and prints the 79 points on the plot. A successful replay explicitly requires the original position failure for 12491. For the lead source the 40 equal bins use mean measured phase and brightness where observations exist. Phase is (6.473 t - 0.6570511766618952) / 2 modulo one. There is no interpolation. The left image is the mean of unflagged, sky-subtracted November 17 measurements in a common sky frame, with Gaussian smoothing and an inverse hyperbolic sine display scale. It shows the field, not a resolved orbit.

For the additional test of unequal minima, in a working copy use

```sh
cd 31080
python3 -B diagnose.py
python3 -B compare.py
```

These regenerate the local catalog.csv and alternation.csv and their alternate-rate tables, then prediction.csv. The root catalog.csv is unaffected. The contrast is first minus second at fixed predicted minima of a six-harmonic fit over two dips. A negative value means less light at the first. Size is the resampled group length in exposures. Inspect n_ok, cycle coverage and conditioning before using intervals. In particular November 17 does not cover a full pair. The fixed term uses minus the sine at half frequency relative to the adopted phase. Prediction gain is the fractional reduction in squared error when adding the alternating terms learned on the last visit without rescaling them. The file bright.csv supplies the measured bright neighbor for an additional test. The tests of unequal dips are exploratory and use the same observations as the original fits.

## Dates and interpretation

In the three numbered directories, D represents program 1006 on November 9 to 10, A and B program 1018 on November 17 and November 29 to 30. Times are exposure midpoints, UTC days since MJD 61361.67598699074. Phase gives time of maximum in turns from that origin. The model includes a cosine at the adopted rate offset by the peak phase. Unset cells are missing values. Fractional half amplitude 0.02 means a fitted rise of 2 percent over the mean. F is the gain in residual sum of squares per added coefficient divided by the remaining variance estimate. Nominal tail probabilities do not include all correlated noise or the effect of selection.

These are exploratory results in previously studied observations. We recorded the rules locally on December 14, 2026 UTC. This was not an external preregistration.

1. Before scoring (05:38:55), the first search in these four patches required positive fitted flux with flag mask 4098 clear, at least 12 readings per retained band before clipping, at least 140 total and five bands. Remove common variation and normalize per filter. Scan 6 to 96 cycles/day at intervals of 0.1 with separate band means. Require F at least 30, at least 6 in each half and in circular photometry and at least 8 after omitting the most frequent detector. Require phase agreement within 0.15 turn. Each subset must have 60 samples and two bands.
2. The nine predictions were fixed before testing November 17 (06:06:33). Only three advanced to November 29 to 30 (06:24:04). Require 120 and 360 good measurements respectively spanning at least half the scheduled time. Scan 21 rates in steps of 0.05 around the prediction. Require an adjusted nominal tail below 0.01, a second aperture score at least 8 within 0.12 turn and a rank probability at most 0.01 with at least 200 comparisons. The common rate then uses steps of 0.0005 across the same range, at least half the peak power on each date and phase differences at most 0.12 turn.
3. For each of 12 and 24 consecutive exposures per block on the last visit, repeat the local rate search after independent sign reversals of blocks of residuals from a linear trend. The script prints the original factor 268 (67 predictions times two dates and two block sizes) and the extended 332 (83 predictions). The extended nominal screening multiplier is 3,486 including 21 rates and both dates. None of the three outcomes changes. This test assumes independent symmetric blocks. It addresses the catalog timings, not positional follow-up.
4. Image tests were fixed by 06:33:34. The chosen frequency and November 17 phase were fixed for the image measurements. Use all November 17 exposures and one from each consecutive triple on the last visit. Require 120 readings, at least 30 usable controls, positive amplitude, F above 10 with both methods, phase within 0.12 and a location within one pixel in both visits. Check competing sources separately.
5. The western test was specified after the original failure. It used the separate exposure list and rules fixed by 07:25:38. These exposures belong to the same early sequence, with disjoint exposure keys. They share possible instrument and pointing effects. Require at least 48 usable readings, positive coefficients exceeding five nominal errors, phase differences within 0.12, stronger than at least 30 local controls in both methods and positive smooth estimates in all eight filters. Also check position terms, a stricter mask and filter removals. The new map peak must be within 0.068 arcsec of the western prediction and at least 0.105 from the original in both mask choices and all single-filter omissions. Joint fits must favor the western component.

## Table guide

- Each numbered light.csv contains exposure keys, band, time, index, corrected fractional fitted and aperture fluxes and target measurements. The target-only calculation ignores the comparison correction while retaining the same selected detections. In pixels.csv the two image measurements use a smooth weight and a two-pixel circular aperture. The uncut values precede robust clipping. Pixel coordinates and time support the fit of detector-position terms.
- The root tables use region to select the original search number. predicted.csv contains the two later tests and initial grid center. blocks.csv is the original block test. comparison.csv gives local image scores. measure.csv gives both image methods, controls and diagnostic variants. bias.csv checks subsets divided by detection in the source catalog. neighbors.csv gives nearby Roman measurements. blend.csv gives simultaneous comparison changes c1 to c3 and their IDs. The main table and the per-source tables use different ID columns. Use region to join across tables.
- maps.csv contains signed changes on a pixel grid, location.csv the fits under different image selections, smoothing and position corrections. East and north are in arcseconds, dx and dy in detector pixels. The resampling radii describe scatter, not absolute calibration. In 31080, components.csv gives joint fits for the southern and northern components, alternate_location.csv the exploratory half-frequency position fits. Do not treat ill-conditioned fits or poor profile residuals as precise component photometry.
- The two other numbered folders include local positions, simultaneous fits and example component time series. The last component of the 12491 model is the western site. The profile widths and pointing corrections vary. The estimates are diagnostic.
- Within extra only, A means the 12491 field and B the 11637 field. These are additional program 1006 exposures, not later dates. The local fit tables give fixed-phase signed coefficients and nominal errors, control tables the corresponding comparison results and curves the contributing measurements. The two maps use the primary and stricter masks. The location table includes single-filter omissions. Within earlier, use selection.csv for the dates and filters, fit57.csv and light57.csv for the older measurements. Receipt tables give the archive file hashes.
- The release contains the target series and image tests. It omits the much larger survey search population, full catalog comparison ensemble, sky queries and raw images. It cannot verify completeness or priority. The supplied models are approximations, especially in blends.

## Optional extraction from public data

Work in a separate copy. Use an environment with the image dependencies in requirements.txt. Large transfers are involved, about 320 GiB for all five sets before retries. Run only the sets you need. Check the retrieval logs for complete, valid downloads before interpreting output. Products may change. The keys are in frame.csv under each directory. Data are public Roman WFI products from MAST via the STScI public data bucket. The provider retains rights to the underlying data.

In any numbered directory run

```sh
python3 -B get.py frame.csv stars.csv results --workers 4
python3 -B direct.py results analysis
PYTHONPATH=. python3 -B ../spatial.py results analysis
PYTHONPATH=. python3 -B ../bias.py
```

For 31080, continue in that directory with

```sh
python3 -B split.py results analysis
PYTHONPATH=..:. python3 -B altplace.py
PYTHONPATH=. python3 -B ../field.py results field.webp
```

For the other two regions, run python3 -B joint.py 12491 or python3 -B joint.py 11637 in the corresponding directory after the main extraction.

In extra or earlier, run the local get.py with the same arguments as in a numbered directory. In extra run analyze60.py and then place60.py. In earlier run analyze57.py. Run the respective verify.py with the new measurements in a working copy. Compare results/log.csv against receipt.csv. Floating point libraries can produce small differences. The offline checks do not require these downloads.

Observations by the Roman commissioning teams. Derived measurements and analysis by Dude Ops Astronomical Research with Codex and Gemini assistance. Scientific contributions CC BY 4.0, software MIT.
