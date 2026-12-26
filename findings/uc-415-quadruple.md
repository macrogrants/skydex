---
id: uc-415-quadruple
name: WDS 00392+3925 (UC 415) quadruple candidate
short_description: Candidate quadruple A+((Ba+Bc)+Bb) at 100.8 pc adding a 187.4-day inner orbit to the known Nagarajan+2024 triple.
subtitle: Candidate quadruple · A+((Ba+Bc)+Bb) · P(Bc) = 187.4 d · P(Bb) = 2,258 d · 100.8 pc
claim: WDS 00392+3925 (UC 415; Gaia DR4 368673468634740608 and 368673468634741376) is a candidate hierarchical quadruple A+((Ba+Bc)+Bb) at 100.8 pc. The wide pair and outer binary Bb were already published as a triple by Nagarajan et al. (2024). Independent Gaia DR4 epoch refits calibrated on co-scanned star A recover the 187.40-day inner orbit of Bc (Delta BIC 769 over outer-only), while showing that Bc's class (late-M dwarf or helium white dwarf) depends on its eccentricity. Unconfirmed candidate; near-IR RV monitoring is needed.
claim_type: archival candidate
status: candidate
kind: hierarchical-quadruple-candidate
moving: false
discoverer: Rohan Bhatt (@risingmoonscholar)
discovered_date: '2026-12-25'
viewer: data-plot
coords:
  ra_deg: 9.794258908106364
  dec_deg: 39.420966890506804
  epoch_mjd: 57936.375
identifiers:
- WDS 00392+3925
- UC 415
- 2MASS J00391072+3925162
- 2MASS J00391110+3925303
- Gaia DR4 368673468634741376
- Gaia DR4 368673468634740608
images:
  cutout: findings/assets/uc-415-quadruple/cutout.webp
  cutout_label: Pan-STARRS DR1 colour cutout (60 arcsec, north up, east left) showing B (lower right) and wide companion A 14.8 arcsec northeast.
  fov_arcsec: 60.0
  scale_label: 15 arcsec (about 1,512 au at 100.8 pc)
summary_rows:
- label: Inner orbit (Ba+Bc)
  value: P = 187.40 d · a0 = 1.36 +/- 0.48 mas · Delta chi^2 = 798
  dim: Delta BIC = 769 over outer-only using A's 0.092 mas floor · control A shows Delta chi^2 = 4.4
- label: Outer orbit (Bb)
  value: P = 2,258 +/- 149 d · a0 = 5.26 mas · M2 = 0.098 Msun (0.394 Msun host)
  dim: Predicts Gaia DR3 Acceleration7 (chi^2 = 12 vs 717 without orbit)
- label: Wide pair (A-B)
  value: 14.78 arcsec (1,489 au projected) · dv/v_esc = 0.39
  dim: Delta plx = 0.08 sigma · chance alignment < 1.7e-5 · DR4 faint-RVS RVs differ by 3.5 sigma
- label: Distance
  value: 100.8 pc (DR4-corrected parallaxes 9.920 and 9.924 mas)
  dim: Inner-in-outer Mardling-Aarseth stability ratio 1.05 (marginal, 23% draws unstable)
