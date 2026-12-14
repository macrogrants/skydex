# TIC 264875309 · checking the Gaia scan signal

Run in this directory. The first command needs only the committed tables. The second regenerates the figure. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and Matplotlib 3.10.8. The optional image check also uses PyArrow 26.0.1.

```sh
python3 analyze.py
python3 figure.py scan.png
```

## Inputs

Use integer IDs throughout. The target is Gaia DR4 **5295355102973449984** at epoch 2017.5. The comparison is **5294336714686915072**. Links below point to the ESA Gaia DR4 archive, region 9023. The files can be hundreds of MB. None is required for the offline fit.

| Product | Use |
|---|---|
| [EpochImageGoldenSample 002/016](https://cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochImageGoldenSample/data/region=9023/sector_002/EpochImageGoldenSample_9023_002_016.parquet) | Target detector windows |
| [EpochImageGoldenSample 002/010](https://cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochImageGoldenSample/data/region=9023/sector_002/EpochImageGoldenSample_9023_002_010.parquet) | Comparison windows |
| [EpochPhotometry 001/024](https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/region=9023/sector_001/EpochPhotometry_9023_001_024.parquet) | G, BP and RP magnitudes |
| [RvsEpochParametersSingle 001/002](https://cdn.gea.esac.esa.int/Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/data/region=9023/sector_001/RvsEpochParametersSingle_9023_001_002.parquet) | Single-source velocities and errors in km/s |
| [RvsEpochSpectrumGoldenSample 002/005](https://cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/RvsEpochSpectrumGoldenSample/data/region=9023/sector_002/RvsEpochSpectrumGoldenSample_9023_002_005.parquet) | Spectrum coverage check only |

`visits.csv` joins the calibrated image profiles to the photometry and velocity products on `transit_id` after filtering by source ID. Blanks mean no match. All 32 matched velocities have a valid flag and none assumes two sets of lines. Transit 44744362543564262 has no usable image angle. `t` is the approximate day from JD 2455197.5 decoded from the transit ID. `fov` identifies the telescope field. `pitch` is mas per along-scan sample and `angle` is scan position angle in degrees. `row` and `n_ccd` give detector row and accepted exposure count.

## Optional check from detector samples

Pass the local files for 002/016 and 002/010 in that order. The script also works with the corresponding source rows extracted from those files.

```sh
python3 windows.py EpochImageGoldenSample_9023_002_016.parquet EpochImageGoldenSample_9023_002_010.parquet --plots plots
```

We use AF2–9 windows with 18 × 12 finite samples, valid angle and gate, integrated signal at least 10,000 after edge subtraction and maximum in bins 4–13 (zero based). Group within 300 seconds, require three detectors and keep t > 1700. All 652 accepted target windows used gate zero. The AF5 displays show the central six across-scan bins at native relative pitch, without interpolation. Along-scan bins run left to right. The aligned and transverse transit IDs are 97475433383645495 and 46609740983702152.

For `peaks.csv`, `proj` is the median absolute cosine relative to the catalog axis. `mult` is the fraction of detectors with a second peak. Require two-bin spacing, prominence ≥2% of the maximum, height >18% of the maximum and secondary location in bins 3–14. This independent peak-count rule differs from the catalog flag.

`response.csv` supplies the fixed calibration at each accepted target detector. A ridge fit to 30 separate reference stars used field, gate, detector cell, fractional pixel harmonics and interactions with penalty six and a free intercept. The check uses those saved responses. It does not retrain the external calibration or repeat target selection. Divide the first four normalized Fourier amplitudes by their scales. Subtract the phase offsets from phases 2–4 relative to the first harmonic. Visit medians give h1–h4 and p2–p4 (radians).

## Fit and validation

For signed projected spacing g, fraction f, pitch p and mode k, the model is `1 − f + f exp(−2πi k g / (18p))`. The image fit uses four amplitude residuals and three wrapped relative phase residuals weighted by 0.6, with equal weight per visit. Phase information chooses between opposite directions of the same axis. Minimize squared errors near the reported solution. A field-specific multiplicative scale for each amplitude is fitted on the training visits in every fold. RMS pools all seven dimensionless residuals over held-out visits.

The folds are equal-duration time blocks, sorted observing days modulo five, detector rows and 30° sectors modulo 180°. Acceleration acts toward the origin along the reference separation. The two gravity trials integrate the relative two-body equation in AU and Julian years, refitting both sky coordinates, both sky rates and the light fraction. The velocity slope uses the linear image solution, excludes no matched velocities and holds the projected gaps fixed during day resampling.

## Selection and field controls

The parent screen used a reported velocity scan significance above 6 and amplitude above 5 km/s with finite direction. It retained 78 of 389,632 rows in the first region 9023 file, representing 74 identities after linking. The first bright sample passed the original image tests in 3/6 cases and the separate exploratory extension in 2/3. This object belongs to the extension. The respective low-signal controls gave 0/6 and 0/3. They differ in selection from the target. The matched control here was chosen by magnitude and log velocity transit count before inspecting the images.

`python3 field.py` prints the exact VizieR Gaia DR3 query. Pass the saved XML response to `python3 field.py field.xml` to verify the counts. Exclude the central 180″ of the 2° cone, retain 12.5 ≤ G ≤ 14.5, and require motion within 20 mas/yr of (−64.04871, +29.567816) mas/yr and parallax within 2 mas of 5.949468 mas. The brightness range brackets the inferred component magnitudes of 13.04 and 13.44. For n successes, scale half the 95th percentile of χ² with 2(n+1) degrees of freedom by the ratio of the 0.15″ cap area to the annulus area. Convert that mean to occupancy with the Poisson zero-count probability.

## Identification and scope

Propagating the DR4 motion gives (117.635566°, −57.280019°) near J2000. The TIC and 2MASS rows share their infrared key. The propagated DR3 match is within 0.02″ and lacks a parallax. SIMBAD and VSX cones, WDS, INT4, selected SOAR and Gemini speckle lists, ExoFOP and the checked spectroscopy catalogs supplied no independent pair measurement. Literature and Skydex searches used the TIC, Gaia and infrared aliases. Catalog and text searches can miss individual table entries. The analysis makes no priority claim.
