---
id: mm-sip-crn-gaia-dr4-5-orbits
name: "5 Unmodeled Thin-Disk B8–A0 Gaia DR4 Orbits (MM-SIP-CRN)"
batch_count: 5
short_description: "Five unclaimed thin-disk B8–A0 Gaia DR4 binary orbits including APOGEE+RVS periastron-confirmed HD 282147"
subtitle: "Wave 5 MM-SIP-CRN batch · 5 KEEP_GOLD non_single_star = 0 orbits · ΔBIC_ast 90.9–495.7 · GSP-Phot [M/H] trap exposed"
claim: "Batch catalog of five newly discovered, adversarially verified, 100% unclaimed Gaia DR4 non_single_star = 0 thin-disk B8–A0 binary orbits (TYC 6609-313-1, HD 291796, CD-41 4504, HD 282147, HD 315642; P = 153.25–1416.05 d, e = 0.106–0.604, a₀ = 0.302–0.911 mas, ΔBIC_ast = 90.9–495.7, drop-2 χ²_ν = 0.97–2.49, all passing LOYO 5/5–6/6 and clean bit-4/9 survival) identified by the multi-modal invariant MM-SIP-CRN pipeline alongside flagship BD-11 557. Includes APOGEE DR17 + Gaia RVS periastron-plunge confirmation across 9.1 cycles on eccentric HD 282147 (e = 0.604, +3.00 to -29.47 km/s) and candidate hierarchical triple HD 291796 (1416.1 d outer orbit + 75.4 km/s rapid APOGEE swings), exposes a Gaia DR4 GSP-Phot hot-star [M/H] template bias misclassifying thin-disk B8–A0 stars (|Z| = 4–253 pc, v_LSR = 8.1–18.7 km/s) as metal-poor halo stars, and transparently logs four culled non_single_star = 1 prior-claim stars."
claim_type: "new discovery"
status: reported
kind: astrometric-binary
known_host: true
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-14"
viewer: figure
coords:
  ra_deg: 143.435225
  dec_deg: -28.029107
  epoch_mjd: null
identifiers:
  - "TYC 6609-313-1"
  - "Gaia DR4 5633897035266167936"
  - "HD 291796"
  - "Gaia DR4 3120434894647845504"
  - "CD-41 4504"
  - "CPD-42 2941"
  - "Gaia DR4 5524186390660139520"
  - "HD 282147"
  - "BD+30 666"
  - "Gaia DR4 171267357142946688"
  - "HD 315642"
  - "CPD-26 6424"
  - "Gaia DR4 4052894147528113152"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: ["dss2", "legacy", "unwise"]
  scale_label: '10" (~8,510 AU at 851 pc; lead TYC 6609-313-1)'
  figure: "findings/assets/mm-sip-crn-gaia-dr4-5-orbits.webp"
  figure_caption: "Sky-plane reflex orbits, phase-folded AL residuals, and Galactic kinematics vs GSP-Phot [M/H] diagnostic for all five KEEP_GOLD unclaimed thin-disk B8–A0 Gaia DR4 non_single_star = 0 orbits. (a) TYC 6609-313-1 (P = 1191.5 d, ΔBIC = 495.7, LOYO 6/6, Z = +253 pc). (b) HD 291796 (P = 1416.0 d, ΔBIC = 384.3, candidate hierarchical triple, Z = -56 pc). (c) CD-41 4504 (P = 311.3 d, ΔBIC = 212.2, G = 8.98, Z = +4 pc). (d) HD 282147 (P = 153.3 d, e = 0.604, ΔBIC = 90.9, drop-2 χ²_ν = 0.97, APOGEE+RVS periastron plunge). (e) HD 315642 (P = 1056.4 d, ΔBIC = 120.5, lower-tier Gold n = 34). (f) Galactic height |Z| vs v_LSR colored by GSP-Phot [M/H], demonstrating that all five B8–A0 stars have cold thin-disk kinematics despite spurious hot-star GSP-Phot [M/H] = -1.03 to -2.96 (only companion flagship BD-11 557 at Z = -2.41 kpc is genuinely thick-disk/halo)."
