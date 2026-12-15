---
id: tess-transit-crn-16-validated-exoplanets
name: "TOI-6978.01 statistical validation"
batch_count: 16
short_description: "Statistical validation of 16 zero-overlap TESS exoplanet candidates, led by 0.97 R⊕ T = 7.56 TOI-6978.01 (HD 188559)"
subtitle: "11 KEEP_GOLD + 5 KEEP_MULTI across 15 hosts · Led by TOI-6978.01 (23.61 pc, FPP = 1e-6) · Live Gaia DR4 NSS = 0 (16/16) · 8 red-team excised"
claim: "Independent statistical validation (PRIOR_CANDIDATE_UPGRADE) of 16 previously unvalidated, zero-overlap TESS TOI and CTOI exoplanet candidates (11 KEEP_GOLD with FPP_M1 + 1σ < 0.015 and 5 KEEP_MULTI with FPP_M10 + 1σ < 0.015 across 15 unique host stars), led by the bright (T = 7.56), nearby (23.61 pc) Earth-sized (0.97–1.03 R⊕) K-dwarf candidate TOI-6978.01 (HD 188559; P = 9.126 d, FPP = 1e-6, NFPP = 0). All 16 pass correlated-noise vetting (Transit-CRN), multi-seed TRICERATOPS, an 8.0 R⊕ brown-dwarf radius ceiling, and live Gaia DR4 astrometry/IPD/RVS vetting (NSS = 0 for 16/16); all remain statistically validated candidates under official TOI/CTOI designations pending dynamical RV mass confirmation, and 8 red-team-excised or downgraded targets are transparently logged under Left out."
claim_type: confirmation
status: candidate
kind: exoplanet-statistical-validations
known_host: true
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"
viewer: figure
coords:
  ra_deg: 299.638248
  dec_deg: -54.937423
  epoch_mjd: null
identifiers:
  - "TOI-6978.01"
  - "HD 188559"
  - "HIP 98316"
  - "GJ 1247"
  - "TOI-6858.01"
  - "TOI-4096.01"
  - "TOI-3356.01"
  - "TOI-5274.01"
  - "TOI-6900.01"
  - "CTOI-101641905.02"
  - "TOI-4410.01"
  - "TOI-6543.01"
  - "TOI-7885.01"
  - "TOI-6864.01"
  - "TOI-6655.02"
  - "TOI-3485.01"
  - "TOI-699.01"
  - "TOI-6655.01"
  - "TOI-7504.01"
  - "TIC 320847025"
  - "TIC 201254754"
  - "TIC 272782321"
  - "TIC 229138584"
  - "TIC 356682805"
  - "TIC 140893722"
  - "TIC 101641905"
  - "TIC 280803800"
  - "TIC 390151888"
  - "TIC 43724768"
  - "TIC 25959926"
  - "TIC 304690618"
  - "TIC 394672497"
  - "TIC 149302744"
  - "TIC 110795273"
  - "Gaia DR4 6449124395465377920"
  - "Gaia DR4 4918267900777813504"
  - "Gaia DR4 1643108084900761728"
  - "Gaia DR4 4917856133673927424"
  - "Gaia DR4 1075005957430143488"
  - "Gaia DR4 4649856565324851328"
  - "Gaia DR4 4031919378256628352"
  - "Gaia DR4 4695749081145974912"
  - "Gaia DR4 6071334644028381312"
  - "Gaia DR4 3183749825054957056"
  - "Gaia DR4 62640521761230848"
  - "Gaia DR4 6433223400044059776"
  - "Gaia DR4 5839162215363809024"
  - "Gaia DR4 4757718827800055936"
  - "Gaia DR4 5612191232633991040"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: ["dss2", "unwise"]
  scale_label: '20" (lead TOI-6978.01 / HD 188559, d = 23.61 pc)'
  figure: "findings/assets/tess-transit-crn-16-validated-exoplanets.webp"
  figure_caption: "Summary of the 16 adversarially verified statistically validated TESS exoplanet candidates (11 KEEP_GOLD + 5 KEEP_MULTI across 15 hosts). Top left: 7-year phase-folded SPOC PDCSAP transit of flagship Earth-sized candidate TOI-6978.01 (HD 188559; T = 7.56, 23.61 pc, 0.97–1.03 R⊕, P = 9.126 d, FPP = 1e-6, Gemini-S/Zorro speckle, 32 archival 2004–2006 HARPS GTO spectra). Bottom left: period–radius distribution colored by Tmag relative to the 8.0 R⊕ brown-dwarf degeneracy ceiling (dashed line), highlighting TOI-6978.01, nearby M-dwarf super-Earth TOI-6858.01, and sole Euclid DR1 VIS survivor TOI-3356.01. Right: 4×4 gallery of phase-folded binned TESS transits for all 16 survivors (11 amber KEEP_GOLD, 5 teal KEEP_MULTI), including Planet Hunters TESS candidate CTOI-101641905.02."
