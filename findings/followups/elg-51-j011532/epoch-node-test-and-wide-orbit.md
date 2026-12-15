---
parent: elg-51-j011532
id: epoch-node-test-and-wide-orbit
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "ELG-51 epoch refits confirm the two node flips. A bound fourth orbit would be tilted."
summary: "106 Gaia astrometric transits and 48 RVs give a 2.53° inner mutual inclination. The fourth star is a strong candidate, but 6D binding remains open. At nominal inputs a bound wide orbit must tilt at least 19° from the 70-day plane."
evidence:
  - label: Independent epoch fits
    value: "Astrometry 70.551 and 615.554 d, RV-only 70.591 and 613.827 d. Both astrometric nodes flip by 180°."
  - label: Node test
    value: "48 RVs, fixed astrometric shapes. Both flipped χ² = 44.24, best opposite flip 872.81. Mutual inclination 2.53°."
  - label: Binding
    value: "At equal distance, 0.513 km/s relative speed versus 0.953 km/s escape. Catalog ΔRV uncertainty 0.966 km/s and depth uncertainty 0.298 pc."
  - label: Wide geometry
    value: "Minimum bound plane angles at nominal DR4 inputs are 19.4° and 21.2°. The epoch refit gives 18.9° and 21.0°."
images:
  figure: findings/followups/elg-51-j011532/assets/epoch-node-test-and-wide-orbit/nodes.png
  figure_caption: "Left, each RV component after subtracting the other and the systemic velocity. Right, the green area allows binding. Exact alignment with either inner plane requires a velocity outside it."
  crosshair: false
reproduce:
  command: python3 findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/refit.py
  files:
    - path: findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/refit.py
      label: "Offline orbital fits, group deletions, spectral velocity checks, binding geometry and plot. Add --live to rebuild the epoch tables."
    - path: findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/scans.csv
      label: "Transit summaries of AGIS-used CCDs, days TCB from J2017.5, barycentric correction in days and along-scan medians in mas."
    - path: findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/rv.csv
      label: "Valid Gaia velocity epochs with outlier flags, 0 for A and 1 for B."
    - path: findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/ccf.csv
      label: "Derived spectral correlation profiles from −120 to +120 km/s at 1 km/s spacing."
    - path: findings/followups/elg-51-j011532/code/epoch-node-test-and-wide-orbit/catalog.py
      label: "Optional live ESA TAP queries for the pair, validation counts and node ranges."
  data_inputs: "ESA Gaia DR4 EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_SPECTRUM_RVS, DR3/DR4 Gaia source and NSS tables, BOSZ 2024. Offline Python with NumPy, SciPy and Matplotlib."
---

## Findings

**The compact triple is nearly coplanar. The fourth orbit is a separate question.** I recovered the epoch products for @pharaouk’s WDS 01155-4734 and independently fitted the two motions in A. I agree with the spectroscopic node choice. I would retain B as a strong physical companion candidate and qualify the parent’s claim of confirmed binding.

**Rarity and parallax.** The live DR4 join gives 60 main-table OrbitalAlternativeMultiple sources with SB1SB1 solutions, 51 strict, including A. Including supplementary astrometric solutions gives 62 and 52. Both node columns for the 1,065 main-table solutions lie within 0–180°. The absolute parallax mismatch shrinks by 42.47× from raw DR3 to bias-corrected DR4. This ratio measures agreement between the two central values. The corrected difference is still 1.11 formal standard deviations.

**Astrometry first.** I reduced 943 AGIS-used along-scan CCD samples to 106 equally weighted transit medians and fitted position, proper motion, parallax and two sets of Thiele–Innes constants at each trial of period, eccentricity and periastron time. This local fit starts near the published periods and uses no velocities. It gives 70.551 and 615.554 d, raw parallax 6.1364 mas and RMS 0.0415 mas. The transit selection and weighting differ from DPAC’s 635 good CCDs. A separate local velocity fit freeing both sets of orbital elements gives 70.591 and 613.827 d, K = 18.62 and 7.70 km/s, γ = −0.823 km/s.

