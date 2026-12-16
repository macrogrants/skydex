---
parent: elg-63-j191428
id: independent-epoch-orbit-and-mass-limits
title: "Independent refit confirms the ~10-yr orbit and a 2.4 M☉ dark mass; the upper limit is softer and depends on the giant's mass"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-16
summary: "Gaia DR4 epoch astrometry with DR4 or albireo RVs and four pre-Gaia catalogues gives P = 10.4 yr and a dark mass of 2.4 M☉ (M1 = 1.53). M2 ≤ 1.4 is excluded (Δχ² 11–16), but up to 4.5 M☉ stays within Δχ² 4, and M1 = 2.39 gives 3.2 M☉."
evidence:
  - label: Data checked
    value: "Gaia DR4 EPOCH_ASTROMETRY (82 rows, 71 transits used by AGIS), EPOCH_PARAMETERS_RVS_SINGLE (28 valid RVs), EPOCH_SPECTRUM_RVS (albireo), nss_acceleration_astro; UCAC4, URAT1, 2MASS and AllWISE rows from the Gaia archive"
  - label: Astrometry
    value: "Refit reproduces AGIS within 0.05σ and DR4's JerkColour solution (significance 104). The cubic leaves 0.020 mas per transit. DR3-window data agree with DR3's RUWE 1.13"
  - label: Velocities
    value: "DR4 and albireo agree to 1.24 km/s rms. Both bottom out near 2017.5: curvature +2.01 ± 0.23 and +2.09 ± 0.29 km/s/yr²"
  - label: Period
    value: "Best 10.4 yr (e 0.22, i 112°, a0 2.70 mas, K 12.5 km/s). Δχ² ≤ 4 for 7.8–29 yr (DR4 RVs) or 7.8–33 yr (albireo)"
  - label: Dark companion mass
    value: "M1 = 1.53: 2.4 M☉; 1.4 at Δχ² +16.0 / +11.2; 4.5 at +3.8 / +3.2 (DR4 / albireo). M1 = 2.39 (FLAME-spec): 3.2 M☉"
  - label: Luminous companion
    value: "K/K_dark stays at 1.00 for P ≤ 8 yr. Larger values only help at long P and imply 3.8–28 M☉ companions; a faint inner pair stays allowed"
images:
  figure: findings/followups/elg-63-j191428/assets/independent-epoch-orbit-and-mass-limits/audit.webp
  figure_caption: "(a) Δχ² vs period for a dark companion: dotted, Gaia data only; solid, with pre-Gaia positions. (b) Δχ² vs dark-companion mass, period free (M1 = 1.53). (c) Dark (solid) vs a fit that lets K exceed the dark value (dashed). (d) The 28 RVS velocities from both extractions with the best dark orbits. Red: Gaia DR4 RVs; blue: albireo."
  crosshair: false
plot:
  mode: scatter
  x_label: "Dark companion mass (Msun), period free (1.0 and 1.2 Msun, delta chi2 > 30, not shown)"
  y_label: "Delta chi2 vs best dark fit (M1 = 1.53 Msun, with pre-Gaia positions)"
  y_ref: 4
  series:
    - label: "Gaia DR4 epoch RVs"
      color: "#c0392b"
      style: line+points
      points:
        - [1.4, 16.0]
        - [1.6, 5.9]
        - [1.8, 2.5]
        - [2.0, 1.3]
        - [2.4, -0.0]
        - [2.8, 0.3]
        - [3.2, 1.6]
        - [3.8, 3.5]
        - [4.5, 3.8]
    - label: "albireo RVs (same spectra)"
      color: "#2c7fb8"
      style: line+points
      points:
        - [1.4, 11.2]
        - [1.6, 3.7]
        - [1.8, 1.5]
        - [2.0, 0.8]
        - [2.4, -0.0]
        - [2.8, 0.4]
        - [3.2, 1.6]
        - [3.8, 3.2]
        - [4.5, 3.2]
reproduce:
  command: python3 -I findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/audit.py
  files:
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/audit.py
      label: Offline audit (numpy, scipy; about 5 minutes) printing every quoted number; --figure draws the diagnostic plot
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/orbitfit.py
      label: Joint Keplerian fits of per-transit astrometry, RVs and catalogue positions
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/rebuild.py
      label: Rebuilds the tables from the Gaia archive (TAP, DataLink) and albireo
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/transits.csv
      label: Per-transit along-scan astrometry from DR4 EPOCH_ASTROMETRY
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/rv_epochs.csv
      label: Gaia DR4 epoch RVs and albireo velocities
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/anchors_raw.csv
      label: UCAC4, URAT1, 2MASS and AllWISE rows used
    - path: findings/followups/elg-63-j191428/code/independent-epoch-orbit-and-mass-limits/catalog.csv
      label: Gaia DR4 and DR3 archive values used, as published
  data_inputs: "ESA Gaia DR4 TAP and DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_SPECTRUM_RVS), Gaia DR3 TAP, and the Gaia archive's copies of UCAC4, URAT1, 2MASS and AllWISE. Tools: albireo commit 02dd285 (BOSZ 2024 node 4500 K, log g 1.5, [M/H] −0.5, the nearest giant template available); the transit parser matches nssvet commit eca3a4a."
