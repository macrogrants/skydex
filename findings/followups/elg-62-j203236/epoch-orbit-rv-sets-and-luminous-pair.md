---
parent: elg-62-j203236
id: epoch-orbit-rv-sets-and-luminous-pair
title: "No mass-gap black hole: refits give a 1.9 or 2.6 M☉ dark mass, and a companion with ~15–19% of the light fits better"
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-16
summary: "Gaia DR4 epoch astrometry, DR4 or albireo RVs and five pre-Gaia catalogues give P ≈ 9 yr and a dark mass of 2.6 or 1.9 M☉, not 3.08. A companion with 15–19% of the light fits better (Δχ² 3.8–4.4). Dark M2 ≤ 1.4 is not excluded with albireo RVs."
evidence:
  - label: Data checked
    value: "Gaia DR4 EPOCH_ASTROMETRY (117 rows, 108 transits used by AGIS), EPOCH_PARAMETERS_RVS_SINGLE (47 valid RVs), EPOCH_SPECTRUM_RVS (albireo), nss_acceleration_astro, DR3 Acceleration7; Tycho-2, UCAC4, URAT1, 2MASS and AllWISE rows from the Gaia archive"
  - label: Astrometry
    value: "Refit reproduces AGIS within 0.18σ and DR4's JerkColour solution (significance 106). The cubic leaves 0.070 mas per transit. DR4 does publish this acceleration solution"
  - label: Velocities
    value: "Same 47 spectra, two extractions: DR4 slope −5.17 ± 0.39, albireo −4.60 ± 0.39 km/s/yr. DR4 errors need ~2.4 km/s extra jitter"
  - label: Period
    value: "Gaia alone: P ≳ 8 yr with no upper limit (Δχ² ≤ 2.6 out to 60 yr). With pre-Gaia positions: best 9.0 yr; 7.5–11.6 yr at Δχ² ≤ 4"
  - label: Dark companion mass (M1 = 1.60)
    value: "DR4 RVs: 2.6 M☉ (1.4 at Δχ² +9.6; 3.0 at +0.6). albireo RVs: 1.8–2.0 M☉ (1.4 at +2.3; 3.0 at +6.5)"
  - label: Luminous companion
    value: "K/K_dark = 1.47 (DR4) or 1.40 (albireo) beats a dark companion by Δχ² 4.4 / 3.8: companion light 19% / 15%, M2 2.4 / 1.75 M☉"
images:
  figure: findings/followups/elg-62-j203236/assets/epoch-orbit-rv-sets-and-luminous-pair/audit.webp
  figure_caption: "(a) Δχ² vs period for a dark companion: dotted, Gaia data only; solid, with pre-Gaia positions. (b) Δχ² vs dark-companion mass, period free. (c) Dark (solid) vs a fit that lets K exceed the dark value (dashed). (d) The 47 RVS velocities from both extractions with the best dark orbits. Red: Gaia DR4 RVs; blue: albireo."
  crosshair: false
plot:
  mode: scatter
  x_label: "Dark companion mass (Msun), period free"
  y_label: "Delta chi2 vs best dark fit (M1 = 1.60 Msun, with pre-Gaia positions)"
  y_ref: 4
  series:
    - label: "Gaia DR4 epoch RVs"
      color: "#c0392b"
      style: line+points
      points:
        - [1.0, 23.5]
        - [1.2, 15.3]
        - [1.4, 9.8]
        - [1.6, 6.0]
        - [1.8, 3.4]
        - [2.0, 1.8]
        - [2.3, 0.4]
        - [2.6, 0.0]
        - [3.0, 0.8]
        - [3.5, 2.9]
        - [4.0, 5.8]
    - label: "albireo RVs (same spectra)"
      color: "#2c7fb8"
      style: line+points
      points:
        - [1.0, 10.6]
        - [1.2, 5.4]
        - [1.4, 2.3]
        - [1.6, 0.7]
        - [1.8, 0.0]
        - [2.0, 0.1]
        - [2.3, 1.3]
        - [2.6, 3.2]
        - [3.0, 6.5]
        - [3.5, 11.1]
        - [4.0, 14.5]
reproduce:
  command: python3 -I findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/audit.py
  files:
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/audit.py
      label: Offline audit (numpy, scipy; about 2 minutes) printing every quoted number; --figure draws the diagnostic plot
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/orbitfit.py
      label: Joint Keplerian fits of per-transit astrometry, RVs and catalogue positions
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/rebuild.py
      label: Rebuilds the tables from the Gaia archive (TAP, DataLink) and albireo
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/transits.csv
      label: Per-transit along-scan astrometry from DR4 EPOCH_ASTROMETRY
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/rv_epochs.csv
      label: Gaia DR4 epoch RVs and albireo velocities
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/anchors_raw.csv
      label: Tycho-2, UCAC4, URAT1, 2MASS and AllWISE rows used
    - path: findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/catalog.csv
      label: Gaia DR4 and DR3 archive values used, as published
  data_inputs: "ESA Gaia DR4 TAP and DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_SPECTRUM_RVS), Gaia DR3 TAP, and the Gaia archive's copies of Tycho-2, UCAC4, URAT1, 2MASS and AllWISE. Tools: albireo commit 02dd285 (BOSZ 2024 node 6500 K, log g 4.0, [M/H] 0); the transit parser matches nssvet commit eca3a4a."
---

## Findings

**The long-period orbit is real, but the data do not pick out a 3.1 M☉ dark object.** The answer depends on how the velocities are measured. A companion that supplies some of the light, such as the page's own 1.0 + 1.0 M☉ pair, fits better than a dark one.

### The astrometry is sound