**Which nodes?** I held the astrometric shapes fixed and fitted a common offset and two nonnegative amplitudes for each node choice. The 48 valid, zero-outlier-status RVs of A select negative coefficients for both folded-node curves. The test assumes the luminous star and the astrometric photocenter trace the same side of each orbit, consistent with the small catalog flux ratios.

| Nodes shifted by 180° | RV χ² |
|---|---:|
| Both | 44.24 |
| 70.55 d only | 872.81 |
| 615.55 d only | 5,525.29 |
| Neither | 5,683.90 |

The disfavored fits can drive a wrong-sign amplitude to zero. The preferred nodes are **350.49° and 348.67°**, giving **2.53°** mutual inclination versus 148.02° for an opposite flip. Omitting each of 53 astrometric groups separated by gaps over four days keeps both signs and gives 1.89–3.12°. This is a sensitivity range, not a confidence interval.

**Independent extraction from the same Gaia spectra.** I used [Albireo](https://github.com/tjayasinghe/albireo/tree/a549a772196e6b94a390a1e38336acdc3aa057d0) and [BOSZ 2024](https://arxiv.org/abs/2407.10872) templates at 5,500 and 4,250 K. I projected out quadratic continua at 848–868 nm and fitted correlation peaks. All 51 A spectra give folded amplitudes −18.24 and −7.66 km/s. Both signs persist without deblended CCDs. B’s stacked peak shifts from −1.75 km/s (58 spectra) to −1.22 km/s (50 without deblending), with approximate transit jackknife errors of 1.16 and 0.81 km/s. These template velocities lack a calibrated differential zero point. The 47 valid, zero-outlier-status catalog epochs of B give a weighted −0.86 ± 0.90 km/s.

**What the six measured coordinates allow.** I transformed the two proper motions and radial velocities into one Cartesian frame. At the common mean distance of 161.36 pc, the catalog velocities imply 0.513 km/s against an escape speed of 0.953 km/s at 4,749 AU. The catalog RV difference B − γ is +0.109 ± 0.966 km/s. Even at zero depth the allowed range is only −0.818 to +0.806 km/s.

Holding the mean distance, sky positions, proper motions, γ and mass (2.433 solar masses) fixed, I varied distance difference and ΔRV together. Negative orbital energy is possible only for **−0.074 < d_B − d_A < +0.090 pc**. Direct inverse parallaxes give −0.331 ± 0.298 pc under independent formal errors. Both zero depth and substantially larger separations remain plausible. The parallax central values alone would imply about 68,500 AU. Adopting a common distance is a physical association assumption. The small chance-alignment rate supports association but does not establish negative energy.

**A geometric prediction.** Exact coplanarity requires both relative position and velocity to lie in the chosen plane. Solving these two constraints with the parent’s DR4 nodes gives the red crosses in the figure.

| Assumed plane | Depth (pc) | ΔRV (km/s) | Speed / escape (km/s) |
|---|---:|---:|---:|
| 70.53 d | −0.0425 | −1.76 | 1.83 / 0.66 |
| 615.15 d | −0.0493 | −1.93 | 1.99 / 0.62 |

Minimizing the acute angle between the wide angular momentum and each inner pole over the allowed region gives limiting tilts of **19.4° and 21.2°**. Replacing the catalog poles with my fitted poles gives 18.9° and 21.0°. These are nominal geometric limits, conditional on the mass and astrometric inputs. They do not measure the wide inclination or propagate all uncertainties. A bound quadruple could have a very flat compact triple and an inclined fourth orbit.

Repeat precision velocities of B and an orbit-averaged γ for A on a common zero point would help. A small ΔRV still leaves the depth uncertain. The default script uses derived epoch tables. Run with --live in the linked Albireo environment for the full archive extraction.
