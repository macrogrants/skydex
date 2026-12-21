---
id: tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways
name: "HD 147977 (M7) + 2: Three Dual-RV Gaia DR4 × CRVAD-2 6D B-Type Open-Cluster Runaways"
short_description: "Three dual-RV Gaia DR4 B-type cluster runaways: HD 147977 (M7), HD 9590 (Alpha Persei) & HD 196330 (HSC 1553)"
claim: "An all-sky 6D traceback survey pairing 2,663 clean CRVAD-2 optical-RV O/B stars with official 66-month ESA Gaia DR4 astrometry across 359 young/mid-young Hunt & Reffert (2024) open clusters (age <= 200 Myr, d <= 2 kpc), calibrated against 7/7 blindly recovered known OB runaways (mu Col, HD 30112, AE Aur, zeta Pup, 53 Ari, xi Per, 68 Cyg) and symmetric forward-time (+t) nulls (7 vs 0 at d_min <= 10 pc, v_ej >= 50 km/s in <= 100 Myr clusters, p = 0.0078; contrasting with a 1:1 222 vs 213 field F-star chance-flyby floor across 24,573 Gaia DR4 F-stars), identifies three zero-overlap, dual-RV-locked B-type cluster runaways absent from Gaia DR4 NSS, SB9, WDS, and 1,943 prior Skydex findings: flagship HD 147977 (HIP 80675, Gaia DR4 5831863519780579584, B9 III) traced for the first time to Messier 7 / NGC 6475 (d_now = 134.6 pc = 11.3 r_t, d_min = 6.60/6.62/6.61 pc across McMillan17/MWPotential2014/Irrgang13, t_flight = 2.90 Myr vs 170.6 Myr age, v_ej = 45.3 km/s, P_hit = 100.0%, P_core = 96.0%, 5D->RV_pred = +1.50 km/s vs CRVAD-2 +1.5 +/- 4.3 and 53-transit Gaia DR4 RVS +0.55 +/- 0.62 km/s); uncatalogued runaway HD 9590 (HIP 7401, Gaia DR4 409644982742510976, B9) traced to Alpha Persei / Melotte 20 (d_now = 62.5 pc = 3.7 r_t, d_min = 9.09/9.09/9.08 pc, t_flight = 1.56 Myr vs 55.6 Myr age, v_ej = 38.6 km/s, P_hit = 100.0%, P_core = 99.9%, CRVAD-2 +6.0 +/- 3.0 vs 59-transit Gaia DR4 RVS +5.60 +/- 0.34 km/s); and uncatalogued runaway HD 196330 (HIP 101537, Gaia DR4 2179857122922397184, B9) traced to HSC 1553 (d_now = 329.3 pc = 9.7 r_t, d_min = 17.10/17.07/16.55 pc [10.57 pc CRVAD-2] inside r_t = 33.9 pc, t_flight = 8.38 Myr vs 38.5 Myr age, v_ej = 38.4 km/s, P_hit = 100.0%, P_core = 97.4%, CRVAD-2 +6.0 +/- 1.5 vs 50-transit Gaia DR4 RVS +4.69 +/- 0.15 km/s). Dual-RV Gate-2 vetting additionally exposes and vetoes four deceptive hot-star RVS/binary impostors (HD 192968, HD 124995, HD 125745, HIP 97949)."
claim_type: new discovery
status: candidate
kind: runaway-star
ra: 247.06296
dec: -58.59997
uat:
  - "Runaway stars"
  - "Open star clusters"
  - "B stars"
  - "High-velocity stars"
  - "Galaxy kinematics"
moving: false
hunt: galactic-centre-cluster-hvs

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways/figure.webp"
  figure_caption: "Four-panel Gaia DR4 × CRVAD-2 6D verification of HD 147977 (M7), HD 9590 (Alpha Persei), and HD 196330 (HSC 1553). (A) Multi-potential 3D separation d(t)/r_t vs lookback time in McMillan17 (solid) and MWPotential2014 (dashed), showing sharp convergence well inside each parent cluster's tidal radius. (B) Flagship HD 147977 held-out 5D->RV prediction curve (RV_pred = +1.50 km/s) matching both CRVAD-2 optical RV (+1.5 +/- 4.3 km/s) and 53-transit Gaia DR4 RVS (+0.55 +/- 0.62 km/s). (C) Parent cluster CMD lock against 961 NGC 6475 and 616 Melotte 20 Hunt & Reffert (2024) members. (D) Symmetric backward (-t) vs forward (+t) encounter excess (7:0 in <=100 Myr OB clusters at d<=10 pc, v>=50 km/s vs 222:213 1:1 floor in 24,573 field F-stars)."

