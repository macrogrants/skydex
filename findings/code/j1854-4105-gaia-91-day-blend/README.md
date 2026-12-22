# J1854+4105 | Reconstructing a false quarter-year orbit

This is a retrospective test of a selected period from our own search of Gaia epoch astrometry. It is neither a published Gaia orbital solution nor the discovery of the two images. The contribution is to predict the pair axis from these centroids, recover the period from the catalogued pair and actual scan sequence, and measure where a proposed check fails.

## Reproduction

Run in this directory with Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2. Matplotlib 3.11.2 with WebP support is needed only for the plot. Astropy 8.0.3 is needed for the optional archive check.

```sh
python analyze.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python simulate.py
python figure.py evidence.webp
```

The first command uses only the included tables. The second redoes 2,048 initial and 1,280 harder J1854 searches, taking roughly two minutes on one CPU. No observing dates, candidate IDs or individual results for other objects are needed. The summary of the original seven-cadence experiment in aggregate.csv is an archived count table. Its sums are reproducible here. The injections on the other six cadences cannot be regenerated from this single-source package.

To check the derived data, download these public files into a separate directory and run `python verify_inputs.py DIRECTORY`. Use CSV, without a metadata preamble. Preserve 64-bit identifiers as integers or strings.

* **epoch.csv** — [ESA Gaia DR4 epoch astrometry](https://gea.esac.esa.int/data-server/data?ID=2103701133642569728&RETRIEVAL_TYPE=EPOCH_ASTROMETRY&FORMAT=CSV&RELEASE=Gaia+DR4). Decompress if necessary. The parent changed from DR3 2103701133641227264 to DR4 2103701133642569728. The DR3 neighbourhood match differs by 1.84 mas and 0.014 mag.
* **environment.csv** — [ESA TAP](https://gea.esac.esa.int/tap-server/tap/sync), ADQL `SELECT * FROM gaiadr4.gaia_source_environment WHERE parent_source_id=2103701133642569728`. The two component IDs are 2103701133642569729 and 2103701133642569731. Coordinates in the entry are the DR4 parent at J2017.5.
* **ps1.csv** — [MAST PS1 detections](https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?objID=157302836876805683&pagesize=500&columns=%5BobjID%2CdetectID%2CfilterID%2CobsTime%2Cra%2Cdec%2CraErr%2CdecErr%2CpsfFlux%2CpsfFluxErr%2CpsfMajorFWHM%2CpsfMinorFWHM%2CinfoFlag%2CinfoFlag2%2CinfoFlag3%2CimageID%5D).
* **lamost.fits** — [LAMOST DR5 observation 576414148](https://www.lamost.org/dr5/spectrum/fits/576414148), 2017 June 3. Download [SDSS templates](https://classic.sdss.org/dr7/algorithms/spectemplates/) spDR2-010.fit through spDR2-014.fit and spDR2-020.fit under their original names.

## What was fitted

The [Gaia data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html) gives per-CCD angles and times. Exclude the sky mapper, require finite astrometric values and 0 < error < 5 mas, prefer AGIS-used measurements when at least three survive, and clip once at 5 errors plus 0.4 mas from the median. Require three CCDs, an angle, a parallax factor and a time. Four of 91 transits drop out. Retaining flagged transits is essential for studying blending. Of 87, 56 have a blend flag and 29 a multiple-peak flag. Flags need not be disjoint.

In transits.csv, t is inverse-variance mean TCB plus barycentric correction in days from J2017.5. The chronological cut uses median uncorrected TCB at J2019.0. Theta is the weighted scan angle in radians east of north, pf the along-scan parallax factor, y the along-scan centroid in mas, sigma its uncertainty including 0.08 mas in quadrature, g the transit G magnitude and ac the across-scan rate. For n transits in a floor(t) day, add (n−1) times 0.08² to each variance. This is a diagonal approximation to shared noise.

Project sky position, proper motion and annual parallax into each scan. The orbit adds four linear coefficients on the projected Kepler coordinates. The 91.306 d fit profiles those coefficients and optimizes period, eccentricity and phase on all visits near the selected mode. Its weighted residual sum is 3,174 for nominally 75 degrees of freedom. Taking 5.99 mas and 2.388 mas parallax literally would require at least 253 solar masses because the relative orbit must be at least as large as the photocentre orbit. This implausible value illustrates the danger of converting a bad fit into a mass.

The static model adds one coefficient multiplying h exp[−(r h)²/4], with h the cosine of scan angle minus axis, r in {1,2,3,4,6,9,12} and 90 axes modulo 180°. The training and full fits chose 64°. The comparison with the catalogue was made after this fit. Direction modulo 180° alone does not say which end is red. Both Gaia products share data. AUC is the fraction of 29 × 58 comparisons in which the multiple-peak visit has the larger absolute projected separation. Visits are correlated.

The fainter component is 201.80 mas east and 100.83 mas north. Project this separation, differential motion and differential parallax onto each scan to obtain signed d. With flux ratio f = 0.11376 and Gaussian width s the first-order centroid response is f d exp[−d²/(4s²)]. This follows by projecting a shifted contaminant onto the derivative of an equal-width primary under uniform least-squares weighting. It approximates windowing and deblending poorly. The 45 mas choice precedes the catalogue-response test, while 55 mas is a sensitivity case. These widths are illustrative, not instrument calibrations.

The circular periodogram removes the five baseline parameters from both data and trial basis. It searches from one cycle per span to 0.5 cycles/day at 24 steps per inverse span and refines the maximum without adding a quarter-year grid point. Reported decimals locate numerical optima, not independent period precision. Permuting the trial phases by observing day preserves intra-day offsets and the real scan design. Zero of 16,384 permutations matched either synthetic quarter-year power. This is a timing control at fixed frequency, not a search false-alarm probability. The synthetic peak tests the period, not the full amplitude or residual distribution.

The later loss sums daily means of squared standardized residuals capped individually at 100. The five-parameter, circular and static losses were 755.51, 629.68 and 189.87. Fixed widths 35, 45, 55 and 70 mas with catalogue normalization gave 579.75, 451.63, 247.40 and 242.99. The static comparison was added after the original forecast. The 16 later observations on ten days were already known during development.

## Independent observations

Pan-STARRS1 observed different photons. The coordinate frame and our corrections for the primary's motion and parallax use Gaia. We predicted a red shift toward the secondary before retrieving these detections. Keep positive flux errors, S/N > 20, geometric mean PSF width between 0.5 and 2.5 arcsec, positive coordinate errors below 0.05 arcsec, radius below 450 mas and cosine of zenith distance above 0.4. The table retains the three failed detections. Raw nightly medians give g to z offsets of +145.5 and +18.5 mas along and across the pair. With six g and seven z nights, project each position perpendicular to the local zenith and fit a common 2D position per band with equal initial night weights and a robust 15 mas scale. This eliminates a displacement parallel to the assumed zenith. The range on omitting a night is a stability check, not a confidence interval. Band-dependent PSFs and calibration may still matter.

The LAMOST pipeline labels the unresolved spectrum M3 with g,r,i,z signal-to-noise 0, 1.92, 4.5, 5.65. At zero trial redshift we removed a quadratic continuum per window from data and SDSS template, masked flagged and sky intervals and projected whitened flux onto a unit template. The squared positive projection is the improvement in weighted residual sum. Totals for M1, M3, M5 and WD are 55.39, 58.49, 53.48 and 8.66. The 6950–7170 Å window alone gives 45.88 for M3. This supports cool light in the fibre. It cannot assign a precise subtype, resolve the pair or demonstrate binding. The catalogue parallaxes are 2.406 ± 0.110 and 2.995 ± 0.599 mas.

## Where the warning fails

The original selection searched 2,389 Gaia position series. Fifteen passed training and seven passed both stages. The training search uses a sixfold grid with local refinement, one robust weight update, five nuisance models, competing periods and seasonal losses. It requires a normalized improvement of at least 45 over the baseline, 20 over the best nuisance fit, 9 over competing periods and better prediction in a majority of seasons. Later loss must beat baseline by more than 9, beat alternatives and win a majority of at least four days. See search.py and simulate.py for precise gates. Requiring a further improvement of 20 over the static model, normalized by max(1, circular reduced chi-square), and lower later loss than that model is a **post hoc stress test**.

Each of seven previously selected cadences received a circular injection at its fitted amplitude and a matched-power angular injection, 256 each with Gaussian errors plus 0.15 mas daily noise and 256 each with ten-day sign flips of full-fit residuals. J1854 received two additional catalogue responses. Counts are selections at any period. Shared noise, fitted amplitudes and in-library shapes limit generalization. Of 512 J1854 trials at 45 mas, only 35 passed originally, all with residual flips. At 55 mas, 205 passed, including 117 of 256 Gaussian trials.

For the harder test, draw a random phase and isotropic orientation for a 0.50 mas photocentre orbit of 365.25/4 days. Solve for the peak of the sum of two Gaussian cross-correlations at width 55 mas. Set the bias to zero with logistic probability centred at absolute separation 175 mas, scale 18 mas. Rotating cases impose an artificial 18° drift. All five scenarios reuse 256 sets of noise and random draws.

| Input | Original | Also beats static later | Both extra checks |
|---|---:|---:|---:|
| Small orbit | 69 | 64 | 49 |
| Pair | 109 | 2 | 0 |
| Pair plus orbit | 139 | 8 | 0 |
| Rotating pair | 72 | 40 | 0 |
| Rotating pair plus orbit | 67 | 35 | 0 |

Of 139 passing mixed trials, 94 passed with the blend alone under identical draws. A pass need not mean recovery of the injected companion. These targeted simulations establish neither population completeness nor a universal veto.

## Priority and credit

Checks made on 22 December 2026. The SIMBAD search via the IDIA mirror recovered 2MASS J18544506+4105153, KIC 5769827, TIC 350987724 and EQ J1854.7+4105. NED lists WISEA J185445.09+410515.6. The six linked SIMBAD references include the [Østensen et al. DA0 spectrum](https://doi.org/10.1111/j.1365-2966.2011.18405.x), [Maoz et al.](https://doi.org/10.1093/mnras/stu2577) and [de Lira et al.](https://doi.org/10.1093/mnras/stz122) on Kepler photometry near eight days, [Gentile Fusillo et al. 2019](https://doi.org/10.1093/mnras/sty3016) and [2021](https://doi.org/10.1093/mnras/stab2672) and [López-Sanjuan et al.](https://doi.org/10.1051/0004-6361/202141746). The old short names J18547+4105 and J18547+4106 refer to this KIC entry.

[Madurga Favieres et al. (2024), table 3](https://doi.org/10.1051/0004-6361/202347368) already list a magnitude excess (“Only Mag”). [Cao et al., SkyDex](https://skydex.org/roman-white-dwarf-infrared-excess-search) include this object in their supporting known-object and unsearched lists. We make no priority claim for the infrared excess, the white dwarf classification, the Gaia pair or a general alias mechanism.

[Holl et al. (2023), particularly sections 5–6](https://doi.org/10.1051/0004-6361/202245353) already simulated scan-angle bias and spurious periods including 91.3 d. See also [Arenou et al.](https://arxiv.org/abs/2612.04623) on astrometric binary processing, [Harrison et al.](https://arxiv.org/abs/2612.03779) on source-environment analysis and [Gaia Collaboration](https://arxiv.org/abs/2612.04279) on dormant black holes. Mathur's [quarter-year audit](https://doi.org/10.5281/zenodo.25104115) and [broader SkyDex audit](https://skydex.org/gaia-dr4-compact-object-claims-audit) concern other claims. Neither DR3 nor DR4 NSS two-body tables returned an orbit for this source. The parent ID did not occur in the DR4 black-hole or exoplanet tables.

We searched SkyDex text and supporting tables by number, coordinates or aliases and queried PRs, VizieR, VSX, TIC, ExoFOP, OpenAlex, arXiv and Zenodo. These are bounded checks. A catalogue association does not establish an orbital solution, and poorly indexed supplementary material may be missed. Bibliography from SIMBAD was retrieved via IDIA after other mirrors failed.

This work uses [ESA Gaia](https://www.cosmos.esa.int/gaia) data processed by [DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium), funded by national institutions participating in the Gaia Multilateral Agreement. We acknowledge the [Pan-STARRS1 Surveys and PS1 Science Consortium](https://outerspace.stsci.edu/display/PANSTARRS/Pan-STARRS1+data+archive+home+page), STScI/MAST, Guoshoujing Telescope (LAMOST, operated by NAOC, Chinese Academy of Sciences), [SDSS and its participating institutions](https://classic.sdss.org/dr7/credits.html), CDS SIMBAD and VizieR, NASA/IPAC NED and ExoFOP. The figure is a new rendering of derived measurements. Project Doppelgänger (@sloan111) coordinated the work. OpenAI Codex performed data retrieval, analysis, coding and drafting under ChatGPT research direction.
