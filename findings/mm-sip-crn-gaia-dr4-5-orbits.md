---
id: mm-sip-crn-gaia-dr4-5-orbits
name: "5 Unmodeled Thin-Disk B8–A0 Gaia DR4 Orbits (MM-SIP-CRN)"
batch_count: 5
short_description: "Five unclaimed thin-disk B8–A0 Gaia DR4 binary orbits with APOGEE DR17 periastron drop on eccentric HD 282147"
subtitle: "Wave 5 MM-SIP-CRN batch · 5 KEEP_GOLD non_single_star = 0 orbits · ΔBIC_ast 90.9–495.7 · DR4 ap_hot/ap_xp [M/H] audit"
claim: "Batch catalog of five newly discovered, adversarially verified, 100% unclaimed Gaia DR4 non_single_star = 0 thin-disk B8–A0 binary orbits (TYC 6609-313-1, HD 291796, CD-41 4504, HD 282147, HD 315642; P = 153.25–1416.05 d, e = 0.106–0.604, a₀ = 0.302–0.911 mas, ΔBIC_ast = 90.9–495.7, drop-2 χ²_ν = 0.97–2.49, all passing LOYO 5/5–6/6 and clean bit-4/9 survival) identified by the multi-modal invariant MM-SIP-CRN pipeline alongside flagship BD-11 557. Includes eccentric HD 282147 (P = 153.25 d, e = 0.604), whose APOGEE DR17 VHELIO series (+4.48 to -25.35 km/s, drop -29.83 km/s in 11.09 d, matching Br11–13 -31.2 to -33.5 km/s) and joint DR17+Gaia fits (fixed-ω K = -14.27 ± 2.81 km/s; free-ω K = 15.89 ± 3.71 km/s, |Δω| = 9.54°) support the rapid periastron drop while Gaia-only RVs show weaker fixed-ω amplitude (-8.21 ± 3.26 [±6.11 scaled] km/s, ~2σ tension vs K_dark ~ 20–21 km/s; free-ω |Δω| = 68.55° fails LGO-CV), audits Gaia DR4 hot-star [M/H] origins (3 ap_hot ESP-HS + 2 ap_xp GSP-Phot whose ESP-HS Teff = 10,394–12,690 K reinforce thin-disk B8–A0 membership across |Z| = 4–253 pc, v_LSR = 8.1–18.7 km/s), and transparently logs four culled non_single_star = 1 prior-claim stars."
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
  figure_caption: "Sky-plane reflex orbits, phase-folded AL residuals, and Galactic kinematics vs Gaia DR4 [M/H] (ap_hot vs ap_xp) diagnostic for all five KEEP_GOLD unclaimed thin-disk B8–A0 Gaia DR4 non_single_star = 0 orbits. (a) TYC 6609-313-1 (P = 1191.5 d, ΔBIC = 495.7, LOYO 6/6, Z = +253 pc, 85 valid Gaia RVS epochs). (b) HD 291796 (P = 1416.1 d, ΔBIC = 384.3, thin-disk A0 astrometric binary, Z = -56 pc). (c) CD-41 4504 (P = 311.3 d, ΔBIC = 212.2, G = 8.98, Z = +4 pc, 11 valid Gaia RVS epochs). (d) HD 282147 (P = 153.3 d, e = 0.604, ΔBIC = 90.9, drop-2 χ²_ν = 0.97, APOGEE DR17 -29.83 km/s periastron drop). (e) HD 315642 (P = 1056.4 d, ΔBIC = 120.5, lower-tier Gold n = 34). (f) Galactic height |Z| vs v_LSR separating ap_hot (ESP-HS circles: TYC 6609-313-1, CD-41 4504, HD 315642) and ap_xp (GSP-Phot squares: HD 291796, HD 282147, whose ESP-HS Teff = 10,394 and 12,690 K reinforce thin-disk B8–A0 membership; only companion flagship BD-11 557 at Z = -2.41 kpc is thick-disk/halo)."
