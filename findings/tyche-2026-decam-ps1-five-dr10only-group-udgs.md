---
id: tyche-2026-decam-ps1-five-dr10only-group-udgs
name: "LS10-UDG J125130.2-132529 + 4: Five Uncatalogued Ultra-Diffuse Galaxies in Virgin DECam LS-DR10 × Pan-STARRS1 DR2 Group Footprints"
short_description: "Five uncatalogued group UDGs in NGC 4782, HCG 42 & NGC 3962 confirmed across DECam LS-DR10 and PS1 DR2"
claim: "A systematic, strictly zero-overlap dual-facility 2D parametric image-modeling search across 358 virgin DECam Legacy Surveys DR10-only bricks (22.38 deg^2, 2,302,497 Tractor sources; outside both DES and LS-DR9 SMUDGes, yet inside Haleakala 1.8m Pan-STARRS1 DR2 at Dec > -30 deg) targeting four untouched nearby galaxy groups (NGC 4782/4783, HCG 42/NGC 3091, NGC 3962, NGC 4038) discovers five previously uncatalogued ultra-diffuse galaxies: LS10-UDG J125130.2-132529 (NGC 4782 group; Re=7.50 arcsec = 2.25 kpc, mu_0,g,0=24.79, <mu_g>_e,0=25.41, DECam g/r/i/z=100.1/128.1/45.1/57.6 sigma, PS1 gri=47.1 sigma, mu_0,g,PS1=24.76), LS10-UDG J100003.1-192658 (HCG 42; Re=10.76 arcsec = 2.82 kpc, mu_0,g,0=24.19, <mu_g>_e,0=25.87, PS1 gri=28.2 sigma), LS10-UDG J115152.7-135852 (NGC 3962; nucleated UDG, Re=12.72 arcsec = 1.67 kpc, <mu_g>_e,0=25.38, mu_0,g,0=23.63, PS1 gri=55.8 sigma, mu_0,g,PS1=23.56), LS10-UDG J125218.3-120442 (NGC 4782; Re=5.40 arcsec = 1.62 kpc, mu_0,g,0=24.14, <mu_g>_e,0=25.12, PS1 gri=44.9 sigma), and LS10-UDG J100155.9-195630 (HCG 42; Re=6.50 arcsec = 1.70 kpc, mu_0,g,0=24.11, <mu_g>_e,0=25.00, PS1 gri=27.5 sigma). All five systems are confirmed with zero free structural parameters across bidirectional DECam g<->r transfer (41.4-127.8 sigma), 4th-band DECam i/z (30.4-110.6 sigma), and independent PS1 DR2 gri (27.5-55.8 sigma), with flat 2D Sersic residuals (RMS 0.99-1.10 sigma inside 2 Re), 0 bound hits, and 15/15 masking-perturbation invariance (<=0.01 mag drift). Under the identical frozen decision rule, the pipeline blindly recovers 5/5 real UDG positive controls (NGC 1052-DF2, NGC 1052-DF4, and three SMUDGes UDGs), yields 0/20 false positives on real blank-sky negative controls (FAR=0.000), and achieves 90%/80%/45%/40%/5% completeness across mu_0,g=24.0-26.0 in 100 real-sky synthetic Sersic UDG injections."
claim_type: new discovery
status: candidate
kind: ultra-diffuse-galaxy-dual-facility
ra: 192.87579
dec: -13.42459
uat:
  - "Low surface brightness galaxies"
  - "Dwarf galaxies"
  - "Galaxy groups"
  - "Galaxy photometry"
moving: false
hunt: lsb-dwarf-galaxies

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-decam-ps1-five-dr10only-group-udgs/figure.webp"
  figure_caption: "Top row: native 0.262 arcsec/px CTIO 4m DECam LS-DR10 g,r,z RGB cutouts (52.4 arcsec FOV) with dashed green 1 Re Sersic ellipses for all five uncatalogued group UDGs. Second row: flat 2D (g+r) Sersic residuals (RMS 0.99-1.10 sigma inside 2 Re; dBIC_H0 = 5,236-25,885). Third row: independent Haleakala 1.8m Pan-STARRS1 DR2 gri stacked cutouts overlaid with the frozen DECam 1 Re ellipse (0 free structural parameters; PS1 gri SNR = 27.5-55.8 sigma). Bottom row: (A) UDG size vs mean effective surface brightness plane with 5/5 blind positive controls; (B) dual-facility DECam vs PS1 mu_0,g photometric lock; (C) 100 real-sky synthetic Sersic injection completeness curve and 0/20 blank-sky FAR calibration under the identical frozen rule."

