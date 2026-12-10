---
id: tyc-6068-twins
name: TYC 6068-1392-1 / TYC 6068-1401-1
short_description: Wide twin stars showing a +0.11 dex/1000 K refractory gradient in ESPRESSO (+6.27σ LOO, 0/54 nulls) & FEROS (+0.090 Fe)
subtitle: ESPRESSO R=140k + FEROS R=48k · Δ[Fe/H] +0.080..+0.107 · Tc slope +0.113/10³K · z_CN,LOO +6.27σ (0/54 null)
claim: High-resolution ESO Phase 3 differential spectroscopy of the co-natal F-type wide binary TYC 6068-1392-1 / TYC 6068-1401-1 (Gaia DR3/DR4 5668676409117097984 / 5668675653202854528; sep 30.90", 5,797 AU) reveals a repeatable bulk metal offset across three ESPRESSO epochs (+0.052 to +0.107 dex, +0.080 co-add) and FEROS (+0.090 dex) paired with a volatile-to-refractory condensation-temperature trend (+0.1126 +/- 0.0069 dex/10^3 K on the 3-epoch co-add; LOO STD-VIF z_CN,LOO = +6.27 sigma on 2025-03-30 with 0/54 co-natal nulls exceeding and z_GCE,LOO = +3.29 sigma against 63 field doppelgangers), though McDonough (2003) Bulk Earth stoichiometry formally fails goodness-of-fit (chi2 = 228.0/22, p = 3.5e-36) because >1250 K ultra-refractories steepen at +0.196 +/- 0.021 dex/10^3 K and equal Li sits in moderate 1.9-2.9 sigma tension (+/-50 K, 1.1 ppm BE Li) with undiluted accretion.
claim_type: new discovery
status: candidate
kind: twin-star-chemical-contrast
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 155.914244
  dec_deg: -19.390055
  epoch_mjd: 57936.0
identifiers:
- TYC 6068-1392-1
- TYC 6068-1401-1
- Gaia DR4 5668676409117097984
- Gaia DR4 5668675653202854528
- Gaia DR3 5668676409117097984
- Gaia DR3 5668675653202854528
- RAVE J102339.7-192354
images:
  cutouts:
  - src: findings/assets/tyc-6068-twins/dss2.webp
    label: DSS2 Color · TYC 6068-1392-1 (N, metal-rich) & 1401-1 (S, baseline) · 30.90" sep (N up, E left)
    crosshair:
    - 0.515
    - 0.323
  - src: findings/assets/tyc-6068-twins/twomass.webp
    label: 2MASS JHKs · Co-natal 5,797 AU F-Type Twin Pair (N up, E left)
    crosshair:
    - 0.515
    - 0.323
  fov_arcsec: 90
  scale_label: 15" (~2,812 AU at 187.5 pc)
summary_rows:
- label: separation
  value: 30.90" · 5,797 AU
  dim: Δv_tan 0.63 < v_esc 0.78 km/s · R_ch 8.4e-5
- label: ESPRESSO Tc
  value: +0.1126 ± 0.0069 /10³K
  dim: Δ[Fe/H] +0.080 co-add · +0.107 (03-30)
- label: LOO calibration
  value: z_CN +6.27σ · z_GCE +3.29σ
  dim: 0/54 co-natal nulls (p=0.0182) · FEROS Fe +0.090
- label: model caveats
  value: BE χ² 228.0/22 · Li 1.9–2.9σ
  dim: p=3.5e-36 (>1250K +0.196) · BE Li 1.1 ppm ±50K
viewer_data:
  export_pill: ESPRESSO +6.27σ LOO · Δ[Fe/H] +0.080..+0.107 · FEROS Fe +0.090
  plot:
    mode: scatter
    title: 'TYC 6068-1392-1 minus 1401-1: 24-Element Δ[X/H] vs Condensation Temp (ESPRESSO)'
    x_label: 50% Condensation Temperature Tc (K; Lodders 2003)
    y_label: Differential Abundance Δ[X/H] (dex)
    x_min: -30
    x_max: 1730
    y_min: -0.05
    y_max: 0.32
    y_ref: 0.0
    legend_pos: top-left
    annotations:
    - x: 40.0
      y: 0.015
      text: C,O -0.006..-0.005
      align: left
      color: '#475569'
    - x: 1653.0
      y: 0.25
      text: Al,Ti,Sc,Nd +0.13..+0.22
      align: right
      color: '#b91c1c'
    - x: 920.0
      y: -0.032
      text: FEROS R=48k bulk Fe +0.090 dex (z_GCE +2.57σ)
      align: center
      color: '#d97706'
    series:
    - label: ESPRESSO 3-Ep Co-add (24 elem, σ_Fe=0.025)
      color: '#b91c1c'
      style: points
      points:
      - - 40.0
        - -0.00623
        - 0.015932
      - - 180.0
        - -0.005324
        - 0.013681
      - - 664.0
        - 0.0289
        - 0.029999
      - - 726.0
        - 0.010601
        - 0.022629
      - - 958.0
        - -0.010825
        - 0.009012
      - - 1037.0
        - 0.051192
        - 0.022715
      - - 1158.0
        - 0.101114
        - 0.010308
      - - 1296.0
        - 0.082006
        - 0.009561
      - - 1310.0
        - 0.079655
        - 0.010443
      - - 1334.0
        - 0.078596
        - 0.006375
      - - 1336.0
        - 0.098156
        - 0.008579
      - - 1352.0
        - 0.110131
        - 0.016494
      - - 1353.0
        - 0.089528
        - 0.007397
      - - 1429.0
        - 0.080358
        - 0.013542
      - - 1455.0
        - 0.054583
        - 0.010099
      - - 1464.0
        - 0.162076
        - 0.025298
      - - 1478.0
        - 0.142657
        - 0.038897
      - - 1517.0
        - 0.142456
        - 0.008682
      - - 1578.0
        - 0.175032
        - 0.041572
      - - 1582.0
        - 0.133676
        - 0.007581
      - - 1602.0
        - 0.166868
        - 0.032508
      - - 1653.0
        - 0.174802
        - 0.014454
      - - 1659.0
        - 0.13291
        - 0.009259
      - - 1659.0
        - 0.157841
        - 0.024655
    - label: ESPRESSO 2025-03-30 (24 elem, σ_Fe=0.032)
      color: '#2563eb'
      style: points
      points:
      - - 40.0
        - -0.003342
        - 0.012705
      - - 180.0
        - -0.005488
        - 0.018496
      - - 664.0
        - 0.02407
        - 0.044755
      - - 726.0
        - 0.035032
        - 0.028766
      - - 958.0
        - 0.014837
        - 0.01133
      - - 1037.0
        - 0.104543
        - 0.050451
      - - 1158.0
        - 0.120802
        - 0.016952
      - - 1296.0
        - 0.113406
        - 0.009119
      - - 1310.0
        - 0.096168
        - 0.009202
      - - 1334.0
        - 0.104843
        - 0.006611
      - - 1336.0
        - 0.126167
        - 0.020959
      - - 1352.0
        - 0.150372
        - 0.014447
      - - 1353.0
        - 0.110003
        - 0.008347
      - - 1429.0
        - 0.096014
        - 0.013662
      - - 1455.0
        - 0.094656
        - 0.020747
      - - 1464.0
        - 0.128682
        - 0.025298
      - - 1478.0
        - 0.211581
        - 0.029072
      - - 1517.0
        - 0.157327
        - 0.009628
      - - 1578.0
        - 0.217707
        - 0.08926
      - - 1582.0
        - 0.166224
        - 0.008872
      - - 1602.0
        - 0.219968
        - 0.038785
      - - 1653.0
        - 0.208653
        - 0.032388
      - - 1659.0
        - 0.170925
        - 0.016653
      - - 1659.0
        - 0.19417
        - 0.016092
    - label: Co-add WLS Tc Slope (+0.1126 dex/10^3 K)
      color: '#111827'
      style: line
      points:
      - - 40.0
        - -0.0539
      - - 1659.0
        - 0.1284
reproduce:
  command: python3 findings/code/tyc-6068-twins/verify_tyc6068.py
  files:
  - path: findings/code/tyc-6068-twins/verify_tyc6068.py
    label: Offline stdlib verification of all calibration, WLS, Bulk-Earth, Li, and ESO program numbers
  - path: findings/code/tyc-6068-twins/tyc6068_elements_tc.csv
    label: 24-element ESPRESSO (03-30 & 3-epoch co-add) and FEROS differential abundances
  - path: findings/code/tyc-6068-twins/tyc6068_multiepoch.csv
    label: Epoch-by-epoch ESPRESSO (2025-02-25, 02-27, 03-30, co-add) and FEROS metrics
  - path: findings/code/tyc-6068-twins/tyc6068_epoch_comparisons.csv
    label: Cross-epoch and ESPRESSO-vs-FEROS element chi2 & line correlation comparisons
  - path: findings/code/tyc-6068-twins/tyc6068_mass_grid.csv
    label: Calibrated Bulk Earth (McDonough 2003, 1.1 ppm Li) mass & predicted dA(Li) grid
  - path: findings/code/tyc-6068-twins/tyc6068_sensitivity_grid.csv
    label: Fixed-atmosphere dTeff/dlogg/dvt unweighted-median sensitivity grid
  - path: findings/code/tyc-6068-twins/tyc6068_audit_summary.json
    label: Gaia DR4 astrometry, DRS CCF headers, Bulk-Earth GOF, Li audit, and prior survey metadata
  - path: findings/code/tyc-6068-twins/calibration_summary.json
    label: Out-of-sample LOO STD-VIF, ESPRESSO-only subset, and GCE calibration summaries
  - path: findings/code/tyc-6068-twins/candidates_ranked.csv
    label: All 58 measured Gaia-vetted ESO twin survey/control rows (51 QC-passing, 42 systems)
  - path: findings/code/tyc-6068-twins/eso_program_attributions.csv
    label: Complete 61-program ESO Phase 3 attribution manifest (743 used spectra)
  repo: https://github.com/rpinho/eso-planet-eating-twins-2026
  data_inputs: Public ESO Phase 3 1D spectra (Program 114.27GE.001 ESPRESSO; Program 0109.A-9001(A) FEROS; plus 59 additional programs in eso_program_attributions.csv), El-Badry et al. (2021) wide binaries (doi:10.5281/zenodo.4435257), ESA Gaia DR3/DR4 TAP, and SIMBAD TAP.
credit:
  observed_by: 'ESO VLT/ESPRESSO Prog. 114.27GE.001 (PI: L. Pasquini; co-Is: Patat, Saglia, Ludwig, Leao, Magrini, Murphy, de Medeiros, Chaname) and MPG/ESO 2.2m/FEROS Prog. 0109.A-9001(A) (PI: H.-W. Rix)'
  measured_by: Ricardo Pinho (@rpinho)
  found_by: Ricardo Pinho (@rpinho)
data:
  survey: ESO Phase 3 Archive (ESPRESSO, FEROS, HARPS, UVES) + ESA Gaia DR4 + El-Badry et al. (2021)
  release: Public ESO Phase 3 releases through 2025-05 (TYC 6068) / 2026-12-06 (survey); Gaia DR3/DR4
  usage_rules: Public archival ESO Phase 3, Gaia DR3/DR4, and SIMBAD data; P116 follow-up of TYC 6068 under 116.28NN.001 (release 2027-04-02) remains proprietary and is strictly excluded.
known_check:
  date: '2026-12-10'
  sources:
  - SIMBAD (simbad.cfa.harvard.edu)
  - ESA Gaia DR3 GSP-Spec / FLAME & Gaia DR4
  - RAVE DR4-DR6 (J102339.7-192354)
  - NASA Exoplanet Archive & ExoFOP
  - ESO telbib (114.27GE.001 & 0109.A-9001(A))
  - NASA ADS & arXiv (arXiv:2601.21728 Chae 2026; arXiv:2610.28220 Pasquini et al. 2026)
  - Zenodo & Skydex
  result: 'Pair appears in Gaia DR3 GSP-Spec, RAVE DR4-DR6, Christian+22 control lists, and Chae (2026, arXiv:2601.21728 Table 7 entries 34A/34B LCO/NRES RVs), with 0 ESO telbib papers and 0 prior multi-element Tc or engulfment claims on ADS/arXiv/Zenodo/Skydex. High scoop-risk warning: Pasquini et al. (arXiv:2610.28220, crediting 116.28NN.001 with co-I L. Berni) announce Berni et al. (2026) and re-observed this pair on 2026-04-02 (proprietary until 2027-04-02).'
reported_to: Public release repository at https://github.com/rpinho/eso-planet-eating-twins-2026 (2026-12-10)
---
## Evidence
- **Cross-survey detection & out-of-sample calibration (`candidates_ranked.csv`, `calibration_summary.json`):** Across `388,652` public ESO Phase 3 high-resolution spectra ($R \ge 48{,}000$, $\mathrm{SNR} \ge 50$) cross-matched against `1,148,051` El-Badry et al. (2021) wide binaries and vetted with ESA Gaia DR4 (`5200 <= Teff <= 6400 K`, `log g >= 4.0`, `|dTeff| <= 200 K`, `|dlogg| <= 0.20`, `RUWE < 1.25`, `0` NSS flags, isolated non-cluster), **51 QC-passing rows (42 unique systems, 16 novel)** meet all quality gates. On strictly out-of-sample Leave-One-Out (`LOO`) `STD-VIF` correlated-error GLS calibrated against $N = 54$ *a priori* non-engulfed `HIGHRES` co-natal binaries (`LOO STD-VIF = 2.05`), **`TYC 6068-1392-1 / TYC 6068-1401-1`** ranks #1 (`z_CN,LOO = +6.27σ` on `ESPRESSO 2025-03-30`, `z_rawcov = +4.45σ`, `0/54` co-natal null exceedances, `p_emp = 1/55 = 0.0182`, beating the `N_rows = 51` Šidák $\alpha=0.01$ threshold `3.72`) and remains separated against $N = 63$ field Galactic-chemical-evolution doppelgängers strictly excluding both target stars (`z_GCE,LOO = +3.29σ`, `0/63` exceed). Under an `ESPRESSO`-only LOO covariance (`N = 16`, `LOO STD-VIF = 3.24`), `2025-03-30` scores `+5.46σ` (`+5.36σ` on the 3-epoch co-add).
- **Blind control validation:** The identical automated pipeline recovers known literature pairs `HIP 34407/34426` (`HARPS +5.60σ`, `UVES +5.49σ`), `HD 129171/129209` (`UVES +4.47σ`, plus `UVES-Blue Be II 3131.07 Å` $\Delta A(\mathrm{Be}) = +0.23\,\mathrm{dex}$ matching Rathsam+26), `Liu24 Pair 77` (`-3.61σ`), `Liu24 Pair 69` (`+3.07σ`), and `Pair 33` (`-3.06σ`), while wide-temperature control `HIP 64030A/B` (`spec ΔTeff = 671 K > 400 K`) confirms why strict `|ΔTeff| <= 200 K` and GCE calibration (`z_GCE,LOO = +0.14σ`) are mandatory.
- **Multi-epoch `ESPRESSO` & honest `FEROS` confirmation (`tyc6068_multiepoch.csv`, `tyc6068_epoch_comparisons.csv`):**
  - All three public `ESPRESSO` epochs from `114.27GE.001` (`2025-02-25` header SNR `21.3/17.7`; `2025-02-27` `40.5/41.2`; `2025-03-30` `59.0/58.6`) show consistent volatile-vs-refractory contrast (`C, O, Na` `-0.038 to +0.028 dex` individually and `-0.011 to -0.005` co-add vs `Al, Ti, Sc` `+0.118 to +0.209 dex`, WLS $T_c$ slope `+0.1126 +/- 0.0069 dex/10^3 K`, `z_CN,LOO = +4.72σ` to `+6.27σ`, `+6.01σ` co-add). However, cross-epoch element $\chi^2$ (`71.7/23` for `02-27 vs 03-30`, `52.3/20` for `02-25 vs 03-30`) indicates formal uncertainties underestimate epoch-to-epoch scatter by $\sim 1.6\text{--}1.8\times$, matching our `2.05` empirical `LOO STD-VIF`.
  - Independent `FEROS` (`0109.A-9001(A)`, `2022-05-09/10`, SNR `55.4/56.8`) confirms the **bulk metal offset** (`Δ[Fe/H] = +0.090 dex`, `Fe II = +0.100`), **not** the detailed element-by-element $T_c$ staircase (`ESP 03-30 vs FEROS`: $\chi^2 = 116.8/22$, $p = 6.56\times 10^{-15}$, `z_GCE,LOO = +2.57σ`).

## Measured
- **Astrometry & Binarity (`Gaia DR4`):** `TYC 6068-1392-1` (`5668676409117097984`, metal-rich, `RA=155.91424°`, `Dec=-19.39006°`, `G=10.555`, `plx=5.327±0.008 mas`, `Teff=6227 K`, `logg=4.41`, `RUWE=1.023`) and `TYC 6068-1401-1` (`5668675653202854528`, baseline, `RA=155.91542°`, `Dec=-19.39857°`, `G=10.563`, `plx=5.335±0.008 mas`, `Teff=6180 K`, `logg=4.37`, `RUWE=1.010`), separation `30.90"` (`5,797 AU`), `Δv_tan = 0.629 < v_esc = 0.782 km/s`, `R_chance = 8.42e-05`, `0` NSS flags, `0` multi-peak IPD flags.
- **Spectroscopic Velocities, Broadening & Line Balance:** `ESPRESSO` DRS RVs stay constant across 3 epochs (`14.379 / 14.368 / 14.373 km/s` vs `14.420 / 14.436 / 14.432 km/s`), matching `FEROS` 2022 and `Gaia DR4`. Star 2 shows broader lines (`DRS FWHM = 8.03 vs 7.13 km/s`, approx. `vsini ~ 3.3-3.5 vs 2.6-2.8 km/s`), while `Fe I` CoG EWs remain unbiased with line strength (`r_EW = -0.048, p = 0.59`).
- **Representative 3-Epoch Co-add Differential Abundances (`tyc6068_elements_tc.csv`):** `C (40 K) = -0.006 ± 0.016`, `O (180 K) = -0.005 ± 0.014`, `Na (958 K) = -0.011 ± 0.009`, `Fe (1334 K) = +0.079 ± 0.006` (`139 lines`; `Fe I +0.080`, `Fe II +0.081`), `Ca (1517 K) = +0.142 ± 0.009`, `Ti (1582 K) = +0.134 ± 0.008`, `Nd (1602 K) = +0.167 ± 0.033`, `Al (1653 K) = +0.175 ± 0.014`, `Sc (1659 K) = +0.133 ± 0.009`, `Y (1659 K) = +0.158 ± 0.025`.
- **Lithium (`Li I 6707.8 Å`):** Equal undepleted F-star Li in `ESPRESSO` (`03-30 EW = 54.0 vs 54.3 mÅ`, `ΔA(Li) = -0.028`; co-add `53.8 vs 53.1 mÅ`, `ΔA(Li) = -0.046`). Note a `3.62σ` cross-instrument discrepancy on Star 2 in `FEROS` (`47.8 ± 1.6 mÅ` at `R=48k`).

## Inferred
- **Calibrated Rocky-Engulfment Scale vs Formal Model Rejection (`tyc6068_mass_grid.csv`):** Removing the `+0.34 dex` `5800 K` grid zero-point offset, McDonough (2003, Table 3) Bulk Earth accretion fits yield **`0.84–1.73 M_earth`** across inverse-variance-weighted `03-30` and 3-epoch co-add solar/Gaia baselines (`Teff = 6167–6227 K`, `M_cz = 912–1259 M_earth`; or `1.46–2.23 M_earth` across fixed-atmosphere unweighted-median perturbations in `tyc6068_sensitivity_grid.csv`), improving strongly over a flat offset (`Δχ² = 175.4` co-add, `192.2` `03-30`). **However, Bulk Earth stoichiometry formally fails goodness-of-fit (`χ² = 228.0 / 22 dof`, `p = 3.50e-36` co-add; `157.3 / 22`, `p = 1.95e-22` `03-30`)** because refractories above `1250 K` (`N = 17`) steepen internally at **`+0.196 ± 0.021 dex/10^3 K`** (`χ²_const = 144.4/16`), which bulk chondritic/Earth ratios cannot reproduce without super-refractory fractionation or radiative-levitation/stellar-physics effects.
- **Lithium Tension (`1.1 ppm` BE Li):** Observed equal Li (`ΔA(Li) ~ 0`) sits in **`1.9–2.5σ` tension** (`03-30`; `2.2–2.9σ` co-add) under `±50 K` `ΔTeff` uncertainty (`3.1–4.6σ` at `±30 K`; dropping to `0.5–1.3σ` at fixed `Gaia +47 K`) with undiluted Bulk-Earth accretion (`+0.088 to +0.125 dex` predicted).
- **Atomic Diffusion Context:** At `Teff ~ 6200 K`, qualitative published MIST benchmarks (Dotter+17; no explicit evolutionary run inside this repo) suggest `≲0.01–0.02 dex` differential settling across `ΔTeff ~ 50 K`, and rotational suppression runs opposite to the observed sign; correlations favor $T_c$ (`r = +0.865`) over $Z$ (`r = +0.470`) or $\chi_1$ (`r = -0.556`).

## Confidence
High for the empirical differential metal offset and positive $T_c$ trend (computed: `0/54` LOO `HIGHRES` nulls exceed, `0/63` GCE doppelgängers exceed, multi-epoch `ESPRESSO` persistence, `FEROS` bulk offset confirmation); **unresolved / tentative** as to physical origin, given the formal Bulk Earth $\chi^2$ rejection ($p = 3.5\times 10^{-36}$) and moderate Li tension (`1.9–2.9σ`).

## Left out
- The follow-up `ESPRESSO` observation of `TYC 6068` under `116.28NN.001` (`2026-04-02`, SNR `54.2/43.3`, public release `2027-04-02`) is proprietary and strictly excluded (`0` `ADP.2026*` files in pipeline).
- Earlier public `2025-02-25` and `2025-02-27` `114.27GE.001` epochs fall below the automated survey `SNR >= 50` floor and are audited separately in `tyc6068_multiepoch.csv` and co-added cleanly with `2025-03-30`.
- `HD 83386A/B` (Rank #8 on `FEROS`) exhibits a Li contrast (`ΔA(Li) = +1.38 dex`) but minimal Fe offset (`+0.014 dex`) and GCE-consistent $T_c$ (`z_GCE,LOO = +0.80σ`), so it is noted as a secondary non-refractory curiosity.

## Open questions
- What physical process explains the steep internal slope above `1250 K` (`+0.196 ± 0.021 dex/10^3 K`) alongside constant volatiles (`C, O, Na ~ 0`) and near-equal `Li` — early refractory dust depletion in the protoplanetary disk (Booth & Owen 2020), thermohaline-diluted refractory-rich accretion (Sevilla+22), or unmodeled non-LTE / radiative levitation in `Teff ~ 6200 K` stars?
- Independent `Be II 3131 Å` ultraviolet spectroscopy and non-LTE 3D atmospheric modeling are required to test light-element dilution cleanly.

## Reproduce
- Complete public repository (full pipeline `01`–`06_*.py`, `REPORT_ESO_HIGHRES_TWINS.md`, `fig1_differential_spectra_and_tc.png`, `fig2_controls_and_li_be.png`, and line lists): https://github.com/rpinho/eso-planet-eating-twins-2026
- Standalone offline verification directly from the bundled derived CSV/JSON tables in this PR (Python 3 stdlib only):
  ```bash
  python3 findings/code/tyc-6068-twins/verify_tyc6068.py
  ```

## Corrections
- `2026-12-10`: Initial Skydex submission following clean-room blind audit, full `114.27GE.001` / `0109.A-9001(A)` / `61`-program ESO Phase 3 attribution audit, Bulk Earth $\chi^2$ goodness-of-fit test, and `±50 K` Li systematic assessment.