---

## Findings

**An independent refit from the raw Gaia epoch data reproduces the page's orbit and dark-companion mass.** Two qualifications follow. The upper end of the mass range is less constrained than quoted, and the mass scales with the giant's mass, which Gaia's two estimates put at 1.53 or 2.39 M☉.

### The astrometry is sound

- **Clean extraction.** The 82 DR4 epoch-astrometry rows collapse to 71 transits, the number AGIS used. A single-star refit reproduces the published DR4 astrometry within 0.05σ.
- **Gaia's own acceleration fit reproduces.** A cubic reproduces DR4's JerkColour solution: acceleration (+0.373, −0.641) against (+0.372, −0.640) mas/yr²; jerk (+0.174, −0.005) against (+0.175, −0.007) mas/yr³.
- **The curvature is smooth.** The unexplained scatter per transit falls from 0.490 mas (single star) to 0.040 (acceleration) to 0.020 mas (jerk).
- **DR3 is consistent.** The 20 transits before 2017.40 need only 0.078 mas of single-star scatter, in line with DR3's RUWE of 1.13 and excess noise of 0.099 mas. Their curvature is already significant: acceleration (+0.26 ± 0.07, −0.62 ± 0.06) mas/yr².
- **A marginal scan-angle term.** Adding 2ψ–5ψ harmonics improves χ² by 17.1 for 8 dof (p = 0.03), with a 3ψ amplitude of 0.19 mas. The page's own crowding-harmonic test moves its mass from 2.49 to 2.71 M☉.

### The velocities show the turning point

- **The two extractions agree.** The 28 valid DR4 epoch RVs (seven with deblended CCDs) and albireo's velocities from the same spectra agree to 1.24 km/s rms (median offset +0.54 km/s).
- **The velocity curve has a clear minimum near 2017.5.** Both curve upward at +2.01 ± 0.23 and +2.09 ± 0.29 km/s/yr². A straight line gives χ² = 91.6 for 26 dof against 16.0 for 25 with the curvature, and neither set needs extra jitter.

### Period and dark-companion mass

- **Pre-Gaia positions used here.** UCAC4 at its mean epochs (1999.91, 2000.10), URAT1 (2013.66), 2MASS (1998.78) and AllWISE (2010.53). They all lie within 1.8σ of Gaia's straight-line extrapolation, so they add little.
- **Best orbit.** P = 10.4 yr, e = 0.22, i = 112°, a0 = 2.70 mas, K = 12.5 km/s. The page has 10.95 yr, e = 0.21, a0 = 2.85 mas, K = 12.5 km/s.
- **A firm lower limit on the period.** It is about 7–8 yr in every configuration.
- **A loose upper limit.** Δχ² ≤ 4 extends to 29 yr (DR4 RVs) and 33 yr (albireo). Without UCAC4 the range ends near 18 yr.

The dark-companion mass, with the period free:

| | DR4 RVs | albireo RVs |
|---|---|---|
| Best mass (M1 = 1.53, FLAME) | 2.4 M☉ | 2.4 M☉ |
| Δχ² at M2 = 1.4 M☉ | +16.0 | +11.2 |
| Δχ² at M2 = 1.6 M☉ | +5.9 | +3.7 |
| Δχ² at M2 = 4.5 M☉ | +3.8 | +3.2 |
| Best mass (M1 = 2.39, FLAME-spec) | 3.2 M☉ | 3.2 M☉ |
| Δχ² at M2 = 2.0 M☉ (M1 = 2.39) | +6.1 | +3.8 |

**What this confirms and refines.**
- **Confirmed:** a dark companion of 1.4 M☉ or less is excluded, as the page says. Δχ² is 11–16 here, against the page's 3.51σ.
- **Refined:** the upper end is open to at least 4.5 M☉ at Δχ² < 4 (the page's 2σ upper limit is 3.72 M☉).
- **Refined:** the giant's mass matters. Gaia's RVS-based FLAME mass of 2.39 M☉ moves the best dark mass to 3.2 M☉.

### A luminous companion is not ruled out

- **Short periods favour a dark companion.** Letting the RV amplitude exceed the dark value (K/K_dark ≥ 1) changes nothing at P ≤ 8 yr, where K/K_dark stays at 1.00.
- **Long periods favour a luminous one, but implausibly.** At longer periods K/K_dark of 1.2–1.9 fits slightly better (Δχ² down to −3.1 and −3.6). Those solutions need companions of 3.8–28 M☉, far too luminous to hide beside a single-lined 54 L☉ giant; at 30 yr they would supply 40–44% of the light.
- **A faint inner pair remains possible, as the page says.** An inner pair supplying the page's estimated 6.6% of the light barely shrinks the photocentre orbit (K/K_dark ≈ 1.12 at the best dark mass), which these data cannot tell apart from 1.00. A blue high-resolution spectrum is the right test.

### Not done

- I did not re-measure TESS or the SED, because MAST is not reachable from here.
- I did not search APOGEE or LAMOST for extra velocities.
- The parent's verifier runs and reproduces its own results.json exactly.