viewer_data:
  export_pill: Gaia DR4 B two-orbit solution · P2 = 187.4 d · P1 = 2,258 d
  plot:
    mode: scatter
    x_label: Photocentre Delta alpha* (mas, east left)
    y_label: Photocentre Delta delta (mas, north up)
    equal_aspect: true
    invert_x: true
    x_ref: 0
    y_ref: 0
    legend_pos: bottom-left
    series:
    - label: Outer orbit Bb (2,258 d, a0 = 5.26 mas)
      style: line
      color: '#13699d'
      points:
      - [-1.33138, -2.98938]
      - [-1.53728, -3.06806]
      - [-1.72689, -3.11307]
      - [-1.89875, -3.12406]
      - [-2.05158, -3.10097]
      - [-2.18419, -3.04395]
      - [-2.29559, -2.95345]
      - [-2.38492, -2.83016]
      - [-2.4515, -2.67501]
      - [-2.49483, -2.48918]
      - [-2.51458, -2.27409]
      - [-2.5106, -2.03137]
      - [-2.48291, -1.76288]
      - [-2.43173, -1.47065]
      - [-2.35745, -1.15691]
      - [-2.26063, -0.82405]
      - [-2.14202, -0.4746]
      - [-2.0025, -0.11122]
      - [-1.84315, 0.26333]
      - [-1.66518, 0.64619]
      - [-1.46993, 1.03445]
      - [-1.25891, 1.42515]
      - [-1.03371, 1.81533]
      - [-0.79605, 2.20201]
      - [-0.54773, 2.58224]
      - [-0.29065, 2.95315]
      - [-0.02676, 3.3119]
      - [0.24193, 3.65575]
      - [0.51337, 3.98211]
      - [0.7855, 4.28847]
      - [1.05624, 4.57252]
      - [1.32355, 4.83209]
      - [1.58537, 5.06519]
      - [1.83973, 5.27007]
      - [2.08467, 5.44516]
      - [2.31835, 5.58912]
      - [2.53898, 5.70086]
      - [2.74489, 5.77954]
      - [2.93449, 5.82455]
      - [3.10636, 5.83554]
      - [3.25919, 5.81245]
      - [3.3918, 5.75543]
      - [3.5032, 5.66493]
      - [3.59252, 5.54164]
      - [3.65911, 5.38649]
      - [3.70244, 5.20066]
      - [3.72219, 4.98557]
      - [3.7182, 4.74285]
      - [3.69052, 4.47436]
      - [3.63934, 4.18213]
      - [3.56506, 3.86839]
      - [3.46824, 3.53553]
      - [3.34962, 3.18608]
      - [3.21011, 2.8227]
      - [3.05076, 2.44815]
      - [2.87278, 2.06529]
      - [2.67754, 1.67703]
      - [2.46652, 1.28633]
      - [2.24132, 0.89615]
      - [2.00365, 0.50947]
      - [1.75534, 0.12923]
      - [1.49826, -0.24167]
      - [1.23437, -0.60042]
      - [0.96568, -0.94427]
      - [0.69424, -1.27063]
      - [0.42211, -1.577]
      - [0.15136, -1.86104]
      - [-0.11594, -2.12061]
      - [-0.37776, -2.35371]
      - [-0.63212, -2.55859]
      - [-0.87707, -2.73368]
      - [-1.11075, -2.87764]
      - [-1.33138, -2.98938]
    - label: Inner orbit Bc (187.4 d, a0 = 1.36 mas)
      style: line
      color: '#d97706'
      points:
      - [0.20018, -0.07717]
      - [0.1448, -0.16935]
      - [0.08722, -0.2598]
      - [0.02787, -0.34785]
      - [-0.03279, -0.43283]
      - [-0.09432, -0.51409]
      - [-0.15623, -0.59101]
      - [-0.21805, -0.66301]
      - [-0.27933, -0.72953]
      - [-0.33958, -0.79008]
      - [-0.39835, -0.84418]
      - [-0.4552, -0.89144]
      - [-0.50969, -0.93148]
      - [-0.5614, -0.96401]
      - [-0.60995, -0.98878]
      - [-0.65496, -1.00559]
      - [-0.69609, -1.01433]
      - [-0.73303, -1.01492]
      - [-0.7655, -1.00736]
      - [-0.79325, -0.99171]
      - [-0.81606, -0.96808]
      - [-0.83377, -0.93666]
      - [-0.84624, -0.89768]
      - [-0.85337, -0.85145]
      - [-0.85512, -0.79831]
      - [-0.85146, -0.73867]
      - [-0.84243, -0.67298]
      - [-0.82809, -0.60174]
      - [-0.80855, -0.5255]
      - [-0.78397, -0.44483]
      - [-0.75453, -0.36035]
      - [-0.72045, -0.2727]
      - [-0.68199, -0.18255]
      - [-0.63944, -0.09058]
      - [-0.59314, 0.0025]
      - [-0.54343, 0.09599]
      - [-0.49068, 0.18917]
      - [-0.43531, 0.28134]
      - [-0.37773, 0.3718]
      - [-0.31838, 0.45985]
      - [-0.25771, 0.54483]
      - [-0.19619, 0.62609]
      - [-0.13428, 0.70301]
      - [-0.07245, 0.77501]
      - [-0.01118, 0.84153]
      - [0.04907, 0.90207]
      - [0.10785, 0.95618]
      - [0.1647, 1.00344]
      - [0.21918, 1.04348]
      - [0.2709, 1.07601]
      - [0.31945, 1.10078]
      - [0.36446, 1.11759]
      - [0.40559, 1.12633]
      - [0.44253, 1.12692]
      - [0.475, 1.11936]
      - [0.50274, 1.1037]
      - [0.52556, 1.08008]
      - [0.54327, 1.04866]
      - [0.55573, 1.00968]
      - [0.56287, 0.96345]
      - [0.56461, 0.91031]
      - [0.56096, 0.85067]
      - [0.55192, 0.78498]
      - [0.53759, 0.71374]
      - [0.51805, 0.6375]
      - [0.49347, 0.55683]
      - [0.46402, 0.47235]
      - [0.42994, 0.3847]
      - [0.39148, 0.29455]
      - [0.34894, 0.20258]
      - [0.30263, 0.1095]
      - [0.25292, 0.01601]
      - [0.20018, -0.07717]
credit:
  found_by: Hartkopf et al. 2013 (WDS UC 415); El-Badry & Rix 2018, Tian et al. 2020, and SUPERWIDE (wide pair); Gaia DR3 NSS (2022) and Nagarajan, El-Badry et al. 2024 (triple A+(Ba+Bb)); ESA Gaia DR4 (nss_multiple_orbits entry introducing Bc)
  measured_by: Rohan Bhatt (@risingmoonscholar) for independent A-calibrated epoch refits of Bc, DR3 acceleration cross-check, e2-profile light-limit test, and quadruple assembly