summary_rows:
  - label: batch catalog
    value: "5 KEEP_GOLD thin-disk B8–A0 orbits"
    dim: "All non_single_star = 0 · 0/5 prior claims · 4 nss = 1 stars culled & logged"
  - label: lead astrometry
    value: "TYC 6609-313-1 (ΔBIC_ast = 495.7)"
    dim: "P = 1191.52 d · e = 0.211 · a₀ = 0.651 mas · LOYO 6/6 · nbref = 0"
  - label: RV periastron
    value: "HD 282147 (P = 153.25 d, e = 0.604)"
    dim: "4 APOGEE (+3.00 → -29.47 km/s) + 14 RVS (9.1 cycles later, K = 31.5 ± 8.8 km/s)"
  - label: candidate triple
    value: "HD 291796 (P = 1416.05 d, ΔBIC = 384.3)"
    dim: "12 APOGEE RVs swing 75.4 km/s in 1–2 d (inner SB1/SB2 vs A0 CCF noise)"
  - label: bright midplane
    value: "CD-41 4504 (G = 8.98, P = 311.28 d)"
    dim: "Z = +4 pc · ΔBIC = 212.2 · HD 315642 lower-tier Gold (n = 34, P = 1056.45 d)"
  - label: artifact exposed
    value: "GSP-Phot hot-star [M/H] = -1.03 to -2.96"
    dim: "All 5 have thin-disk kinematics (|Z| = 4–253 pc, v_LSR = 8.1–18.7 km/s; NOT halo)"
reproduce:
  command: "python3 -I findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py"
  files:
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py
      label: "Pure Python 3 stdlib clean-room verifier (5x 9p Thiele-Innes refits, HD 282147 periastron plunge, HD 291796 swing, P_perp proof, 4-star kill ledger)"
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/catalog.csv
      label: "Complete 56-column audited catalog for all 5 KEEP_GOLD thin-disk B8–A0 orbits"
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/summary.json
      label: "Full transit-level astrometry, multi-survey APOGEE/RVS/GALAH arrays, MM-SIP-CRN benchmark, GSP-Phot correction, and 4 killed nss=1 stars"
  repo: null
  data_inputs: "ESA Gaia DR4 Golden Sample CDN Parquet chunks (EpochAstrometry, EpochRv via OffsetIndex HTTP Range slicing; 1.096 GB campaign transfer), ESA Gaia DR4/DR3 TAP (29 NSS/binary/variability tables), SDSS/APOGEE DR17, GALAH DR4, LAMOST MRS, CDS SIMBAD and VizieR (Skiff MK, 2MASS, AllWISE, GALEX, binary/variable catalogs), NASA Exoplanet Archive."
credit:
  observed_by: "ESA Gaia mission (DR4, DR3); SDSS/APOGEE DR17; GALAH DR4; GALEX"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "ESA Gaia DR4, Gaia DR3, SDSS/APOGEE DR17, GALAH DR4"
  release: "Gaia DR4 (2026-12-02); Gaia DR3; APOGEE DR17; GALAH DR4"
  usage_rules: "Public archival data (ESA Gaia, SDSS/APOGEE, GALAH, CDS SIMBAD/VizieR, NASA Exoplanet Archive); no proprietary restrictions."