summary_rows:
  - label: validated batch
    value: "16 candidates (11 GOLD + 5 MULTI)"
    dim: "15 hosts · PRIOR_CANDIDATE_UPGRADE · pending RV mass confirmation"
  - label: lead spotlight
    value: "TOI-6978.01 (HD 188559) · 0.97–1.03 R⊕"
    dim: "T = 7.56 · 23.61 pc · P = 9.126 d · FPP = 1e-6 · 32 archival HARPS"
  - label: Stage 1 benchmark
    value: "AUC 0.9456 · 0/25 (0.0%) FVR"
    dim: "50 targets (25 CP + 25 FP) at 2.25 px; 1/25 (4.0%) at Tmag-scaled"
  - label: live Gaia DR4
    value: "16/16 NSS = 0 · RUWE 0.940–1.058"
    dim: "0 hidden SB1/NSS binaries · IPD multi-peak = 0 (16/16)"
  - label: red-team audit
    value: "8/24 excised or downgraded"
    dim: "1 artifact · 2 active scoops · 2 >8 R⊕ BD ceiling · 1 DR4 binary · Euclid bug fixed"
reproduce:
  command: "python3 -I findings/code/tess-transit-crn-16-validated-exoplanets/verify.py"
  files:
    - path: findings/code/tess-transit-crn-16-validated-exoplanets/verify.py
      label: "Pure Python 3 stdlib clean-room verifier (16-row CSV<->JSON parity, Stage 1 50-target AUC/FVR recomputation, locked Transit-CRN/TRICERATOPS/DR4/BD/Euclid gates, funnel arithmetic)"
    - path: findings/code/tess-transit-crn-16-validated-exoplanets/catalog.csv
      label: "Locked 16-row machine-readable catalog of ephemerides, stellar parameters, Transit-CRN metrics, FPP/NFPP, live Gaia DR4 astrometry/RVS, ESO archive notes, and caveats"
    - path: findings/code/tess-transit-crn-16-validated-exoplanets/summary.json
      label: "Complete locked master summary including all 50 Stage 1 calibration targets, discovery funnel, Euclid DR1 core-masking audit, 16 survivors with binned transits, and 8 red-team-excised targets"
  repo: null
  data_inputs: "Public NASA MAST TESS SPOC and MIT QLP light curves (Sectors 1–109); ESA Gaia DR4 and DR3 TAP; ESA Euclid DR1 VIS mosaics; ExoFOP-TESS TOI/CTOI tables and archival speckle/AO contrast curves; NASA Exoplanet Archive; ESO Science Archive TAP."
credit:
  observed_by: "NASA TESS Mission (SPOC / MIT QLP / MAST), ESA Gaia DR4 & DR3, ESA Euclid DR1 (VIS), ESO Science Archive (HARPS/UVES), and archival ExoFOP speckle/AO/ground-based observers (Gemini-S/Zorro, Gemini-N/'Alopeke, Keck2/NIRC2, Palomar/PHARO, WIYN/NESSI, SOAR/HRCam, SAI, LCO, MUSCAT4, CHIRON, TRES)"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
  found_by: "Prior TESS TOI/CTOI discoverers credited per system (TESS Science Office; ExoFOP CTOI discoverer eisner / Planet Hunters TESS for CTOI-101641905.02; Montalto et al. 2020 for TOI-3356.01; prior unvalidated RAVEN vet_table entries in Lafarga et al. 2026 for TOI-4096.01 and TOI-3356.01); independently vetted and statistically validated by Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NASA TESS (SPOC / MIT QLP), ESA Gaia DR4 & DR3, ESA Euclid DR1 VIS, ExoFOP-TESS archival speckle/AO, ESO Science Archive"
  release: "Public MAST TESS Sectors 1–109; Gaia DR4 (2026-12-02) & DR3; Euclid DR1 (2026); ExoFOP-TESS (2026-12)"
  usage_rules: "Public non-embargoed archive data"
