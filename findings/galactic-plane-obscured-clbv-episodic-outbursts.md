---
id: galactic-plane-obscured-clbv-episodic-outbursts
name: "[GKM2010] MN81 + 3"
batch_count: 4
short_description: "Four unreported 2014-2024 mid-IR episodic outbursts in obscured Galactic-plane cLBVs with calibrated occurrence rates"
claim: "A competing-model mid-infrared and optical census of Galactic-plane massive stars (235,700 Galactic-Centre VVVxNEOWISE star-yr, 2,320 NEOWISE confirmed-massive star-yr, and 9,900 optical Gaia DR4/ASAS-SN star-yr) identifies four previously unreported 2014-2024 episodic outbursts in obscured MIPSGAL-shell candidate luminous blue variables: vetted co-leads [GKM2010] MN81 (Beq/LBV?, ΔW1 = -0.86 mag, ΔW2 = -0.88 mag, M3 ΔBIC = +26.6) and [GKM2010] MN90 (SOFIA shell L ~ 10^5 L_sun, 2021-2023 outburst ΔW1 = -0.80 mag, M3 ΔBIC = +27.8), plus 2014-edge open leads [GKM2010] MN39 (ΔW1 = 1.53 mag) and [GKM2010] MN47 (ΔW1 = 1.52 mag)."
claim_type: new discovery
status: candidate
kind: variable-star
hunt: episodic-mass-ejections-massive-stars
moving: false
known_host: true
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
label: "galactic-plane-obscured-clbv-outbursts"
uat:
  - "Luminous blue variable stars"
  - "Circumstellar dust"
  - "Massive stars"
  - "Stellar mass loss"
  - "Infrared photometry"
credit:
  observed_by: "NASA WISE/NEOWISE-R, Spitzer GLIMPSE/MIPSGAL, ESO VISTA VVV/VIRAC2, 2MASS, UKIDSS GPS, ESA Gaia DR4, and ASAS-SN"
  measured_by: "Paradigma Discovery Well five-model multi-band episodic pipeline and independent forensic audit"
  found_by: "@SinatrasC, with Paradigma Discovery Well"
data:
  release: "NEOWISE-R Single Exposure (2014-2024), AllWISE (2010), Spitzer GLIMPSE/MIPSGAL, 2MASS, VVV/VIRAC2, Gaia DR4, and ASAS-SN v3"
  usage_rules: "Public archival survey catalogs (NASA/IPAC IRSA, ESO, ESA Gaia Archive, ASAS-SN); all derived tables and plots freely redistributable."
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: unwise
  figure: "findings/assets/galactic-plane-obscured-clbv-episodic-outbursts/figure.webp"
  figure_caption: "Four-panel discovery summary: (A) [GKM2010] MN81 20-year GLIMPSE/AllWISE/NEOWISE-R W1 and W2 light curve, M3 episodic fit, and W1-W2 color track showing the unsaturated 2015.24 eruption and exact return to 2010 quiescence; (B) [GKM2010] MN90 17-year flat baseline, isolated 2021-2023 outburst post-dating Arneson et al. (2018) SOFIA observations, and 2024 recovery; (C) 2014-edge open leads MN39 and MN47; (D) blind vs real-sky calibration scorecard and completeness-corrected Galactic-plane occurrence rates."
viewer_data:
  plot:
    mode: timeseries
    title: "[GKM2010] MN81 (Lead cLBV) — AllWISE 2010 + NEOWISE-R 2014-2024"
    x_label: "Year (UTC)"
    y_label: "Magnitude (Vega)"
    invert_y: true
    highlight_x: [2014.2, 2018.8]
    series:
      - label: "W1 (3.4 um)"
        color: "#1b4965"
        points:
          - [2010.400, 8.505, 0.025]
          - [2014.248, 8.090, 0.023]
          - [2014.741, 8.130, 0.015]
          - [2015.239, 7.665, 0.015]
          - [2015.731, 7.745, 0.033]
          - [2016.237, 7.928, 0.022]
          - [2016.714, 7.907, 0.020]
          - [2017.241, 8.020, 0.015]
          - [2017.701, 8.318, 0.015]
          - [2018.239, 8.379, 0.015]
          - [2018.688, 8.191, 0.015]
          - [2019.243, 8.266, 0.025]
          - [2019.693, 8.444, 0.015]
          - [2020.241, 8.368, 0.033]
          - [2020.690, 8.468, 0.015]
          - [2021.238, 8.507, 0.016]
          - [2021.687, 8.480, 0.015]
          - [2022.243, 8.399, 0.017]
          - [2022.692, 8.496, 0.017]
          - [2023.240, 8.529, 0.015]
          - [2023.689, 8.522, 0.015]
          - [2024.237, 8.458, 0.015]
      - label: "W2 (4.6 um)"
        color: "#c1121f"
        points:
          - [2010.400, 7.655, 0.025]
          - [2014.248, 7.200, 0.015]
          - [2014.741, 7.247, 0.015]
          - [2015.239, 6.785, 0.015]
          - [2015.731, 6.852, 0.036]
          - [2016.237, 6.972, 0.016]
          - [2016.714, 7.024, 0.015]
          - [2017.241, 7.120, 0.015]
          - [2017.701, 7.431, 0.015]
          - [2018.239, 7.554, 0.015]
          - [2018.688, 7.339, 0.015]
          - [2019.243, 7.397, 0.015]
          - [2019.693, 7.585, 0.015]
          - [2020.241, 7.533, 0.023]
          - [2020.690, 7.617, 0.015]
          - [2021.238, 7.656, 0.015]
          - [2021.687, 7.623, 0.015]
          - [2022.243, 7.558, 0.016]
          - [2022.692, 7.621, 0.015]
          - [2023.240, 7.666, 0.015]
          - [2023.689, 7.655, 0.015]
          - [2024.237, 7.603, 0.016]
