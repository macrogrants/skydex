---
parent: gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings
id: erass1-xray-and-3pot-confirmation-ngc2451b
title: "Independent 3-Potential Confirmation, SRG/eROSITA eRASS1 X-Ray Detection & RV-Offset Audit of the Two NGC 2451B Escapers"
kind: follow-up
author: "@SinatrasC, with Paradigma Discovery Well"
date: 2026-12-19
summary: "Independent 5-model GALAH DR4 x Gaia DR4 3-potential traceback confirms both NGC 2451B escapers, adds an eRASS1 X-ray detection on 2939250187440158592 (log L_X=29.99), flags its -1.38 km/s RV offset, and notes Kos (2024) prior art for 5921347784656610816."
reproduce:
  command: "python3 findings/followups/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/code/erass1-xray-and-3pot-confirmation-ngc2451b/reproduce.py"
  files:
    - path: "findings/followups/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/code/erass1-xray-and-3pot-confirmation-ngc2451b/reproduce.py"
      label: "Pure-stdlib offline StaticMW orbit verifier for both NGC 2451B escapers"
    - path: "findings/followups/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/code/erass1-xray-and-3pot-confirmation-ngc2451b/ngc2451b_confirmations.csv"
      label: "Measured 6D, 3-potential, 11-element, 5D-RV, P_rot, and eRASS1 parameters for both NGC 2451B stars"
    - path: "findings/followups/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/code/erass1-xray-and-3pot-confirmation-ngc2451b/ngc2451b_centroid.json"
      label: "Gaia DR4 NGC 2451B core 6D centroid used for orbit integration"
  data_inputs: "GALAH DR4, ESA Gaia DR4 (gaia_source, vari_rotation_modulation), SRG/eROSITA eRASS1 Main v1.2, Kos (2024, J/A+A/691/A28)"
images:
  figure: "findings/followups/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/assets/erass1-xray-and-3pot-confirmation-ngc2451b/figure.webp"
  figure_caption: "A: 3-potential traceback (StaticMW & MW+LMC solid, RotatingBar dashed) of both NGC 2451B escapers converging to 2.4 & 9.5 pc at -32.2 & -29.7 Myr versus +t divergence. B: 11-element GALAH DR4 multi-nucleosynthetic match against NGC 2451B core members (±1σ) and thin-disk IQR."
evidence:
  - label: "2939250187440158592 (UCAC4 350-015458)"
    value: "d_min = 2.4/16.5/2.3 pc (St/Bar/LMC) @ -32.2 Myr; 5D-RV err = 0.00 km/s; NEW eRASS1 1eRASS J063714.4-201133 (2.62 arcsec, log L_X = 29.99)"
  - label: "5538633900432278016"
    value: "d_min = 9.5/13.9/9.5 pc (St/Bar/LMC) @ -29.7 Myr; 5D-RV err = +0.50 km/s; dlnL vs resonant/chance = +10.5/+18.9; P_rot = 4.01 d"
  - label: "RV & prior-art caveats"
    value: "2939250187440158592 has DR4 (+20.93) vs GALAH (+22.32) RV offset (-1.38 km/s); UPK 612 star 5921347784656610816 is listed in Kos (2024, J/A+A/691/A28)"
---

## Findings

- **Context:** During an independent 271,787-star GALAH DR4 × ESA Gaia DR4 5-model traceback sweep (`Forward 24 vs 3`, `Reverse 41 vs 4`, `0/25` synthetic FPR, `0/54` real FP), both NGC 2451B escapers (`Gaia DR4 2939250187440158592` and `5538633900432278016`) independently passed all gates. Because `@wilsoncwfung` published both on `2026-12-19`, we isolated them out of our main discovery batch and report our complementary multi-messenger and 3-potential verification here.
- **New SRG/eROSITA `eRASS1` coronal X-ray confirmation (`2939250187440158592` / `UCAC4 350-015458`):** Directly matched to `1eRASS J063714.4-201133` (`2.62"` separation, `log L_X = 29.99 erg/s`), providing a fifth independent 30-Myr youth clock alongside lithium (`A(Li) = 2.61`), Gaia DR4 `P_rot = 3.11 d`, `v sin i = 12.0 km/s`, and 11-element GALAH DR4 matching (`[Ba/Fe] = +0.206`). Three-potential traceback converges to `2.4 / 16.5 / 2.3 pc` (`StaticMW / RotatingBar / MW+LMC`) at `-32.2 Myr` (`5D`-only astrometric RV concealment predicts `+22.24 km/s`, `0.00 km/s` residual vs GALAH).
- **RV-offset caveat on `2939250187440158592`:** Gaia DR4 RVS (`+20.93 km/s`, `70` transits) and GALAH DR4 (`+22.32 km/s`) differ by `-1.38 km/s` (`RUWE = 1.123`). Using DR4-only RV inflates `d_min` to `45.2 pc`, whereas GALAH-only RV and 5D astrometric prediction agree at `+22.24–22.32 km/s` (`d_min = 2.4–4.1 pc`). A single high-resolution RV epoch will test whether this is a zero-point offset or low-amplitude SB1.
- **3-potential confirmation of `5538633900432278016`:** Converges to `9.5 / 13.9 / 9.5 pc` (`StaticMW / RotatingBar / MW+LMC`) at `-29.7 Myr` (`Δv = 2.5 km/s`), beats resonant-stream (`ΔlnL = +10.5`), chance (`+18.9`), bound-core (`+46.2`), and artifact (`+23.5`) rivals, matches 5D-predicted RV within `+0.50 km/s`, and has `[Ba/Fe] = +0.324 dex` and Gaia DR4 `P_rot = 4.01 d` (below `eRASS1` flux limit at `434 pc`).
- **Prior-art note on parent target `Gaia DR4 5921347784656610816` (`UPK 612`):** Our 16-catalog VizieR sweep flags `5921347784656610816` as a previously catalogued `UPK 612` tidal-tail member in Kos (2024, `J/A+A/691/A28`), which we used strictly as a blind positive control (`d_min = 8.85 pc` at `-38.4 Myr`).
