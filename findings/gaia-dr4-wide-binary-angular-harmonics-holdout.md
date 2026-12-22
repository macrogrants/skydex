---
id: gaia-dr4-wide-binary-angular-harmonics-holdout
name: "Gaia DR4 Wide-Binary Angular Harmonics (cos 2 psi, cos 4 psi), Frozen 7.2 kAU Hold-Out & QUMOND Template Replication"
short_description: "Gaia DR4 wide binaries (23,288 pairs): frozen 7.2 kAU hold-out (p=0.00145), cos(4 psi) p=1.35e-10 & QUMOND check"
subtitle: "23,288 DR4 Pairs · Frozen Hold-Out p=0.00145 (A·E1 [POP]) · Fourth Harmonic p=1.35e-10 (A·E1 [POP]) · QUMOND Null (B·E1)"
claim: "Across 23,288 Gaia DR4 main-sequence wide binaries matched from El-Badry, Rix & Heintz (2021) (14,880 discovery pairs <200 pc and 8,408 hold-out pairs 200-333 pc; 46,576 stars audited in gaiadr4.nss_multiplicity), explicitly crediting prior detections of the declining radial eccentricity excess (Hwang+22, Hamilton & Modak 23, Zimmerman 2026-12-03, Devine 2026-12-06, Kupferberg 2026-12-08) and prior DR4 gravity studies, we lock three narrowed contributions verified across GPT-6.3 Astra (max) R1-R2: (1) a frozen-protocol 7.2 kAU hold-out on the 200-333 pc shell passing all 3 prespecified criteria (<cos 2 psi> = +0.0513 +/- 0.0093 inside 1.6-7.2 kAU vs -0.0040 +/- 0.0155 outside 7.2-50 kAU, Delta C2 = +0.0553 +/- 0.0181, one-sided permutation p = 0.001450; survives nss_multiplicity pruning at p = 0.00836 and joint velocity-constrained hidden-triple mixtures whose minimum outer C2 is +0.0483 at alpha=1.6 vs -0.0040 observed; weakens for dG > 1 at p = 0.2058; A · E1 · [POP]; specific 7.2 kAU scale B · E1 · [POP] because discovery and hold-out differ by 2.9 sigma in 4-7.2 kAU); (2) detection of a strong fourth angular harmonic at 1.6-4 kAU (<cos 4 psi> = +0.05518 +/- 0.00794, 8.3 SE above matched power-law -0.0109; 18-bin histogram deviance 80.5/16 dof, nominal p = 1.35e-10; A · E1 · [POP]), rejecting a single power law p(e) ~ e^alpha; and (3) an independent QUMOND local-boost template replication restoring Banik & Zhao (2022, Eq. 38) exponent 3.7 and line-of-sight depth (G_eff/G = 0.992 [0.969, 1.018], A = -0.04 [-0.10, +0.02], 0/200 QUMOND mocks as low as data, one-sided 95% Clopper-Pearson upper bound <= 0.01487; B · E1 · [NULL]). Bare Python 3.12 (zero pandas) Cold 1T == Cold 4T 40/40 byte-exact, 46/46 shipped tamper rejected, 0/776,818,500 unconverged Kepler solves in adopted solver, and 5/5 native figures verified; residual R2 verifier/selection disclosures archived verbatim."
claim_type: characterization
status: candidate
known_host: false
kind: wide-binary-population-and-gravity-test
uat:
  - "Wide binary stars"
  - "Orbital eccentricity"
  - "Galactic dynamics"
  - "Astrometry"
  - "Modified Newtonian dynamics"
moving: false
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-22"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/gaia-dr4-wide-binary-angular-harmonics-holdout"
coords:
  ra_deg: 0.0
  dec_deg: 0.0
identifiers:
  - "El-Badry-2021-Gaia-DR4-23288-WideBinaries"
  - "Gaia-DR4-Holdout-200-333pc-7p2kAU"
  - "QUMOND-BanikZhao2022-Eq38-Replication"