summary_rows:
  - label: batch catalog
    value: "5 KEEP_GOLD thin-disk B8–A0 orbits"
    dim: "All non_single_star = 0 · 0/5 prior claims · 4 nss = 1 stars culled & logged"
  - label: lead astrometry
    value: "TYC 6609-313-1 (ΔBIC_ast = 495.7)"
    dim: "P = 1191.52 d · e = 0.211 · a₀ = 0.651 mas · LOYO 6/6 · 85 Gaia RVS (K = +2.9 ± 3.8)"
  - label: eccentric RV drop
    value: "HD 282147 (P = 153.25 d, e = 0.604)"
    dim: "DR17 drop -29.83 km/s in 11.09 d · Joint fixed-ω K = -14.27 ± 2.81 (free-ω |Δω| = 9.54°)"
  - label: long-period A0
    value: "HD 291796 (P = 1416.05 d, ΔBIC = 384.3)"
    dim: "Thin-disk A0 binary · 12 DR17 VHELIO span 16.57 km/s (DR16 triple claim retracted)"
  - label: bright midplane
    value: "CD-41 4504 (G = 8.98, P = 311.28 d, 11 RVS)"
    dim: "Z = +4 pc · ΔBIC = 212.2 · HD 315642 lower-tier Gold (n = 34, P = 1056.45 d)"
  - label: DR4 [M/H] audit
    value: "3 ap_hot (ESP-HS) + 2 ap_xp (GSP-Phot)"
    dim: "All 5 have thin-disk kinematics (|Z| = 4–253 pc, v_LSR = 8.1–18.7 km/s; ESP-HS 10.4–12.7 kK)"
reproduce:
  command: "python3 -I findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py"
  files:
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py
      label: "Pure Python 3 stdlib clean-room verifier (5x 9p Thiele-Innes refits, HD 282147 fixed/free-ω & LGO-CV, HD 291796 DR17 span, TYC 85 RVs, CD-41 11 RVs, ap_origin, P_perp proof)"
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/catalog.csv
      label: "Complete 62-column audited catalog for all 5 KEEP_GOLD thin-disk B8–A0 orbits (with explicit ap_origin, GSP-Phot, and ESP-HS columns)"
    - path: findings/code/mm-sip-crn-gaia-dr4-5-orbits/summary.json
      label: "Full transit-level astrometry, audited APOGEE DR17 VHELIO + Gaia RVS + GALAH arrays, ap_origin breakdown, MM-SIP-CRN benchmark, and 4 killed nss=1 stars"
  repo: null
  data_inputs: "ESA Gaia DR4 Golden Sample CDN Parquet chunks (EpochAstrometry, EpochRv via OffsetIndex HTTP Range slicing; 1.096 GB campaign transfer), ESA Gaia DR4/DR3 TAP (29 NSS/binary/variability tables; astrophysical_parameters / ap_origin), SDSS/APOGEE DR17 (VizieR III/286/allvis VHELIO & apVisit Brackett lines), GALAH DR4, LAMOST MRS, CDS SIMBAD and VizieR (Skiff MK, 2MASS, AllWISE, GALEX, binary/variable catalogs), NASA Exoplanet Archive."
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
reported_to: "Zenodo preprint: Concept DOI https://doi.org/10.5281/zenodo.25203299 (Version 2 updated 2026-12-15)"
---

## Evidence