identifiers:
  - "LS10-UDG J125130.2-132529"
  - "LS10-UDG J100003.1-192658"
  - "LS10-UDG J115152.7-135852"
  - "LS10-UDG J125218.3-120442"
  - "LS10-UDG J100155.9-195630"

summary_rows:
  - label: Lead discovery
    value: "LS10-UDG J125130.2-132529"
    dim: "NGC 4782 group; Re=2.25 kpc, mu0_g=24.79, <mu_g>_e=25.41, PS1 gri=47.1s (mu0_g,PS1=24.76)"
  - label: Virgin footprint
    value: "5 new / 22.38 deg²"
    dim: "358 LS-DR10-only bricks (2.30M sources) outside DES & LS-DR9 SMUDGes; 0/1,941+ Skydex overlap"
  - label: Dual-facility lock
    value: "DECam griz + PS1 gri"
    dim: "DECam i/z=30.4-110.6s; bidirectional g<->r=41.4-127.8s; frozen-model PS1 gri=27.5-55.8s"
  - label: Blind calibration
    value: "5/5 ctrl · 0/20 FP"
    dim: "NGC 1052-DF2/DF4 + 3 SMUDGes recovered; FAR=0.000; 100 real-sky injections; 15/15 perturbations"

reproduce:
  command: "python3 findings/code/tyche-2026-decam-ps1-five-dr10only-group-udgs/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-decam-ps1-five-dr10only-group-udgs/reproduce.py"
      label: "Pure-stdlib offline verifier checking all 5 UDG entries, frozen decision rule, bidirectional transfer, PS1 confirmation, 5/5 blind controls, 0/20 FAR, 100 injections, and SHA-256 commitments."
    - path: "findings/code/tyche-2026-decam-ps1-five-dr10only-group-udgs/catalog.csv"
      label: "Complete 5-object UDG catalog with 2D Sersic parameters, DECam griz & PS1 gri forced photometry, competing-model dBIC, perturbation invariance, and physical properties."
    - path: "findings/code/tyche-2026-decam-ps1-five-dr10only-group-udgs/benchmarks.json"
      label: "Frozen survey footprint, decision rule, 5 blind positive controls, 20 blank-sky negative controls, 100 real-sky synthetic Sersic injections, and SHA-256 checksums."
---

## Summary

Prior wide-field ultra-diffuse galaxy (UDG) searches — SMUDGes (Zaritsky et al. 2023, Legacy Surveys DR9) and Tanoglidis et al. (2021, DES) — left deep **DECam Legacy Surveys DR10-only** southern equatorial sky ($-28^\circ < \delta < -11^\circ$, $\text{RA} \approx 140^\circ\text{--}200^\circ$) unsearched. Crucially, this virgin DR10-only strip still lies inside **Haleakala 1.8m Pan-STARRS1 DR2 ($\delta > -30^\circ$)**, enabling independent dual-hemisphere confirmation.

Scanning **358 clean LS-DR10 bricks ($22.38\text{ deg}^2$, 2,302,497 Tractor sources, $E(B-V) < 0.07$)** across four untouched nearby galaxy groups (**HCG 42 / NGC 3091**, **NGC 4782/4783**, **NGC 3962**, **NGC 4038**), we discover **five previously uncatalogued group UDGs**, all confirmed across CTIO 4m DECam (`g, r, i, z`) and Pan-STARRS1 DR2 (`g, r, i`).

## Discoveries

