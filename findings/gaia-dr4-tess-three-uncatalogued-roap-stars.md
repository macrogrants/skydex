---
id: gaia-dr4-tess-three-uncatalogued-roap-stars
name: "Three Uncatalogued Magnetic Rapidly Oscillating Ap (roAp) Stars"
batch_count: 3
short_description: "Three uncatalogued magnetic roAp stars in Gaia DR4 + TESS, led by BD+20 2952's 6.62-min Kurtz dipole triplet"
claim: "A joint Gaia DR4 and TESS SPOC 2-minute search (1,802 stars screened) identifies three uncatalogued magnetic rapidly oscillating Ap (roAp) star candidates—BD+20 2952 (TIC 135170093, ν₀ = 217.530 d⁻¹, 6.62 min, Kurtz dipole triplet, Δa = +18.21 mmag, also an uncatalogued Ap star), HD 354944 (TIC 86496008, 128.355 d⁻¹, 11.22 min, coherent across 2 years in S54/S81, Δa = +13.43 mmag), and BD-20 3206 (TIC 179225467, Cycle 8 S100, 110.514 d⁻¹, 13.03 min, extreme Δa = +48.27 mmag)—all passing competing-model, bidirectional transfer, pixel-level TPF, zero-leakage, and prior-art audits."
claim_type: new discovery
status: candidate
kind: variable-star
hunt: atypical-chemical-abundances
moving: false
known_host: true
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
label: "gaia-dr4-tess-roap-trio"
uat:
  - "Rapidly oscillating Ap star"
  - "Ap stars"
  - "Chemically peculiar stars"
  - "Asteroseismology"
credit:
  observed_by: "ESA Gaia Mission (DR4) and NASA TESS Mission (SPOC 2-min light curves and TPFs)"
  measured_by: "Paradigma Discovery Well oblique-pulsator competing-model pipeline"
  found_by: "@SinatrasC, with Paradigma Discovery Well"
data:
  release: "Gaia DR4 (vari_classifier_result, XP sampled spectra, epoch photometry, astrometry) and TESS SPOC Sectors 1–109"
  usage_rules: "Public archival data (ESA Gaia Archive and NASA MAST); all derived tables and plots freely redistributable."
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: dss2
  figure: "findings/assets/gaia-dr4-tess-three-uncatalogued-roap-stars/figure.webp"
  figure_caption: "Four-panel discovery summary: (A) stacked high-frequency TESS amplitude spectra for BD+20 2952 (with dipole triplet inset), HD 354944 (S54/S81), and BD-20 3206; (B) independent TESS + Gaia DR4 RP rotational phase lock; (C) calibrated Gaia XP Maitzen Δa vs Teff separating magnetic Ap stars from normal controls and vetoed BD+69 80; (D) frozen M3_roAp competing-model score vs TPF pulsation offset across 31 real benchmarks/controls, 3 confirmed stars, 3 open leads, and 1 veto."
coords:
  ra_deg: 213.991018
  dec_deg: 19.548791
  epoch_mjd: null
identifiers:
  - "BD+20 2952"
  - "TIC 135170093"
  - "Gaia DR4 1239992521903395968"
  - "HD 354944"
  - "TIC 86496008"
  - "Gaia DR4 1807835645680086272"
  - "BD-20 3206"
  - "TIC 179225467"
  - "Gaia DR4 5475968678312908800"
summary_rows:
  - label: "Uncatalogued roAp stars"
    value: "3 confirmed (BD+20 2952, HD 354944, BD-20 3206)"
    dim: "From 1,802 Gaia DR4 + TESS SPOC 2-min stars (S1–S109)"
  - label: "Lead BD+20 2952"
    value: "ν₀ = 217.530 d⁻¹ (6.62 min), Kurtz dipole triplet"
    dim: "SNR 19.6 · ΔBIC +574.8 · Gaia XP Δa = +18.21 mmag · uncatalogued Ap"
  - label: "HD 354944 & BD-20 3206"
    value: "128.355 d⁻¹ (S54/S81) & 110.514 d⁻¹ (S100)"
    dim: "Δa = +13.43 & +48.27 mmag · Gaia DR4 RP rotation confirmed"
  - label: "Blind & real controls"
    value: "Real 9/10 TPR, 0/21 FP · Blind AUC 0.9097"
    dim: "0.0 leakage · TPF offsets 0.16–0.60 px · 3 open leads withheld"