- **Multi-Modal `MM-SIP-CRN` discovery & zero-shortcut validation:** These five `KEEP_GOLD` orbits were discovered alongside flagship `KEEP_PLATINUM` `BD-11 557` (published separately under `bd-11-557`) by deploying our five-fold `MM-SIP-CRN` ensemble across three targeted Gaia DR4 discovery veins (`129` candidates ranked, `60` vetted within `1.096 GB` total network transfer, incorporating external multi-survey RV epochs from LAMOST MRS, APOGEE DR17, and GALAH DR4). `MM-SIP-CRN` pairs the astrometric scan-law null-space projector with an exact per-survey RV zero-point null-space projector `P_perp^{gamma_inst}` (shift-invariant to `< 2.5e-14 km/s` across `17/18` RV/cross-modal features; the single empirically calibrated cross-survey shift feature is audited separately and removing it slightly raises OOF ROC-AUC from `0.9440` to `0.9475`). On a leak-free five-fold benchmark of `185` real Gaia DR4 binaries and impostors, `MM-SIP-CRN` achieves full-epoch `ROC-AUC = 0.9440`, `PR-AUC = 0.8394`, `88.5%` hard-negative rejection at `90%` TPR, and sparse-epoch `ROC-AUC = 0.9478` (`15/16` blind recall on named Gaia BH1–BH26), without RV-availability or parallax shortcuts (`AUC = 0.9355` within RV-present stars; `0.9439` within RV-absent stars).
- **Independent astrometric confirmation & Gaia DR4 `[M/H]` provenance (`ap_origin`):** Independent archival re-extraction of `433` Gaia DR4 transits (`3,832` CCDs) by `@tjayasinghe` recovers all five astrometric periods, beating a five-parameter model in `26/27` held-out annual blocks. All five stars entered Vein A via `gaia_source.mh = -1.03` to `-2.96`, which initially suggested metal-poor halo binaries; checking `ap_origin` clarifies that **three values (`TYC 6609-313-1`, `CD-41 4504`, `HD 315642`) originate from `ap_hot` (`ESP-HS` `[Fe/H]`)** while **two (`HD 291796`, `HD 282147`) originate from `ap_xp` (`GSP-Phot` `[M/H]`)** — and notably `ESP-HS` assigns hot solar/super-solar solutions (`Teff = 10,394 K, [Fe/H] = +0.53` on `HD 291796`; `Teff = 12,690 K, [Fe/H] = +0.48` on `HD 282147`) that reinforce Skiff MK types (`A0`, `B8/9`) and cold thin-disk kinematics (`|Z| = 4–253 pc`, `v_LSR = 8.1–18.7 km/s`; panel (f)). Only companion flagship `BD-11 557` (`Z = -2.41 kpc`, `v_LSR = 71.3 km/s`) is genuinely thick-disk/halo.
- **Per-target astrometric & audited multi-survey RV diagnostics:**
  - `TYC 6609-313-1` (`ΔBIC_ast = 495.72`, `N_ast = 144`): exact PFOV/FFOV match (`1189.4 d`, `a₀ = 0.649 mas`, `ΔBIC = 214.9` vs `1195.1 d`, `a₀ = 0.647 mas`, `ΔBIC = 258.6`), `LOYO 6/6`, `LOTO max Δa₀ = 0.88%`, clean bit-4/9 `ΔBIC = 322.89`, `SIMBAD nbref = 0`. Now bundles all `85` valid Gaia DR4 single-transit RVS epochs (`median_err = 17.96 km/s`; fixed-`ω` `K = +2.9 ± 3.8 km/s`, consistent with `K_dark ~ 3.9–4.1 km/s`).
  - `HD 291796` (`ΔBIC_ast = 384.34`, `N_ast = 84`): solid PFOV/FFOV match (`1459.4 d`, `a₀ = 0.906 mas` vs `1392.2 d`, `a₀ = 0.939 mas`), `LOYO 5/5`, `LOTO max Δa₀ = 0.89%`, `ρ(ϖ, a₀) = +0.007`. Replacing erroneous v1 APOGEE DR16 (`III/284/allvis` `HRV`, `7.54–82.97 km/s`) with real APOGEE DR17 (`III/286/allvis` `VHELIO`, `12` visits) yields `10.98–27.55 km/s` (`16.57 km/s` span, `e_RV = 0.42–1.00 km/s`; `12/12` `SUSPECT_BROAD_LINES`, `10/12` `RV_SUSPECT`, `2/12` `RV_REJECT`), matching `@tjayasinghe`'s Br11 refit span (`21.75 km/s`). The v1 `75.4 km/s` swing and candidate hierarchical triple claim are retracted; `HD 291796` is reclassified as `THIN_DISK_A0_ASTROMETRIC_BINARY`.
  - `CD-41 4504` (`ΔBIC_ast = 212.15`, `N_ast = 75`, `G = 8.98`): exact PFOV/FFOV match (`310.0 d`, `ΔBIC = 99.2` vs `311.8 d`, `ΔBIC = 88.0`), `LOYO 5/5`, `LOTO max Δa₀ = 1.0%`. Dropping a single `7.3σ` outlier transit lowers `χ²_ν` from `3.30` to `2.42` (matching intra-CCD mean `2.00`). Gaia RVS epochs are deduplicated from `12` to `11` unique valid (`rv_validity_flag = True`) measurements (`median_err = 9.93 km/s`).
  - `HD 282147` (`ΔBIC_ast = 90.88`, `N_ast = 36`, `e = 0.6039`): exact PFOV/FFOV match (`154.1 d` vs `153.5 d`), `drop-2 χ²_ν = 0.97`, `LOYO 5/5`, `ρ(ϖ, a₀) = -0.027`. Replacing v1 DR16 values with real APOGEE DR17 `VHELIO` gives `+4.48, -25.35, -9.00, -20.41 km/s` (`e_RV = 1.29–1.71 km/s`, `4/4` `SUSPECT_BROAD_LINES + RV_SUSPECT`), confirming a rapid `-29.83 km/s` drop over `11.09 d` across periastron (`φ = 0.957 → 0.029`) that matches individual Brackett-line refits (`Br11–13`: `-31.2, -33.1, -33.5 km/s`) and the dark-companion astrometric prediction (`-33.5` to `-34.0 km/s`). On the `14` Gaia DR4 RVS epochs alone, the v1 spliced `K = 31.5 ± 8.8, Δω = 17.9°` claim is retracted: free-`ω` yields `K = 31.51 ± 8.81 km/s` at `ω_rv = 171.03°` (`|Δω| = 68.55°`, failing leave-group-out CV `91.8` vs `61.4` constant), while fixing `ω` to the astrometric orbit (`282.48°`) gives signed `K = -8.21 ± 3.26 km/s` (`± 6.11` residual-scaled, `~2σ` tension vs `K_dark ~ 20–21 km/s`). By contrast, APOGEE DR17 (`fixed-ω K = -15.01 ± 6.03`; free-`ω` `|Δω| = 8.96°`; `Br13` `fixed-ω K = -19.42 ± 1.53`, free-`ω` `|Δω| = 1.60°`) and the joint DR17+Gaia fits (`fixed-ω K = -14.27 ± 2.81`, free-jitter `ΔBIC_RV = +3.23`; free-`ω` `K = 15.89 ± 3.71`, `|Δω| = 9.54°`) all share the same negative orbital sign (`K < 0`).
  - `HD 315642` (`ΔBIC_ast = 120.45`, `N_ast = 34`): passes `LOYO 5/5`, fixed DR3/DR4 parallax stability (`< 4%`), and clean bit-4/9 survival (`ΔBIC = 71.46`); retained as lower-tier `KEEP_GOLD` with explicit small-`N` and noisy-RVS caveats below.

