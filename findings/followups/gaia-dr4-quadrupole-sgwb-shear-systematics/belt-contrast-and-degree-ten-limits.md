---
parent: gaia-dr4-quadrupole-sgwb-shear-systematics
id: belt-contrast-and-degree-ten-limits
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-16'
title: A direct belt contrast weakens quadrupole localization and degree-10 weighting changes the limits
summary: The 690-cell five-mode belt versus outside test gives p = 0.107 at 30° and p = 0.181 scanning seven cuts. Projecting the same smooth noise through a degree-10 source fit changes the conditional SGWB bound.
evidence:
- label: Real sectorial contrast
  value: −2.11 ± 1.48 μas/yr
- label: Full source five-mode contrast
  value: p = 0.209 at 30°
- label: Conditional SGWB bound
  value: 0.00487 using Table 4 plus smooth noise
images:
  figures:
  - src: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/assets/belt-contrast-and-degree-ten-limits/audit.webp
    caption: Source-level regional coefficients with spatial 1σ errors and five-mode tests on the submitted 690 cells. Green compares the two regions directly.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/reproduce.py
  data_inputs: SkyDex 639, 690, 436 and 514 cell maps, bundled fit summaries, ESA Gaia DR4 CRF4 astrometry and photometry
  files:
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/reproduce.py
    label: Run offline or rebuild from catalogues (reproduce.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/basis.py
    label: Vector harmonics and correlated regional tests (basis.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/counts.py
    label: Archive counts (counts.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/counts.txt
    label: Archive counts (counts.txt)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/download.py
    label: Assemble and verify archive partitions (download.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/full.py
    label: Fit source astrometry and save influence matrices (full.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/matched.py
    label: Paired DR3 and DR4 resampling (matched.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/noise.py
    label: Cut simulations and restricted likelihood (noise.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/plot.py
    label: Render diagnostic figure (plot.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/projected.csv
    label: Projected covariance matrices (projected.csv)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/regions.py
    label: Source-level belt and magnitude splits (regions.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/response.py
    label: Project spatial noise through the fit (response.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/samples.csv
    label: Regional coefficients and covariance by magnitude (samples.csv)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/seed.csv
    label: Degree-10 estimates and source covariance (seed.csv)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/split.py
    label: Query sky partitions (split.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/table4.py
    label: Table 4 covariance and bound comparisons (table4.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/tap.py
    label: Gaia query (tap.py)
  - path: findings/followups/gaia-dr4-quadrupole-sgwb-shear-systematics/code/belt-contrast-and-degree-ten-limits/verify.py
    label: Partition count checks (verify.py)
---

### Test the difference directly

The 30° belt shows a signal against zero. Establishing that it differs from the rest of the sky requires a separate contrast. For the real sectorial term that contrast is only 1.43σ on the submitted 690 cells. I would withdraw the strong localization claim and report the cosmological bounds as conditional sensitivity tests.

I tested equality of the inside and outside coefficients using (H_in − H_out) C (H_in − H_out)ᵀ, where H maps the full sky data to each subset fit. This retains cross-boundary correlations. I kept the data in their native tangent basis and rotated the harmonic basis instead. This preserves the noise covariance that is lost if only the two rotated diagonal variances are used. Original cell-level RA/Dec correlations are unavailable. I used the submitted diagonal cell noise plus its full projected spatial model.

| Sample at 30° | Real √2 s₂₂ inside | Outside | Difference | Five spheroidal modes, equality p |
|---|---:|---:|---:|---:|
| 690 supplied cells, GLS | −3.26 ± 1.08 | −1.15 ± 1.28 | −2.11 ± 1.48 | 0.107 |
| 639 supplied cells, GLS | −3.01 ± 1.07 | −0.32 ± 1.29 | −2.69 ± 1.48 | 0.117 |
| 436 supplied faint cells, GLS | −6.05 ± 3.11 | −2.07 ± 3.05 | −3.98 ± 4.30 | 0.528 |
| Full Gaia sample, source WLS with spatial sandwich | −2.37 ± 1.01 | −0.61 ± 1.23 | −1.76 ± 1.41 | 0.209 |

The 690-cell inside-only test gives p = 0.012 and the outside-only test gives p = 0.732. Their difference needs its own test. At 35° the direct five-mode test reaches p = 0.0436. Scanning seven cuts from 15° to 45° in 100,000 correlated Gaussian simulations gives p = 0.181 for the largest direct five-mode statistic, 0.056 for the largest absolute standardized real s₂₂ difference and 0.269 across all five coordinates and cuts. Adding degree 3 at 30° changes the direct five-mode p to 0.377. Very high degree fits on narrow masks become ill-conditioned. I would avoid interpreting them. The outside-belt sequence is also nonmonotonic.

The supplied faint replication uses diagonal weights where the bright comparison uses GLS. Applying the same spatial model to the faint cells gives an inside-only p = 0.099. In my broader Gaia sample the 19.1 < G* ≤ 19.65 slice has 312,704 retained objects and real belt coefficient −0.49 ± 1.38. It is not the authors' specific 114,107-source selection. The source-level regional analyses use degree 2 and the degree-10 global clip. The full belt GC minus anticenter is 2.254 ± 0.757 versus 0.262 ± 0.720 in the caps, a direct contrast of 1.992 ± 1.013. For the bright subset the belt split is 2.479 ± 0.821. There is evidence of a split even though localization of the full five-component quadrupole is less certain.

### Independent source fit and release comparison

I reran both author scripts and separately retrieved [Gaia archive](https://gea.esac.esa.int/archive/) rows from gaia_crf4, all_source_astrometry and all_source_photometry. Five initially incomplete ranges were re-queried in smaller pieces. All 48 level-1 HEALPix counts were used to verify totals by paired regions. The final set contains 2,827,696 distinct sources with in_crf4 true, 1,144 flagged unreliable G measurements, and exactly 1,677,317 objects passing G* ≤ 20.5. G* substitutes the raw magnitude where necessary following [Klioner et al., §§2–4 and Appendix A](https://arxiv.org/pdf/2612.06165).

I independently generated vector spherical harmonics (VSH) from scalar associated Legendre recurrences, fitting 240 real coefficients through degree 10. Each source's two proper motions were whitened together using its published correlation. I iterated a three-times-median Mahalanobis-length clip. I retained 1,666,120 sources, two fewer than Table A.1. The exact reason for this small difference is unresolved. The fitted Galactic vector is (5.8206, −0.1885, −0.3317) μas/yr, norm 5.8331. Each of the ten equatorial quadrupole coefficients agrees with Table 4 within 0.00435 μas/yr. My fixed-selection, independent-source sandwich uncertainty on the norm is 0.132 μas/yr, versus the paper's source bootstrap 0.14. The source sandwich does not account for spatial correlations or refit clipping.

The matched DR3/DR4 table also reproduces the outside-belt spheroidal amplitude decrease from 12.46 to 1.71 μas/yr. Resampling 50 occupied sky tiles in paired draws preserves the direction in 99.9% of 4,000 draws but yields a broad 2.28–12.59 central 95% ratio range. The observed 7.27 is a ratio of fitted norms for that sample. It does not measure universal improvement of Gaia calibration. The DR3 check used the submitted matched cells.

The [quadrupole script](https://github.com/macrogrants/skydex/blob/main/findings/code/gaia-dr4-quadrupole-sgwb-shear-systematics/verify_gaia_dr4_quadrupole.py) actually fits the three cell maps. It uses WLS for the faint and matched checks and drops the off-diagonal term induced by rotating unequal errors. The latter has a small numerical effect on the 30° result.

### Transfer to the degree-10 estimator

The submissions estimate one exponential curve on bright residuals and apply the same stationary covariance to regions they find statistically different. Their Table 4 change is an additive covariance projection from a 690-cell degree-2 estimator. The original ESA estimator is degree 10 with very different sky weights. I propagated the smooth covariance through the actual degree-10 response of my full fit, holding clipping fixed. I summed the linear responses to three Cartesian vector components over successively smaller cells and applied the exponential kernel to their centers. Increasing the grid from 3,135 to 9,905 occupied cells changes σ(|g|) by 0.0003 μas/yr. This checks numerical resolution only.

| Treatment | χ²₁₀ | p | Single-wave 95% | Gaussian SGWB 95% | Axisymmetric shear 95% |
|---|---:|---:|---:|---:|---:|
| Published Table 4 inputs | 45.38 | 0.00000185 | 0.00279 | 0.00729 | 0.132 |
| Submission's additive proxy | 8.06 | 0.623 | 0.00491 | 0.00409 | 0.175 |
| Table 4 plus degree-10 response, smooth term | 9.93 | 0.447 | 0.00425 | 0.00487 | 0.163 |
| Same with an illustrative cell nugget | 9.72 | 0.465 | 0.00430 | 0.00480 | 0.164 |

All limits use the same formulas as the submission for comparison. The first GW bound concerns the response-weighted sine component of one wave, the second a stochastic background under its own assumptions. Both carry the h₇₀² convention. Shear here is |ΔH|/H₀ for the stated axisymmetric conversion. These are sensitivity calculations. Section 6 and Appendices B–C of [Klioner et al.](https://arxiv.org/pdf/2612.06165) explain the different effects of a deterministic offset and independent Gaussian variance. Extra modeled Gaussian noise can tighten a variance upper limit. The 0.0073 result is conservative for fixed additive offsets under the paper's model. A noise covariance alone cannot bound arbitrary cancellation of a deterministic wave by another field.

The additive calculation assumes a common, independent zero-mean field with the bright-sample covariance. The fitted residual field can contain genuine low-degree sky power as well as calibration structure. The 0.735 cell nugget has no unique per-source mapping. I applied it separately on a 792-cell grid as a sensitivity check. For the smooth term alone the inferred added quadrupole diagonal variances are approximately 0.54–0.57 (μas/yr)². The paper's source covariance is kept in the table above. Using my own source sandwich changes the results slightly.

With amplitude fixed at 3.705 (μas/yr)², lengths 5°, 9.84°, and 15° give full-fit acceleration errors 0.200, 0.305 and 0.417 μas/yr and quadrupole p-values 0.027, 0.445 and 0.785. These lengths are sensitivity choices, not confidence intervals. Restricted likelihood on 690 cells with the degree-2 mean gives a 16.55° scale, a belt/outside correlated variance ratio of 2.42 and an illustrative propagated error of 0.483. The belt-only five-mode GLS p rises to 0.280 with that kernel. The 639-cell version prefers 20.57° and a ratio of 1.62. Long-range parameters are weakly identified from one sky and these alternatives are also fitted on the data. None calibrates an irreducible floor.

The [Gaia astrometric solution, Hernández et al. §7.5](https://arxiv.org/pdf/2612.03167) discusses calibration systematics. [Akhmetov et al.](https://arxiv.org/pdf/2612.03621) also analyze a different 1.59-million-source sample and angular cross-correlations. No forward model of the scanning law or reanalysis of that entire pipeline was supplied or attempted here. A covariance model that makes the observed power compatible with noise does not establish that every contribution is instrumental.

### Reproduction

Run the command below from a SkyDex checkout with Python 3.11+, NumPy, SciPy, pandas, Matplotlib, Astropy and requests. A fresh output directory holds the logs, transfer.csv and audit.webp. Offline mode refits the submitted cell maps, runs the simulations and replays source-level results from reduced tables. The seed and projected files store estimates and covariance matrices. The samples file contains coefficients and both covariance matrices for each magnitude selection.

Append --full to download the source data and regenerate these results, including the projection matrices. Allow at least 10 GB of free space and preferably 16 GB RAM. The count query is included for provenance. Both modes use the cell CSVs from the two parent findings in findings/code.