known_check:
  date: "2026-12-14"
  sources:
    - "ESA Gaia DR4 & DR3 TAP (all 29 NSS, binary, RV-orbit, acceleration, supplementary, exoplanet, resolved-pair, and variability tables; all 5/5 flagged non_single_star = 0)"
    - "CDS SIMBAD (0/5 prior binary, orbital, or companion designations; TYC 6609-313-1 has nbref = 0)"
    - "VizieR live CfA catalogs (WDS, SB9, ORB6, Kervella+22, Brandt HGCA, APOGEE Joker/SB2, El-Badry WB/NS, Shahaf AMRF, VSX, ASAS-SN, ZTF, TESS EB, Skiff MK)"
    - "NASA Exoplanet Archive, arXiv, Zenodo, NASA/ADS, and Skydex internal catalog"
  result: "0/5 prior orbital, binary, acceleration, or eclipsing-binary claims across all 29 Gaia tables and external archives as of 2026-12-14 (all 5/5 have non_single_star = 0). Four additional campaign finalists carrying non_single_star = 1 in gaiadr4.nss_acceleration_astro were caught and culled during adversarial auditing and are logged transparently under Left out."
reported_to: "Zenodo preprint (2026-12-14): Concept DOI https://doi.org/10.5281/zenodo.25203299 · Version 1 https://doi.org/10.5281/zenodo.25203300 (https://zenodo.org/records/25203300)"
---

## Evidence

- **Multi-Modal `MM-SIP-CRN` discovery & zero-shortcut validation:** These five `KEEP_GOLD` orbits were discovered alongside flagship `KEEP_PLATINUM` `BD-11 557` (published separately under `bd-11-557`) by deploying our five-fold `MM-SIP-CRN` ensemble across three targeted Gaia DR4 discovery veins (`129` candidates ranked, `60` vetted within `1.096 GB` total network transfer, incorporating `386` external multi-survey RV epochs from LAMOST MRS, APOGEE DR17, and GALAH DR4). `MM-SIP-CRN` pairs the astrometric scan-law null-space projector with an exact per-survey RV zero-point null-space projector `P_perp^{gamma_inst}` (shift-invariant to `< 2.5e-14 km/s` across `17/18` RV/cross-modal features; the single empirically calibrated cross-survey shift feature is audited separately and removing it slightly raises OOF ROC-AUC from `0.9440` to `0.9475`). On a leak-free five-fold benchmark of `185` real Gaia DR4 binaries and impostors, `MM-SIP-CRN` achieves full-epoch `ROC-AUC = 0.9440`, `PR-AUC = 0.8394`, `88.5%` hard-negative rejection at `90%` TPR, and sparse-epoch `ROC-AUC = 0.9478` (`15/16` blind recall on named Gaia BH1–BH26), without RV-availability or parallax shortcuts (`AUC = 0.9355` within RV-present stars; `0.9439` within RV-absent stars).
- **Independent adversarial audit & exposure of the Gaia DR4 GSP-Phot hot-star `[M/H]` artifact:** All five stars entered Vein A via Gaia DR4 GSP-Phot `[M/H] = -1.03` to `-2.96`, which initially suggested metal-poor halo binaries. Independent cross-checking of Skiff MK spectral types (`A0`, `B8/9`), effective temperatures (`Teff = 7853–11883 K` on 4/5 stars; bright GALEX UV on `HD 282147`), Galactic heights (`|Z| = 4–253 pc`), and cold LSR space motions (`v_LSR = 8.1–18.7 km/s`) proved that **all five are thin-disk B8–A0 stars** whose GSP-Phot `[M/H] < -1.0` values are a hot-star BP/RP spectrophotometric template artifact (panel (f) of the attached figure). Only companion flagship `BD-11 557` (`Z = -2.41 kpc`, `v_LSR = 71.3 km/s`) is genuinely thick-disk/halo.
- **Robustness across PFOV/FFOV splits, LOTO, LOYO, bit-4/9 clean transits, and multi-survey RVs:**
  - `TYC 6609-313-1` (`ΔBIC_ast = 495.72`, `N = 144`): exact PFOV/FFOV match (`1189.4 d`, `a₀ = 0.649 mas`, `ΔBIC = 214.9` vs `1195.1 d`, `a₀ = 0.647 mas`, `ΔBIC = 258.6`), `LOYO 6/6`, `LOTO max Δa₀ = 0.88%`, clean bit-4/9 `ΔBIC = 322.89`, `SIMBAD nbref = 0`.
  - `HD 291796` (`ΔBIC_ast = 384.34`, `N = 84`): solid PFOV/FFOV match (`1459.4 d`, `a₀ = 0.906 mas` vs `1392.2 d`, `a₀ = 0.939 mas`), `LOYO 5/5`, `LOTO max Δa₀ = 0.89%`, `ρ(ϖ, a₀) = +0.007`, paired with `12` high-SNR APOGEE DR17 RVs (`SNR = 69–149`) swinging `75.4 km/s` over `1–2 d` (`+42.1 km/s` in `2.0 d`, `+38.6 km/s` in `1.0 d` during MJD `56231–56264`).
  - `CD-41 4504` (`ΔBIC_ast = 212.15`, `N = 75`, `G = 8.98`): exact PFOV/FFOV match (`310.0 d`, `ΔBIC = 99.2` vs `311.8 d`, `ΔBIC = 88.0`), `LOYO 5/5`, `LOTO max Δa₀ = 1.0%`. Dropping a single `7.3σ` outlier transit lowers `χ²_ν` from `3.30` to `2.42` (matching intra-CCD mean `2.00`) and eliminates a spurious `460.8 d` residual periodogram peak.
  - `HD 282147` (`ΔBIC_ast = 90.88`, `N = 36`, `e = 0.6039`): exact PFOV/FFOV match (`154.1 d` vs `153.5 d`), `drop-2 χ²_ν = 0.97`, `LOYO 5/5`, `ρ(ϖ, a₀) = -0.027`. Four high-SNR APOGEE DR17 visits (`SNR = 190–254`, MJD `56993–57027`) caught the exact periastron velocity plunge (`+3.00 → -29.47 → -21.68 → -16.71 km/s` across phases `φ = 0.957 → 0.029 → 0.140 → 0.179`, dropping `32.47 km/s` in `11.1 d`), independently confirmed `9.1` orbital cycles later by `14` Gaia DR4 RVS epochs (`-30.11 km/s` at `φ = 0.081`, `K = 31.5 ± 8.8 km/s`, `Δω = 17.9°`).
  - `HD 315642` (`ΔBIC_ast = 120.45`, `N = 34`): passes `LOYO 5/5`, fixed DR3/DR4 parallax stability (`< 4%`), and clean bit-4/9 survival (`ΔBIC = 71.46`); retained as lower-tier `KEEP_GOLD` with explicit small-`N` and noisy-RVS caveats below.