images:
  figure: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig1_angular_harmonics.webp
  crosshair: false
  scale_label: "Gaia DR4 wide-binary angular harmonics <cos 2 psi>, fourth harmonic <cos 4 psi> rejecting a single power law (p=1.35e-10), and continuously recalibrated eccentricity slopes alpha across discovery and frozen hold-out shells"
  cutout_label: "Angular Harmonics & Recalibrated Alpha, Frozen Hold-Out & Multiplicity/Hidden-Triple Controls, QUMOND Template Replication, Speed Distributions, and 17 Gravity Selection Variants"
  cutouts:
    - src: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig1_angular_harmonics.webp
      label: "Mean <cos 2 psi> decline across 1.6-50 kAU, fourth harmonic <cos 4 psi> = +0.0552 +/- 0.0079 rejecting p(e) ~ e^alpha at 1.6-4 kAU, and continuously calibrated eccentricity slopes alpha (1.69, 1.60, 0.90)"
    - src: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig2_splits_and_controls.webp
      label: "Frozen 7.2 kAU hold-out split (p=0.00145), gaiadr4.nss_multiplicity pruning (p=0.00836), twin/contrast splits (dG>1 p=0.2058), and joint velocity-constrained hidden-triple rival controls (min +0.0483 vs -0.0040 obs)"
    - src: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig3_gravity_template.webp
      label: "Banik & Zhao (2022, Eq. 38) exponent-3.7 QUMOND template replication with line-of-sight depth (G_eff/G = 0.992, A = -0.04, 0/200 QUMOND mocks, CP95 <= 0.01487)"
    - src: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig4_speed_distributions.webp
      label: "Complete-tail normalized sky-plane speed distributions vtilde comparing Gaia DR4 data against Newtonian and QUMOND templates and hidden-triple mixtures"
    - src: findings/assets/gaia-dr4-wide-binary-angular-harmonics-holdout/fig5_gravity_variants.webp
      label: "All 17 gravity selection variants across both power-law and free-form eccentricity families with explicit prespecification markers"
summary_rows:
  - label: frozen hold-out
    value: "A · E1 · [POP] (p = 0.00145)"
    dim: "Delta cos(2 psi) = +0.0553 +/- 0.0181 (200-333 pc, 8,006 pairs); nss_multiplicity p=0.00836; triple rival min +0.0483"
  - label: fourth harmonic
    value: "A · E1 · [POP] (p = 1.35e-10)"
    dim: "<cos 4 psi> = +0.0552 +/- 0.0079 at 1.6-4 kAU (8.3 SE above power-law -0.0109; 18-bin deviance 80.5/16 dof)"
  - label: qumond replication
    value: "B · E1 · [NULL] (G_eff/G=0.992)"
    dim: "Banik & Zhao Eq. 38 exp=3.7 + depth: A=-0.04 (-0.10..+0.02), 0/200 mocks (CP95 <= 0.01487); replication, no priority"
  - label: transition scale
    value: "B · E1 · [POP] (5.1 kAU comb.)"
    dim: "Discovery (+0.0815) & hold-out (+0.0072) differ by 2.9 sigma in 4-7.2 kAU; physical cause & age test remain open (E1)"
---

## Summary

