---
id: robopol-fermi-lat-fig5a-duration-correlation-window-bias
name: "Weekly Sampling Bias Collapses the Claimed 4.51-Sigma RoboPol/Fermi-LAT Rotation-Duration Correlation to 0.78 Sigma"
short_description: "Window-preserving calendar shifts collapse Glykopoulou+2026 RoboPol/Fermi-LAT 4.51-sigma correlation to 0.78 sigma"
subtitle: "Fermi-LAT LCR + RoboPol · Glykopoulou+2026 A&A 710, A260 Fig. 5a Refutation · 4.51s -> 0.78s (2,184/9,999 calendar shifts) · B · E2 · [NULL]"
claim: "In Glykopoulou, Liodakis & Blinov (2026, A&A 710, A260 / arXiv:2605.18955, Section 3.4 & Fig. 5a), a 4.51-sigma median Spearman correlation (r_s = 0.601, two-sided p = 6.4e-6 across 48 EVPA rotations in 25 blazars) between rotation duration T and the within-window gamma-ray peak-to-mean ratio R = max(F_gamma)/mean(F_gamma) is interpreted as enhanced contemporaneous gamma-ray activity during longer rotations. Reproducing the published statistic exactly (r_s = 0.601255, nominal p = 6.21e-6, 4.52 sigma) and independently recovering 47/48 Fermi-LAT weekly LCR flux ratios to < 10^-6, we prove that R grows mechanically with the number of weekly measurements n inside longer windows (r_s(T, n) = 0.7881, r_s(n, R) = 0.7632; analytically E[R_n] = H_n for i.i.d. exponential fluxes, rising from 1.0 at n=1 to 2.45 at n=6). Preserving optical windows and applying 9,999 independent per-source calendar shifts to the real Fermi-LAT light curves (with identical 50,000 duration perturbations per alignment), 2,184/9,999 shifted controls equal or exceed r_s = 0.601255 (upper-tail p = 0.2185 +/- 0.0041, two-sided p = 0.4370, equivalent to 0.78 sigma). The null persists across all 8 alternative reference controls (p_upper = 0.22-0.80, including 46 direct-match events p_upper = 0.2540, unperturbed shifts 0.3024, post-2018 epochs 0.2827, and the extreme adversarial bound 0.0523 = 1.62 sigma), while peak-injection controls verify 98-100% power for genuine physical growth. Scoped strictly to the Fig. 5a temporal-association significance (rotation identifications and other observables remain open); verified across 3 offline cold replays (15/15 byte-exact, 0 SkyDex overlaps). Classified B · E2 · [NULL]."
claim_type: refutation
status: candidate
known_host: true
kind: statistical-refutation
uat:
  - "Blazars"
  - "Gamma-ray astronomy"
  - "Optical polarization"
  - "Astrostatistics"
moving: false
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/robopol-fermi-lat-fig5a-duration-correlation-window-bias"
coords:
  ra_deg: 238.92935
  dec_deg: 11.19010
identifiers:
  - "doi:10.1051/0004-6361/202558360"
  - "arXiv:2605.18955"
  - "4FGL J1555.7+1111"
  - "PG 1553+113"
  - "4FGL J2022.5+7612"
  - "4FGL J1558.8+5625"
images:
  figure: findings/assets/robopol-fermi-lat-fig5a-duration-correlation-window-bias/fig1.webp
  crosshair: false
  scale_label: "Published 48 RoboPol rotation events (r_s = 0.601, nominal 4.51 sigma) vs 9,999 window-preserving Fermi-LAT calendar shifts (2,184/9,999 >= observed, p_upper = 0.2185, two-sided 0.78 sigma)"
  cutout_label: "Calendar-Shift Null Collapse, Window-Size Selection Mechanism, and 8 Alternative Controls + Peak-Injection Power"
  cutouts:
    - src: findings/assets/robopol-fermi-lat-fig5a-duration-correlation-window-bias/fig1.webp
      label: "Panel A: Reproduced 48 published points from Glykopoulou+2026 Fig. 5a; Panel B: 9,999 per-source Fermi-LAT calendar shifts yielding upper-tail p = 0.2185 (two-sided 0.78 sigma)"
    - src: findings/assets/robopol-fermi-lat-fig5a-duration-correlation-window-bias/fig2.webp
      label: "Panel A: Strong correlation r_s = 0.788 between rotation duration and usable weekly Fermi detections; Panel B: Independent lognormal draws reproduce the measured peak/mean growth with sample count"
    - src: findings/assets/robopol-fermi-lat-fig5a-duration-correlation-window-bias/fig3.webp
      label: "Panel A: Null persistence across all 8 alternative reference controls (p_upper = 0.22-0.80); Panel B: 98-100% power on injected physical peak growth"