identifiers:
  - "HD 147977"
  - "HIP 80675"
  - "Gaia DR4 5831863519780579584"
  - "HD 9590"
  - "HIP 7401"
  - "Gaia DR4 409644982742510976"
  - "HD 196330"
  - "HIP 101537"
  - "Gaia DR4 2179857122922397184"

summary_rows:
  - label: Flagship discovery
    value: "HD 147977 → NGC 6475 (M7)"
    dim: "B9 III; d_min=6.60/6.62/6.61 pc, t=2.90 Myr, v_ej=45.3 km/s, P_core=96.0%, 5D→RV=+1.50 vs +0.55/+1.5"
  - label: Additional discoveries
    value: "HD 9590 (α Per) & HD 196330 (HSC 1553)"
    dim: "Both B9, RUWE<0.99, 50-59 RVS transits, |ΔRV|≤1.31 km/s, P_hit=100.0%, P_core=97.4-99.9%"
  - label: Blind calibration
    value: "7/7 OB controls · 7:0 -t/+t"
    dim: "Recovers μ Col, HD 30112, AE Aur, ζ Pup, 53 Ari, ξ Per, 68 Cyg; 0/1,943 Skydex overlap"
  - label: Gate-2 vetoes
    value: "4 impostors caught · 1:1 F-star floor"
    dim: "Dual-RV vetoes HD 192968 (54 km/s Be RVS bias), HD 124995, HD 125745 (SB), HIP 97949 (WDS)"

reproduce:
  command: "python3 findings/code/tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways/reproduce.py"
      label: "Pure-stdlib offline verifier that independently re-integrates 3D RK4 orbits in McMillan17 and MWPotential2014 from frozen Gaia DR4 6D observables and checks all gates, controls, and SHA-256 checksums."
    - path: "findings/code/tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways/catalog.csv"
      label: "Complete 6D astrometry, dual-facility RVs, 5D->RV predictions, 3-potential traceback metrics, and 2,000-draw MC probabilities for all 3 B-type runaways."
    - path: "findings/code/tyche-2026-gaia-dr4-crvad2-three-b-cluster-runaways/benchmarks.json"
      label: "Frozen survey totals, decision rule, 7 blind positive controls, symmetric -t/+t tables, 24,573-star F-star diagnostic, 4 caught Gate-2 impostors, and SHA-256 receipt."
---

## Summary

All-sky 6D cluster-runaway searches in Gaia DR4 face two severe failure modes: (1) **old field-star chance flybys**—which we verify directly by tracing 24,573 clean solar-metallicity Gaia DR4 F-stars (`Teff = 6200–7500 K`) against 175 young open clusters, finding a 1:1 backward-vs-forward floor (`-t = 222` vs `+t = 213`) across every separation cut; and (2) **hot-star RVS Paschen/Be biases** in early-type stars.

Pairing **2,663 clean CRVAD-2 optical-RV O/B stars** (`III/254/crvad2`) with **official 66-month ESA Gaia DR4 5D astrometry** (`gaiadr4.gaia_source`, `tentative_parallax_bias`-corrected) across **359 Hunt & Reffert (2024) open clusters** (`age <= 200 Myr`, `d <= 2 kpc`, `CST >= 5`, `N >= 30`, `e_RV <= 3 km/s`) breaks both barriers: in `<= 100 Myr` clusters, backward encounters dominate symmetric forward-time nulls **`7 vs 0` (`p = 0.0078`)** at `d_min <= 10 pc, v_ej >= 50 km/s` and **`10 vs 1` (`p = 0.0059`)** at `d_min <= 12 pc`, while blindly recovering **7/7 classic OB cluster runaways** (`mu Col`, `HD 30112`, `AE Aur`, `zeta Pup`, `53 Ari`, `xi Per`, `68 Cyg`). Requiring independent **dual-facility RV lock** (`|RV_CRVAD2 - RV_DR4| <= 2.0 km/s`), multi-transit RVS stability, three-potential convergence, and zero NSS/SB9/WDS/Skydex overlap yields **three Gold B-type cluster runaways**.

## Discoveries