known_check:
  date: "2026-12-15"
  sources:
    - "NASA Exoplanet Archive (pscomppars and ps tables, 4,569 unique TICs)"
    - "ExoFOP-TESS (8,183 TOIs, unpromoted CTOIs, live observing notes, SG4 priority)"
    - "Lafarga et al. (2026) RAVEN val_table.csv (143 validated planets) and vet_table.csv"
    - "ESA Gaia DR4 TAP (gaia_source, nss_two_body_orbit, nss_acceleration_astro, nss_non_linear_spectro, vari_eclipsing_binary, all_source_rvs, gaia_exoplanet_candidates)"
    - "ESO Science Archive TAP (HARPS, ESPRESSO, UVES spectroscopic sweep)"
    - "CDS SIMBAD, arXiv, and Zenodo literature search"
    - "Skydex findings/*.md (1,112 existing entries)"
  result: "All 16 targets are prior TESS TOI/CTOI planet candidates (PRIOR_CANDIDATE_UPGRADE) with 0/16 prior statistical validation or confirmation claims in NASA Exoplanet Archive, Lafarga et al. (2026) val_table.csv, arXiv, Zenodo, or Skydex (1,112 existing entries) as of 2026-12-15. TOI-4096.01 and TOI-3356.01 appear only as unvalidated candidates in Lafarga et al. (2026) vet_table.csv; CTOI-101641905.02 is credited to Planet Hunters TESS (eisner); TOI-3356.01 was originally cataloged as a CTOI by Montalto et al. (2020). Two active professional follow-up overlaps (TOI-870.01 and TOI-7872.01) were excised under Left out."
reported_to: "Zenodo preprint (2026-12-15): Concept DOI https://doi.org/10.5281/zenodo.25241595 · Version 1 https://doi.org/10.5281/zenodo.25241596 (https://zenodo.org/records/25241596)"
---

## Evidence

This `batch_count: 16` confirmation entry upgrades **16 previously unvalidated, zero-overlap TESS TOI and CTOI planet candidates (`PRIOR_CANDIDATE_UPGRADE`)**—**11 `KEEP_GOLD` + 5 `KEEP_MULTI` across 15 unique host stars**—to formal statistical validation using an empirically calibrated correlated-noise vetter (`Transit-CRN`), multi-seed `TRICERATOPS`, archival speckle/AO imaging, `Euclid` DR1 VIS mosaics, and live `Gaia` DR4 astrometry/IPD/RVS vetting. Every system retains its official TOI/CTOI designation (no confirmed-planet letter suffixes pending RV mass confirmation), and original discovery/vetting credit is explicitly preserved for the TESS Science Office, ExoFOP CTOI discoverer `eisner` / Planet Hunters TESS (`CTOI-101641905.02`), Montalto et al. (2020) (`TOI-3356.01`), Lafarga et al. (2026) RAVEN `vet_table` (`TOI-4096.01`, `TOI-3356.01`), and archival speckle/AO observers.

- **Stage 1 empirical 50-target calibration (25 Confirmed Planets + 25 False Positives):** Before validating any candidate, the locked `Transit-CRN` + `TRICERATOPS` pipeline (`SNR_pdc >= 7.0`, `SNR_sap >= 5.0`, `LOTO_min >= 5.0`, `odd_even < 3.0σ`, `secondary < 3.0σ`, `centroid < 5.0σ`, `0/32` shifted null-phase exceedances, `>= 3` transits across `>= 2` sectors, `NFPP < 0.001`, `FPP_M1 + 1σ < 0.015`) was benchmarked on 25 CPs and 25 empirical FPs (11 NEB, 8 other FP, 3 centroid FP, 2 EB, 1 BEB):

| Calibration Configuration | `ROC-AUC` (`TRICERATOPS` / Combined) | Validated CPs (Overall / Isolated `NFPP < 0.001`) | Empirical False Validations (FVR) |
|---|---:|---|---|
| **Conservative `2.25 px` aperture (v1)** | **`0.9456` / `0.9440`** | `12/25` (`48%`) / `12/15` (`80%`) | **`0/25` (`0.0%`)** |
| `Tmag`-scaled aperture (v2) | `0.9296` / `0.9088` | `16/25` (`64%`) / `16/20` (`80%`) | `1/25` (`4.0%`; EB `TOI-133.01`, 4-sector odd–even miss) |

- **Combined Track 6A + 6B discovery funnel & five-check adversarial audit:** Starting from the full ExoFOP TOI (8,183 rows) and unpromoted CTOI tables with zero-overlap pre-screening against NASA Exoplanet Archive (`4,569` unique TICs), active SG4 RV targets, and `>= 3` logged spectra, we vetted **`271`** candidates (`108` Track 6A + `163` Track 6B). `Transit-CRN` rejected `136`, leaving `135` (`52 + 83`) for multi-seed `TRICERATOPS` and live `Gaia` DR4 vetting: `45` failed `NFPP >= 0.001`, `63` failed FPP gates, `2` hit numerical errors, and `1` failed initial DR4 checks, yielding `24` initial validations (`9` Track 6A + `15` Track 6B). An independent five-check Red-Team audit (live `Gaia` DR4 NSS/IPD/RVS, live ESO Science Archive TAP + ExoFOP/RAVEN prior-claim sweep, multi-planet sibling check, raw `Euclid` DR1 VIS saturated-core audit, and transit physics + `8.0 R⊕` brown-dwarf ceiling) excised or downgraded **`8/24`** targets (logged under `## Left out`), leaving the locked **16-candidate catalog (`11 KEEP_GOLD + 5 KEEP_MULTI`)**.

