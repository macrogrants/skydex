---
id: tyc-3223-690-1-quadruple
name: TYC 3223-690-1 quadruple candidate
short_description: Candidate 2+2 quadruple (Aa+Ab)+(Ba+Bb) at 113.8 pc linking the Gaia DR3/DR4 binary TYC 3223-690-1 to a 155 au pair.
subtitle: Candidate 2+2 quadruple · (Aa+Ab)+(Ba+Bb) · P(Ab) = 794.2 d · 2,820 au · 113.8 pc
claim: TYC 3223-690-1 (Gaia DR4 1934360709282088064) and the resolved 1.36-arcsec pair Ba+Bb 24.8 arcsec west form a candidate 2+2 hierarchical quadruple (Aa+Ab)+(Ba+Bb) at 113.8 pc. Both subsystems were already published separately; this work links them using orbit-corrected Gaia DR4 astrometry and RVs, independently recovers Ab's 794.2-day orbit from both epochs and RVs alone, and rules out a dark Ab at 5.5 sigma (4.4 sigma from RVs alone). Unconfirmed candidate; resolved spectra of Ba and Bb are needed.
claim_type: archival candidate
status: candidate
kind: hierarchical-quadruple-candidate
moving: false
discoverer: Rohan Bhatt (@risingmoonscholar)
discovered_date: '2026-12-25'
viewer: data-plot
coords:
  ra_deg: 344.15207295324115
  dec_deg: 42.8119986322585
  epoch_mjd: 57936.375
identifiers:
- TYC 3223-690-1
- 2MASS J22563643+4248432
- TIC 154706624
- 2MASS J22563422+4248397
- Gaia DR4 1934360709282088064
- Gaia DR4 1934360709280006272
- Gaia DR4 1934360709282087296
images:
  cutout: findings/assets/tyc-3223-690-1-quadruple/cutout.webp
  cutout_label: Pan-STARRS DR1 colour cutout (72 arcsec, north up, east left) showing TYC 3223-690-1 (A) on the left and the 1.36-arcsec pair Ba+Bb 24.8 arcsec west.
  fov_arcsec: 72.0
  scale_label: 15 arcsec (about 1,707 au at 113.8 pc)
summary_rows:
- label: Inner orbit (Aa+Ab)
  value: P = 794.24 d · e = 0.321 · a0 = 5.596 mas · K1 = 9.99 km/s
  dim: Luminous M dwarf 0.51 to 0.55 Msun · dark companion ruled out at 5.5 sigma (4.4 sigma RV-only)
- label: Outer link A-(Ba+Bb)
  value: 24.78 arcsec (2,820 au projected) · dv_tan = 0.89 vs v_esc = 1.33 km/s (Mamajek branch)
  dim: Delta plx = 0.08 sigma · Delta RV = 1.3 sigma · chance alignment < 4.7e-5
- label: Resolved B pair
  value: Ba-Bb 1.361 arcsec (155 au) · 0.67 + 0.66 Msun · dv/v_esc = 0.45
  dim: RV scatter in Ba/Bb is scan-angle blend noise (shuffle FAP 1.0)
- label: Distance
  value: 113.8 pc (DR4-corrected parallax 8.787 +/- 0.012 mas)
  dim: Missed by DR3 wide-binary lists due to A's unmodelled orbit
viewer_data:
  export_pill: Gaia DR4 Aa+Ab refit · P = 794.24 d · a0 = 5.596 mas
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
    - label: Aa+Ab refit 794.24 d (a0 = 5.596 mas)
      style: line
      color: '#13699d'
      points:
      - [0.94031, 0.18312]
      - [1.2516, -0.14814]
      - [1.54997, -0.47893]
      - [1.83318, -0.80674]
      - [2.09905, -1.12906]
      - [2.34556, -1.44345]
      - [2.57084, -1.74751]
      - [2.77318, -2.03892]
      - [2.95103, -2.31548]
      - [3.10305, -2.57508]
      - [3.22806, -2.81573]
      - [3.32513, -3.03562]
      - [3.39351, -3.23306]
      - [3.43269, -3.40655]
      - [3.44236, -3.55478]
      - [3.42245, -3.6766]
      - [3.37312, -3.77111]
      - [3.29473, -3.83757]
      - [3.18789, -3.87549]
      - [3.05341, -3.88457]
      - [2.89231, -3.86474]
      - [2.70581, -3.81616]
      - [2.49535, -3.7392]
      - [2.26251, -3.63443]
      - [2.00907, -3.50266]
      - [1.73697, -3.3449]
      - [1.44826, -3.16233]
      - [1.14515, -2.95636]
      - [0.82995, -2.72854]
      - [0.50505, -2.48062]
      - [0.17292, -2.21447]
      - [-0.1639, -1.93214]
      - [-0.50285, -1.63575]
      - [-0.84136, -1.32757]
      - [-1.17684, -1.00995]
      - [-1.50675, -0.6853]
      - [-1.82857, -0.35609]
      - [-2.13985, -0.02484]
      - [-2.43823, 0.30595]
      - [-2.72143, 0.63376]
      - [-2.9873, 0.95608]
      - [-3.23382, 1.27047]
      - [-3.4591, 1.57453]
      - [-3.66144, 1.86595]
      - [-3.83929, 2.1425]
      - [-3.9913, 2.4021]
      - [-4.11632, 2.64276]
      - [-4.21339, 2.86264]
      - [-4.28177, 3.06008]
      - [-4.32095, 3.23357]
      - [-4.33062, 3.3818]
      - [-4.31071, 3.50363]
      - [-4.26138, 3.59813]
      - [-4.18299, 3.6646]
      - [-4.07615, 3.70251]
      - [-3.94167, 3.71159]
      - [-3.78057, 3.69177]
      - [-3.59407, 3.64318]
      - [-3.38361, 3.56622]
      - [-3.15077, 3.46145]
      - [-2.89733, 3.32968]
      - [-2.62522, 3.17192]
      - [-2.33652, 2.98935]
      - [-2.03341, 2.78338]
      - [-1.7182, 2.55556]
      - [-1.3933, 2.30764]
      - [-1.06118, 2.0415]
      - [-0.72436, 1.75916]
      - [-0.3854, 1.46277]
      - [-0.0469, 1.15459]
      - [0.28859, 0.83697]
      - [0.61849, 0.51232]
      - [0.94031, 0.18312]