| Designation (HIP / Gaia DR4) | SpT (`G`) | Parent Cluster (Age, $r_t$) | $d_{\rm now}$ (pc) | $d_{\min}$ McM17 / MW14 / Irr13 (pc) | $t_{\rm flight}$ (Myr) | $v_{\rm ej}$ (km/s) | RV: 5D-pred / CRVAD-2 / DR4 RVS ($N_{\rm tr}$) | $P_{\rm hit}$ / $P_{\rm core}$ |
|---|---|---|---:|---:|---:|---:|---|---:|
| **HD 147977** (`HIP 80675`, `5831863519780579584`) | B9 III (5.66) | **NGC 6475 / M7** (170.6 Myr, 11.9 pc) | 134.6 ($11.3\,r_t$) | **6.60 / 6.62 / 6.61** | **2.90** | **45.3** | +1.50 / +1.5±4.3 / **+0.55±0.62** (53) | **100.0% / 96.0%** |
| **HD 9590** (`HIP 7401`, `409644982742510976`) | B9 (7.02) | **Melotte 20 / α Per** (55.6 Myr, 16.8 pc) | 62.5 ($3.7\,r_t$) | **9.09 / 9.09 / 9.08** | **1.56** | **38.6** | +12.00 / +6.0±3.0 / **+5.60±0.34** (59) | **100.0% / 99.9%** |
| **HD 196330** (`HIP 101537`, `2179857122922397184`) | B9 (7.26) | **HSC 1553** (38.5 Myr, 33.9 pc) | 329.3 ($9.7\,r_t$) | **17.10 / 17.07 / 16.55*** | **8.38** | **38.4** | +7.75 / +6.0±1.5 / **+4.69±0.15** (50) | **100.0% / 97.4%** |

*\*Under CRVAD-2 optical RV (`+6.0 km/s`), HD 196330 converges to `d_min = 10.57 pc` (`0.31 r_t`) at `t = 8.18 Myr` (`v_ej = 39.3 km/s`). All 2,000-draw Monte Carlo integrations include the Gaia DR4 `0.025 mas` systematic parallax error floor.*

## Method, Controls & Gate-2 Vetting

- **Multi-Potential 6D Integration & Frozen Rule**: Bias-corrected Gaia DR4 astrometry (`plx_corr = plx - tentative_parallax_bias`, `plx/err = 200.8–687.7σ`, `RUWE = 0.946–1.081`) is integrated with `dt = -0.02 Myr` RK4 in three axisymmetric Milky Way potentials (`McMillan17`, `MWPotential2014`, `Irrgang13`). Every survivor satisfies the frozen rule: `d_now >= max(25 pc, 3 r_t)`, `d_min <= r_t`, `v_ej >= 35 km/s`, `t_flight <= cluster_age`, `|RV_CRVAD2 - RV_DR4| <= 2.0 km/s`, `RUWE < 1.20`, `rv_nb_transits >= 30`, `P_hit >= 90%` across all three potentials, `P_core >= 90%`, and zero binary flags (`gaiadr4.nss_two_body_orbit`, `gaiadr4.nss_acceleration_astro`, `SB9`, `WDS`).
- **Held-Out 5D→RV & CMD Age Lock**: Using 5D astrometry alone, `HD 147977` predicts `RV_pred = +1.50 km/s` to intercept Messier 7—matching CRVAD-2 (`+1.5 ± 4.3 km/s`) and 53-transit Gaia DR4 RVS (`+0.55 ± 0.62 km/s`) within `0.95 km/s`. Its evolved `B9 III` luminosity (`M_G = -1.60`, `BP-RP = +0.075`) matches Messier 7's `170.6 Myr` turnoff giant branch; `HD 9590` (`M_G = +0.53`, `BP-RP = +0.120`) sits on `Melotte 20`'s upper main sequence.
- **Impostors Caught & Novelty**: Dual-RV Gate-2 vetting rejected four deceptive candidates—`HD 192968` (`B1 Vne`, `53.9 km/s` hot-star Be RVS bias: `-78.9` vs `-25.0 km/s`), `HD 124995` (`+80.1` vs `+0.40 km/s`), `HD 125745` (`rv_renormalised_gof = 15.47` spectroscopic binary), and `HIP 97949` (`WDS 2.1"` double & `20.6 km/s` RV mismatch). All three Gold stars have **0/1,943 Skydex overlaps**; `HD 9590` and `HD 196330` are completely uncatalogued as runaways, while `HD 147977` (flagged as an unassociated field runaway in Tetzlaff et al. 2011) is traced back to Messier 7 (`NGC 6475`) for the first time.