- **Lead spotlight — Earth-sized `TOI-6978.01` (`HD 188559` / `HIP 98316` / `GJ 1247`, `TIC 320847025`):**
  - **Bright nearby K3V host:** `T = 7.562`, `d = 23.61 pc`, `Teff = 4747 K`, `R* = 0.751 R☉`, `M* = 0.76 M☉`.
  - **7-year multi-sector transit coherence:** Across 4 TESS SPOC sectors spanning 7 years (Sectors 13, 27, 67, 105; BTJD 1661–4225), **`9/10` individual transits** show positive dips (`136–241 ppm`), folding at `P = 9.125814 d` into a flat-bottomed box transit (`D_fit = 156.1 ppm`, `T23/T14 = 0.85`, `dur = 3.173 h`, `dur/T14,max = 0.99`, `Rp = 0.97 R⊕` catalog / `1.03 R⊕` PDC, `Teq = 710 K`) with `SNR_pdc = 12.11`, `SNR_sap = 6.54`, `LOTO_min = 9.94`, `odd_even = 0.16σ`, `secondary = 0.26σ`, `centroid = 1.34σ`, and `0/32` null-phase exceedances (`empirical red Z = 5.42`).
  - **Imaging, live `Gaia` DR4 & archival HARPS GTO quietness:** Gemini-S/Zorro 562/832 nm speckle rules out companions to `Δm = 6.51` at `0.5"` and `7.34` at `1.17"`; live `Gaia` DR4 confirms a quiet single star (`RUWE = 1.024`, `NSS = 0`, `IPD_multi = 0`, `N_RVS = 52` epochs, `RV = 16.719 ± 0.117 km/s`, `χ² p = 0.488`; nearest DR4 neighbor at `2.41"` has `ΔG = 10.84`, max 50% eclipse dilution `23 ppm`). Multi-seed `TRICERATOPS` gives **`FPP_M1 = 1 × 10⁻⁶ ± 1 × 10⁻⁶`** (`+1σ = 3 × 10⁻⁶`) and **`NFPP = 0.0`**. Live ESO TAP finds **32 archival 2004–2006 HARPS GTO spectra** (`072.C-0488(E)`, `0.4 m/s` RV-quiet, plus 2 UVES spectra in 2009) and **zero TESS-era RVs (2018–2026)**, ruling out any stellar EB, brown dwarf, or giant planet while remaining fully compatible with a ~`1 M⊕` rocky planet (`K ≈ 0.37 m/s`).

## Measured

### Locked 16-Candidate Statistically Validated Catalog (`11 KEEP_GOLD + 5 KEEP_MULTI`, 15 Unique Hosts)

Full ephemerides, stellar parameters, DR4 RVS statistics, contrast-curve details, and per-target caveats are archived in `findings/code/tess-transit-crn-16-validated-exoplanets/catalog.csv` and `summary.json`. All 16 satisfy `null_exceed = 0`, `secondary_sigma < 1.75`, live `Gaia` DR4 `NSS = 0`, `IPD_multi = 0`, `NFPP < 0.001`, `Rp <= 8.0 R⊕` (catalog and PDC), and `prior_validation_claims = 0`.

