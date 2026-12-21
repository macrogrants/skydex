---
parent: gaia-dr4-hot-jupiter-outer-giant-companions
id: toi4201-rv-sensitivity
title: "TOI-4201: published radial velocities do not constrain the direction of its Gaia acceleration"
kind: correction
author: AI-assisted audit (@yaosio)
date: '2026-12-21'
hunt: hot-jupiter-outer-giant-companions
summary: Refit 60 published RVs and 93 raw Gaia DR4 AL transits. Delamer-only data imply a 39.3 m/s/yr optimistic trend uncertainty; physically joint edge-on models across broad masses fit, with unrelated models comparable. No new planet is claimed.
evidence:
- label: Delamer-only data information bound
  value: '39.33 m/s/yr (free NEID/PFS offsets, perfect inner model, no added jitter); 56.87 with nominal jitter'
- label: All published RVs
  value: '60 epochs, 37 within-instrument night groups; harmonic trend −127.99 ± 68.34 m/s/yr, conditional Keplerian −113.41 ± 63.41'
- label: Independent blind orbital benchmark
  value: 'HD 217107 c recovered at 13.51 yr from 952 NETS RVs, published eccentric period 14.069 yr'
- label: Long-period sensitivity
  value: '5 AU, 19.21 MJup circular edge-on: 5.57% global detection power, 0.95% curvature power; nominal noise and uniform phases'
- label: Raw Gaia DR4 acceleration
  value: '93 transits, 818 AGIS-used CCDs; acceleration improves chi-square by 190.96 at 0.05 mas floor'
- label: Actual joint physical profiles
  value: '4.1 AU/13 MJup chi-square 113.17; 5 AU/19.21 MJup 113.52; 10 AU/76.85 MJup 115.95; unrelated model 110.73'
- label: Independent Gaia RVS holdout
  value: '23 valid transits; offset-only chi-square 65.53, joint models 65.22–66.04, nondiagnostic'
plot:
  mode: timeseries
  x_label: Trial separation (AU; mass follows parent lower-bound locus)
  y_label: Simulated recovery probability (%)
  series:
  - label: All RVs, global sinusoid vs no outer signal
    color: '#2563eb'
    style: points
    points:
    - [3, 5.52]
    - [4.1, 5.75]
    - [5, 5.57]
    - [10, 6.30]
  - label: All RVs, curvature beyond linear trend
    color: '#c2410c'
    style: points
    points:
    - [3, 0.93]
    - [4.1, 0.95]
    - [5, 0.95]
    - [10, 0.93]
  - label: HIRES only, global sinusoid vs no outer signal
    color: '#64748b'
    style: points
    points:
    - [3, 1.73]
    - [4.1, 1.73]
    - [5, 1.72]
    - [10, 1.82]
reproduce:
  command: python3 findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/reproduce.py
  files:
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/reproduce.py
    label: Rebuild fits, simulations and direct least-squares checks
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/toi4201-hosted-0930.json
    label: Exact published 60 velocities and prior fit outputs
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1000/rv-global-results.json
    label: Full calibrated sensitivity results
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1000/gaia-nss.csv
    label: ESA Gaia DR4 exact catalogue solution
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/sources.md
    label: Primary data references, public query receipts and limitations
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1030/TOI4201-epoch.csv.receipt
    label: ESA raw epoch source and exact SHA-256
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1030/toi4201-joint-results.json
    label: Physical joint profile parameters and chi-square
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1100/toi4201-independent.json
    label: Independent physical residual checks and forecast examples
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1100/TOI4201-rvs.csv.receipt
    label: ESA raw RVS source and exact SHA-256
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4201-rv-sensitivity/checks-1130/toi4201-rvs-sensitivity.json
    label: Independent RVS holdout with clipping and noise sensitivities
  data_inputs: "Hartman+2023 HIRES; Gan+2023 SPIRou; Delamer+2024 NEID/PFS; Giovinazzi+2025 CDS NETS table; ESA Gaia DR4 NSS TAP, raw AL and RVS DataLink."
---
## Question and prior evidence
The parent identified acceleration of TOI-4201 (Gaia DR4 **2997312063605005056**, consistent with its machine-readable table and NASA Exoplanet Archive). The existing follow-up by @RichardAtCT inferred that any companion accelerates the star mostly in the sky plane from the published Delamer et al. linear RV trend of approximately −0.8 ± 4.9 m/s/yr. This correction does not dispute the Gaia detection, nor claim the paper's fit is wrong; it tests whether the actual published RV time series supports that inference. [Weisserman et al. (2026), §IV.2](https://arxiv.org/html/2609.03031v1#S4.SS2) already found considerable unexcluded companion parameter space from pre-DR4 astrometry, speckle imaging and HIRES-only injection tests. Their conclusion is consistent with this expanded audit.

