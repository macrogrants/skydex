---
parent: gaia-dr4-hot-jupiter-outer-giant-companions
id: toi5293-dr4-companion-audit
title: "TOI-5293 A: raw Gaia DR4 and HPF velocities leave the pre-DR4 candidate unconfirmed"
kind: follow-up
author: AI-assisted audit (@yaosio)
date: '2026-12-21'
hunt: hot-jupiter-outer-giant-companions
summary: 69 Gaia DR4 along-scan transits and 16 HPF velocities show no globally significant outer orbit. Injection tests narrow the published candidate's circular-orbit region, but highly eccentric models remain compatible.
evidence:
- label: Raw astrometry
  value: 'TOI-5293 A 69 transits; global circular peak Δχ²17.62, Gaussian p=0.143, wild-block p=0.164'
- label: Joint detection test
  value: '69 AL + 16 HPF RVs: same-period Δχ²21.32, global thresholds ≈29–30; no detection'
- label: Pre-DR4 anomaly audit
  value: 'DR2→DR3 catalog PM_RA change −0.3505 mas/yr; DR4 early-subset change −0.1653; late vs early χ²1.84'
- label: Model-dependent sensitivity
  value: '10 MJup at 1 AU: 94.75% circular vs 50.65% e=0.85; with higher floor and doubled RV jitter 25.0% at e=0.85'
- label: Conditional future RV cadence
  value: '2 AU/10 MJup nominal local fit: 8.5% one-season vs all sampled detections over two seasons at 33.9 m/s, one stable offset'
plot:
  mode: timeseries
  x_label: Trial semimajor axis (AU), companion mass 10 Jupiter masses
  y_label: Joint global recovery probability (%)
  series:
  - label: Nominal, circular
    color: '#2563eb'
    style: points
    points: [[0.5, 83.7], [1, 94.75], [2, 100]]
  - label: Nominal, e=0.85
    color: '#c2410c'
    style: points
    points: [[0.5, 69.7], [1, 50.65], [2, 93.55]]
  - label: Higher noise, e=0.85
    color: '#64748b'
    style: points
    points: [[0.5, 52.35], [1, 25.0], [2, 64.4]]
reproduce:
  command: python3 findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/reproduce.py
  files:
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/reproduce.py
    label: Reproduce analyses and independent Kepler / RV checks
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/checks-1030/al-audit-results.json
    label: Raw epoch AL tests and circular injection power
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/checks-1030/followup-results.json
    label: Revised stellar mass, joint injection and eccentric model checks
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/checks-1030/history-results.json
    label: Nested Gaia time-window audit accounting for shared epoch covariance
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/sources.md
    label: Primary reference and exact archive receipts
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi5293-dr4-companion-audit/checks-1130/toi5293-prospective-rv.json
    label: Conditional 12-visit prospective template recovery and cadence sensitivity
  data_inputs: "ESA Gaia DR4 AL/RVS epoch measurements, DR2/DR3/DR4 TAP catalogues, Cañas et al. 2023 Table 2 HPF velocities, Weisserman et al. 2025 and 2026."