| Candidate ID | Tier | TIC ID | `Tmag` | `d` (pc) | `P` (d) | `T0` (BJD) | `Rp` cat/PDC (`R⊕`) | `Teq` (K) | `SNR` P/S | `LOTO` | `OE / Cen` (σ) | `FPP_M1` (`FPP_M10`) | `NFPP` | `RUWE` (DR4) | Imaging / Provenance Note |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---|---|---:|---:|---|
| **`TOI-6978.01`** | `GOLD` | `320847025` | `7.56` | `23.61` | `9.125814` | `2458661.083459` | `0.97 / 1.03` | `710` | `12.1 / 6.5` | `9.94` | `0.16 / 1.34` | `1.0e-6 ± 1.0e-6` | `0` | `1.024` | HD 188559; Zorro speckle; 32 archival HARPS (04–06) |
| `TOI-6858.01` | `GOLD` | `201254754` | `11.83` | `61.15` | `3.302485` | `2460202.532610` | `1.74 / 1.99` | `664` | `10.1 / 10.0` | `8.78` | `0.83 / 0.74` | `2.04e-4 ± 3.3e-5` | `1.66e-4` | `1.058` | Early-M dwarf (`3634 K`); Zorro speckle + MUSCAT4 |
| `TOI-4096.01` | `GOLD` | `272782321` | `12.50` | `306.26` | `10.104511` | `2459836.287468` | `3.38 / 4.11` | `787` | `14.1 / 13.9` | `13.02` | `0.20 / 1.14` | `4.64e-4 ± 1.93e-4` | `0` | `0.984` | Keck2/NIRC2 AO + SAI; Lafarga+2026 `vet_table` only |
| `TOI-3356.01` | `GOLD` | `229138584` | `12.13` | `496.00` | `2.912245` | `2459136.464144` | `5.08 / 6.11` | `1602` | `14.3 / 13.5` | `12.41` | `0.18 / 1.18` | `6.93e-4 ± 8.46e-4` | `0` | `0.983` | Sole Euclid DR1 VIS survivor (`r_sat = 0.85"`) + SOAR; Montalto+2020; Lafarga+2026 `vet_table` |
| `TOI-5274.01` | `GOLD` | `356682805` | `13.13` | `245.86` | `6.131349` | `2459628.259748` | `4.78 / 4.68` | `757` | `11.7 / 11.1` | `10.08` | `1.07 / 0.00` | `9.02e-4 ± 1.17e-3` | `0` | `0.979` | Palomar/PHARO AO + SAI; 1 clean TRES recon |
| `TOI-6900.01` | `GOLD` | `140893722` | `11.59` | `121.12` | `13.922337` | `2458332.823317` | `1.72 / 2.30` | `583` | `9.0 / 8.9` | `7.64` | `0.28 / 1.63` | `1.01e-3 ± 5.35e-4` | `5.38e-4` | `0.977` | Zorro speckle; unbound `2.02"` bg star (`ΔG = 6.52`) in NFPP |
| `CTOI-101641905.02` | `GOLD` | `101641905` | `11.21` | `108.44` | `4.308140` | `2458904.577100` | `2.60 / 2.71` | `866` | `13.1 / 11.9` | `11.27` | `0.44 / 1.79` | `1.74e-3 ± 1.01e-3` | `0` | `1.006` | Gemini-N/'Alopeke speckle; Planet Hunters TESS CTOI (`eisner`) |
| `TOI-4410.01` | `GOLD` | `280803800` | `10.60` | `162.42` | `26.017910` | `2458335.665026` | `2.55 / 2.59` | `609` | `14.3 / 14.8` | `11.86` | `0.37 / 0.58` | `1.76e-3 ± 8.94e-4` | `0` | `0.940` | Zorro speckle; flat box (`T23/T14 = 0.85`) |
| `TOI-6543.01` | `GOLD` | `390151888` | `9.29` | `115.67` | `15.552370` | `2460067.846787` | `3.55 / 3.64` | `860` | `19.8 / 26.2` | `14.53` | `0.86 / 0.29` | `2.26e-3 ± 2.00e-3` | `2.0e-5` | `1.014` | TIC `contam = 4.13` ghost verified (`CROWDSAP = 0.912`); no speckle yet; `R* = 1.18 R☉` |
| `TOI-7885.01` | `GOLD` | `43724768` | `12.94` | `735.08` | `2.683005` | `2461043.132713` | `6.59 / 7.87` | `1683` | `21.3 / 21.3` | `20.16` | `0.37 / 0.95` | `4.79e-3 ± 3.83e-3` | `1.0e-5` | `0.994` | QLP-only; no speckle yet; RV mass limit needed for BD exclusion |
| `TOI-6864.01` | `GOLD` | `25959926` | `12.61` | `384.08` | `15.510658` | `2460255.849520` | `6.94 / 7.53` | `784` | `20.6 / 21.0` | `18.44` | `0.39 / 0.98` | `7.44e-3 ± 4.90e-3` | `0` | `1.006` | WIYN/NESSI speckle; QLP; RV mass limit needed for BD exclusion |
| `TOI-6655.02` | `MULTI` | `304690618` | `10.18` | `127.16` | `12.958774` | `2460836.183092` | `2.50 / 3.37` | `782` | `24.1 / 23.5` | `20.91` | `0.10 / 1.15` | `0.01164` (`0.00118`) | `4.0e-6` | `1.010` | 2-PC TOI system (with `.01`); 2 single-night HARPS scout |
| `TOI-3485.01` | `MULTI` | `394672497` | `9.62` | `56.88` | `11.841347` | `2459382.714016` | `2.21 / 2.73` | `638` | `22.1 / 21.9` | `18.80` | `2.48 / 0.63` | `0.02586` (`0.00265`) | `1.0e-6` | `0.965` | Near-2:1 2-PC TOI; odd/even verified non-EB (`912` vs `855 ppm`); 3 HARPS scout |
| `TOI-699.01` | `MULTI` | `149302744` | `9.81` | `193.29` | `14.801138` | `2460967.168587` | `2.40 / 3.19` | `1002` | `14.0 / 12.1` | `12.47` | `0.51 / 0.40` | `0.03623` (`0.00375`) | `2.4e-5` | `0.951` | 3-PC TOI (`.01/.02/.03`); SOAR + LCO + 1 CHIRON recon |
| `TOI-6655.01` | `MULTI` | `304690618` | `10.18` | `127.16` | `6.867122` | `2460843.981883` | `2.21 / 2.23` | `966` | `12.8 / 11.1` | `11.44` | `0.53 / 1.80` | `0.03708` (`0.00384`) | `2.0e-6` | `1.010` | Inner sibling of `TOI-6655.02`; 2 LCO transits; 2 HARPS scout |
| `TOI-7504.01` | `MULTI` | `110795273` | `10.40` | `117.20` | `9.471540` | `2460708.164893` | `2.97 / 3.04` | `795` | `17.6 / 18.6` | `15.08` | `0.21 / 1.35` | `0.04767` (`0.00498`) | `0` | `1.015` | 2-PC TOI (with `.02`); high `b ~ 0.92` (`dur/T14,max = 0.46`) + `5057 ppm` spots |