## Measured

### Complete 5-Orbit Batch Catalog (`5/5 KEEP_GOLD`, `0/5` Prior Claims, All `non_single_star = 0`)

| # | Common Name | Gaia DR4 `source_id` | RA (deg) | Dec (deg) | G | RUWE | Z (pc) | v_LSR (km/s) | `ap_origin` ([M/H]_Gaia / GSP / ESP) | N_ast | P ± σ_P (d) | e ± σ_e | a₀ ± σ_a₀ (mas) | i (°) | ϖ_orb (mas) | ΔBIC_ast | χ²_d2 | N_RV (Surveys) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `TYC 6609-313-1` | `5633897035266167936` | 143.435225 | -28.029107 | 10.80 | 1.94 | +253 | 18.1 | `ap_hot` (-1.43 / -0.54 / -1.43) | 144 | 1191.521 ± 5.134 | 0.2111 ± 0.0207 | 0.6514 ± 0.0114 | 48.83 | 1.1291 ± 0.0103 | 495.72 | 2.08 | 85 (Gaia RVS) |
| 2 | `HD 291796` | `3120434894647845504` | 98.484431 | +0.122749 | 10.65 | 3.69 | -56 | 8.1 | `ap_xp` (-2.96 / -2.96 / +0.53) | 84 | 1416.05 ± 19.04 | 0.3030 ± 0.0320 | 0.9114 ± 0.0101 | 87.46 | 1.1619 ± 0.0132 | 384.34 | 2.49 | 42 (12 DR17, 30 RVS) |
| 3 | `CD-41 4504` | `5524186390660139520` | 131.855572 | -42.475196 | 8.98 | 1.87 | +4 | 18.2 | `ap_hot` (-1.03 / -1.18 / -1.03) | 75 | 311.277 ± 0.747 | 0.1059 ± 0.0501 | 0.6086 ± 0.0176 | 83.52 | 2.2678 ± 0.0119 | 212.15 | 2.42 | 11 (Gaia RVS) |
| 4 | `HD 282147` | `171267357142946688` | 67.343113 | +31.122628 | 10.23 | 1.47 | -183 | 18.7 | `ap_xp` (-1.91 / -1.91 / +0.48) | 36 | 153.254 ± 0.337 | 0.6039 ± 0.0867 | 0.3022 ± 0.0272 | 58.33 | 1.1472 ± 0.0105 | 90.88 | 0.97 | 18 (4 DR17, 14 RVS) |
| 5 | `HD 315642` | `4052894147528113152` | 275.863703 | -26.085035 | 10.14 | 2.32 | -61 | 13.6 | `ap_hot` (-1.07 / -0.64 / -1.07) | 34 | 1056.445 ± 7.709 | 0.4358 ± 0.0487 | 0.7298 ± 0.0286 | 113.82 | 1.7335 ± 0.0163 | 120.45 | 2.30 | 10 (9 RVS, 1 GALAH) |

