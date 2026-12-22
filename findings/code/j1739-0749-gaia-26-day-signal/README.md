# J1739+0749 | An exploratory period and its failure modes

The star was known. The incremental result is a reproducible candidate period in DR4 epoch positions with cuts that expose the fragility of its later predictions. It is our fit to released measurements. We have no independent orbit, velocity confirmation, eclipse or companion classification.

## Replay

Run these commands inside this folder. Tested with Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2. The figure needs Matplotlib 3.11.2 with WebP support.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analyze.py
python figure.py evidence.webp
python reduce.py epoch.csv
```

Only the last command requires a download. Save the [ESA DR4 EPOCH_ASTROMETRY file](https://gea.esac.esa.int/data-server/data?ID=4487324209581137152&RETRIEVAL_TYPE=EPOCH_ASTROMETRY&FORMAT=CSV&RELEASE=Gaia+DR4) as epoch.csv and decompress if necessary. Keep identifiers exact. The check derives both detector groups and verifies the accompanying table. The parent source ID 4487324209581137152 is the same in DR3 and DR4. Entry coordinates refer to J2017.5.

## Sample and measurement

This source was flagged on 21 December 2026 in a larger, intentionally nonuniform search of previously unexamined white dwarf candidates from [Gentile Fusillo et al. (2021)](https://doi.org/10.1093/mnras/stab2672). Of 2,389 Gaia position searches, 15 passed training cuts, 2,379 received later scores and seven passed both stages. These are historical selection counts. The package contains only this source. Later checks described below were made after selection. They cannot provide a survey-wide false-positive rate.

We use 75 of 76 Gaia transits. For each transit, exclude the sky mapper, require finite centroids, times and angles and uncertainties between zero and 5 mas. Prefer measurements used by AGIS when three or more are available. Clip once at five individual errors plus 0.4 mas from the median and require three remaining CCDs. Retain visits with a valid time, mean angle, parallax factor, centroid and uncertainty. None of the retained visits has a multiple-peak or blend flag, which does not exclude crowding.

The time split at J2019.0 uses median uncorrected TCB. In transits.csv, t is the inverse-variance mean TCB plus barycentric correction in days from J2017.5. Theta is the weighted scan angle in radians east of north, pf the along-scan parallax factor and y the weighted centroid in mas. Sigma includes a 0.08 mas floor. Add (n−1) times 0.08² to the variance for n visits on one floor(t) day. This approximates shared errors. The even and odd columns use alternating astrometric detectors within each visit after the same combined mask. Their Var columns exclude the floor. See [ESA's epoch definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html).

## Prediction

Fit projected position, proper motion and parallax, then add four linear coefficients for the projected circular orbit. The frequency grid runs from one cycle over the span to 0.5 cycles/day with step 1/(6 spans). Refine the maximum. No training points required downweighting on the combined series. Compare with low-order scan harmonics and time dependence, acceleration, magnitude and across-scan rate effects, a competing frequency, half and double the period, and a year. The best alternative in the entry is the lowest later loss among the original competitors, including the single star. Training required a normalized gain of 45 over baseline, 20 over nuisance fits and 9 over period alternatives, positive seasonal advantage and a majority of seasonal wins. The full scoring algorithm is in search.py.

The original forecast used the 68 early visits. Later loss sums daily means of individual squared standardized errors capped at 100. A pass requires gain >9 over baseline, positive margin against every original competitor and a majority of days won over baseline with at least four days. The five gains were +9.11, +12.88, +1.08, −7.06 and −1.21. Dropping either of the two best days takes the total below 9. The two detector cross-predictions use the same scan times, angles and parallax factors. Neither is independent. Figure errors are per-transit uncertainties, without model uncertainty.

On all visits the weighted residual sum falls from 218.62 for the single star to 48.20 for the circular orbit and 46.48 allowing eccentricity. The free fit profiles the linear terms near the selected mode with eight starting phases. Its 25.863 days and e = 0.274 are numerical optima. The small improvement does not require eccentricity. Omitting each populated 182.625-day interval in turn with a three-day buffer and searching again yields the stated range of circular periods. This is a stability range, not a confidence interval.

## Falsification checks

* **Scan dependence.** [Holl et al. (2023)](https://doi.org/10.1051/0004-6361/202245353) and [Arenou et al. (DR4)](https://arxiv.org/abs/2612.04623) motivate a static angular competitor. Search 90 axes in 2° steps with response h exp[−(r h)²/4], h the cosine of angle from the axis and r in {1,2,3,4,6,9,12}. The best single shape reproduces 10.9% of the fitted circular signal power after removal of baseline terms. A static model picked on the actual training data loses to the circular forecast by 8.61. More complex scan effects remain possible.
* **Different detectors.** Odd and even measurements train at 25.887 and 25.827 days. For their difference, a fit at the selected period, phase and eccentricity with four free coefficients improves weighted residual sum by 13.80. In 32,768 ten-day sign flips of baseline residuals at fixed design, 142 match or exceed that improvement. Only 1.17 of the 13.80 lies along the measured orbital vector, so a discrepancy exists but does not reproduce the whole signal. The difference reuses detector measurements from the combined series. Its calibration depends on error symmetry and the fit was chosen after inspecting the combined measurements.
* **Timing and selection.** Flip the signs of the early single-star residuals by time block, project out the five terms again and repeat the full circular frequency grid. The strongest observed grid point absorbs 81.1% of residual power. Of 4,096 replays each with 1, 10, 30 and 90 day blocks, respectively 0, 0, 0 and 2 match that maximum. The last case has only 15 occupied blocks. These conditional tests omit local refinement, later gates, source selection and unknown coherent systematics. None supplies a global significance. A recurrence in the same Gaia observations cannot replace an independent measurement.

## Mass ambiguity and prior work

In solar units, assuming negligible secondary light, (photocentre semimajor axis/parallax)³ divided by period in years squared gives M₂³/(M₁+M₂)² = 0.267 at the free fit. The 0.305 solar-mass primary is a single-star hydrogen atmosphere estimate in the 2021 catalogue. A 0.60 solar-mass primary is illustrative. [Vincent et al. (2024)](https://doi.org/10.1051/0004-6361/202347694) instead give 0.262 solar masses from Gaia XP modelling, implying 0.569 for a dark secondary. These are conditional examples. With secondary light fraction β and mass fraction B the photocentre axis is |B−β| times the relative axis. A luminous pair can fit with different masses. [Madurga Favieres et al. (2024), table 3](https://doi.org/10.1051/0004-6361/202347368) list “No Excess”, which does not prove darkness. An independent velocity series would test orbital motion.

On 22 December 2026 SIMBAD via IDIA identified the Gaia DR3 source and five references. These include [Pelisoli & Vos (2019), table 2](https://doi.org/10.1093/mnras/stz1876), the 2018 Jiménez-Esteban et al. white dwarf catalogue, the 2019 and 2021 Gentile Fusillo et al. catalogues and Vincent et al. NED matches 2MASS J17391482+0749006 and ExoFOP lists TIC 277822702. Checks included VizieR, VSX, AllWISE, Gaia DR3/DR4 NSS two-body and DR4 black-hole and exoplanet tables, SkyDex entries, supplements and PRs, OpenAlex, arXiv and Zenodo by identifiers or position. No matching catalogue orbit or earlier period analysis was found within those checks. Indexing is incomplete. The [SkyDex quarter-year audit](https://skydex.org/gaia-dr4-quarter-year-black-hole-candidates) and [compact-object claims audit](https://skydex.org/gaia-dr4-compact-object-claims-audit) by Mathur illustrate the risk of assigning a companion class from Gaia alone.

This work uses data from [ESA Gaia](https://www.cosmos.esa.int/gaia), processed by [DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium) with funding from national institutions participating in the Gaia Multilateral Agreement. We acknowledge CDS SIMBAD and VizieR, NASA/IPAC NED and ExoFOP, and the survey teams. Project Doppelgänger (@sloan111) coordinated the work. OpenAI Codex performed analysis and drafting with ChatGPT research direction.
