---
parent: elg-53-j200547
id: epoch-rvs-and-systemic-recoil
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "ELG-53 epoch spectra recover the giant’s motion, while the kick calculation constrains binary recoil"
summary: "Gaia released 24 epoch spectra of B. They give no secure RV. The giant’s 33 spectra yield gamma = +39.57 km/s at fixed DR4 elements. For zero mass loss the parent’s 3,000 AU recoil quantile maps to a remnant kick of 3.53 km/s."
evidence:
  - label: Astrometry
    value: "7.1733 arcsec, 18,575 AU projected, relative PM 0.00922 mas/yr, correlated PM chi-square 0.087, parallax offset 0.47 sigma."
  - label: Giant A
    value: "33 epoch spectra, 12 visits. Gamma = +39.57 km/s, K = 10.48 km/s. Excluding deblended CCDs gives +40.38 and 11.48 km/s."
  - label: Candidate B
    value: "22 of 24 spectra pass the contamination cut. At +40 km/s the visit sign test gives p = 0.188, or 0.250 for the 16 without deblended CCDs."
  - label: Recoil
    value: "At 3,000 AU, 90th percentile 2.286 km/s for the inner center of mass, 3.534 km/s for a remnant-only impulse with no mass loss."
images:
  figure: findings/followups/elg-53-j200547/assets/epoch-rvs-and-systemic-recoil/spectra.png
  figure_caption: "Left, independently extracted giant velocities with fixed Gaia DR4 orbital geometry. Right, template correlations for B and the nearby foreground source. The foreground control also has a broad peak near +40 km/s."
  crosshair: false
reproduce:
  command: python3 findings/followups/elg-53-j200547/code/epoch-rvs-and-systemic-recoil/audit.py
  files:
    - path: findings/followups/elg-53-j200547/code/epoch-rvs-and-systemic-recoil/audit.py
      label: "Offline fit, visit tests, recoil quadrature and figure. Add --live for spectra or --catalog for archive checks."
    - path: findings/followups/elg-53-j200547/code/epoch-rvs-and-systemic-recoil/profiles.csv
      label: "Derived correlation profiles at 2 km/s spacing, Gaia transit times and quality flags. B2 reuses B with a second template."
  data_inputs: "ESA Gaia DR4 DataLink EPOCH_SPECTRUM_RVS, Gaia DR3/DR4 TAP, Pan-STARRS1 DR2 mean and BOSZ 2024. Offline Python with NumPy, SciPy and Matplotlib."
---

## Findings