*Notes:* `[M/H]` provenance separates `gaia_source.mh` by `ap_origin`: `3 ap_hot` (`ESP-HS` `[Fe/H]`: `TYC 6609-313-1`, `CD-41 4504`, `HD 315642`) and `2 ap_xp` (`GSP-Phot` `[M/H]`: `HD 291796`, `HD 282147`, whose `ESP-HS` temperatures `10,394 K` and `12,690 K` and `[Fe/H] = +0.53, +0.48` reinforce thin-disk B8–A0 membership). `χ²_d2` is post-orbit astrometric reduced `χ²_ν` after dropping the top two outlier transits (raw values: `2.27, 2.91, 3.30, 1.55, 2.82`). Full 62-column parameters (including `teff_gaia_K`, `teff_gspphot_K`, `teff_esphs_K`, `vsini_esphs`, `ω`, `Ω`, `tp`, DR3/DR4 parallaxes, `ρ(ϖ, a₀)`, LOTO/LOYO/bit-4/9 metrics, GALEX magnitudes, and notes) are bundled in `catalog.csv`.

## Inferred

- **Thin-disk B8–A0 astrometric binaries (`TYC 6609-313-1`, `HD 291796`, `CD-41 4504`, `HD 315642`):**
  - `TYC 6609-313-1` (`d = 851 pc`, `Teff = 10,877 K`, `ap_hot`, `B9/A0`, `M1 ~ 2.0–2.5 M☉`): astrometric dark-companion mass floor `0.49 M☉` (`M2 ~ 0.49–1.4 M☉`); `85` valid Gaia RVS epochs (`median_err = 17.96 km/s`) yield fixed-`ω` `K = +2.9 ± 3.8 km/s`, consistent with `K_dark ~ 3.9–4.1 km/s`.
  - `HD 291796` (`d = 844 pc`, `Z = -56 pc`, Skiff `A0`, `ap_xp` `Teff = 7853 K` vs `ESP-HS` `10,394 K`, `[Fe/H] = +0.53`, `M1 ~ 2.0–2.4 M☉`): long-period `1416.05 d` thin-disk astrometric binary (`ΔBIC_ast = 384.3`, dark floor `0.61 M☉`). Reclassified from v1 candidate hierarchical triple after replacing DR16 (`III/284`) with DR17 (`III/286`) `VHELIO` (`10.98–27.55 km/s`, `16.57 km/s` span; all 12 visits flagged `SUSPECT_BROAD_LINES`, `10/12` `RV_SUSPECT`, `2/12` `RV_REJECT`).
  - `CD-41 4504` (`d = 431 pc`, `Z = +4 pc`, `Teff = 11,883 K`, `ap_hot`, `A0`, `M1 ~ 2.2–2.6 M☉`): bright Galactic-midplane astrometric binary with dark floor `0.60 M☉` (`M2 ~ 0.60–1.6 M☉`) and `11` valid Gaia RVS epochs.
  - `HD 315642` (`d = 589 pc`, `Teff = 11,708 K`, `ap_hot`, `A0`, `M1 ~ 2.3–2.8 M☉`): astrometric dark floor `0.45 M☉` (`M2 ~ 0.45–1.5 M☉`); noisy 9-epoch Gaia RVS + 1 GALAH epoch (`K = 20.5 ± 7.1 km/s`, `2.9σ`) is deliberately not over-interpreted for companion mass or light ratio.