known_check:
  checked_date: '2026-12-24'
  sources: SIMBAD (IDIA TAP mirror, 60 arcsec cones + DR3/DR2/WDS/2MASS IDs), VizieR (205 covering tables), Tokovinin MSC (2026-06-19), SB9, Kervella 2022, GAMS DR4, Zenodo, arXiv, Skydex
  result: The triple A+(Ba+Bb) is published by Nagarajan et al. (2024). SIMBAD has 0 entries for A, B, or UC 415. No paper or table names the 187.4-day fourth body Bc.
reproduce:
  command: python3 -I findings/code/uc-415-quadruple/verify_quadruple.py
  files:
  - findings/code/uc-415-quadruple/verify_quadruple.py
  - findings/code/uc-415-quadruple/results.json
---

## Summary

WDS 00392+3925 (UC 415), comprising Gaia DR4 `368673468634740608` (A, G = 15.59) and `368673468634741376` (B, G = 15.44) separated by 14.78 arcsec (1,489 au projected) at 100.8 pc, is a candidate hierarchical quadruple `A+((Ba+Bc)+Bb)`. The wide pair and B's outer unseen companion (Bb, seen as a Gaia DR3 Acceleration7) were already published as a triple by Nagarajan et al. (2024). Gaia DR4's `OrbitalAlternativeMultiple` solution adds a 187.40-day inner orbit (Bc) around Ba.

## Independent A-calibrated epoch refit

Star A sits 14.8 arcsec from B with nearly identical brightness and colour and is observed in the same Gaia scans. As a single star, A reaches reduced `chi^2 = 1` with a 0.092 mas jitter floor. Adopting A's noise floor for B's 67 ESA-binned transits (1,837 days):

| Model for B | chi^2/dof | Delta BIC vs two orbits |
| --- | ---: | ---: |
| Outer orbit only (2,258 d) | 15.35 | +769 |
| Outer + scan-angle harmonics 2 to 5 | 9.31 | +396 |
| **Outer + inner orbit (187.40 d)** | **0.95** | **0** |
| Outer + inner + harmonics | 1.08 | +31 |

The 187.40-day orbit takes B cleanly down to A's noise level (`Delta chi^2 = 798` in a blind 5 to 600 d scan against a 99th percentile of 594 and next peaks at 636, beating the exact half-year 182.62 d by `Delta chi^2 = 25`; with harmonics in the baseline 187 d beats 53.5 d by `Delta chi^2 = 8.8`, though every harmonic model is worse than the plain 187 d orbit by `Delta BIC >= 31`), while the same scan on A gives `Delta chi^2 = 4.4`. Fitting Bc shifts B's parallax from `9.792` to `9.8627 mas`, matching A's independent `9.8600 mas`. Both data halves recover consistent inner Thiele-Innes constants (`a0_2 = 1.24` and `1.44 mas`), and leave-one-out at ESA's orbital shape (`a0_2 = 1.36 +/- 0.48 mas`, significance 2.86, `e2 = 0.42 +/- 0.34`; free-`e2` profile spans `1.13 to 2.52 mas`) keeps `a0_2` within `1.346 to 1.375 mas`, and B's 71 G epochs show no variability-induced motion (`Delta chi^2 = 2.9`). Meanwhile the outer 2,258 d orbit predicts B's Gaia DR3 Acceleration7 to `chi^2 = 12` (against `717` without the orbit).

## Masses, stability, and caveats

With `M(Ba) = 0.325 Msun` alone, outer companion Bb has a dark mass of `0.087 Msun` (17% chance below `0.077 Msun`). Including inner companion Bc raises the host mass: a `0.394 Msun` host gives **0.098 Msun** (0.087 to 0.109, 2.5% below `0.077 Msun`), and across Bc's allowed M-dwarf or helium white-dwarf classes Bb spans **0.10 to 0.14 Msun**. For inner companion Bc, `a0_2` is degenerate with eccentricity `e2`: a luminous late-M dwarf (`0.09 to 0.14 Msun`, max `a0 = 1.05 mas`) fits at `e2 <= 0.05` (`Delta chi^2 >= 2.3`), whereas a helium white dwarf (`0.18 to 0.36 Msun`) fits at `e2 >= 0.65` (`Delta chi^2 >= 0.3`); intermediate `e2` (`0.10 to 0.60`) fits neither normal class cleanly.

Mardling-Aarseth stability for `(Ba+Bc)` inside Bb gives a marginal ratio of **1.05** (`0.98 to 1.14`, 23% of draws unstable). A and B agree in parallax to 0.08 sigma with `dv_tan = 0.38` vs `v_esc = 0.98 km/s` (chance alignment `< 1.7e-5`), though their low-S/N DR4 combined RVs differ by `29.7 +/- 8.5 km/s` (3.5 sigma; all epoch RVs are flagged invalid) and A is 0.50 mag over-luminous relative to B (possible unresolved pair, not counted). Near-IR RV monitoring of B (`K1 ~ 8 km/s` if dark) and UV photometry (for a helium white dwarf) are needed.