## Actual information and re-fit
[Delamer et al. 2024](https://research-management.mq.edu.au/ws/portalfiles/portal/324487132/Delamer_2024_ApJL_962_L22.pdf) Table 1 has three NEID velocities BJD 2459898.89219–2459903.87132 (4.98 d) and 17 PFS velocities 2459983.56562–2460046.54106 (62.98 d). With independently floating instrument zero points, even a perfectly known inner planet gives the slope Fisher information I=Σ_i Σ_j (t_ij−weighted mean t_i)^2/σ_ij^2. With years and m/s, 1/√I=39.33 m/s/yr under formal errors only or 56.87 with published nominal jitter. The gap between this data-only bound and the printed ±4.9 could involve priors, parameter conventions, units or other information not reproduced here; do not infer an author error. With their nominal inner orbit held fixed, our Delamer-only slope is −95.0±56.9 m/s/yr. Date BJD 2459898.89219 is directly verified in the full paper, not a transposed date.

Combine all 12 [Hartman HIRES](https://arxiv.org/html/2307.06809v2) velocities (exclude the template row lacking RV), 28 [Gan SPIRou](https://arxiv.org/html/2307.07329v2) and all 20 Delamer velocities above. Fit four independent offsets, common P=3.5819194 d inner fundamental and first harmonic, and independent Gaussian quoted errors plus one shared jitter term per consecutive same-instrument visit group separated by ≤0.2 d (37 blocks; nominal 43, 45.2, 67, 13.2 m/s for HIRES, SPIRou, NEID, PFS). Slope −127.99±68.34, χ² 51.659→48.151 (null→trend). Parametric p=0.061; night sign-flip p≈0.034, conditional on fixed covariance. Doubling nominal jitters gives −126.61±129.54, p=0.328 under Gaussian model. A separate nonlinear inner Keplerian with fixed transit epoch & period, fitted e and argument, gives −113.41±63.41 conditional on the fitted nonlinear parameters. Neither a definitive RV acceleration nor an outer orbit is measured. The 2022–23 RV times differ from Gaia's 2014–20 observing interval; even a precise later slope would not establish the earlier acceleration's direction.

## Injection controls: detecting a trend is not measuring an orbit
Before the injection runs fix a 200-point logarithmic outer circular-period grid 30 days–60 years. Profile the inner model and four offsets; test both a no-outer-signal null and a free-linear-trend null. Set 1% global maximum-Δχ² threshold using the more conservative of 5,000 whitened Gaussian simulations and 5,000 night-block residual sign-flips. Blind recovery on the independent 952 [Giovinazzi et al. NETS RVs](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/170/52) for HD 217107, using only its known inner period and per-instrument offsets, recovers a circular period 13.51 yr (published eccentric outer period 14.069 yr, Δχ² 10,938). True-period injection power from noncentral χ² for a dark circular companion with 0.61 solar-mass primary agrees with independent 20,000 Gaussian draws at 5 AU, 19.21 MJup (edge-on 2.07% vs analytic 2.073%). Additional 6,000 full-period-grid injections at each selected point estimate detection anywhere on the grid, not exact period recovery. Uniform phase and edge-on or isotropic inclinations are hypothetical, not conditioned on the Gaia detection. 100 direct full-design least-squares checks validate the projection method.

| Separation & trial mass | All RV global any-period edge-on | All RV isotropic | Edge-on curvature beyond trend | Edge-on pre-specified trend |
|---|---:|---:|---:|---:|
| 1 AU, 3 MJup | 92.82% | 66.70% | 46.60% | 66.45% |
| 3 AU, 6.92 MJup | 5.52% | 3.43% | 0.93% | 13.33% |
| 4.1 AU, 13 MJup | 5.75% | 3.62% | 0.95% | 13.75% |
| 5 AU, 19.21 MJup | 5.57% | 3.57% | 0.95% | 13.70% |
| 10 AU, 80 MJup | 6.30% | 3.90% | 0.93% | 15.10% |

At 5 AU, HIRES-only global any-period edge-on recovery is 1.72%; all-data double jitter gives 1.92%. For comparison the full all-RV observed global peak Δχ²=6.46, parametric global p=0.280; curvature p=0.536. This cannot strongly rule out even large long-period companions along the parent's approximate minimum-mass loci. It is not a posterior on the companion or a general completeness contour for eccentric orbits.

## Actual Gaia DR4 epochs and controls
Retrieved official JerkColour NSS row (93 matched observations, parallax 5.27008 mas, acceleration −0.09597, −0.11867 mas/yr², significance 15.38; jerk −0.06723, −0.08397 mas/yr³). Then independently fitted the actual 93 raw unblended AGIS-used AF transits (818 CCDs, at least 3 good CCDs per transit), weighted centroid normal points with a fixed 0.05 mas per-transit floor. Fit sky position, proper motion, parallax and colour coefficient; no NSS acceleration likelihood was reused. Model χ² 269.14 (single motion), 78.18 (acceleration), 68.17 (jerk); acceleration improvement 190.96. Separate FoVs give acceleration (−0.1355,−0.1213) and (−0.0922,−0.1212) mas/yr²; with FoV offsets, refocus step and scan-angle harmonics Δχ² still 168.37. The 2-day block sign-flip null p≈0.0005 (resolution of 2,000 draws). At 0.10 mas floor Δχ²=85.30. Raw jerk coefficients (−0.10204,−0.11269; −0.07564,−0.07097) are broadly consistent with official catalogue values; these polynomial coefficients describe finite time response, not instantaneous derivatives. The Gaia data show acceleration; formal significance is conditional on assumed per-transit noise and correlations.

## Actual joint physical profiles
For eight preselected trial (relative semimajor axis, dark companion mass) cells, use Kepler's law, nominal primary mass 0.61 solar mass and parallax 5.270075 mas to model the same three-dimensional reflex orbit at actual AL and RV times. Fit eccentricity 0–0.9, phase, inclination, argument and node with 14 deterministic multistarts per cell; profile linear astrometric nuisances and RV inner harmonics and offsets. Two noise regimes: 0.05 mas floor with nominal RV jitters and 0.10 mas floor with doubled jitters. Null χ²=320.80 and 152.77. These are sampled local compatible solutions, not global confidence contours or posterior probabilities. Dark-companion assumption, potential photocentre effects, selection and broader eccentric/period space remain caveats.

| a (AU) | M (MJup) | P (yr) | e nominal | χ² nominal | χ² conservative |
|---:|---:|---:|---:|---:|---:|
| 3 | 6.92 | 6.62 | 0.317 | 146.83 | 75.76 |
| 4.1 | 13 | 10.52 | 0.627 | 113.17 | 60.38 |
| 5 | 19.21 | 14.10 | 0.862 | 113.52 | 60.52 |
| 10 | 76.85 | 38.25 | 0.356 | 115.95 | 61.83 |
| 3 | 10 | 6.60 | 0.367 | 119.44 | 63.49 |
| 3 | 20 | 6.55 | 0.843 | 113.14 | 60.54 |
| 5 | 40 | 13.89 | 0.491 | 116.71 | 62.17 |
| 10 | 40 | 39.28 | 0.513 | 115.55 | 61.63 |

Selected local inclinations are near edge-on (~88–90°); these physically joint models demonstrate that earlier RV information does not uniquely require sky-plane acceleration. They **do not measure the inclination** or prove a common source. Independent AL-only free Thiele–Innes orbit (P=1–120 yr, e≤0.95, 48 starts) approaches the long-period upper boundary; adding an unrelated RV quadratic gives χ²=110.73 (59.61 conservative), compared with best sampled joint 113.14 (60.38 conservative). A simple AL jerk plus unrelated RV linear trend gives 116.32 (61.98 conservative). Neither alternative is a uniquely inferred orbit, and comparisons are not formal model-selection tests. All 16 physical profiles were independently replayed to <2×10⁻⁶ in each χ² component using Brent's Kepler equation solver, separate 3D rotations, five-point finite-difference LOS velocity and direct nuisance-design least squares. The blind RV benchmark above recovers an established outer planet, independently checking cadence handling. The independently validated HD 217107 joint orbit control is documented in [the companion follow-up](https://github.com/macrogrants/skydex/pull/2813).

## Testable next observations and limitations
Illustrative conditional J2027–J2028 RV changes for the nominal local 4.1 AU/13 MJup, 5 AU/19.21 MJup, 3 AU/20 MJup, and 10 AU/76.85 MJup fits are −94, −39, −189, and −119 m/s, respectively; these are not uncertainty intervals or universal predictions. Same-instrument repeated RV epochs over multiple seasons, accounting for the 3.58-day inner planet and activity, could distinguish these sampled families. The independent Gaia RVS holdout was retrieved after an initial timeout: 42 unique transits, 23 valid finite velocities with positive errors, all retained at 8-MAD. Nominal per-transit errors are 5.02–14.11 km/s (median 9.32). Times are already barycentric, converted TCB→TDB without a second Roemer delay. Fit one independent offset only; the ground-derived short-period harmonics and outer profiles are fixed. Offset-only χ²=65.53, inner-only 65.46, eight joint profiles 65.22–66.04. At 3-MAD (20 transits), respectively 13.47, 13.40, and 13.12–14.07; doubling reported errors likewise gives 16.38, 16.36, and 16.31–16.51. An offset-only direct least-squares check agrees with the weighted-mean residual formula to <10⁻¹⁰. The high scatter and low precision provide no useful independent orbital discrimination or confirmation. Public NIRPS narrow ESO positional and name queries returned no processed records; broader query failed, so no claim that observations do not exist. No causal inference about inward migration follows.

All RV measurement teams and original Skydex investigators are credited. This work has made use of data from the European Space Agency (ESA) mission [Gaia](https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium ([DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium)). Funding for DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.