- **Eccentric thin-disk binary with DR17 periastron drop (`HD 282147`):** Pairing Skiff MK type `B8/9`, `ESP-HS` `Teff = 12,690 K` (`[Fe/H] = +0.48`), and bright `GALEX FUV = 14.36 / NUV = 14.30` with `BP - RP = 0.624` and `GSP-Phot` `Teff = 6400 K`, `log g = 2.76` points to a reddened `B8/9` star or composite `B8/9 + F-giant` thin-disk binary (`d = 883 pc`, `Z = -183 pc`, `M1 ~ 2.1–2.7 M☉`, dark floor `1.09 M☉`). APOGEE DR17 `VHELIO` (`-29.83 km/s` in `11.09 d`), individual `Br11–13` line shifts (`-31.2` to `-33.5 km/s`), and joint DR17+Gaia fits (`fixed-ω K = -14.27 ± 2.81 km/s`; `free-ω K = 15.89 ± 3.71 km/s`, `|Δω| = 9.54°`) support the rapid eccentric periastron drop, while the smaller Gaia-only fixed-`ω` amplitude (`-8.21 ± 3.26 [± 6.11 scaled] km/s`) leaves a `~2σ` velocity tension relative to a fully dark companion (`K_dark ~ 20–21 km/s`), consistent with possible secondary light or broad-line RVS attenuation.

## Confidence

High confidence in orbital reality and zero prior claims across all `5/5` systems (`ΔBIC_ast = 90.9–495.7`, `LOYO 5/5–6/6`, independent `26/27` held-out annual block wins, clean bit-4/9 `ΔBIC = 49.2–322.9`, `|ρ(ϖ, a₀)| <= 0.277`), with explicit per-system caveats:

- **`HD 282147` Gaia-only vs APOGEE DR17 velocity tension:** While APOGEE DR17 `VHELIO` and `Br11–13` confirm the `-29.8` to `-33.5 km/s` periastron drop, all four APOGEE visits carry `SUSPECT_BROAD_LINES + RV_SUSPECT`, the `14` Gaia RVS epochs alone fail leave-group-out CV under free-`ω` (`91.8` vs `61.4` constant; `|Δω| = 68.55°`), and Gaia-only fixed-`ω` (`K = -8.21 ± 6.11` scaled) is `~2σ` below `K_dark ~ 20–21 km/s`. Dedicated optical RV monitoring across periastron is needed to establish exact spectroscopic confirmation and flux ratio.
- **`HD 291796` APOGEE DR16-to-DR17 retraction:** In v1, our script inadvertently queried VizieR `III/284/allvis` (APOGEE DR16 `HRV`) instead of `III/286/allvis` (DR17 `VHELIO`), producing an erroneous `75.4 km/s` swing. Under DR17 `VHELIO` (`10.98–27.55 km/s`, `16.57 km/s` span) with broad-line and suspect/reject flags, there is no strong evidence for an inner short-period orbit; only the `1416.05 d` astrometric binary is claimed.
- **Bright-star astrometric `χ²_ν`:** Raw `χ²_ν = 1.55–3.30` on these bright `G = 8.98–10.80` stars stems from mild bright-star CCD calibration underestimation (mean intra-CCD `χ² = 1.51–2.01`) plus `1–2` isolated outlier transits (`drop-2 χ²_ν = 0.97–2.49`).
- **Lower-tier Gold caveat on `HD 315642`:** Small clean transit count (`N_ast = 34`, `n_clean_b49 = 17`) leaves the preceding field-of-view split underconstrained on our clean subset (though all-AGIS FoV splits recover `1063` and `1052 d`), and its `2.9σ` RVS+GALAH signal is noisy (`med_err = 12.4 km/s`).
- **Companion nature unconstrained by pure astrometry:** Pure astrometry constrains only the photocentric semi-major axis `a₀` and cannot distinguish main-sequence companions from white dwarfs or compact inner binaries.

## Left out

- **Four Red-Team-Killed `non_single_star = 1` Prior-Claim Stars (Disclosed in Full):** Independent auditing culled `4/10` finalists from the parent `MM-SIP-CRN` campaign — one Vein A `PASS_GOLD` candidate and all three Vein C eROSITA bounded accelerators. Every culled star carried `non_single_star = 1` in Gaia DR4 (already published in `gaiadr4.nss_acceleration_astro`) AND failed independent orbital or spectroscopic checks:

| Gaia DR4 `source_id` | Name | Vein | `nss` | Pre-Audit | Independent Kill Diagnostics |
|---|---|---|---:|---|---|
| `1825092137108591104` | `Gaia DR4 1825092137108591104` | A | 1 | `PASS_GOLD` | Prior claim in `gaiadr4.nss_acceleration_astro` (`JerkColour`, `sig = 27.69`, `gof = 13.79`); fails PFOV/FFOV split (`1752.8 d, a₀ = 0.370 mas` vs `3562.4 d, a₀ = 0.747 mas`; `1.03` cycles); no DR3 parallax; noisy hot-star RVS (`med_err = 22.0 km/s`); thin-disk B9/A0 (`Z = -14 pc`). |
| `5354101115913192960` | `V0545 Vel` (`TYC 8601-3383-1`) | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro` (`sig = 22.74`); known RS CVn (VSX & DR3 `RS`, `G_rms = 0.048 mag`, `P_rot = 15.65 d`); unconstrained `P = 2107 ± 1435 d`, `SNR_a0 = 0.98`, fixed-DR3 `ϖ` shifts `a₀` by `677%`, `LOYO 3/6`. |
| `3698298726865928192` | `ASAS J121929+0030.6` (`TYC 281-496-1`) | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro` (`sig = 42.23`); known variable (VSX `MISC`, `G_rms = 0.055 mag`, `P_rot = 1.44 d`); `P` pinned at `5500 d` bound (`SNR_a0 = 1.35`); all `10` LAMOST MRS RVs duplicated at one timestamp (`MJD = 58143.667`). |
| `3068577356437629952` | `Gaia DR3 3068577356437629952` | C | 1 | Bounded | Prior claim in `gaiadr4.nss_acceleration_astro` (`sig = 16.78`); known RS CVn (VSX & DR3 `RS`, `G_rms = 0.042 mag`, `P_rot = 8.49 d`, inner `7.72 d` RV orbit `K = 34.2 km/s`); `P` pinned at `5500 d` (`SNR_a0 = 2.33`), `LOYO 2/5`, PFOV `ΔBIC = 6.2`. |

- **Companion flagship `BD-11 557`:** The sole `KEEP_PLATINUM` high-latitude evolved A-giant discovery from the same `MM-SIP-CRN` campaign is published as a standalone entry under `bd-11-557`.

## Open questions

- **Optical periastron spectroscopy of `HD 282147` (`G = 10.23`):** High-resolution optical spectra sampling the `153.25 d` (`e = 0.604`) periastron passage will resolve the `~2σ` amplitude tension between APOGEE DR17 (`-15.0` to `-19.4 km/s`) and Gaia RVS (`-8.2 km/s`), test whether `HD 282147` is a reddened `B8/9` binary or a composite `B8/9 + F-giant` system, and measure the companion mass and flux ratio.
- **Companion mass & flux-ratio triage on `TYC 6609-313-1`, `HD 291796`, `CD-41 4504`, and `HD 315642`:** Bright optical magnitudes (`G = 8.98–10.80`) make all four straightforward targets for ground-based RV monitoring, atmospheric parameter confirmation (resolving `GSP-Phot` vs `ESP-HS` discrepancies), and speckle/AO imaging to separate main-sequence from white-dwarf companions.

## Reproduce