## Measured

### Complete 5-Orbit Batch Catalog (`5/5 KEEP_GOLD`, `0/5` Prior Claims, All `non_single_star = 0`)

| # | Common Name | Gaia DR4 `source_id` | RA (deg) | Dec (deg) | G | RUWE | Z (pc) | v_LSR (km/s) | [M/H]_GSP* | N_ast | P ± σ_P (d) | e ± σ_e | a₀ ± σ_a₀ (mas) | i (°) | ϖ_orb (mas) | ΔBIC_ast | χ²_d2 | N_RV (Surveys) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `TYC 6609-313-1` | `5633897035266167936` | 143.435225 | -28.029107 | 10.80 | 1.94 | +253 | 18.1 | -1.43 | 144 | 1191.521 ± 5.134 | 0.2111 ± 0.0207 | 0.6514 ± 0.0114 | 48.83 | 1.1291 ± 0.0103 | 495.72 | 2.08 | 0 |
| 2 | `HD 291796` | `3120434894647845504` | 98.484431 | +0.122749 | 10.65 | 3.69 | -56 | 8.1 | -2.96 | 84 | 1416.05 ± 19.04 | 0.3030 ± 0.0320 | 0.9114 ± 0.0101 | 87.46 | 1.1619 ± 0.0132 | 384.34 | 2.49 | 42 (12 APOGEE, 30 RVS) |
| 3 | `CD-41 4504` | `5524186390660139520` | 131.855572 | -42.475196 | 8.98 | 1.87 | +4 | 18.2 | -1.03 | 75 | 311.277 ± 0.747 | 0.1059 ± 0.0501 | 0.6086 ± 0.0176 | 83.52 | 2.2678 ± 0.0119 | 212.15 | 2.42 | 12 (Gaia RVS) |
| 4 | `HD 282147` | `171267357142946688` | 67.343113 | +31.122628 | 10.23 | 1.47 | -183 | 18.7 | -1.91 | 36 | 153.254 ± 0.337 | 0.6039 ± 0.0867 | 0.3022 ± 0.0272 | 58.33 | 1.1472 ± 0.0105 | 90.88 | 0.97 | 18 (4 APOGEE, 14 RVS) |
| 5 | `HD 315642` | `4052894147528113152` | 275.863703 | -26.085035 | 10.14 | 2.32 | -61 | 13.6 | -1.07 | 34 | 1056.445 ± 7.709 | 0.4358 ± 0.0487 | 0.7298 ± 0.0286 | 113.82 | 1.7335 ± 0.0163 | 120.45 | 2.30 | 10 (9 RVS, 1 GALAH) |