coords:
  ra_deg: 278.431125
  dec_deg: -8.393139
  epoch_mjd: null
identifiers:
  - "[GKM2010] MN81"
  - "2MASS J18334346-0823353"
  - "WISEA J183343.47-082335.4"
  - "Gaia DR4 4156400209244873728"
  - "[GKM2010] MN90"
  - "2MASS J18455593-0308297"
  - "WISEA J184555.94-030829.6"
  - "[GKM2010] MN39"
  - "2MASS J16102654-5121253"
  - "[GKM2010] MN47"
  - "2MASS J16461734-4508478"
summary_rows:
  - label: "Mid-IR cLBV outbursts"
    value: "4 unreported 2014–2024 eruptions (2 leads + 2 edge leads)"
    dim: "MIPSGAL dust shells: MN81, MN90, plus 2014-edge MN39 & MN47"
  - label: "Vetted co-leads"
    value: "MN81 (ΔW1 = −0.86, 2015.2) & MN90 (ΔW1 = −0.80, 2022.7)"
    dim: "M3 ΔBIC +26.6 / +27.8 · W1↔W2 transfer +52.0/+27.4 · shift ≤ 0.057″"
  - label: "Calibrated rates"
    value: "0.99–2.87 × 10⁻³ star⁻¹ yr⁻¹ (Track B, k=2, 95% CI)"
    dim: "Track A GC < 1.47–4.24 × 10⁻⁵ (235,700 star-yr) · optical < 0.35–1.01 × 10⁻³"
  - label: "Calibration & audit"
    value: "Blind AUC 0.9956 (13/15 TPR, 0/15 FPR) · 0.0 leakage"
    dim: "Real-sky 5/5 Miras rejected; shell/SED vetting required alongside M3"
known_check:
  date: "2026-12-19"
  sources:
    - "1,316-source prior-art exclusion index (prior Skydex findings, Lucas+2024, Contreras Pena+2017)"
    - "SPICY YSO catalog, OGLE OCVS LPVs, and AAVSO VSX"
    - "SIMBAD, Mizuno+2010 MIPSGAL shells, Gvaramadze+2010, Flagey+2014, Arneson+2018"
    - "arXiv and OpenAlex literature search by coordinates and MN designations"
  result: "Zero matches in the 1,316-source exclusion index, VSX, SPICY, or OGLE. All four host shells were cataloged statically in Mizuno+2010 and Gvaramadze+2010 (plus pre-outburst spectroscopy for MN81 in Flagey+2014 and 2015-2016 SOFIA observations for MN90 in Arneson+2018); zero prior publications report their 2014-2024 mid-infrared eruptions."
reproduce:
  command: "python3 findings/code/galactic-plane-obscured-clbv-episodic-outbursts/reproduce.py"
  files:
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/reproduce.py"
      label: "Offline Python 3 stdlib verifier asserting photometry, M3 fits, Garwood rates, commitment integrity, and GC veto"
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/targets_summary.csv"
      label: "Frozen photometry, M3 model, cross-band holdout, centroid, rchi2, and parity table (4 survivors + 1 rejected control)"
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/lightcurves_frozen.json"
      label: "Visit-binned NEOWISE-R W1/W2, 2MASS/GLIMPSE/AllWISE/VIRAC baselines, and VVV 60-day bins"
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/modeling_experiment.json"
      label: "Sealed modeling-experiment/v1 bundle for lead candidate [GKM2010] MN81"
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/modeling_audit_receipt.json"
      label: "Automated modeling audit receipt recording cross-band transfer, zero leakage, and real-control calibration gap"
    - path: "findings/code/galactic-plane-obscured-clbv-episodic-outbursts/blind_unblind_summary.json"
      label: "Frozen-before-unblinding 30-target synthetic injection challenge scorecard and real-sky comparison"
  data_inputs: "Public NEOWISE-R, AllWISE, GLIMPSE/MIPSGAL, 2MASS, UKIDSS GPS, VVV/VIRAC2, Gaia DR4, and ASAS-SN v3 archives."