- **Companion preprint (Zenodo Preprint #22):** Nikhil Vinay Sharma (2026), *Multi-Modal Invariant Discovery of Unmodeled Gaia DR4 Binaries with MM-SIP-CRN: Flagship High-Latitude Evolved A-Giant BD-11 557 and Five Thin-Disk B8–A0 Orbits*, Zenodo Concept DOI https://doi.org/10.5281/zenodo.25203299 (Version 2 updated 2026-12-15).
- **Self-contained zero-dependency verification (`< 1 s`, Python 3 standard library only):**
  `python3 -I findings/code/mm-sip-crn-gaia-dr4-5-orbits/verify.py`
  Loads `catalog.csv` and `summary.json` and independently recomputes all `5/5` 9-parameter Thiele–Innes astrometric orbits, verifies thin-disk kinematics (`|Z| <= 253 pc`, `v_LSR <= 18.7 km/s`), exact CSV/JSON parity (including `n_rv_total`, `K_rv_kms`, `dBIC_rv`, `omega_mismatch_deg`), and explicit Gaia DR4 `ap_origin` attribution (`3 ap_hot` + `2 ap_xp`), verifies `HD 282147` DR17 `VHELIO` (`-29.83 km/s` drop in `11.09 d`), Gaia-only fixed-`ω` (`-8.21 ± 3.26 [±6.11 scaled]`) and free-`ω` (`31.51 ± 8.81`, `|Δω| = 68.55°`; LGO-CV `const = 61.4`, `fixed = 79.3`, `free = 91.8`), APOGEE DR17/Br13 (`|Δω| = 1.60°`) and joint DR17+Gaia (`fixed-ω -14.27 ± 2.81`; `free-ω 15.89 ± 3.71`, `|Δω| = 9.54°`), recomputes exact v2 fixed-`ω` free-jitter `ΔBIC_RV` on all 4 audited RV targets, verifies `HD 291796` DR17 `VHELIO` span (`16.57 km/s`) and reclassification to `THIN_DISK_A0_ASTROMETRIC_BINARY`, verifies `TYC 6609-313-1`'s `85` valid Gaia RVS epochs and `CD-41 4504`'s `11` deduplicated Gaia RVS epochs, verifies the `4`-star `non_single_star = 1` rejection ledger, and proves exact algebraic shift invariance (`< 1e-13 km/s`) and idempotence (`< 1e-14 km/s`) of `P_perp^{gamma_inst}`.

## Corrections

- 2026-12-15: incorporated independent audit corrections credited to Tharindu Jayasinghe (`@tjayasinghe`, follow-up `independent-epoch-and-velocity-tests`): (1) replaced erroneous APOGEE DR16 (`VizieR III/284/allvis` `HRV`) values on `HD 291796` (`7.54–82.97 km/s`) with real DR17 (`III/286/allvis` `VHELIO`, `10.98–27.55 km/s`, `16.57 km/s` span, `e_RV = 0.42–1.00 km/s`, `12/12` `SUSPECT_BROAD_LINES`, `10/12` `RV_SUSPECT`, `2/12` `RV_REJECT`), retracted the `75.4 km/s` swing and candidate hierarchical triple claim, and reclassified `HD 291796` to `THIN_DISK_A0_ASTROMETRIC_BINARY`; (2) replaced DR16 values on `HD 282147` with DR17 `VHELIO` (`+4.48, -25.35, -9.00, -20.41 km/s`, drop `-29.83 km/s` in `11.09 d` matching `Br11–13` `-31.2` to `-33.5 km/s`), retracted the spliced Gaia-only `K = 31.5 ± 8.8, Δω = 17.9°` claim, and reported both Gaia-only (`free-ω |Δω| = 68.55°`; LGO-CV `const = 61.4`, `fixed = 79.3`, `free = 91.8`; `fixed-ω K = -8.21 ± 3.26 [±6.11 scaled]`) and APOGEE DR17 (`fixed-ω -15.01 ± 6.03`, `Br13 -19.42 ± 1.53`, `free-ω |Δω| = 1.60°`) + joint DR17+Gaia (`fixed-ω -14.27 ± 2.81`; `free-ω 15.89 ± 3.71`, `|Δω| = 9.54°`) fits without fit-splicing; (3) corrected Gaia DR4 `[M/H]` provenance with explicit `ap_origin`, `GSP-Phot`, and `ESP-HS` columns (`3 ap_hot` `ESP-HS` + `2 ap_xp` `GSP-Phot` with `ESP-HS` `10,394` & `12,690 K` on `HD 291796` & `HD 282147`); (4) bundled `TYC 6609-313-1`'s `85` valid Gaia RVS epochs (`median_err = 17.96 km/s`, `fixed-ω K = +2.9 ± 3.8 km/s`) and deduplicated `CD-41 4504` from `12` to `11` valid Gaia RVS epochs; (5) upgraded `verify.py` and redrew `mm-sip-crn-gaia-dr4-5-orbits.webp`.
- 2026-12-14: initial submission of the five-orbit `MM-SIP-CRN` batch catalog (`5 KEEP_GOLD` unclaimed thin-disk B8–A0 Gaia DR4 `non_single_star = 0` orbits), documenting the hot-star `[M/H]` thin-disk kinematics discrepancy, disclosing all `4` red-team-killed `non_single_star = 1` prior-claim stars, and providing pure-stdlib clean-room verification.