We analyze `23,288` Gaia DR4 main-sequence wide binaries (`14,880` discovery pairs at `< 200 pc` and `8,408` frozen-protocol hold-out pairs at `200-333 pc`, with `46,576` individual stars cross-checked against ESA's `gaiadr4.nss_multiplicity`), explicitly crediting prior detections of the declining wide-binary radial eccentricity excess (`Hwang, Ting & Zakamska 2022`, `Hamilton & Modak 2023`, `Zimmerman 2026-12-03`, `Devine 2026-12-06`, and `Kupferberg 2026-12-08`) and prior Gaia DR4 wide-binary gravity studies (`SkyDex #1723/#2702/#2781`, Devine, Kupferberg, Eckert).

- **Permanent Zenodo Archive (`v1.0.0`, 40 sealed files + Astra R1-R2 audits):** [10.5281/zenodo.25511120](https://doi.org/10.5281/zenodo.25511120)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/gaia-dr4-wide-binary-angular-harmonics-holdout/releases/tag/v1.0.0](https://github.com/Belzedar94/gaia-dr4-wide-binary-angular-harmonics-holdout/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R2 Verified)

| Component | Audited Measurement | Calibrated Scale v1.0 Grade |
|---|---|---|
| **Angular Population Decline (Frozen Hold-Out)** | `1.6-7.2 kAU`: `<cos 2 psi> = +0.0513 +/- 0.0093` vs `7.2-50 kAU`: `-0.0040 +/- 0.0155` (`Delta C2 = +0.0553 +/- 0.0181`, `p = 0.001450`, `28/20,000` shuffles); survives `nss_multiplicity` (`p = 0.00836`) and hidden-triple mixtures (`min +0.0483` at `alpha=1.6`); weakens for `dG > 1` (`p = 0.2058`) | **`A · E1 · [POP]`** |
| **Fourth Angular Harmonic (Power-Law Failure)** | At `1.6-4 kAU`, `<cos 4 psi> = +0.05518 +/- 0.00794` (`8.3 SE` above matched power-law `-0.0109`; 18-bin histogram deviance `80.5 / 16 dof`, nominal `p = 1.35e-10`) | **`A · E1 · [POP]`** |
| **Specific `7.2 kAU` Transition Scale** | Discovery (`+0.0815`) and hold-out (`+0.0072`) differ by `2.9 sigma` in `4-7.2 kAU`; combined step `5.1 kAU` (`3.6-9.4 kAU` 95% CI) | **`B · E1 · [POP]`** |
| **Restricted QUMOND Template Replication** | Banik & Zhao (2022, Eq. 38) exponent `3.7` + line-of-sight depth: `G_eff/G = 0.992 (0.969-1.018)`, `A = -0.04 (-0.10 to +0.02)`, `0/200` QUMOND mocks (`CP95 <= 0.01487`; replication, no priority) | **`B · E1 · [NULL]`** |
| **Exploratory Physical Explanations** | Galactic tides/encounters (`S+ · E1 · [PHYS]`, age test open); general Newtonian gravity below `3 a0` (`S · E1 · [NULL]`, local-boost template only) | **`E1`** (`Box 16 = EXTERNAL_PENDING`) |

## Independent Verification & Transparent Round-2 Disclosures

Two independent `GPT-6.3 Astra (max)` referee rounds (`R1-R2`, archived verbatim in GitHub/Zenodo) verified `40/40` byte-exact bare Python 3.12 (zero pandas) cold `1T`/`4T` replays (`0 B` stderr), `46/46` shipped tamper suite rejections, continuous thermal calibration (`+0.000119`), `0 / 776,818,500` unconverged Kepler solves in the adopted solver, Banik & Zhao exponent `3.7` + fixed free-form variants + exact `CP95 = 0.014867`, priority credits, and `5/5` native figures.

All residual R2 notes from `ASTRA_AUDIT_R2.md` are recorded transparently (preserving all `40/40` sealed hashes untouched): (1) while `46/46` shipped tamper cases fail, Astra R2's expanded resealed probe accepted `8` contradictory cases on standalone `verify_bundle.py`; (2) parent El-Badry+21 EDR3 selection, correlated astrometry, and matched field controls are not fully forward-simulated (`E1`); (3) propagating `-W error::DeprecationWarning` into child processes exposes one NumPy scalar deprecation in `scripts/04_figures.py` (fixing it preserves all 5 PNG hashes); and (4) the non-adopted historical Round-1 Kepler branch retains `24,475` unconverged wide-orbit solves excluded from adopted outputs.
