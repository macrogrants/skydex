---
parent: gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits
id: fov-bidirectional-confirmation-toi3362-toi5027
title: "Independent Five-Model Bidirectional FoV1<->FoV2, 1.5-yr Concealment & Refocus-Step Confirmation of TOI-3362 and TOI-5027"
kind: follow-up
author: "@SinatrasC, with Paradigma Discovery Well"
date: 2026-12-19
summary: "Independent 5-model Gaia DR4 1D-AL modeling confirms TOI-3362 (dBIC=+62.2/+80.3, cos_FoV=+0.966, conceal=+116.0) and TOI-5027 (dBIC=+82.6/+83.2, cos_FoV=+0.999, conceal=+158.0), both surviving refocus-step tests inside our 7.0x eccentric WJ excess."
reproduce:
  command: "python3 findings/followups/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/code/fov-bidirectional-confirmation-toi3362-toi5027/reproduce.py"
  files:
    - path: "findings/followups/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/code/fov-bidirectional-confirmation-toi3362-toi5027/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing H0/H2_7p/H3 fits, FoV1<->FoV2 transfer, and 1.5-yr forward concealment"
    - path: "findings/followups/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/code/fov-bidirectional-confirmation-toi3362-toi5027/transits_toi3362_toi5027.csv"
      label: "Frozen 227-transit raw ESA Gaia DR4 1D-AL epoch astrometry for TOI-3362 (93) and TOI-5027 (134)"
  data_inputs: "ESA Gaia DR4 DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE for Gaia DR4 5351820556994135296 and 5820908638718592256"
images:
  figure: "findings/followups/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/assets/fov-bidirectional-confirmation-toi3362-toi5027/figure.webp"
  figure_caption: "Raw 66-month ESA Gaia DR4 1D-AL curvature split by FoV1 (blue) and FoV2 (red) with the concealed final 1.5-yr forward window shaded for TOI-3362 (Panel A; dlnL = +116.0) and TOI-5027 (Panel B; dlnL = +158.0)."
evidence:
  - label: "TOI-3362 (5351820556994135296)"
    value: "dBIC(H0/H3/H4) = +62.2/+80.3/+67.0; FoV1<->2 = +14.5/+16.1 (cos=+0.966); 1.5-yr conceal = +116.0; refocus step d2lnL = +34.5; 0/33 SB2 RVS"
  - label: "TOI-5027 (5820908638718592256)"
    value: "dBIC(H0/H3/H4) = +82.6/+83.2/+87.5; FoV1<->2 = +2.4/+27.3 (cos=+0.999); 1.5-yr conceal = +158.0; refocus step d2lnL = +52.0; 0/64 SB2 RVS"
  - label: "Population context"
    value: "Both hosts sit in the eccentric warm-Jupiter regime (e_b = 0.815 & 0.385), which exhibits a 7.0x (p=0.029) matched outer-companion excess over circular WJs"
---

## Findings

- **Context:** During an independent 1,087-host Gaia DR4 eccentric warm-Jupiter search (`0/14` real negative FP, `N=40` blinded `ROC-AUC = 0.9975`), `TOI-3362` and `TOI-5027` surfaced as high-significance outer-companion accelerators. Because `@Belzedar94` published both targets in this parent entry on `2026-12-19`, we isolated them out of our main discovery batch and submit our independent 5-model verification here.
- **TOI-3362 (`Gaia DR4 5351820556994135296`, `e_b = 0.815`, `93` transits):** `H2_7p` beats 5p (`ΔBIC = +62.2`), `2ψ + 3ψ + δ_FoV` scan-angle harmonics (`+80.3`), and Student-$t$ jitter (`+67.0`), survives simultaneous `H2 + H3` (`d2lnL = +73.4`), a `2018-12-03` refocus step (`+34.5`), `1.5×` error inflation (`+28.5`), and leave-one-transit-out jackknife (`min ΔBIC = +57.1`). Bidirectional `FoV1 <-> FoV2` (`+14.5 / +16.1`, `cos = +0.966`), `Even <-> Odd` (`+11.5 / +25.5`), and final `1.5-yr` forward concealment (`+116.0`) all confirm the physical acceleration (`M_min = 3.4 / 9.5 M_J` at `3 / 5 AU`, `0/33` SB2 RVS epochs), consistent with the parent entry's open multi-year orbital families.
- **TOI-5027 (`Gaia DR4 5820908638718592256`, `e_b = 0.385`, `134` transits):** `H2_7p` beats 5p (`ΔBIC = +82.6`), scan-angle harmonics (`+83.2`), and Student-$t$ jitter (`+87.5`), survives simultaneous `H2 + H3` (`+78.6`), refocus step (`+52.0`), `1.5×` error inflation (`+85.8`), bidirectional `FoV1 <-> FoV2` (`+2.4 / +27.3`, `cos = +0.999`), `Even <-> Odd` (`+23.7 / +22.4`), and final `1.5-yr` concealment (`+158.0`), giving `M_min = 4.1 / 11.4 M_J` at `3 / 5 AU` (`0/64` SB2 RVS epochs), consistent with the parent entry's `9.8–11.0 M_J` dual-node solutions.