*Notes:* `*[M/H]_GSP` is the biased Gaia DR4 GSP-Phot hot-star metallicity artifact (all five stars are thin-disk B8–A0 stars, NOT metal-poor halo stars). `χ²_d2` is post-orbit astrometric reduced `χ²_ν` after dropping the top two outlier transits (raw values: `2.27, 2.91, 3.30, 1.55, 2.82`). Full 56-column parameters (including `ω`, `Ω`, `tp`, DR3/DR4 parallaxes, `ρ(ϖ, a₀)`, LOTO/LOYO/bit-4/9 metrics, GALEX magnitudes, and notes) are bundled in `catalog.csv`.

## Inferred

- **Thin-disk B8–A0 astrometric binaries (`TYC 6609-313-1`, `CD-41 4504`, `HD 315642`):**
  - `TYC 6609-313-1` (`d = 851 pc`, `Teff = 10877 K`, `B9/A0`, `M1 ~ 2.0–2.5 M☉`): astrometric dark-companion mass floor `0.49 M☉` (`M2 ~ 0.49–1.4 M☉`, astrometry-only).
  - `CD-41 4504` (`d = 431 pc`, `Z = +4 pc`, `Teff = 11883 K`, `A0`, `M1 ~ 2.2–2.6 M☉`): bright Galactic-midplane astrometric binary with dark floor `0.60 M☉` (`M2 ~ 0.60–1.6 M☉`).
  - `HD 315642` (`d = 589 pc`, `Teff = 11708 K`, `A0`, `M1 ~ 2.3–2.8 M☉`): astrometric dark floor `0.45 M☉` (`M2 ~ 0.45–1.5 M☉`); noisy 9-epoch Gaia RVS + 1 GALAH epoch (`K = 20.5 ± 7.1 km/s`, `2.9σ`) is deliberately not over-interpreted for companion mass or light ratio.
- **APOGEE+RVS periastron-confirmed eccentric binary (`HD 282147`):** Pairing Skiff MK type `B8/9` and bright `GALEX FUV = 14.36 / NUV = 14.30` (`FUV - NUV = +0.06`) with `BP - RP = 0.624` and GSP-Phot `Teff = 6400 K`, `log g = 2.76` points to either a reddened `B8/9` star or a composite `B8/9 + F-giant` thin-disk binary (`d = 883 pc`, `Z = -183 pc`, `M1 ~ 2.1–2.7 M☉`, `M2 ~ 0.7–1.5 M☉`, dark floor `1.09 M☉`), with the `e = 0.604` periastron passage independently locked across `9.1` cycles by APOGEE DR17 and Gaia DR4 RVS.
- **Candidate hierarchical triple (`HD 291796`):** The rock-solid `1416.05 d` outer astrometric orbit (`ΔBIC_ast = 384.3`, `a₀ = 0.911 mas`) predicts only `K_dark,outer ~ 6.2 km/s` (`M1 ~ 2.0–2.4 M☉`, outer dark floor `0.61 M☉`), yet `12` high-SNR APOGEE DR17 epochs swing by `75.4 km/s` over `1–2 d` (`std = 20 km/s`) while `30` hot-star Gaia RVS epochs have `med_err = 12.2 km/s`. This strongly flags a **candidate hierarchical triple** (short-period inner SB1/SB2 orbiting inside the `1416 d` outer orbit), with broad-lined A0 APOGEE H-band CCF instability as the alternative hypothesis to test optically.