## Inferred

- **Radii & equilibrium temperatures:** Physical zero-albedo equilibrium temperatures (`Teq = Teff * sqrt(R* / (2a))`) and PDC-measured planetary radii (`Rp,PDC`) are derived from transit-masked local detrended TESS photometry paired with TIC v8.2 / `Gaia` DR3/DR4 host-star parameters; catalog radii (`Rp,cat`) are reported alongside `Rp,PDC` in `catalog.csv`.
- **Multiplicity boost (`KEEP_MULTI`):** For the five `KEEP_MULTI` candidates (`TOI-6655.02`, `TOI-3485.01`, `TOI-699.01`, `TOI-6655.01`, `TOI-7504.01`), each sibling was verified to be an active Planet Candidate (`PC`) with zero FP/EB/APC siblings, applying the conservative Lissauer et al. (2012) factor `M = 10`: `FPP_M10 = FPP_1 / [FPP_1 + 10 (1 - FPP_1)]`. Note `TOI-6655.02` already satisfies `FPP_M1 = 0.01164 < 0.015` in the mean prior to multiplicity boosting.
- **Brown-dwarf ceiling & RV mass confirmation:** Statistical validation constrains astrophysical blend probabilities under planetary-radius priors and does not constitute dynamical mass confirmation. All 16 candidates strictly obey `Rp <= 8.0 R⊕` in both catalog and PDC measurements; the two largest candidates (`TOI-7885.01` at `6.59 / 7.87 R⊕` and `TOI-6864.01` at `6.94 / 7.53 R⊕`) carry explicit caveats requiring RV mass upper limits to definitively exclude brown dwarfs.

## Confidence

**Computed statistical validation (all 16 remain statistically validated exoplanet candidates pending dynamical RV mass confirmation):**

- **Strengths:** Empirically calibrated pipeline (`ROC-AUC = 0.9456`, `0/25` false validations at `2.25 px`), 100% live `Gaia` DR4 astrometry/IPD/RVS clearance (`NSS = 0`, `RUWE = 0.940–1.058`, `IPD_multi = 0`), strict `0/32` shifted null-phase exceedances, `NFPP < 0.001` (`<= 5.38 × 10⁻⁴`), five-check adversarial red-team pruning (`24 -> 16`), and zero prior statistical validation claims across NASA Exoplanet Archive, Lafarga et al. (2026) `val_table.csv`, arXiv, Zenodo, and Skydex (`1,112` entries).
- **Explicit per-target caveats:**
  1. `TOI-6543.01` (`T = 9.29`, `R* = 1.18 R☉`) and `TOI-7885.01` (`d = 735 pc`, QLP-only) currently lack high-resolution speckle/AO imaging and rely on `Gaia` DR3/DR4 isolation plus `TRICERATOPS` background modeling; `TOI-6543.01`'s ExoFOP `contam = 4.13` was verified as a TIC v8.2 ghost artifact (real SPOC `CROWDSAP = 0.912`, nearest DR4 star `5.78"` at `ΔG = 7.34`).
  2. `TOI-7885.01` (`6.59 / 7.87 R⊕`) and `TOI-6864.01` (`6.94 / 7.53 R⊕`, QLP) remain `<= 8.0 R⊕` with quiet `Gaia` DR4 RVS (`std/err = 0.95` and `1.12`) ruling out stellar EBs, but warrant RV mass limits to fully exclude brown dwarfs.
  3. `TOI-6900.01` has an unbound distant `Gaia` DR4 background star at `2.02"` (`ΔG = 6.52`, parallax `0.32` vs `8.20 mas`) already modeled in `TRICERATOPS` (`NFPP = 5.38 × 10⁻⁴`).
  4. `TOI-3485.01` has `odd_even = 2.48σ` (inspected transit-by-transit against the `TOI-133.01` failure mode: odd median `912 ppm` vs even `855 ppm` across 7 transits, confirming no EB alternation); `TOI-7504.01` has a short transit duration (`dur/T14,max = 0.46`) implying high impact parameter `b ~ 0.92` or eccentricity alongside `5,057 ppm` rotational spot modulation.