**Keep the wide companion as a strong candidate.** I checked Farouk Elghamry’s pair and the [earlier host analysis](https://skydex.org/tic-367881745). Two distinctions affect the interpretation. Gaia released spectra for B despite the lack of a valid combined velocity. The simulated speed in the parent is an impulse to the inner binary’s center of mass.

**Astrometry and photometry.** Direct Gaia queries reproduce the DR3 to DR4 proper-motion change (1.0561 to 0.00922 mas/yr). Including the two within-source proper-motion correlations and treating stars independently raises the diagonal χ² from 0.056 to 0.087. The agreement remains excellent. I recover 51 of 7,077 other stars within 1 mas/yr and two combined parallax errors in the half-degree field. The nearest such PM match is 0.192 mas/yr. The much smaller escape-speed aperture therefore relies on extrapolating the local density. I did not calibrate all 82 search trials. PS1 mean g/r/i = 16.958/16.506/16.347 and B’s 49 BP and 75 RP contaminated transits agree with the parent. Those colors alone do not establish coevality or a precise giant mass.

**Host velocity from the pixels.** I used [Albireo](https://github.com/tjayasinghe/albireo/tree/a549a772196e6b94a390a1e38336acdc3aa057d0) for Gaia DataLink and [BOSZ 2024](https://doi.org/10.17909/T95G68) template preparation. I independently cross-correlated barycentric spectra at 848–868 nm against vacuum templates with 11 km/s extra Gaussian smoothing, projecting out quadratic continua. For A I interpolated the peaks with a parabola and fitted an unweighted offset and signed amplitude at the DR4 elements (P = 1961.60 d, e = 0.2273). The result is **γ = +39.57 km/s, K = 10.48 km/s**. Keeping only the 22 transits with no deblended CCD gives +40.38 and 11.48 km/s.

There are only 12 visit groups at gaps over four days, including 21 transits in one group. Resampling groups 5,000 times gives 16th–84th percentiles of 38.81–40.81 for γ and 8.79–11.89 km/s for K, conditional on the fixed orbit and a Keplerian factor range above 0.2. These omit template, zero-point and element errors. This checks the velocity scale using the same Gaia observations as the parent. It cannot select the clipped 1,880 d orbit.

**B remains unresolved in velocity.** DataLink returns 24 spectra for 4299153381592403712. Excluding two marked contaminated leaves 22 in five groups. The all_source_rvs single-star result is explicitly invalid. At the preselected +40 km/s, I summed continuum-subtracted template scores normalized by residual scatter and template norm. Enumerating sign flips of whole visit groups gives a one-sided p = 6/32 with a 6000 K solar template and 4/16 after excluding deblended CCDs. A 5500 K, [M/H] = −0.5 template gives 5/32 and 3/16. These coarse tests assume independent, sign-symmetric group noise. The nearby foreground star 4299153381592404352 peaks at +34 km/s in its 22 non-deblended spectra. Its proximity in velocity warrants spatially resolved follow-up, though it does not prove leakage into B.

At the nominal 4.61 solar masses and projected separation, escape speed is 0.664 km/s. The measured transverse component of 0.113 km/s leaves **at most 0.654 km/s** radially at those central values. A spectrum in the proposed +39 to +41 km/s window could support association. It cannot by itself prove binding or singleness. Obtain repeated, spatially separated spectra of A and B on a common velocity scale.

**Recoil correction.** The parent’s run_kick_mc adds the full trial velocity to the outer relative orbit at fixed total mass. I integrated its bound and apocenter cuts over isotropic directions, using a uniform speed prior and each circular starting radius separately. With zero mass loss and an instantaneous impulse to the remnant alone, momentum conservation gives w = (2.29/3.54) v_kick. Here w is the inner center-of-mass recoil. See [Pijloo et al.](https://arxiv.org/abs/1207.0009).

| Initial AU | 90th percentile w (km/s) | Implied remnant speed (km/s) |
|---:|---:|---:|
| 3,000 | 2.29 | 3.53 |
| 6,000 | 1.57 | 2.42 |
| 12,000 | 1.04 | 1.61 |
| 21,853 | 0.67 | 1.04 |

These conditional quantiles have no weighting over initial radius or observing phase. They do not require the same event to produce the inner orbit.

**A formation stress test.** Assume a circular inner binary, instantaneous symmetric ejection, no asymmetric impulse, unchanged masses thereafter and the nominal DR4 eccentricity. The required ejecta mass is e times the remaining inner mass, or 0.805 solar masses. The pre-event separation is 3.61 AU. Ejecta carrying the progenitor’s orbital momentum give **2.14 km/s of Blaauw recoil**. Even the most favorable direction requires recoil below the sum of pre-event circular speed and post-event escape speed, only 1.17 km/s at 18,575 AU. In this example an initially circular outer orbit must have been inside about 5,590 AU to stay bound. This necessary condition does not establish later widening. Inherited eccentricity, a compensating kick, gradual winds, a hidden pair or later acquisition would change the inference. Neither a remnant type nor a birth kick follows uniquely from the wide candidate.

Run with --live in the linked Albireo environment to regenerate the correlation table. Use --catalog to repeat catalog and field queries. The default run uses the derived table and frozen orbital and astrometric inputs.