---

## Evidence

Episodic mass ejections in evolved massive stars are poorly bounded in the dusty Galactic plane, where optical surveys miss obscured hosts. We ran a two-track competing-model census contrasting an asymmetric episodic model (`M3`) against periodic pulsation (`M0`), periodic eclipses (`M1`), correlated damped random-walk noise (`M2`), and constant/step/spike nulls (`M4`): **Track A** screened `23,570` Galactic-Centre VVV/VIRAC2×NEOWISE stars (`235,700` star-yr), and **Track B** screened `1,830` confirmed Galactic-plane massive stars (`232` clean NEOWISE-R stars, `2,320` star-yr; `9,900` optical Gaia DR4/ASAS-SN star-yr). Four obscured MIPSGAL-shell candidate luminous blue variables (cLBVs) show previously unreported `2014–2024` mid-infrared outbursts:

1. **`[GKM2010] MN81` (Lead)** — Spectroscopically observed `Beq` (`LBV?`) star (Flagey et al. 2014) inside a `25″` `24 μm` shell (`MGE 023.4499+00.0820`). Unsaturated NEOWISE-R photometry (`W1=7.67–8.53`, `W2=6.79–7.67`) captures a `2014–2019` outburst peaking at `2015.24` (`ΔW1=-0.864`, `ΔW2=-0.881 mag`, `M3 ΔBIC=+26.63` vs `M4`). Post-2020 quiescence (`W1=8.480`, `W2=7.621`) matches AllWISE 2010 (`8.505/7.655`) within `0.02–0.03 mag`, with `0.036″` centroid stability, `rchi2<3` preserving `0.797/0.814 mag`, orbit-parity `r=0.915`, and cross-band holdout `W1↔W2 ΔBIC=+52.0/+50.6` (`3.53×/3.49×` RMSE gain, `0.0` leakage).
2. **`[GKM2010] MN90` (Co-Lead)** — Obscured cLBV inside a `34″–60″` dust shell (`L~10⁵ L☉`, `d≈4.8 kpc`, Arneson et al. 2018 SOFIA/FORCAST). After `17 yr` of flat quiescence across GLIMPSE 2004, AllWISE 2010, and NEOWISE `2014–2020`, an isolated `2021–2023` outburst (`ΔW1=-0.801`, `ΔW2=-0.718 mag`, `M3 ΔBIC=+27.76` vs `M2`, cross-band `+27.4/+26.9`) recovered in `2024` (`W1=7.46`, `W2=6.70`), post-dating Arneson et al. (2018) by `3–5 yr`. Mild peak saturation (`W1≈6.75`) adds `~0.10–0.15 mag` peak uncertainty, but `rchi2<3` preserves `0.644 mag` and both concealment widths pass.
3. **`[GKM2010] MN39` & `[GKM2010] MN47` (2014-Edge Open Leads)** — MIPSGAL-shell cLBVs peaking near NEOWISE's `2014.17` edge (`ΔW1=1.529/1.519`, `ΔW2=1.968/1.433 mag`, cross-band `+22.9/+30.2` and `+32.4/+39.3`). Both rose from AllWISE 2010 and VIRAC (`ΔKs=-0.70`, unsaturated `ΔJ=-0.71 mag` vs 2MASS), with `MN39` color evolution (`W1-W2: 2.21→1.80`) and `<0.08″` centroid stability, but remain open leads pending NIR spectra and because left-edge peaks cap NEOWISE-only `M3` (`MN47 ΔBIC=+5.73`).

## Measured

| Target (`2MASS`) | Tier | Peak | `ΔW1`/`ΔW2` | `M3 ΔBIC` | `W1↔W2` | Shift | `rchi2<3` | Parity `r` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `[GKM2010] MN81` (`J18334346-0823353`) | Lead | `2015.24` | `0.864`/`0.881` | `+26.63` | `+52.0`/`+50.6` | `0.036″` | `0.797` | `0.915` |
| `[GKM2010] MN90` (`J18455593-0308297`) | Co-Lead | `2022.70` | `0.801`/`0.718` | `+27.76` | `+27.4`/`+26.9` | `0.057″` | `0.644` | `0.774` |
| `[GKM2010] MN39` (`J16102654-5121253`) | Open Lead | `2014.17` | `1.529`/`1.968` | `+17.75` | `+22.9`/`+30.2` | `0.047″` | `1.383` | `0.969` |
| `[GKM2010] MN47` (`J16461734-4508478`) | Open Lead | `2014.18` | `1.519`/`1.433` | `+5.73` | `+32.4`/`+39.3` | `0.072″` | `1.196` | `0.956` |