## Left out

This `batch_count: 16` entry strictly includes ONLY the 16 red-team-approved survivors (`11 KEEP_GOLD + 5 KEEP_MULTI`). All **8 initial validations excised or downgraded by our independent five-check adversarial audit** (`24 -> 16`) are excluded from `catalog.csv` and transparently logged below (and archived in `summary.json`):

| Candidate ID | Track | `Tmag` | `P` (d) | `Rp` cat/PDC (`R⊕`) | Initial `FPP_M1` | Red-Team Verdict | Independent Adversarial Excision / Downgrade Reason |
|---|---|---:|---:|---|---:|---|---|
| `CTOI-156138731.01` | 6B | `10.53` | `1.329` | `4.00 / 2.06` | `0.000834` | `KILL_ARTIFACT` | Duration `3.60 h = 1.57 T14,max`; local linear detrending collapses depth to `41.8 ppm` (phase-0 bin `+8 ppm`); `secondary = 2.70σ`. |
| `TOI-870.01` | 6B | `10.78` | `22.038` | `2.33 / 2.11` | `0.000144` | `KILL_ACTIVE_SCOOP` | Hidden ESO Science Archive TAP sweep exposed **14 unlogged VLT/ESPRESSO RV spectra** (`109.2391.001`, `110.24AD.001`; PI: Grieves) + HST STELa campaign. |
| `TOI-7872.01` | 6B | `14.43` | `2.943` | `7.15 / 7.79` | `0.001861` | `KILL_ACTIVE_SCOOP` | Double fail: live ExoFOP note (`binnenfeld`, 2026-07-28) reports proprietary `Gaia` epoch-photometry validation + `Euclid` VIS saturated-core bug (masked `FPP = 0.0253`, `+1σ = 0.0493`). |
| `CTOI-207202468.01` | 6A | `11.11` | `10.508` | `2.36 / 2.15` | `0.005121` | `DOWNGRADE_CANDIDATE` | `Euclid` DR1 VIS saturated-core bug (`Δm = 6.83` at `0.275"` inside saturated core); masking `r < 0.85"` raises `FPP = 0.0560` (`+1σ = 0.0727`). Needs speckle/AO `< 0.85"`. |
| `CTOI-231015381.01` | 6A | `11.88` | `2.591` | `2.89 / 2.61` | `0.006018` | `DOWNGRADE_CANDIDATE` | `Euclid` DR1 VIS omitted `(0.85", 0.0)` anchor so `np.interp` fabricated `Δm = 4.22` at `0.50"`; proper anchoring raises `FPP = 0.0235` (`+1σ = 0.0265`). |
| `TOI-6865.01` | 6B | `12.79` | `2.447` | `4.74 / 5.09` | `0.005803` | `DOWNGRADE_CANDIDATE` | Unresolved sub-`0.1"` equal-mass binary: live `Gaia` DR4 `ipd_gof_harmonic_amplitude = 0.583`, CMD `ΔM_G = -0.75 mag` on a `4186 K` dwarf, inflated `R* = 0.88 R☉`, `NFPP = 0.00097`, `centroid = 2.06σ`. |
| `TOI-4163.01` | 6B | `12.49` | `21.562` | `7.76 / 9.96` | `0.000023` | `DOWNGRADE_CANDIDATE` | Genuine on-target transit (`T23/T14 = 0.90`), but `Rp,PDC = 9.96 R⊕ > 8.0 R⊕` brown-dwarf / late-M-dwarf degeneracy ceiling with zero RV mass limit. |
| `TOI-5612.01` | 6B | `13.11` | `7.131` | `7.99 / 8.85` | `0.004053` | `DOWNGRADE_CANDIDATE` | Genuine on-target transit (`T23/T14 = 0.75`), but `Rp,PDC = 8.85 R⊕ > 8.0 R⊕` brown-dwarf / late-M-dwarf degeneracy ceiling with zero RV mass limit. |