known_check:
  date: "2026-12-19"
  sources:
    - "Holdsworth et al. (2021, 2024) TESS roAp catalogs"
    - "Balona (2022) TESS Ap/roAp catalog (J/MNRAS/510/5743)"
    - "Rolo et al. (2026) recent roAp survey"
    - "Renson & Manfroid (2009) Ap/Am/HgMn catalog"
    - "AAVSO VSX, CDS Sesame, arXiv, and OpenAlex"
  result: "Zero prior roAp or high-frequency pulsation reports for all three stars across all checked catalogs and literature corpora. BD+20 2952 carries only the generic automated Gaia DR3 variable-class import (ACV|roAm|roAp|SXARI) in AAVSO VSX with no reported high-frequency pulsation period, and is absent from Renson & Manfroid (2009) (listed only as A5V)."
reproduce:
  command: "python3 findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/reproduce.py"
      label: "Offline Python 3 stdlib verifier asserting all published metrics, controls, and blind ROC-AUC"
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/confirmed_roap_stars.csv"
      label: "Frozen photometry, Gaia XP Δa, M3 oblique-pulsator fits, TPF, and transfer table (N=3)"
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/open_leads_and_vetoes.csv"
      label: "Withheld open leads (N=3), vetoed impostor (N=1), and excluded Balona 2022 rediscoveries (N=3)"
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/benchmarks_and_controls.csv"
      label: "Real-sky calibration table: 10 known roAp benchmarks and 21 negative controls"
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/blind_unblinding_summary.json"
      label: "Frozen-before-unblinding 24-target synthetic challenge scorecard and sensitivity curve"
    - path: "findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/survey_funnel.json"
      label: "All-sky Gaia DR4 and TESS SPOC S1–S109 screening funnel counts"
  data_inputs: "Public Gaia DR4 tables/XP/epoch photometry and NASA MAST TESS SPOC 2-min light curves and TPFs."
---

## Evidence

Rapidly oscillating Ap (roAp) stars are strongly magnetic, chemically peculiar A/F stars pulsating in high-overtone acoustic modes (`60–350 d⁻¹`). Screening `1,802` Gaia DR4 chemically peculiar candidates and Cycle 5–8 Renson Ap stars with TESS SPOC 2-minute photometry (`Sectors 1–109`) using a frozen oblique-pulsator competing-model pipeline (`M3_roAp` vs rotational noise `M0`, δ Scuti cascade `M1a`, transient burst `M1b`, and blended-neighbor TPF `M2`) yields **three unanimous, previously uncatalogued roAp stars**:

1. **`BD+20 2952` (`TIC 135170093`)** — Flagship uncatalogued roAp **and uncatalogued Ap star** (absent from Renson & Manfroid 2009; `A5V` in SIMBAD). TESS S50 reveals a symmetric Kurtz oblique-pulsator **dipole triplet** at `ν₀ = 217.530 d⁻¹` (`6.62 min`, `A = 0.248 mmag`, `SNR = 19.6`, `ΔBIC_M3_M0 = +574.8`, `ΔBIC_sideband = +120.3`), split by `f_rot = 0.7248 d⁻¹` (`P_rot = 1.380 d`, independently confirmed in Gaia DR4 `G/BP/RP` epoch photometry with `RP p = 2.6×10⁻¹¹`), plus a second radial overtone at `212.353 d⁻¹` (`Δν = 5.18 d⁻¹`). It has `0` Gaia neighbors within `60″`, `RUWE = 1.004`, and calibrated Gaia XP Maitzen `Δa = +18.21 mmag` (`dep5200 = 5.95%`).
2. **`HD 354944` (`TIC 86496008`)** — Known `F0 Sr` Ap star (`Δa = +13.43 mmag`) showing exact multi-epoch coherent pulsation at `ν₀ = 128.355 d⁻¹` (`11.22 min`, `A = 0.156 mmag`, `SNR = 12.1`, `SAP 13.8`, `ΔBIC_M3_M0 = +149.5`, `ΔBIC_M3_M1 = +95.0`) across TESS `S54` and `S81` (`>2 yr` apart), with a dipole sideband (`f_rot = 0.0639 d⁻¹`, matching Gaia DR4's `0.0666 d⁻¹` double-wave fundamental, `ΔBIC_sideband = +16.5`) and bidirectional cross-sector transfer (`S54 ↔ S81`: `Δχ² = +245.0 / +204.4`).
3. **`BD-20 3206` (`TIC 179225467`)** — Known `FpSrCrEu` star with extreme Gaia XP `Δa = +48.27 mmag` (`dep5200 = 9.33%`, `3.0×` our known-roAp XP benchmark median `+16.07 mmag`). Cycle 8 `S100` reveals a coherent singlet at `ν₀ = 110.514 d⁻¹` (`13.03 min`, `A = 0.096 mmag`, `SNR = 8.7`, `ΔBIC_M3_M0 = +70.4`, `H1/H2 Δφ = 2.0°`), a second overtone at `107.541 d⁻¹` (`Δν = 2.97 d⁻¹`), and `f_rot = 0.1762 d⁻¹` (`P_rot = 5.676 d`) confirmed in Gaia DR4 `RP` (`p = 1.4×10⁻¹⁵`).

## Measured

| Star (TIC) | G / Teff | XP Δa | Sec | ν₀ (d⁻¹) / P | A (mmag) / SNR | ΔBIC (M0/M1) | Transfer Δχ² | TPF Δr |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `BD+20 2952` (`135170093`) | `9.51`/`7569K` | `+18.21` | `50` | `217.530`/`6.62m` | `0.248`/`19.6` | `+574.8`/`+129.6` | `+218.7`/`+273.4` | `0.60 px` |
| `HD 354944` (`86496008`) | `9.44`/`7313K` | `+13.43` | `54,81` | `128.355`/`11.22m` | `0.156`/`12.1` | `+149.5`/`+95.0` | `+245.0`/`+204.4` | `0.16 px` |
| `BD-20 3206` (`179225467`) | `9.75`/`7516K` | `+48.27` | `100` | `110.514`/`13.03m` | `0.096`/`8.7` | `+70.4`/`+9.8` | `+51.6`/`+46.4` | `0.47 px` |

All three have zero `10–60 d⁻¹` δ Scuti modes, survive `±0.15 d` momentum-dump masking, show `0` Gaia epochs in `OBMT 2227.8–2242.6`, and pass sentinel-corruption leakage checks (`max Δ = 0.0`).

## Inferred

Under Kurtz's oblique pulsator model, `(A₋₁ + A₊₁)/A₀ = tan i tan β` yields magnetic obliquity geometry `tan i tan β = 0.802` (`BD+20 2952`) and `0.529` (`HD 354944`), consistent with inclined kilo-Gauss dipolar fields. The `Δν = 5.18 d⁻¹` (`59.9 μHz`) and `2.97 d⁻¹` (`34.4 μHz`) spacings match consecutive radial overtones (`Δν` or `Δν/2`) in cool main-sequence Ap stars (`Teff ≈ 7300–7600 K`).

## Confidence

High. On `31` real archival stars, our frozen pipeline recovers `9/10` known roAp benchmarks (`90.0%` TPR, including Przybylski's Star `HD 101065`; sole miss `HD 60435` from sector-to-sector radial-order mode switching) with `0/21` false positives (`0.0%` FPR: `0/7` high-freq δ Sct, `0/6` α² CVn, `0/7` quiet A/F, `0/1` mid-δ Sct). On an independent `24`-target blind synthetic challenge cryptographically committed before unblinding, it achieved `11/12` (`91.7%`) TPR, `1/12` (`8.3%`) FPR, and `ROC-AUC = 0.9097` (sim-vs-real gap `ΔTPR = +0.017`, `ΔFPR = -0.083`). All perturbations (detrending, bounds, `SAP` vs `PDCSAP`) and wide-mask sideband concealment (`±0.15/±0.35 d⁻¹` on `BD+20 2952`) pass.

## Left out

Three model-gated **open leads** were withheld: `CD-41 8266` (`TIC 307314394`, Cycle 8 `S101+S102` transfer and disjoint TPF apertures ruling out its `59.4″` bright neighbor, but `ΔBIC = +18.4` / `SAP SNR = 4.99` below gate), `HD 113894` (`TIC 422332733`, magnetic Ap with `142.00 d⁻¹`, failed half-sector transfer), and `HD 180585` (`TIC 211473375`, marginal `30 ppm`, unresolved Gaia DR4 binary `fluxratio ≤ 0.50`, no XP). One impostor, `BD+69 80` (`TIC 352427094`), passed LC-only `M3` at `62.30 d⁻¹` but was **vetoed** as a chemically normal δ Scuti star (`Δa = -4.32 mmag`, dominant `59.785 d⁻¹` `SNR = 78.4` forest). Three blind rediscoveries of Balona (2022) roAp stars (`HD 62526`, `HD 47528`, `HD 125467`) were excluded as prior art.

## Open questions

High-resolution optical spectroscopy (`R ≥ 40,000`) provides a decisive falsifiable test. We predict: (1) `Nd III 6145 Å`, `Pr III 6160 Å`, and `Eu II 6645 Å` rare-earth excesses and Balmer core-wing anomalies in all three stars—confirming `BD+20 2952` as a new ApSrCrEu star; (2) mean magnetic field moduli `⟨B⟩ ~ 1–10 kG` (strongest in `BD-20 3206`); and (3) coherent recovery at `217.530`, `128.355`, and `110.514 d⁻¹` in future TESS sectors.

## Reproduce

Run `python3 findings/code/gaia-dr4-tess-three-uncatalogued-roap-stars/reproduce.py` (Python 3 stdlib only, offline) to recompute and assert all metrics, control rates, blind ROC-AUC, and funnel counts from the frozen tables.

## Corrections

None yet (initial submission `2026-12-19`).