All four have `0` affected epochs in Gaia DR4's `OBMT 2227.8–2242.6` (May 8–12, 2015; `G≥12.8`) window and `0.0` sentinel-corruption leakage.

## Inferred

Multi-year `0.8–2.0 mag` mid-IR brightenings (`FWHM≈2–6 yr`) inside `24 μm` circumstellar nebulae match S Doradus expansion or warm dust re-emission in obscured LBVs (`M_Ks≈-7.0` to `-9.0`, `A_V≈26–56` at `d≈4.8–6 kpc`). Under exact Garwood Poisson statistics with blind completeness (`C_blind=13/15=0.867`) and conservative real-sky completeness (`C_real=3/10=0.300`), Track B obscured massive-star mid-IR outbursts occur at `0.99 [0.12,3.59]×10⁻³` (`C_blind`) to `2.87 [0.35,10.38]×10⁻³` star⁻¹ yr⁻¹ (`C_real`, `k=2`; `1.99` to `5.75×10⁻³` for `k=4`, 95% CI). Track A Galactic-Centre massive-star ejections are bounded at `<1.47×10⁻⁵` (`C_blind`) or `<4.24×10⁻⁵` star⁻¹ yr⁻¹ (`C_real`, `k=0`, 95% UL), and Track B optical RSG/YHG Great Dimmings at `<3.49×10⁻⁴` or `<1.01×10⁻³` star⁻¹ yr⁻¹ (`k=0`).

## Confidence

Moderate-to-high for `MN81` and `MN90`; moderate for `MN39` and `MN47`. On a frozen `30`-target blind synthetic challenge (`15` dust-condensation ejections, `15` Miras/EBs/YSO-DRWs/artifacts), our pipeline achieved `13/15` TPR (`86.7%`, `13/13` for `ΔKs≥0.74 mag`), `0/15` FPR, and `ROC-AUC=0.9956`. On `27` unsaturated real-sky controls, it rejected `5/5` Miras (`0%` FPR) but showed a `56.7%` sim-to-real TPR gap (`3/10` clean positives) and light-curve degeneracy with R CrB (`2/4→0/4` after SED/host vetting) and eruptive YSOs (`3/5→2/5`; `3/17` FPR, separation `0.124<0.20`). Our automated modeling audit therefore flags `UNCALIBRATED_DIAGNOSTIC` for light-curve-only selection—alongside `MN81`'s `tau_d_max = 600 d` bound hit and `260 d` wide-mask concealment miss (`M0` norm RMSE `5.64` vs `M3` `8.11` across 3 masked peak visits, whereas co-lead `MN90` passes both `120 d` and `260 d` widths)—demonstrating that host shell/SED classification is mandatory alongside `M3`.

## Left out

Track A Galactic-Centre finalist `2MASS J17452590-2915489` (`M3 ΔBIC=+19.36`) was **forensically vetoed**: its VVV dimming came from `n=2` epochs in `2016` with `40%` neighbor shift; NEOWISE `W1` failed orbit parity (`+0.120 mag` offset); GLIMPSE `[3.6]` disagreed with AllWISE `W1` by `1.76 mag`; and Nuclear Disc extinction (`A_Ks=2.5–3.5`) yields AGB luminosity (`M_Ks≈-6.6` to `-7.5`). Six bright optical RSG/YHG finalists (`V0397 Cen`, `2MASS J12543600-6258077`, `V1239 Cep`, `IRAS 22306+5920`, `2MASS J18132226-1754156`, and `2MASS J18451684-0321146`) failed `M3` (`ΔBIC=-72.1` to `+3.7`) as continuous semi-regular/DRW noise.

## Open questions

Near-infrared `H/K`-band spectroscopy (`R≥2,000`) provides the decisive test: checking `Brγ`, `Fe II 1.688 μm`, `He I 2.058 μm`, and `Mg II` P Cygni emission in `MN90`, `MN39`, and `MN47`, and S Doradus spectral evolution in `MN81` since Flagey et al. (2014). Continued `3–5 μm` monitoring (NEO Surveyor / Roman) will track post-2024 recurrence.

## Reproduce

Run `python3 findings/code/galactic-plane-obscured-clbv-episodic-outbursts/reproduce.py` (Python 3 stdlib only, offline) to assert all photometry, Garwood rates, blind-challenge scores, commitment integrity, and the Galactic-Centre forensic veto.

## Corrections

None yet (initial submission `2026-12-19`).