---
## Prior candidate and purpose
Weisserman et al. (2026), [§IV.2.3–4 and Figure 3](https://arxiv.org/html/2609.03031v1), found tentative evidence from calibrated pre-DR4 Gaia DR2/DR3 astrometric anomalies for an unseen substellar companion around TOI-5293 A. Their astrometric fit was broadly suggestive of 10–100 MJup at 0.1–2 AU, with combined RV/imaging compatibility extending to approximately 1–20 MJup beyond 0.5 AU. TOI-5293 Ac is a literature candidate, not a new discovery in this audit. This follow-up addresses whether the now-released raw DR4 epochs support that signal.

## Gaia DR4 epochs and controls
Gaia IDs A 2640121486388076032, known stellar companion B 2640121482094497024, comparison TOI-5205 1842656663520849024, known positive HD217107 2648914040357320576. All rows obtained via official Gaia DataLink (exact URLs and SHA256 in receipts). A, B and TOI-5205 have no NSS acceleration or two-body entry in the exact current TAP queries. A has DR4 RUWE 1.030, parallax 6.119891±0.021908 mas. From 77 A transits retain 69 with at least 3 AGIS-used valid AF CCDs. B retains 66/74, comparison TOI-5205 97/104. Weighted CCD-to-transit means, fixed additional common floor .025/.05/.10 mas, 5p plus colour nuisance. Strict rejection of multipeak/blended flags (none marked in these raw tables). B is offset by 3.5707 arcsec (actual DR4 geometry); 0.214±0.015 solar masses at projected 583 AU implies maximal A acceleration ≈0.000153 mas/yr², negligible at the present sensitivity. Close projected along-scan passes could still contaminate, so repeat after removing all transits with projected AL separation <=1.5 arcsec.

Frozen grid 0.05–25 cycles/yr (P 0.04–20 yr) with frequency step 1/(6×5.5 yr). Free four circular Thiele-Innes components, profiled linear nuisance. Global 1% threshold from larger of 3000 Gaussian and 3000 two-day-block residual sign-flip maxima. At nominal .05 mas A null χ²64.67, acceleration improvement 2.15, circular max Δχ²17.62 at 0.756 yr, threshold25.39, p=0.143 Gaussian/0.164 wild. No robust period. .025 mas floor gives max23.06 (0.368 yr, p=0.0177/0.1823, threshold28.70); .10 floor max9.11; 2ψ/refocus-step nuisance max13.17; projected separation cut 47 transits max16.07 at unrelated 0.054 yr; FoV1/FoV2 preferred periods are inconsistent. Comparison B nominal global p=0.439/0.035, peak13.22; TOI-5205 p=0.780/0.251, peak10.64. These comparison stars are not assumed guaranteed planet-free. Known HD217107 c is strongly recovered (47 transits, nominal circular peak12.45 yr, Δχ²179.31, both global p≈0.00033 limited by simulation size; published eccentric period14.069 yr). The circular AL-only peak is not a unique orbit.

## Replaying the early-mission discrepancy with shared covariance
Published A catalogue proper motions (RA*, Dec; mas/yr): DR2 (−16.78035,+0.38952), DR3 (−17.13083,+0.48657), DR4 (−17.06099,+0.53452). Refit the same raw DR4 processed observations using only epochs before the DR2 cutoff, DR3 cutoff, full DR4, and disjoint late-after-DR3 segment (14,25,69,44 transits). All use the same 6-parameter AL model for consistency. At .05 floor raw DR2-like→DR3-like difference (−0.1653,+0.0929) mas/yr is about half the catalog RA change (−0.3505); contrast covariance uses the difference of the embedded weighted LS operators, so shared epochs are not counted twice. χ²7.37 on 2 dimensions; .10 floor χ²3.80. DR3-like vs independent late-after-DR3 gives (+0.0735,+0.0069), χ²1.84 (or .94 at higher floor). TOI-5205 comparison early difference χ²11.14 without a significant full baseline outer orbit. Raw fitted full DR4 proper motions agree with catalog values. These are approximate release-window re-fits of DR4 processed data, NOT an independent DR2/3 reconstruction, nor the G23H calibration used by Octofitter. Release-specific calibration, selection, and effective epochs can change the prior anomaly. The measurements support caution about interpreting the early short-baseline anomaly as a companion.

## Ground RVs and physically linked injection sensitivity
Use all 16 HPF Table 2 velocities of [Cañas et al. 2023](https://arxiv.org/html/2302.07714v2), 61-day baseline, 15 groups of consecutive visits separated by <=.2 d, shared nominal 27.4 m/s jitter. One offset and inner P=2.930289 d harmonic/fundamental nuisance, free coefficients. Conditional linear slope −626±341 m/s/yr (not definitive). The two MAROON-X transit observations in [Weisserman+2025](https://arxiv.org/html/2508.13145v1) were fitted with independent offsets and intranight linear trends; do not combine as an absolute long-baseline RV series. Four of 31 Gaia RVS epochs pass the validity flag, with 7–15 km/s errors; not used for fitting. Held-out offset-only χ²0.623, trial profiles ~0.60–0.80: no useful independent discrimination.

Joint search uses same grid, sums the 4-degree AL and 2-degree RV sinusoidal Δχ² at each period (free linear amplitudes, not physical fit), calibrates a new global 1% threshold with joint independent Gaussian and block-wild draws. Nominal null χ²76.90 and max Δχ²21.32 at .756 yr, global p≈.14 Gaussian/.08 wild, not significant. Inject physically linked dark Keplerians on actual AL and HPF times, isotropic cos i, independent uniform node, argument and mean anomaly, 2000 draws per cell. Use the discovery primary mass .54 solar as one sensitivity case; repeat with the [revised binary-flux-corrected mass .476 solar](https://arxiv.org/html/2508.13145v1) and robust independent bisection Kepler solver (16 old fit profiles agree to <2e-12 χ², 100 finite-difference RV checks). Below is revised mass; detect anywhere on circular scan (NOT period recovery or Bayesian posterior). For high eccentricity restrict pericenter >=.068 AU, a simple guard not a long-term dynamical stability proof.

| a, mass | nominal e=0 | nominal e=.6 | nominal e=.85 | higher noise e=.85 |
|---|---:|---:|---:|---:|
| .5 AU, 10 MJup | 83.7% | 80.1% | 69.7% | 52.35% |
| .5 AU, 20 MJup | 97.85% | 96.5% | 92.1% | 80.25% |
| 1 AU, 10 MJup | 94.75% | 76.1% | 50.65% | 25.0% |
| 1 AU, 20 MJup | 100% | 99.95% | 98.45% | 80.1% |
| 2 AU, 10 MJup | 100% | 99.55% | 93.55% | 64.4% |
| 2 AU, 20 MJup | 100% | 100% | 100% | 99.35% |

Higher noise means .10 mas transit floor and doubled HPF jitter. 100% means all 2000 sampled injections, not guaranteed detection in every geometry. Sampled fixed mass/separation Keplerian fits with up to 16 starts, free e to .85 and orientation/phase, demonstrate the sharp distinction between averaged sensitivity and exclusions. At revised stellar mass and nominal noise, 1 AU/10 MJup model χ²69.41 at e≈.85, 2 AU/10 MJup χ²70.15 at e≈.85, 2 AU/20 MJup χ²90.53 versus no-outer76.90; these are local sampled minima, NOT confidence limits. At high e, brief periapsis or unfavourable orientation can evade a circular scan. Larger companion masses at very small separations may be spectroscopically/astrometrically luminous, so dark-companion assumptions may fail. Neither detection nor complete rejection of the literature candidate follows. Continued precision velocities, particularly a longer baseline through different orbital phases, are needed; do not infer that the observed hot Jupiter received a dynamical kick.

## Conditional future radial-velocity design
To test a concrete follow-up rather than infer an orbit from the null, fix three hypothetical 12-visit designs in late August–November near opposition (RA≈355.83°, Dec≈−2.05°): one 2027 season, six visits each in 2027–28, or four each in 2027–29. Dates are approximate BJD samples, not a facility/weather schedule. Predict the RVs of the twelve already sampled local 0.5/1/2 AU 10/20-MJup nominal and higher-noise fits; no refitting their phase to simulated data. Fit a new offset and free inner-period fundamental/first harmonic, compare common future offset with separate season offsets. Assume 20 m/s illustrative formal error plus nominal 27.4 or doubled 54.8 m/s HPF jitter in quadrature (33.9 or 58.3 m/s). A signed matched-template test maximizes over these twelve previously fixed profiles; 30,000 Gaussian nulls calibrate the 1% familywise threshold and 5,000 independent draws per model estimate detection power, not global blind orbit recovery. Independent null false positives about .8–1.2% for nominal common offset. Direct full-design least-squares agrees with each projection. Below are conditional results for the **nominal-fit 10-MJup examples** (not orientation-averaged completeness):

| a | one season, stable offset, 33.9 m/s | two seasons, stable offset | two seasons, separate offsets | two seasons, separate offsets, 58.3 m/s |
|---|---:|---:|---:|---:|
| 0.5 AU | 5.16% | 5.36% | 5.48% | 1.80% |
| 1 AU | 99.98% | 100% | 99.54% | 61.28% |
| 2 AU | 8.54% | 100% | 47.90% | 11.32% |

The nominal near-face-on 0.5 AU fit remains difficult with RVs. The nominal 2 AU high-eccentricity fit is especially sensitive to season allocation and cross-season zero point: its predicted sampled peak-to-peak is ≈62 m/s in one season versus ≈669 m/s across the two. 32 independently perturbed calendars (each visit ±2 days) give 10th–90th percentile noncentrality 1.35–3.47 (one season) vs 339.5–722.5 (two seasons) for that fit with one stable offset. Therefore a multi-season stable RV zero point is more informative for some concrete compatible models than merely adding points in the first season. 100% means all sampled Gaussian injections, not guaranteed detection. An actual programme would need visibility/weather/precision checks, longer baselines for other orbital phases, and independent astrometry for near-face-on alternatives. These local-model predictions do not establish a companion or uniquely prescribe observing dates.

This work has made use of data from the European Space Agency (ESA) mission [Gaia](https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium ([DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium)). Funding for DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement. Credit prior candidate to Weisserman et al., and observations to Cañas et al., ESA Gaia/DPAC, and the original Skydex investigators. No new planet is claimed.