- **`Euclid` DR1 VIS saturated-core bug caught & fixed:** Auditing raw `Euclid` DR1 VIS cutouts for all 4 `Euclid`-validated initial candidates revealed that masking only exact zeros (`img != 0.0`) left partially saturated core pixels (`r < 0.85"`) on bright stars (`T = 11.1–14.4`) unmasked, fabricating spurious inner contrast (`Δm = 4.1–6.8 mag` at `0.275"`), while `CTOI-231015381.01` lacked an explicit `(0.85", 0.0)` anchor. Enforcing strict `r_sat = 0.85"` core masking with an explicit `(0.85", 0.0)` zero-contrast anchor (patched in our contrast-curve code) pushed `CTOI-207202468.01`, `CTOI-231015381.01`, and `TOI-7872.01` above `FPP = 0.015`, leaving **`TOI-3356.01`** as the **sole honest `Euclid` DR1 VIS survivor** (`FPP = 0.000693 ± 0.000846`, `+1σ = 0.001538`, independently reinforced by archival SOAR/HRCam speckle imaging).

## Open questions

- **Extreme-precision RV mass confirmation of flagship `TOI-6978.01` (`HD 188559`):** At `T = 7.56` and `23.61 pc`, an Earth-mass planet at `P = 9.126 d` induces `K ≈ 0.37 m/s`, making `TOI-6978.01` a high-priority target for VLT/ESPRESSO or HARPS mass confirmation—and the 32 archival 2004–2006 HARPS GTO spectra provide a 20-year baseline for long-period companion checks.
- **High-resolution speckle/AO imaging & RV mass upper limits:** Speckle/AO imaging for `TOI-6543.01` and `TOI-7885.01` (and `< 0.85"` ground-based speckle for downgraded `Euclid` targets `CTOI-207202468.01` and `CTOI-231015381.01`), plus RV mass upper limits for the two `6.6–7.9 R⊕` candidates (`TOI-7885.01`, `TOI-6864.01`) and downgraded `> 8 R⊕` candidates (`TOI-4163.01`, `TOI-5612.01`), will distinguish planetary from brown-dwarf companions.
- **What would refute a candidate:** Precision RV measurements detecting a stellar or brown-dwarf orbital semi-amplitude, or higher-resolution imaging/chromatic transit photometry localizing an eclipse to an unresolved sub-arcsecond companion.

## Reproduce

- **Companion preprint (Zenodo Preprint #24, 2026-12-15):** Nikhil Vinay Sharma (2026), *Statistical Validation of Sixteen Zero-Overlap TESS Exoplanet Candidates Using Correlated-Noise Vetting, Archival High-Resolution Imaging, Euclid DR1, and Live Gaia DR4 Astrometry*, Zenodo Concept DOI https://doi.org/10.5281/zenodo.25241595 · Version 1 https://doi.org/10.5281/zenodo.25241596 (https://zenodo.org/records/25241596).
- **Self-contained clean-room verification (`< 1 s`, 100% pure Python 3 standard library):**
  `python3 -I findings/code/tess-transit-crn-16-validated-exoplanets/verify.py`
  (or `cd findings/code/tess-transit-crn-16-validated-exoplanets && python3 -I verify.py`).
  Independently verifies strictly 16 validated rows (`11 KEEP_GOLD + 5 KEEP_MULTI` across 15 unique hosts) with exact `catalog.csv <-> summary.json` numerical parity and zero overlap with the 8 excised targets; recomputes Stage 1 50-target ROC-AUC (`0.9456` / `0.9440` at `2.25 px`; `0.9296` / `0.9088` at `Tmag`-scaled) and FVR (`0/25` and `1/25`) directly from raw calibration scores; checks every locked `Transit-CRN`, `TRICERATOPS`, `8.0 R⊕` ceiling, live `Gaia` DR4 `NSS = 0`, and `Euclid` DR1 core-masking (`r_sat >= 0.85"` on `TOI-3356.01`) gate; and validates funnel arithmetic (`271 -> 135 -> 24 -> 16`).

## Corrections

- 2026-12-15: Initial submission of the 16-candidate statistically validated TESS exoplanet batch (`11 KEEP_GOLD + 5 KEEP_MULTI` across 15 unique hosts), led by `TOI-6978.01` (`HD 188559`), framed honestly as statistically validated candidates (`PRIOR_CANDIDATE_UPGRADE`) using official TOI/CTOI designations pending RV mass confirmation, with full attribution of prior discoverers and transparent logging of all 8 red-team-excised or downgraded targets under `## Left out`.