credit:
  found_by: Gaia DR3 NSS (2022) and Shahaf et al. 2023 (A's inner orbit); El-Badry, Rix & Heintz 2021, Hwang et al. 2022, and Medan et al. 2023 (Ba-Bb pair); ESA Gaia DR4 (AstroSpectroSB1 and nss_resolved_pair)
  measured_by: Rohan Bhatt (@risingmoonscholar) for the A-(Ba+Bb) quadruple association, independent epoch and RV-only refits, and blended-RV null tests on Ba and Bb
known_check:
  checked_date: '2026-12-25'
  sources: SIMBAD (Harvard mirror), VizieR (203 tables per star), Tokovinin MSC (2026-06-19), Shariat et al. 2025, WDS, SB9, Kervella 2019/2022, SUPERWIDE, Zenodo, arXiv, Skydex
  result: Ab is published in Gaia DR3 NSS (2022) and Ba-Bb in El-Badry et al. (2021). No catalogue searched links A to Ba+Bb or counts the system as a quadruple.
reproduce:
  command: python3 -I findings/code/tyc-3223-690-1-quadruple/verify_quadruple.py
  files:
  - findings/code/tyc-3223-690-1-quadruple/verify_quadruple.py
  - findings/code/tyc-3223-690-1-quadruple/results.json
---

## Summary

TYC 3223-690-1 (A, Gaia DR4 `1934360709282088064`, G = 10.38) and the resolved 1.361-arcsec pair Ba (`1934360709280006272`, G = 12.47) + Bb (`1934360709282087296`, G = 12.67) located 24.78 arcsec west form a candidate 2+2 hierarchical quadruple `(Aa+Ab)+(Ba+Bb)` at 113.8 pc. Every individual body was already catalogued: Ab in Gaia DR3 NSS (2022) and Ba-Bb in El-Badry et al. (2021). Wide-binary catalogues missed the A-B link because A's DR3 five-parameter parallax (`8.25 mas`, RUWE 14) was pulled 0.49 mas low by its unmodelled orbit, and Ba's proper motion carries its orbital motion around Bb.

## Independent refits and companion tests

- **A's 794-day orbit (Ab):** Fitting A's 109 ESA-binned DR4 astrometric transits (0.032 mas noise floor) recovers `P = 794.24 d`, `e = 0.321`, `a0 = 5.596 mas`, `i = 77.89 deg` (`Delta BIC = +269,477` over single star; `+174,161` over 4th-order polynomial; `+224,184` over scan-angle harmonics). Independently, a blind Keplerian fit to A's 70 DR4 epoch RVs alone recovers `P = 789.5 d`, `e = 0.294`, `K1 = 9.79 +/- 0.18 km/s` (`chi^2 = 68.3` vs `3,189` for a constant).
- **Dark Ab ruled out:** With the DR4-corrected parallax (`8.787 mas`), a dark companion predicts `K(a0) = 9.01 km/s`. The measured `K1 = 9.99 +/- 0.18 km/s` at the astrometric shape exceeds this by **5.5 sigma** (`a1/a0 = 1.109`), and the independent RV-only fit (`9.79 +/- 0.18 km/s`) exceeds it by **4.4 sigma**, giving a luminous early-M dwarf of **0.514 Msun** (for ESA `M1 = 0.836 Msun`) to **0.548 Msun** (for Mamajek `M1 = 0.939 Msun`, G flux ratio `0.038`).
- **No fifth body in Ba or Bb:** Ba and Bb show 8.7 and 11.5 km/s RV scatter, but same-day pairs agree within 1.4 and 0.7 sigma and residual periodograms after a scan-angle blend model have shuffle FAP 1.0 for both. No acceleration is detected in Ba's astrometry (`Delta BIC = +2.8`).

## Binding, stability, and follow-up

From our own epoch fits, A and the Ba+Bb centre of mass agree in parallax to 0.08 sigma (`Delta plx = -0.008 +/- 0.10 mas`), in systemic RV to 1.3 sigma (`-0.55 +/- 0.12` vs `-1.30 +/- 0.58 km/s`), and have `dv_tan = 0.89 km/s` against `v_esc = 1.33 km/s` on the Mamajek mass branch (`2.82 Msun`, ratio 0.67; 3D ratio 0.88), or `1.30 km/s` on ESA's mass branch (`2.68 Msun`, ratio 0.69; 3D ratio 0.90). A 1-degree DR3 cone predicts fewer than `4.7e-5` chance matches within 24.8 arcsec. The 2+2 hierarchy is Mardling-Aarseth stable for outer eccentricities up to about 0.5 to 0.6. Separate high-resolution spectra of Ba and Bb are needed to sharpen their systemic RVs and test 3D binding.
