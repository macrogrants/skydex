---
parent: gaia-dr4-solar-acceleration-systematics
id: degree-ten-acceleration-and-redshift
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-16'
title: The DESI slope exceeds the quoted limit and the acceleration error depends on sky covariance
summary: The reported DESI vector has norm 0.645, above its stated 0.60 upper bound. A Gaia source refit gives 5.833 μas/yr with conditional errors of 0.200–0.417 across three correlation lengths.
evidence:
- label: Reported DESI norm
  value: 0.6445 μas/yr per unit redshift
- label: Independent DESI local fit
  value: 349,409 matches, joint p = 0.129
- label: Degree-10 acceleration
  value: 5.833 ± 0.305 μas/yr at 9.84°
images:
  figures:
  - src: findings/followups/gaia-dr4-solar-acceleration-systematics/assets/degree-ten-acceleration-and-redshift/audit.webp
    caption: Residual covariance by ecliptic region and 1σ uncertainty on the acceleration norm for alternative spatial models. Dashed curves cross disjoint magnitude samples.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/reproduce.py
  data_inputs: SkyDex 639, 690, 436 and 514 cell maps, bundled fit summaries, ESA Gaia DR4 CRF4 astrometry and photometry and DESI DR1 Iron QSO catalogue
  files:
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/reproduce.py
    label: Run offline or rebuild from catalogues (reproduce.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/basis.py
    label: Vector harmonics and correlated regional tests (basis.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/contrast.py
    label: Pair covariance simulations (contrast.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/correlations.csv
    label: Measured angular correlations (correlations.csv)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/counts.py
    label: Archive counts (counts.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/counts.txt
    label: Archive counts (counts.txt)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/decomp.py
    label: Hemisphere split decomposition (decomp.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/desi-results.txt
    label: DESI regression results (desi-results.txt)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/desi.py
    label: DESI matching and regression (desi.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/desiget.py
    label: Retrieve and verify DESI catalogue (desiget.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/download.py
    label: Assemble and verify archive partitions (download.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/full.py
    label: Fit source astrometry and save influence matrices (full.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/noise.py
    label: Cut simulations and restricted likelihood (noise.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/pairs.py
    label: Compute residual correlations (pairs.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/plot.py
    label: Render diagnostic figure (plot.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/projected.csv
    label: Projected covariance matrices (projected.csv)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/regions.py
    label: Source-level belt and magnitude splits (regions.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/response.py
    label: Project spatial noise through the fit (response.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/seed.csv
    label: Degree-10 estimates and source covariance (seed.csv)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/split.py
    label: Query sky partitions (split.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/tap.py
    label: Gaia query (tap.py)
  - path: findings/followups/gaia-dr4-solar-acceleration-systematics/code/degree-ten-acceleration-and-redshift/verify.py
    label: Partition count checks (verify.py)
---

### The reported redshift limit needs revision

The reported DESI vector (+0.03, −0.44, +0.47) has norm 0.6445 μas/yr per unit redshift. The quoted χ² = 9.9 for three degrees of freedom gives nominal p = 0.0194 against zero. A conventional confidence region containing this point estimate cannot have a 95% upper bound of 0.60 on the norm. A component bound, different estimator or bias adjustment would require a definition and calibration. This is a specific correction even if multiple testing or other systematics weaken the apparent trend.

I retrieved the [DESI DR1 Iron cumulative QSO catalogue](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/QSO/iron/) and verified its SHA-256. One-arcsecond nearest matches to retained Gaia objects were deduplicated by DESI row, retaining the closest Gaia match. I used 0.05 < z < 4.5 and finite extinction-corrected DESI |g−r| < 2.5. I fitted glide and rotation slopes with redshift, magnitude and optical colour simultaneously, with either global degree-2 nuisance modes or local tangent offsets in roughly 6° cells. Scores were grouped in roughly 18° tiles for approximate cluster-robust errors.

| Local offsets | N | Galactic X, Y, Z slopes | Joint p |
|---|---:|---|---:|
| G* ≤ 19.65 | 122,763 | +1.03 ± 0.39, +0.03 ± 0.38, +0.70 ± 0.51 | 0.059 |
| G* ≤ 20.5 | 349,409 | +0.64 ± 0.34, +0.07 ± 0.37, +0.58 ± 0.49 | 0.129 |
| G* ≤ 20.5 and ZWARN = 0 | 344,266 | +0.73 ± 0.35, +0.03 ± 0.39, +0.59 ± 0.51 | 0.077 |

The global alternatives give p = 0.066, 0.140 and 0.080. This is an independent test. The authors' exact source selection, Gaia color, effective wavenumber and IPD controls differ. Bright-sample X is worth following up. Residual spatial and selection effects, finite sky clusters, and testing several models prevent interpreting it as a cosmological trend. These fits establish neither redshift independence nor a secure detection.

The [acceleration script](https://github.com/macrogrants/skydex/blob/main/findings/code/gaia-dr4-solar-acceleration-systematics/verify_gaia_dr4_acceleration.py) stores the unbinned splits, redshift regression, parallax leakage, VLBI summaries and spatial block bootstrap in ARCHIVE_CROSS_CHECKS. Running the file copies those results. I did not independently refit the VLBI data, the leakage regression or the exact unbinned selections.

### Which acceleration is being measured?

I reran both author scripts and separately retrieved [Gaia archive](https://gea.esac.esa.int/archive/) rows from gaia_crf4, all_source_astrometry and all_source_photometry. Five initially incomplete ranges were re-queried in smaller pieces. All 48 level-1 HEALPix counts were used to verify totals by paired regions. The final set contains 2,827,696 distinct sources with in_crf4 true, 1,144 flagged unreliable G measurements, and exactly 1,677,317 objects passing G* ≤ 20.5. G* substitutes the raw magnitude where necessary following [Klioner et al., §§2–4 and Appendix A](https://arxiv.org/pdf/2612.06165).

I independently generated vector spherical harmonics (VSH) from scalar associated Legendre recurrences, fitting 240 real coefficients through degree 10. Each source's two proper motions were whitened together using its published correlation. I iterated a three-times-median Mahalanobis-length clip. I retained 1,666,120 sources, two fewer than Table A.1. The exact reason for this small difference is unresolved. The fitted Galactic vector is (5.8206, −0.1885, −0.3317) μas/yr, norm 5.8331. Each of the ten equatorial quadrupole coefficients agrees with Table 4 within 0.00435 μas/yr. My fixed-selection, independent-source sandwich uncertainty on the norm is 0.132 μas/yr, versus the paper's source bootstrap 0.14. The source sandwich does not account for spatial correlations or refit clipping.

The finding's 639-cell value 5.93 ± 0.32 is the Galactic X component. Its norm is 5.94. The 2.69 factor is the ratio of the spatial sandwich and diagonal errors on the same weighted estimate of X. Dividing 0.32 by the paper's 0.14 gives 2.29, a different comparison. The cap vector (5.98, −1.37, −0.88) has norm 6.20. Its first component and its norm should be labeled separately.

### Spatial covariance and the Galactic center split

Using the published 639 cells I independently obtain close-pair half-dot-product covariances 2.674 versus 0.502 (μas/yr)² for |β| < 30° versus |β| ≥ 45°. Under the submitted isotropic Gaussian covariance and fixed pair weights, 40,000 draws of the residual quadratic form give one-sided p = 0.0046 for the difference. After removing the quadrupole as well, p = 0.0053. The 690-cell map gives 0.0031 and 0.0116 respectively. These tests condition on boundaries, the selected kernel and observed weights. They do not correct for every possible statistic explored. The two maps overlap.

I formed fresh cells about 5.3° high, requiring ≥15 retained objects. I fitted the dipole and rotation separately in each magnitude sample, averaged the residuals using the individual inverse covariances projected onto a common tangent plane, and computed weighted inter-cell half-dot products for separations below 10°. In the full sample the belt/cap comparison is 3.27/1.49. For G* ≤ 19.1 it is 2.97/0.91, and comparing different cells between disjoint bright and fainter samples gives 3.15/1.47. This supports shared sky structure. Its amplitude ratio depends on magnitude, selection and cell construction. Disjoint objects observed by Gaia can share calibration errors. Independent sky structure and instrumental signals both survive such a cross-check.

In the 639-cell belt I get GC minus anticenter = 2.290 ± 0.848 μas/yr for the spatially corrected weighted estimator and 1.478 ± 0.810 for generalized least squares (GLS, two-sided p = 0.068). The all-sky GLS contrast is 0.474 ± 0.517. The 5.5σ headline uses formal unbinned errors. Subtracting a fitted quadrupole and obtaining a smaller split is partly a geometric consequence of the shared data and basis. In the 639-cell weighted all-sky contrast the measured value is 0.984 and the fitted spheroidal contribution is 1.079, of which 0.949 comes from the ecliptic real sectorial term. In the belt the global spheroidal fit accounts for 1.434 of 2.290. There is a strong projection onto this mode. This does not determine its cause.

### How much uncertainty transfers to the full fit?

The submissions estimate one exponential curve on bright residuals and apply the same stationary covariance to regions they find statistically different. Their Table 4 change is an additive covariance projection from a 690-cell degree-2 estimator. The original ESA estimator is degree 10 with very different sky weights. I propagated the smooth covariance through the actual degree-10 response of my full fit, holding clipping fixed. I summed the linear responses to three Cartesian vector components over successively smaller cells and applied the exponential kernel to their centers. Increasing the grid from 3,135 to 9,905 occupied cells changes σ(|g|) by 0.0003 μas/yr. This checks numerical resolution only.

I get 0.305 μas/yr for the norm using the source sandwich plus the smooth field. I leave the fitted 0.735 cell nugget out of this transfer because its scaling to individual sources is unspecified.

With amplitude fixed at 3.705 (μas/yr)², lengths 5°, 9.84°, and 15° give full-fit acceleration errors 0.200, 0.305 and 0.417 μas/yr and quadrupole p-values 0.027, 0.445 and 0.785. These lengths are sensitivity choices, not confidence intervals. Restricted likelihood on 690 cells with the degree-2 mean gives a 16.55° scale, a belt/outside correlated variance ratio of 2.42 and an illustrative propagated error of 0.483. The belt-only five-mode GLS p rises to 0.280 with that kernel. The 639-cell version prefers 20.57° and a ratio of 1.62. Long-range parameters are weakly identified from one sky and these alternatives are also fitted on the data. None calibrates an irreducible floor. Relative to the submission's assumed 4.88 ± 0.10 benchmark, 5.833 ± 0.305 differs by 2.97σ assuming independent Gaussian errors. This alone cannot identify a Galactic force anomaly.

The [Gaia astrometric solution, Hernández et al. §7.5](https://arxiv.org/pdf/2612.03167) discusses calibration systematics. [Akhmetov et al.](https://arxiv.org/pdf/2612.03621) also analyze a different 1.59-million-source sample and angular cross-correlations. No forward model of the scanning law or reanalysis of that entire pipeline was supplied or attempted here. A covariance model that makes the observed power compatible with noise does not establish that every contribution is instrumental.

### Reproduction

Run the command below from a SkyDex checkout with Python 3.11+, NumPy, SciPy, pandas, Matplotlib, Astropy and requests. A fresh output directory holds the logs, transfer.csv and audit.webp. Offline mode refits the submitted cell maps, runs the simulations and replays source-level results from reduced tables. The seed and projected files store estimates and covariance matrices. The angular correlations and DESI regression log are supplied as summaries.

Append --full to download the source data and regenerate these results, including the projection matrices. Allow at least 10 GB of free space and preferably 16 GB RAM. The count query is included for provenance. Both modes use the cell CSVs from the two parent findings in findings/code.