summary_rows:
  - label: published vs reproduced
    value: "r_s = 0.601255 (nominal 4.52s)"
    dim: "Exact match to Glykopoulou+2026 Fig. 5a (0.601, p=6.4e-6, 4.51s); 47/48 Fermi LCR ratios recovered < 10^-6"
  - label: calendar-shift calibration
    value: "2,184/9,999 -> p = 0.437 (0.78s)"
    dim: "Upper-tail p = 0.2185 (+/- 0.0041) preserving optical windows & per-source weekly Fermi-LAT light curves"
  - label: sampling mechanism
    value: "r_s(T, n) = 0.788 · B · E2 · [NULL]"
    dim: "R_1 = 1 identically; E[R_n] rises mechanically with weekly count n; all 8 controls p = 0.22-0.80, injection power 98-100%"
---

## Summary

We audit the claimed `4.51 sigma` rank correlation between optical EVPA rotation duration and within-window gamma-ray peak-to-mean flux ratio (`R = max(F_gamma) / mean(F_gamma)`) reported in **Glykopoulou, Liodakis & Blinov (2026, *A&A* 710, A260, Section 3.4 & Fig. 5a)**. Reproducing the published statistic exactly (`r_s = 0.601255`, nominal `p = 6.21 x 10^-6`) and recovering `47/48` Fermi-LAT Light Curve Repository flux ratios to `< 10^-6`, we show that the nominal significance collapses to **`0.78 sigma`** once window-length sampling bias is calibrated.

- **Permanent Zenodo Archive (`v1.0.0`, complete scripts, frozen Fermi-LAT inputs, and reports):** [10.5281/zenodo.25462912](https://doi.org/10.5281/zenodo.25462912)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/robopol-fermi-lat-fig5a-duration-correlation-window-bias/releases/tag/v1.0.0](https://github.com/Belzedar94/robopol-fermi-lat-fig5a-duration-correlation-window-bias/releases/tag/v1.0.0)

## Key Quantitative Comparison

| Test (`48` Published Events, `25` Blazars) | Median Spearman `r_s` | Two-Sided `p` | Equivalent Significance |
|---|---:|---:|---:|
| Published (`Glykopoulou+2026` Fig. 5a) | `0.601` | `6.4 x 10^-6` | `4.51 sigma` |
| Exact Re-Implementation (`50,000` duration draws) | `0.601255` | `6.21 x 10^-6` | `4.52 sigma` |
| **Window-Preserving Calendar Shifts (`9,999` alignments)** | **`0.601255`** | **`0.4370`** (`p_upper = 0.2185`) | **`0.78 sigma`** |

## Why the Correlation Arises Without Temporal Alignment

For `n` weekly detections inside a rotation of duration `T`, a single detection forces `R_1 = 1` identically, while larger `n` mechanically yields a larger sample maximum relative to the window mean (for i.i.d. exponential fluxes, `E[R_n] = H_n`, rising from `1.0` at `n=1` to `2.45` at `n=6`). Across the `47` recovered windows, duration correlates strongly with weekly detection count (`r_s(T, n) = 0.7881`, `r_s(n, R) = 0.7632`). Shifting each blazar's real Fermi-LAT light curve in time while holding optical rotation intervals fixed yields `2,184 / 9,999` controls at least as correlated as the observed alignment (`p_upper = 0.2185`).

## Controls, Power & Scope

All eight alternative reference controls preserve the null (`p_upper = 0.22-0.80`, including `46` direct-match events `0.2540`, unperturbed shifts `0.3024`, and post-2018 epochs `0.2827`; even the extreme adversarial lower-bound assignment gives `0.0523`, `1.62 sigma`), while injected physical peak growth is detected in `98-100%` of trials. Three independent offline cold replays match `15/15` derived outputs byte-for-byte (`rc = 0`, `0 B` stderr). This comment refutes only the nominal temporal-association significance of Fig. 5a; identification of the 27 new rotations and physical coupling through other observables remain open.