- **Clean extraction.** The 117 DR4 epoch-astrometry rows collapse to 108 transits, the number AGIS used. A single-star refit reproduces the published DR4 position, parallax and proper motion within 0.18σ.
- **Gaia's own acceleration fit reproduces.** A cubic (acceleration + jerk) reproduces DR4's `nss_acceleration_astro` JerkColour solution: acceleration (−0.311, −0.407) mas/yr² against (−0.319, −0.411); jerk (+0.552, +0.285) against (+0.563, +0.280) mas/yr³.
- **The curvature is smooth.** The unexplained scatter per transit drops from 0.436 mas (single star) to 0.221 (acceleration) to 0.070 mas (jerk).
- **Correction:** the page says DR4 has only a velocity-trend solution for this star. DR4 also publishes this astrometric acceleration solution (significance 106, RUWE 1.02).
- **DR3 agrees.** Refitting only the transits up to 2017.40, with J2016.0 as reference, gives acceleration (−1.05 ± 0.08, −0.72 ± 0.08) mas/yr². DR3's own Acceleration7 solution is (−1.01 ± 0.06, −0.63 ± 0.06).
- **No crowding signal.** Scan-angle harmonics (2ψ–5ψ) are all ≤ 0.04 mas.

### Two extractions of the same velocities disagree on the slope

- **Gaia's own velocities.** All 47 DR4 epoch RVs are valid; the page keeps 42 after dropping DR4's five outlier flags. They fall at −5.17 ± 0.39 km/s/yr. With their quoted errors they give χ² = 113 for 45 dof, so about 2.4 km/s of extra scatter is needed.
- **albireo on the same spectra.** It measures −4.60 ± 0.39 km/s/yr with χ² = 55 for 45 dof. The per-transit difference from DR4 has 2.77 km/s rms.
- **Why it matters.** The line-of-sight acceleration sets how much of the 3D motion is hidden. This 0.57 km/s/yr difference in slope is the main reason the two mass estimates below differ.

### The period needs the pre-Gaia positions, and the mass needs the RVs

- **Gaia alone gives no upper limit.** Gaia astrometry plus RVs only require P ≳ 8 yr. Beyond about 9 yr the χ² is flat (Δχ² ≤ 2.6 out to 60 yr), while the implied dark mass climbs past 10 M☉. The page's DR4-only solution (13.7 yr, 4.81 M☉) is one point on this flat ridge.
- **Pre-Gaia positions used here.** I added Tycho-2's mean position at its mean epoch with its century-baseline proper motion (−4.2 ± 1.7, −10.4 ± 1.6 mas/yr), UCAC4 at its mean epochs, URAT1 (2013.57), 2MASS and AllWISE.
- **They pin the period near 9 yr.** The best fit is 9.0 yr with either RV set; Δχ² ≤ 4 spans 7.5–9.3 yr (DR4 RVs) and 8.3–11.6 yr (albireo). Dropping UCAC4 or Tycho-2 stretches the upper end to 10–16 yr.
- **I did not use Pan-STARRS.** The page's anchor dated 2007.69 cannot be Pan-STARRS1: its 3π survey ran from 2010 to 2014. The star is also near PS1's saturation limit.

The dark-companion mass, with the period free and M1 = 1.60 M☉:

| RVs | Best M2 | M2 = 1.4 M☉ | M2 = 3.0 M☉ | Masses on the grid with Δχ² < 4 |
|---|---|---|---|---|
| Gaia DR4 | 2.6 M☉ | Δχ² +9.6 | +0.6 | 1.8–3.5 M☉ |
| albireo | 1.8–2.0 M☉ | Δχ² +2.3 | +6.5 | 1.4–2.6 M☉ |

Dropping single anchors or doubling their error floors keeps the best mass within 2.44–2.81 M☉ (DR4 RVs) and 1.88–1.98 M☉ (albireo). The page's 3.08 M☉ and its 3.86σ white-dwarf exclusion rely on the smaller RV errors and its own anchor set.

### A companion that gives off light fits better than a dark one

- **How the test works.** A luminous companion shrinks the photocentre orbit, so the observed K exceeds the value a dark companion predicts.
- **The fit prefers it.** Letting K/K_dark take any value ≥ 1 improves the fit by Δχ² = 4.4 (DR4 RVs, K/K_dark = 1.47) and 3.8 (albireo, 1.40) at P ≈ 9.3 yr.
- **What it implies.** A companion of 2.4 or 1.75 M☉ that supplies 19% or 15% of the G-band light.
- **This is the page's own 1.0 + 1.0 M☉ G-dwarf pair.** The page gives that pair 18.8% of the light and puts it at Δχ² = +2.0. At the best dark masses, 18.8% of the light implies K/K_dark = 1.44 (DR4) or 1.54 (albireo), close to the fitted values, so here that pair is favoured over a dark companion.
- **Why the page's exclusion of heavier pairs is model-dependent.** It ties the pair's light to a coeval mass–luminosity relation. With the dilution left free, the page's own verifier prints Δχ² of +2.1 for a 1.10 + 1.10 M☉ pair and +5.8 for 1.15 + 1.15.

### What this changes

- **The status claim.** "Squarely in the lower mass gap" is not supported. If the companion is dark it is 1.8–2.6 M☉, and the data mildly prefer a companion that adds light.
- **The test the page proposes is the right one.** A high-resolution optical spectrum looking for a second line system at the 15–20% level remains the decisive check, followed by RVs through 2027 and Gaia DR5.

### Not done

- I did not re-measure TESS or the SED, because MAST is not reachable from here.
- I did not search LAMOST or APOGEE for extra velocities.
- The parent's verifier runs and reproduces its own results.json exactly.