## Confidence

High confidence in orbital reality and zero prior claims across all `5/5` systems (`ΔBIC_ast = 90.9–495.7`, `LOYO 5/5–6/6`, clean bit-4/9 `ΔBIC = 49.2–322.9`, `|ρ(ϖ, a₀)| <= 0.277`), with explicit per-system caveats:

- **Bright-star astrometric `χ²_ν`:** Raw `χ²_ν = 1.55–3.30` on these bright `G = 8.98–10.80` stars stems from mild bright-star CCD calibration underestimation (mean intra-CCD `χ² = 1.51–2.01`) plus `1–2` isolated outlier transits (`drop-2 χ²_ν = 0.97–2.49`). Post-orbit 2D residual periodograms show no secondary astrometric orbit (`F = 1.28–2.43`) once the single `7.3σ` transit on `CD-41 4504` is removed.
- **Lower-tier Gold caveat on `HD 315642`:** Small clean transit count (`N_ast = 34`, `n_clean_b49 = 17`) leaves the preceding field-of-view split underconstrained (`PFOV n = 15` against `12` parameters gives `P = 1096 d, a₀ = 2.30 mas`, whereas `FFOV n = 19` matches cleanly at `P = 1055.2 d, a₀ = 0.728 mas, ΔBIC = 79.9`), and its `2.9σ` RVS+GALAH signal is noisy (`med_err = 12.4 km/s`).
- **APOGEE H-band CCF caveat on `HD 291796`:** Hot rapid-rotator `A0` stars have broad Brackett lines in APOGEE; optical spectroscopy is required to verify whether the `75.4 km/s` `1–2 d` swings reflect a true inner binary or H-band CCF instability.
- **Companion nature unconstrained by pure astrometry:** Except for the RV periastron confirmation on `HD 282147`, pure astrometry constrains only the photocentric semi-major axis `a₀` and cannot distinguish main-sequence companions from white dwarfs or compact inner binaries.

## Left out

- **Four Red-Team-Killed `non_single_star = 1` Prior-Claim Stars (Disclosed in Full):** Independent auditing culled `4/10` finalists from the parent `MM-SIP-CRN` campaign — one Vein A `PASS_GOLD` candidate and all three Vein C eROSITA bounded accelerators. Every culled star carried `non_single_star = 1` in Gaia DR4 (already published in `gaiadr4.nss_acceleration_astro`) AND failed independent orbital or spectroscopic checks:

| Gaia DR4 `source_id` | Name | Vein | `nss` | Pre-Audit | Independent Kill Diagnostics |
|---|---|---|---:|---|---|
| `1825092137108591104` | `Gaia DR4 1825092137108591104` | A | 1 | `PASS_GOLD` | Prior claim in `gaiadr4.nss_acceleration_astro` (`JerkColour`, `sig = 27.69`, `gof = 13.79`); fails PFOV/FFOV split (`1752.8 d, a₀ = 0.370 mas` vs `3562.4 d, a₀ = 0.747 mas`; `1.03` cycles); no DR3 parallax; noisy hot-star RVS (`med_err = 22.0 km/s`); thin-disk B9/A0 (`Z = -14 pc`). |
| `5354101115913192960` | `V0545 Vel` (`TYC 8601-3383-1`) | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro`; known RS CVn (VSX & DR3 `RS`, `G_rms = 0.048 mag`, `P_rot = 15.65 d`); unconstrained `P = 2107 ± 1435 d`, `SNR_a0 = 0.98`, fixed-DR3 `ϖ` shifts `a₀` by `677%`, `LOYO 3/6`. |
| `3698298726865928192` | `ASAS J121929+0030.6` (`TYC 281-496-1`) | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro`; known variable (VSX `MISC`, `G_rms = 0.055 mag`, `P_rot = 1.44 d`); `P` pinned at `5500 d` bound (`SNR_a0 = 1.35`); all `10` LAMOST MRS RVs duplicated at one timestamp (`MJD = 58143.667`). |
| `3068577356437629952` | `Gaia DR3 3068577356437629952` | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro`; known RS CVn (VSX & DR3 `RS`, `G_rms = 0.042 mag`, `P_rot = 8.49 d`, inner `7.72 d` RV orbit `K = 34.2 km/s`); `P` pinned at `5500 d` (`SNR_a0 = 2.33`), `LOYO 2/5`, PFOV `ΔBIC = 6.2`. |

- **Companion flagship `BD-11 557`:** The sole `KEEP_PLATINUM` high-latitude evolved A-giant discovery from the same `MM-SIP-CRN` campaign is published as a standalone entry under `bd-11-557`.

## Open questions

- **Optical multi-epoch spectroscopy of `HD 291796` (`G = 10.65`) and `HD 282147` (`G = 10.23`):** High-resolution optical spectra over a 1–5 night cadence on `HD 291796` will decisively confirm or rule out an inner short-period SB1/SB2 inside its `1416 d` outer orbit; optical/NIR spectroscopy of `HD 282147` will determine whether it is a reddened `B8/9` binary or a composite `B8/9 + F-giant` system and pin `M2`.
- **Companion mass & flux-ratio triage on `TYC 6609-313-1`, `CD-41 4504`, and `HD 315642`:** Bright optical magnitudes (`G = 8.98–10.80`) make all three straightforward targets for ground-based RV monitoring and speckle/AO imaging to measure `K_obs`, separate main-sequence from white-dwarf companions, and refine `HD 315642` with additional epochs.

## Reproduce

- **Companion preprint (Zenodo Preprint #22, 2026-12-14):** Nikhil Vinay Sharma (2026), *Multi-Modal Invariant Discovery of Unmodeled Gaia DR4 Binaries with MM-SIP-CRN: Flagship High-Latitude Evolved A-Giant BD-11 557 and Five Thin-Disk B8–A0 Orbits*, Zenodo Concept DOI https://doi.org/10.5281/zenodo.25203299 · Version 1 https://doi.org/10.5281/zenodo.25203300 (https://zenodo.org/records/25203300).
- **Self-contained zero-dependency verification (`< 1 s`, Python 3 standard library only):**
  `python3 -I findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py`
  Loads `catalog.csv` and `summary.json` and independently recomputes all `5/5` 9-parameter Thiele–Innes astrometric orbits, verifies thin-disk kinematics (`|Z| <= 253 pc`, `v_LSR <= 18.7 km/s`) and zero `METAL_POOR_HALO_BINARY` misclassifications, verifies `HD 282147`'s APOGEE+RVS periastron plunge across `9.1` cycles and `HD 291796`'s `75.4 km/s` APOGEE swing, verifies the `4`-star `non_single_star = 1` rejection ledger, and proves exact algebraic shift invariance (`< 1e-13 km/s`) and idempotence (`< 1e-14 km/s`) of `P_perp^{gamma_inst}`.

## Corrections

- 2026-12-14: initial submission of the five-orbit `MM-SIP-CRN` batch catalog (`5 KEEP_GOLD` unclaimed thin-disk B8–A0 Gaia DR4 `non_single_star = 0` orbits), explicitly documenting the Gaia DR4 GSP-Phot hot-star `[M/H]` artifact, disclosing all `4` red-team-killed `non_single_star = 1` prior-claim stars, and providing pure-stdlib clean-room verification.