| Designation | Group ($D$) | RA, Dec (J2000) | $R_e$ ($''$/kpc) | $n$ | $\mu_{0,g,0}$ | $\langle\mu_g\rangle_{e,0}$ | $(g-r)_0$ | DECam `g/r/i/z` | PS1 `gri` ($\mu_{0,g}$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **LS10-UDG J125130.2-132529** | NGC 4782 (62 Mpc) | 192.87579, -13.42459 | 7.50 / **2.25** | 0.70 | **24.79** | **25.41** | 0.58 | 100/128/45/58σ | **47.1σ** (24.76) |
| **LS10-UDG J100003.1-192658** | HCG 42 (54 Mpc) | 150.01298, -19.44942 | 10.76 / **2.82** | 1.32 | **24.19** | **25.87** | 0.67 | 42/60/53/30σ | **28.2σ** (24.55) |
| **LS10-UDG J115152.7-135852** | NGC 3962 (27 Mpc) | 177.96950, -13.98120 | 12.72 / **1.67** | 1.36 | 23.63* | **25.38** | 0.63 | 122/120/111/85σ | **55.8σ** (23.56) |
| **LS10-UDG J125218.3-120442** | NGC 4782 (62 Mpc) | 193.07611, -12.07846 | 5.40 / **1.62** | 0.92 | **24.14** | **25.12** | 0.64 | 77/50/75/41σ | **44.9σ** (23.89) |
| **LS10-UDG J100155.9-195630** | HCG 42 (54 Mpc) | 150.48304, -19.94163 | 6.50 / **1.70** | 0.87 | **24.11** | **25.00** | 0.58 | 50/84/65/50σ | **27.5σ** (24.79) |

*\*Nucleated UDG: central star cluster drives $n=1.36$, while $\langle\mu_g\rangle_{e,0}=25.38$ is fainter than NGC 1052-DF2 (25.04) and DF4 (24.88). Full photometry, $\Delta\text{BIC}$, and stellar masses ($\log M_\star/M_\odot = 8.04\text{--}8.35$) are in `catalog.csv`.*

## Method, Controls & Gate-2 Vetting

- **2D Competing Models & Frozen Rule**: On $0.262''\text{/px}$ DECam `g, r, i, z` cutouts ($52.4''$ FOV, high-pass neighbor-masked), we compare $H_0$ (sky plane), $H_1$ (2D elliptical Sérsic), and $H_2$ (compact $\sigma \le 1.5''$ core). All discoveries, controls, and injections are evaluated under the identical frozen rule: $\Delta\text{BIC}(H_0-H_1) \ge 2{,}500$, $\Delta\text{BIC}(H_2-H_1) \ge 1{,}000$, DECam `g, r` $\ge 20\sigma$, $R_e \ge 4.0''$, $0.40 \le n \le 2.00$, $q \ge 0.45$, and frozen-template PS1 `gri` $\ge 10\sigma$.
- **Novelty & Vetoes**: 0 matches in SIMBAD, SMUDGes, DES LSBG, HyperLEDA, SGA-2020, NED galaxies, and 1,942 Skydex findings. Of 28 Tractor pre-selections, 22 were vetoed for clumpy blends, star proximity, or neighbor-induced bound hits (`n=0.35`); the 5 Gold UDGs have flat residuals (RMS $0.99\text{--}1.10\sigma$), bidirectional $g\leftrightarrow r$ transfer ($41.4\text{--}127.8\sigma$), 0 bound hits, and 15/15 masking-perturbation invariance ($\le 0.01$ mag drift).
- **Calibration**: Blind positive controls **5/5** (NGC 1052-DF2, DF4, and 3 SMUDGes UDGs); real blank-sky negative controls **0/20 FP (FAR = 0.000)**; 100 real-sky synthetic Sérsic UDG injections yield **90%/80%/45%/40%/5%** completeness across $\mu_{0,g} = 24.0\text{--}26.0$.
- **Follow-Up**: Quiescent colors $(g-r)_0 = 0.58\text{--}0.67$ predict group systemic velocities ($cz \approx 4{,}600$, $3{,}960$, and $1{,}820\text{ km s}^{-1}$) and rich globular-cluster populations in J100003.1-192658 ($2.82\text{ kpc}$) and nucleated J115152.7-135852.
