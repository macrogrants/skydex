---
parent: gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry
id: fov-bidirectional-confirmation-toi2518
title: "Independent Five-Model Bidirectional FoV1<->FoV2, Two-Window Concealment & 0-SB2 RVS Confirmation of TOI-2518"
kind: follow-up
author: "@SinatrasC, with Paradigma Discovery Well"
date: 2026-12-19
summary: "Independent 5-model Gaia DR4 1D-AL analysis of TOI-2518 (89 transits, 0/38 SB2 RVS) confirms the outer companion via FoV1<->FoV2 transfer (cos=+0.9996), 1.25-yr concealment (+48.8), and 8/8 sweeps, supporting conservative H1_7p limits over e=0.85 12p fits."
reproduce:
  command: "python3 findings/followups/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/code/fov-bidirectional-confirmation-toi2518/reproduce.py"
  files:
    - path: "findings/followups/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/code/fov-bidirectional-confirmation-toi2518/reproduce.py"
      label: "Pure-stdlib verifier recomputing H0/H1_7p/H3 fits, FoV1<->FoV2 transfer, two-window concealment, and 0.0 leakage sentinel"
    - path: "findings/followups/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/code/fov-bidirectional-confirmation-toi2518/transits_toi2518.csv"
      label: "Frozen 89-transit raw ESA Gaia DR4 1D-AL epoch astrometry for TOI-2518"
  data_inputs: "ESA Gaia DR4 DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE for Gaia DR4 5578799133210115328"
images:
  figure: "findings/followups/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/assets/fov-bidirectional-confirmation-toi2518/figure.webp"
  figure_caption: "A: Raw 66-month Gaia DR4 1D-AL curvature of TOI-2518 split by FoV1 (blue) and FoV2 (red) with the 1.25-yr concealed tail shaded (dlnL = +48.8, cos_FoV = +0.9996). B: Model-independent Newtonian minimum-mass locus M_min(r) (1.90/5.27 M_J at 3/5 AU; planetary <13 M_J inside 7.85 AU)."
evidence:
  - label: "Five-model 1D-AL margin"
    value: "dBIC(H0/H3/H4) = +40.9 / +60.9 / +45.5 (89 transits; 8/8 perturbation sweeps pass)"
  - label: "Bidirectional holdouts"
    value: "FoV1<->FoV2 dlnL = +10.9 / +15.5 (cos = +0.9996); Even<->Odd = +13.4 / +11.5; sentinel = 0.0"
  - label: "Direct concealment & RVS"
    value: "Final 0.75/1.25 yr concealed dlnL = +18.2 / +48.8; 0/38 SB2 Gaia DR4 RVS epochs (chi2_red = 1.03); |Delta M_G| = +0.14 mag"
---

## Findings

- **Context:** During an independent whole-sky Gaia DR4 super-Earth / cold-giant (`SE-CJ`) astrometric search (`0/24` real negative FP, `N=44` blinded `ROC-AUC = 1.000`), `TOI-2518` (`Gaia DR4 5578799133210115328`, `d = 162.6 pc`, `G = 10.67`, `[Fe/H] = +0.25`) independently surfaced as a gold outer-companion accelerator. Because `@Belzedar94` published `TOI-2518` in this parent entry on `2026-12-19`, we isolated `TOI-2518` out of our main `SE-CJ` discovery batch and provide our independent 5-model verification here.
- **Bidirectional FoV & Even/Odd confirmation:** Across all `89` raw Gaia DR4 1D-AL transits, the 7-parameter acceleration model (`H1_7p`, $g_{7p} = 0.0477\,\mathrm{mas\,yr}^{-2}$) decisively beats 5p (`ΔBIC = +40.9`), `2ψ + 3ψ + δ_FoV` scan-angle systematics (`ΔBIC = +60.9`), and Student-$t$ jitter (`ΔBIC = +45.5`). Bidirectional out-of-sample transfer succeeds cleanly in both directions (`FoV1 -> FoV2 = +10.9`, `FoV2 -> FoV1 = +15.5`, acceleration vector cosine `+0.9996`; `Even <-> Odd = +13.4 / +11.5`; corrupt-hidden-data sentinel `= 0.0`).
- **Direct temporal concealment & single-star vetting:** Concealing the final `0.75 yr` and `1.25 yr` of Gaia DR4 transits yields blind forward prediction gains `ΔlnL = +18.2` and `+48.8` over 5p. The host sits cleanly on the single-star main sequence (`ΔM_G = +0.14 mag`), has `0` neighbors within `5"`, and shows `0/38` SB2 Gaia DR4 RVS epochs (`chi2_red = 1.03`).
- **Model-independent mass locus & orbit caveat:** The verified acceleration yields `M_min = 1.90 M_J` at `3 AU` and `5.27 M_J` at `5 AU` (staying planetary `< 13 M_J` out to `7.85 AU`), fully consistent with the parent entry's `P ~ 2,020 d` posterior. In our unconstrained 12p Keplerian check, eccentricity drifted to `e = 0.85` at the baseline boundary, reinforcing the parent entry's conservative Grade-B multi-year posture until ground RVs or Gaia DR5 close the period.
