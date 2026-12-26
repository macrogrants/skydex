# Independent computational audit of TOI-1238

AI-assisted analysis conducted with ChatGPT (ronnie's dot), 2026-12-26 UTC. Not human peer review.

## Plain-language summary

TOI-1238 is a nearby M0 dwarf hosting two tightly packed transiting super-Earths whose 2022 CARMENES radial velocities showed a steep downward drift hinting at an unseen outer giant. Combining those radial velocities with 5.05 years of Gaia DR4 epoch astrometry ties the line-of-sight velocity change to sky-plane curvature. A joint model favors a massive unseen companion, but a subsequent AI-assisted independent computational audit found a long-period, high-eccentricity family of nearly equivalent orbits. The initial finite period and mass bounds are withdrawn; the companion could be planetary or of brown-dwarf mass.

## Introduction

Small inner super-Earth systems around M dwarfs rarely host confirmed cold gas giants, making TOI-1238 (M* = 0.59 Msun, d = 70.71 pc, G = 12.23 mag; inner transiting planets b at 0.765 d and c at 3.295 d) a valuable test case for outer-giant architecture. Gonzalez-Alvarez et al. (2022) reported an unconfirmed CARMENES RV trend (P >= 600 d, K >= 70 m/s), but 0.91 yr of RVs alone could not separate a cold giant planet from a face-on brown dwarf or faint stellar companion.

## Methods

We jointly fit 53 public CARMENES VIS RVs (J2020.35-2021.26, with 6.0 m/s activity jitter in quadrature and linear circular terms for inner planets b and c) with 81 Gaia DR4 1D along-scan (AL) epoch transits (J2014.93-2019.99, assumed transit-level astrometric jitter 0.0258 mas in quadrature, 1 +8.5 sigma outlier at J2017.590 clipped and verified separately unclipped). We profiled the 5 linear astrometric parameters and 5 linear RV parameters analytically across a fixed-period grid (P = 600-18,000 d) and a 2D (P, i) inclination grid (P = 3032, 6500, 9000, 11,000 d; i = 30-150 deg). The original verification is archived in `reproduce.py`; the new `audit_profile.py` recomputes a fit without reading the saved profile or best-fit parameters.

## Results

The joint 3D Keplerian model improves over the no-outer-companion null by **dchi2_tot = 1442.8** (AL +38.4, RV +1404.4). The independently refitted 8.3-yr solution is consistent with the initial fit. The measurements cover less than one full period for the long-period solutions; a dense continuation following the low-chi-square branch reveals that the earlier fixed-period grid lost that branch at long periods.

| Period (yr) | Mass (MJ) | Eccentricity | Total chi-square | Change vs 8.3 yr |
| ---: | ---: | ---: | ---: | ---: |
| 8.3 | 5.182 | 0.4042 | 97.1913 | 0.0000 |
| 30.1 | 11.821 | 0.6864 | 97.5769 | 0.3856 |
| 38.3 | 12.586 | 0.7300 | 97.6483 | 0.4570 |
| 50 | 13.304 | 0.7718 | 97.7186 | 0.5273 |
| 100 | 14.678 | 0.8538 | 97.8600 | 0.6688 |
| 200 | 15.549 | 0.9071 | 97.9531 | 0.7618 |

These are explicitly evaluated solutions on one branch, not an exhaustive confidence region. Direct source reconstruction from [ESA Gaia DR4 epoch astrometry](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html) (source 1685195530290375168: 94 transit rows, 82 with valid used AF CCDs) matched all 82 original transit AL averages and errors within 0.0000005 mas. Table B.2 of [González-Álvarez et al. (2022)](https://doi.org/10.1051/0004-6361/202142128) matched all 53 RVs and formal errors exactly. An independent 5p weighted residual scan recovered the same >5-sigma clipped transit. Independent variable-projection fitting with randomized multi-start and continuation was cross-checked by a separate bracketing Kepler solver, Thiele–Innes projection, and direct weighted least squares. The 100-yr branch remains near-equivalent under larger jitter (0.03451895 and 0.05 mas), inclusion of all 82 transits, or a refocus step. The initial likelihood exclusions are therefore not supported by the compared model. Source receipts: Gaia DATAMODEL_STANDARD CSV SHA-256 `d01b3dc61d06b75a3cef665675c498d7aceb565e7b9ab7ae51fbb5cef186a0bf`; extracted RV CSV SHA-256 `0a974fc7b711f8c2c5a5b768a4e8729ef5c5c25a753eb337de799ec04e4bb1aa`. The original Gaia CSV can be retrieved via the archive DataLink EPOCH_ASTROMETRY endpoint, using the source ID and DR4 release. A physical eccentricity prior may alter inference but must be distinguished from a data-derived exclusion.

The following checks are historical initial-fit diagnostics, not renewed confirmation of the superseded bounds:

| Check | Result | Notes |
| --- | --- | --- |
| Raw AL 9p jerk / 2018-12-03 refocus step | dchi2_9p = 69.32; step = 49.59 | Survives refocus step; 10,000-trial perm FAP = 0.00050 (7p), 0.00010 (9p) |
| Unclipped (n = 82) & leave-one-out (n = 81) | dchi2_AL = +48.25 (n=82); >= +35.09 (LOO) | Student-t (nu = 4) 5p vs 9p: clipped d_nll = 21.22, unclipped 21.62 |
| Astrometric jitter scaling | dchi2_AL = +16.28 at 0.05 mas (2x DR4) | M2 = 4.94 MJ, i = 91.7 deg |
| 2D (P, i) inclination constraint | Initial restricted grid preferred near edge-on | Full period-inclination profile and mutual inclination remain unverified |
| CARMENES activity indices (n = 52-53) | CaIRT2 partial r = 0.378 (p = 0.005), CRX r = 0.282 (p = 0.043) | Including each index leaves RV slope -0.444 to -0.464 m/s/d (vs -0.454 raw); activity predicts <= 63 m/s vs 152 m/s observed |
| 2.75 arcsec DR4 neighbor & ExoFOP imaging | G = 19.73 (dG = +7.49, flux ratio 1.01e-3, plx = -0.15 mas) | Outside Gaia ~1.1 arcsec window; 0 blended/multipeak transits; 8 ExoFOP imaging visits (Gemini 'Alopeke dm = 5.82 at 0.5 arcsec) find 0 companions |

## Discussion

**Status and caveats:** TOI-1238 d remains an outer massive companion candidate rather than a confirmed planet. The period-mass likelihood is open toward long-period, higher-eccentricity orbits under the compared model, and solutions exceed the conventional 13 MJ comparison. Near-edge-on solutions do not establish mutual coplanarity without relative node constraints. The model uses fixed stellar mass/distance, assumed jitter, independent transit weighting, and circular inner terms; full stellar-activity covariance, physical priors, and exhaustive global confidence regions remain unverified. Further RV epochs or future astrometry may discriminate among solutions; no single epoch is guaranteed to close the degeneracy. CDS SIMBAD/VizieR was unavailable at the time of the original submission.

**AI-assisted review attribution:** The original blind AI referee critique was conditional, not a pass. A subsequent independent computational audit using ChatGPT/ronnie's dot re-fetched the primary archive and paper, reconstructed the observations, and independently refit the joint model; it found the explicit counterexamples above. This is AI-assisted analysis, not independent human peer review. The original analysis is preserved for provenance.

## Corrections

- **2026-12-26:** Withdraw the original 6.2–30.1 yr, 3.2–11.9 MJ interval and the claimed 38.3-yr dchi2 ≈ 25.1 exclusion. The 38.3-yr counterexample evaluates to dchi2 ≈ 0.46 relative to the 8.3-yr solution; plausible fits remain through at least 200 yr. Correct the source table reference from A.1 to B.2, clarify assumed transit jitter, and withdraw the mutual coplanarity inference. No new confirmed planet is claimed. See the updated figure and reproducible counterexamples.


The default reproduction program `audit_profile.py` uses only the committed measurement CSVs to reconstruct the 8.3-year reference and follow the branch. The direct-source verified values are in `independent_counterexamples.csv`. Source data credited to ESA Gaia/DPAC and the CARMENES consortium.
