---
parent: vultur-tidal-dark-companion-candidates
id: raw-rvs-chromatic-confirmation-tic12248288-tic60374011
title: "Independent Raw Gaia DR4 RVS, BP/RP Gravity-Darkening & Bidirectional Gaia-TESS Confirmation of TIC 12248288 and TIC 60374011"
kind: follow-up
author: "@SinatrasC, with Paradigma Discovery Well"
date: 2026-12-19
summary: "Independent raw Gaia DR4 RVS orbits (22 & 41 epochs, 0 SB2), Gaia BP/RP chromatic ratios (A2_BP/A2_RP = 1.18 & 1.12), and bidirectional Gaia<->TESS SAP transfer confirm TIC 12248288 and TIC 60374011 as gravity-darkened detached K-giant compact-companion leads."
reproduce:
  command: "python3 findings/followups/vultur-tidal-dark-companion-candidates/code/raw-rvs-chromatic-confirmation-tic12248288-tic60374011/reproduce.py"
  files:
    - path: "findings/followups/vultur-tidal-dark-companion-candidates/code/raw-rvs-chromatic-confirmation-tic12248288-tic60374011/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing raw Gaia DR4 RVS orbits, BP/RP ratios, and phase locks"
    - path: "findings/followups/vultur-tidal-dark-companion-candidates/code/raw-rvs-chromatic-confirmation-tic12248288-tic60374011/summary.csv"
      label: "Measured orbital, chromatic, transfer, and May 2027 ephemeris parameters for both systems"
    - path: "findings/followups/vultur-tidal-dark-companion-candidates/code/raw-rvs-chromatic-confirmation-tic12248288-tic60374011/bundle.json"
      label: "Frozen raw Gaia DR4 epoch RVs, Gaia G/BP/RP photometry, and TESS SAP phase bins"
  data_inputs: "ESA Gaia DR4 RvsEpochParametersSingle, EpochPhotometry (G/BP/RP), all_source_rvs, ap_xp; MAST TESS SAP_FLUX"
images:
  figure: "findings/followups/vultur-tidal-dark-companion-candidates/assets/raw-rvs-chromatic-confirmation-tic12248288-tic60374011/figure.webp"
  figure_caption: "Phase-folded multi-sector TESS SAP (blue) and raw Gaia DR4 G (orange) light curves locked with zero free phase to raw Gaia DR4 RvsEpochParametersSingle radial velocities (red) for TIC 12248288 (Panel A) and TIC 60374011 (Panel B)."
evidence:
  - label: "TIC 12248288 (2061375330473497984)"
    value: "22 raw RVS (0 SB2), K1 = 64.8 +/- 2.2 km/s, M2 >= 1.56 M_sun, R/RL1 = 0.88, vbroad = 36.4 vs v_sync = 41.9 km/s, A2_BP/A2_RP = 1.18, dBIC = +41.8"
  - label: "TIC 60374011 (5512392891500765184)"
    value: "41 raw RVS (0 SB2), K1 = 62.7 +/- 1.3 km/s, M2 >= 1.26 M_sun, R/RL1 = 0.89, A2_BP/A2_RP = 1.12, dBIC = +17.3"
  - label: "Bidirectional Gaia<->TESS transfer"
    value: "R²(G->T / T->G) = +0.793/+0.898 (TIC 12248288) and +0.924/+0.561 (TIC 60374011); TESS phase lock 0.6° & 0.9°"
---

## Findings

- **Context:** During an independent whole-sky Gaia DR4 `NssTwoBodyOrbit` + TESS `SAP_FLUX` competing-model search (`0/15` real-impostor FPR, `N=44` blinded `ROC-AUC = 1.000`), two of our surviving bright K-giant candidates matched entries already reported in `vultur-tidal-dark-companion-candidates` (`@bO-05`). We isolated both systems out of our main discovery batch and provide our raw Gaia DR4 RVS, `BP/RP` chromatic gravity-darkening, and bidirectional transfer measurements here as independent confirmation.
- **TIC 12248288 (`Gaia DR4 2061375330473497984`, `Dec +39.2°`, `G = 13.30`, 7 TESS sectors):** `22` raw `RvsEpochParametersSingle` epochs (`0` SB2) yield `P = 14.08242 d`, `K_1 = 64.8 +/- 2.2 km/s`, `f(M) = 0.415 M_sun`, `M_2 >= 1.56 M_sun`, and `R_1/R_L1 = 0.88` (tidally consistent with Gaia DR4 `vbroad = 36.4 km/s` vs `v_sync = 41.9 km/s`). Chromatic Gaia epoch photometry gives `A_2(BP)/A_2(RP) = 1.18` (gravity-darkened blue enhancement, disfavoring hot luminous B/A/F dilution), TESS/Gaia phase locks are `0.6° / 2.5°`, bidirectional out-of-sample transfer yields `R²(G->T / T->G) = +0.793 / +0.898`, and four-model `ΔBIC = +41.8` (`7/7` perturbations pass).
- **TIC 60374011 (`Gaia DR4 5512392891500765184`, `Dec -42.3°`, `G = 13.51`, 6 TESS sectors):** `41` raw `RvsEpochParametersSingle` epochs (`0` SB2) yield `P = 15.11172 d`, `K_1 = 62.7 +/- 1.3 km/s`, `f(M) = 0.385 M_sun`, `M_2 >= 1.26 M_sun`, and `R_1/R_L1 = 0.89`. Chromatic `A_2(BP)/A_2(RP) = 1.12`, TESS/Gaia phase locks are `0.9° / 4.0°`, bidirectional `R²(G->T / T->G) = +0.924 / +0.561`, and four-model `ΔBIC = +17.3` (`7/7` perturbations pass).
- **Remaining caveat & ephemerides:** Consistent with the parent finding, high-resolution optical/blue spectroscopy is still needed to rule out stripped low-mass primaries (V723 Mon class) or faint inner main-sequence binaries. May 2027 quadrature RV predictions: `TIC 12248288` (`MJD 61541.61 / 61548.65`, `-68.7 / +62.8 km/s`), `TIC 60374011` (`MJD 61541.42 / 61548.98`, `-13.5 / +111.8 km/s`).
