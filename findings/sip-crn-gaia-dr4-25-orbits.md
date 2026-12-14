---
id: sip-crn-gaia-dr4-25-orbits
name: "25 Unmodeled Gaia DR4 SIP-CRN Binary Orbits"
batch_count: 25
short_description: "25 red-team-verified Gaia DR4 non_single_star = 0 binary orbits from blind SIP-CRN deployment across 758,492 stars"
subtitle: "Wave 4 blind SIP-CRN catalog · 16 Platinum + 9 Gold · 2 flagship 3D Ast+RVS binaries · ΔBIC_ast 100.9–308.8"
claim: "Catalog of 25 newly discovered, adversarially verified, 100% unclaimed Gaia DR4 non_single_star = 0 astrometric and joint astrometric–spectroscopic binary orbits (16 Platinum, 9 Gold; P = 81.4–1151.3 d, e = 0.015–0.848, ΔBIC_ast = 100.9–308.8 vs 500-trial null max 27.2, χ²_ν = 0.65–2.96, spanning 11/12 HEALPix faces with Face 5 absent), identified blindly by the frozen Preprint #19 SIP-CRN ensemble across 758,492 scouted Golden Sample stars (402 scored within 1.9225 GB transfer, 35 initial eight-gate passers minus 10 red-team kills) and headlined by 3D joint Ast+RVS binaries Gaia DR4 6774562867873303040 (ΔBIC_joint = 323.6, M2 = 0.619 M☉ orbiting an R = 9.31 R☉ RGB giant) and 6170523890043734912 (ΔBIC_joint = 146.1, κ_phot = 0.785, ℓ = 8.3% luminous K/M dwarf)."
claim_type: "new discovery"
status: reported
kind: astrometric-binary
known_host: true
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-14"
viewer: data-plot
coords:
  ra_deg: 313.29181
  dec_deg: -39.86139
  epoch_mjd: null
identifiers:
  - "Gaia DR4 6774562867873303040"
  - "Gaia DR4 3964886797171450368"
  - "Gaia DR4 5468208226461585280"
  - "Gaia DR4 733344435768970752"
  - "Gaia DR4 4900723371690503680"
  - "Gaia DR4 4404908807991619328"
  - "Gaia DR4 1739236943408009856"
  - "Gaia DR4 1664069896126585984"
  - "Gaia DR4 135773369451035392"
  - "Gaia DR4 2416878397831633408"
  - "Gaia DR4 2488908091761540736"
  - "Gaia DR4 4378230635809942272"
  - "Gaia DR4 3567674512102184704"
  - "Gaia DR4 775032865812767744"
  - "Gaia DR4 1442042317674542464"
  - "Gaia DR4 687607432113782400"
  - "Gaia DR4 2416919457718810624"
  - "Gaia DR4 4396890344566557184"
  - "Gaia DR4 217370910487123456"
  - "Gaia DR4 3712452808768767744"
  - "Gaia DR4 6784455483225348992"
  - "Gaia DR4 6170523890043734912"
  - "Gaia DR4 3569289179287316608"
  - "Gaia DR4 3567441278198184832"
  - "Gaia DR4 3567049714619710720"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: ["dss2", "legacy", "unwise"]
  scale_label: '10" (~12,670 AU at 1,267 pc; flagship DR4 6774562867873303040)'
  figure: "findings/images/sip-crn-gaia-dr4-25-orbits.webp"
  figure_caption: "Wave 4 blind SIP-CRN catalog overview (25 red-team-verified Gaia DR4 non_single_star = 0 orbits: 16 Platinum, 9 Gold). Top left: sky-plane reflex orbit of flagship 3D binary Gaia DR4 6774562867873303040 (P = 897.70 d, e = 0.848, a₀ = 0.554 mas). Top middle: phase-folded Gaia DR4 EPOCH_RV curve (N = 27, ΔBIC_joint = 323.6, K = 15.87 ± 0.38 km/s, κ_phot = 1.004, M2 = 0.62 M☉). Top right: Galactic sky distribution across 11/12 HEALPix faces (Face 5 absent). Bottom left: period–eccentricity distribution vs Gaia scan-law hazard zones. Bottom right: ΔBIC_ast (100.9–308.8) vs 500-trial timestamp-permutation null ceiling (max = 27.2; 0/500 >= 40)."
summary_rows:
  - label: catalog
    value: "25 orbits · 16 Platinum + 9 Gold"
    dim: "758,492 scouted → 402 scored → 35 vetted → 10 red-team killed"
  - label: significance
    value: "ΔBIC_ast 100.9–308.8 (med 165.7)"
    dim: "500-trial null max 27.2 (0/500 ≥ 40) · χ²_ν = 0.65–2.96 (med 1.13)"
  - label: orbital range
    value: "P = 81.4–1151.3 d · e = 0.015–0.848"
    dim: "a₀ = 0.285–1.446 mas · G = 12.06–15.87 · 11/12 HEALPix faces (no Face 5)"
  - label: flagship 3D RGB
    value: "DR4 6774562867873303040 (ΔBIC_J = 323.6)"
    dim: "P = 897.70 d · e = 0.848 · M2 = 0.619 M☉ · R = 9.31 R☉ RGB (MS/WD deg.)"
  - label: flagship 3D MS
    value: "DR4 6170523890043734912 (ΔBIC_J = 146.1)"
    dim: "P = 108.03 d · e = 0.480 · κ_phot = 0.785 → ℓ = 8.3% K/M dwarf"
  - label: AMRF Class II
    value: "4 candidates (A = 0.50–0.63)"
    dim: "1442042... (0.56), 733344... (0.52), 775032... (0.50), 135773... (0.63*)"
viewer_data:
  export_pill: "25 Gaia DR4 Orbits · Flagship 6774562867873303040 (P = 897.70 d, e = 0.848, ΔBIC_J = 323.6)"
  plot:
    mode: phase
    title: "Flagship Gaia DR4 6774562867873303040: Phase-folded Gaia DR4 RVS radial velocity (N = 27) and 3D joint Keplerian fit"
    x_label: "Orbital phase φ (P = 897.70 d, tp = 2878.60 d TCB)"
    y_label: "Radial velocity (km/s)"
    x_min: -0.25
    x_max: 0.75
    y_min: 4.0
    y_max: 43.0
    y_ref: 12.09
    legend_pos: top-right
    annotations:
      - x: 0.04
        y: 38.5
        text: "Periastron RVS +38.49 ± 0.66 km/s (0.32 d from tp)"
        align: left
        color: "#dc2626"
      - x: 0.45
        y: 26.0
        text: "K = 15.87 ± 0.38 km/s · κ = 1.004 · M2 = 0.619 M☉"
        align: center
        color: "#1e293b"
    series:
      - label: "3D joint Keplerian RV model (P = 897.70 d, e = 0.848, K = 15.87 km/s)"
        color: "#dc2626"
        style: line
        points:
          - [-0.25, 12.479]
          - [-0.24, 12.639]
          - [-0.23, 12.808]
          - [-0.22, 12.987]
          - [-0.21, 13.177]
          - [-0.2, 13.38]
          - [-0.19, 13.596]
          - [-0.18, 13.829]
          - [-0.17, 14.08]
          - [-0.16, 14.353]
          - [-0.15, 14.65]
          - [-0.14, 14.977]
          - [-0.13, 15.339]
          - [-0.12, 15.744]
          - [-0.11, 16.2]
          - [-0.1, 16.721]
          - [-0.09, 17.325]
          - [-0.08, 18.038]
          - [-0.07, 18.896]
          - [-0.06, 19.959]
          - [-0.058, 20.204]
          - [-0.056, 20.461]
          - [-0.054, 20.733]
          - [-0.052, 21.019]
          - [-0.05, 21.323]
          - [-0.048, 21.645]
          - [-0.046, 21.987]
          - [-0.044, 22.352]
          - [-0.042, 22.742]
          - [-0.04, 23.159]
          - [-0.038, 23.607]
          - [-0.036, 24.09]
          - [-0.034, 24.612]
          - [-0.032, 25.178]
          - [-0.03, 25.795]
          - [-0.028, 26.467]
          - [-0.026, 27.205]
          - [-0.024, 28.017]
          - [-0.022, 28.912]
          - [-0.02, 29.903]
          - [-0.018, 30.999]
          - [-0.016, 32.211]
          - [-0.014, 33.542]
          - [-0.012, 34.979]
          - [-0.01, 36.482]
          - [-0.008, 37.95]
          - [-0.006, 39.188]
          - [-0.004, 39.877]
          - [-0.002, 39.621]
          - [0.0, 38.143]
          - [0.002, 35.537]
          - [0.004, 32.275]
          - [0.006, 28.915]
          - [0.008, 25.834]
          - [0.01, 23.183]
          - [0.012, 20.974]
          - [0.014, 19.153]
          - [0.016, 17.656]
          - [0.018, 16.419]
          - [0.02, 15.39]
          - [0.022, 14.527]
          - [0.024, 13.798]
          - [0.026, 13.176]
          - [0.028, 12.642]
          - [0.03, 12.18]
          - [0.032, 11.779]
          - [0.034, 11.427]
          - [0.036, 11.117]
          - [0.038, 10.842]
          - [0.04, 10.599]
          - [0.042, 10.381]
          - [0.044, 10.186]
          - [0.046, 10.011]
          - [0.048, 9.852]
          - [0.05, 9.709]
          - [0.052, 9.579]
          - [0.054, 9.461]
          - [0.056, 9.354]
          - [0.058, 9.255]
          - [0.06, 9.165]
          - [0.07, 8.815]
          - [0.08, 8.582]
          - [0.09, 8.425]
          - [0.1, 8.319]
          - [0.11, 8.249]
          - [0.12, 8.206]
          - [0.13, 8.181]
          - [0.14, 8.172]
          - [0.15, 8.173]
          - [0.16, 8.184]
          - [0.17, 8.202]
          - [0.18, 8.226]
          - [0.19, 8.254]
          - [0.2, 8.286]
          - [0.21, 8.322]
          - [0.22, 8.36]
          - [0.23, 8.401]
          - [0.24, 8.444]
          - [0.25, 8.488]
          - [0.26, 8.534]
          - [0.27, 8.582]
          - [0.28, 8.63]
          - [0.29, 8.68]
          - [0.3, 8.731]
          - [0.31, 8.783]
          - [0.32, 8.836]
          - [0.33, 8.89]
          - [0.34, 8.945]
          - [0.35, 9.0]
          - [0.36, 9.057]
          - [0.37, 9.114]
          - [0.38, 9.172]
          - [0.39, 9.231]
          - [0.4, 9.291]
          - [0.41, 9.352]
          - [0.42, 9.414]
          - [0.43, 9.477]
          - [0.44, 9.54]
          - [0.45, 9.605]
          - [0.46, 9.671]
          - [0.47, 9.738]
          - [0.48, 9.806]
          - [0.49, 9.875]
          - [0.5, 9.945]
          - [0.51, 10.017]
          - [0.52, 10.091]
          - [0.53, 10.165]
          - [0.54, 10.242]
          - [0.55, 10.32]
          - [0.56, 10.4]
          - [0.57, 10.481]
          - [0.58, 10.565]
          - [0.59, 10.651]
          - [0.6, 10.739]
          - [0.61, 10.829]
          - [0.62, 10.922]
          - [0.63, 11.018]
          - [0.64, 11.117]
          - [0.65, 11.218]
          - [0.66, 11.324]
          - [0.67, 11.433]
          - [0.68, 11.545]
          - [0.69, 11.663]
          - [0.7, 11.784]
          - [0.71, 11.911]
          - [0.72, 12.043]
          - [0.73, 12.182]
          - [0.74, 12.327]
          - [0.75, 12.479]
      - label: "Gaia DR4 EPOCH_RV (N = 27, periastron spike preserved)"
        color: "#1d4ed8"
        style: points
        points:
          - [-0.2179, 14.324, 1.053]
          - [-0.2003, 13.432, 0.908]
          - [-0.2003, 13.508, 1.06]
          - [-0.1814, 13.592, 0.854]
          - [-0.0583, 19.569, 0.925]
          - [-0.0004, 38.491, 0.656]
          - [0.1075, 8.769, 0.704]
          - [0.1076, 8.472, 0.714]
          - [0.1223, 8.955, 0.928]
          - [0.1551, 8.456, 1.42]
          - [0.1866, 7.062, 0.725]
          - [0.2055, 7.617, 0.875]
          - [0.2057, 8.135, 0.925]
          - [0.2145, 8.301, 0.714]
          - [0.2149, 10.196, 1.853]
          - [0.215, 8.005, 1.257]
          - [0.3196, 9.695, 1.034]
          - [0.3602, 8.536, 1.012]
          - [0.3938, 8.941, 1.596]
          - [0.4172, 8.426, 1.092]
          - [0.5237, 10.097, 1.059]
          - [0.5815, 10.604, 0.789]
          - [0.6108, 10.923, 0.687]
          - [0.6322, 9.946, 0.997]
          - [0.7071, 11.591, 1.837]
          - [0.7072, 10.868, 1.783]
          - [0.737, 14.64, 1.029]
reproduce:
  command: "python3 -I findings/code/sip-crn-gaia-dr4-25-orbits/verify.py"
  files:
    - path: findings/code/sip-crn-gaia-dr4-25-orbits/verify.py
      label: "Zero-dependency Python 3 stdlib verifier recomputing all 25 astrometric orbits and 3 RVS systems from scratch"
    - path: findings/code/sip-crn-gaia-dr4-25-orbits/wave4_final_25_catalog.csv
      label: "Complete 66-column master catalog table for all 25 red-team-verified Gaia DR4 orbits"
    - path: findings/code/sip-crn-gaia-dr4-25-orbits/wave4_final_25_summary.json
      label: "Campaign funnel, bandwidth ledger, 10-star rejection ledger, 500-trial null samples, and compact transit-level Gaia DR4 arrays"
    - path: findings/code/sip-crn-gaia-dr4-25-orbits/plot_data.json
      label: "Flagship phase-folded RVS data/model curve and 25-orbit population summary matching the interactive viewer"
  repo: null
  data_inputs: "ESA Gaia DR4 Golden Sample CDN Parquet chunks (EpochAstrometry, EpochRv, EpochPhotometry via OffsetIndex HTTP Range slicing; 1,922,525,998 B total transfer), ESA Gaia DR4/DR3 TAP (66 tables), CDS SIMBAD and VizieR, NASA Exoplanet Archive."
credit:
  observed_by: "ESA Gaia mission (DR4, DR3)"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "ESA Gaia DR4, Gaia DR3"
  release: "Gaia DR4 (2026-12-02); Gaia DR3"
  usage_rules: "Public archival data (ESA Gaia, CDS SIMBAD/VizieR, NASA Exoplanet Archive); no proprietary restrictions."
known_check:
  date: "2026-12-14"
  sources:
    - "ESA Gaia DR4 & DR3 TAP (66 non-single-star, acceleration, spectroscopic, compact-object, resolved-pair, exoplanet, and variability tables; all 25/25 flagged non_single_star = 0)"
    - "SIMBAD TAP (0/25 prior binary, orbital, or companion entries)"
    - "VizieR (33 targeted binary/acceleration/compact-object families incl. WDS, ORB6, SB9, Brandt HGCA, Kervella PMa, El-Badry+21, Shahaf+23/24, plus 774-catalog broad cone sweep)"
    - "NASA Exoplanet Archive (ps, pscomppars, toi), Skydex (952 finding cards and 1,391 PRs), Zenodo API, and arXiv/web exact-ID searches"
  result: "0/25 prior orbital, eclipsing-binary, acceleration, or companion claims across all 66 Gaia DR4/DR3 tables and external archives as of 2026-12-14 (verdict UNCLAIMED_CLEAN for 25/25 systems). Six stars appear only in benign non-binary Gaia DR4 variability/rotation/RV-statistics summary tables (SOLARLIKE rotation on 5 stars plus the unrelated 40.42 d^-1 short-timescale pulsator flag on 4900723371690503680; all prob_ecl <= 0.0045)."
reported_to: "Zenodo preprint (2026-12-14): Concept DOI https://doi.org/10.5281/zenodo.25173800 · Version 1 https://doi.org/10.5281/zenodo.25173801 (original frozen SIP-CRN methods preprint: https://doi.org/10.5281/zenodo.25128057)"
---

## Evidence

- **Large-scale blind deployment of frozen `SIP-CRN` within `< 2 GB` transfer.** Using a bit-for-bit exact (`max |Δ| = 0.00`) Parquet `OffsetIndex` HTTP `Range` slicer across `125` ESA Gaia DR4 Golden Sample CDN chunks (`1,922,525,998 B` / `1.9225 GB` SI total transfer across `3,635` CDN `Range` requests and `973` TAP queries), we scouted `758,492` stars (`9,625` Run-1 pilot + `369,067` Batch 1 + `379,800` Batch 2), pre-screened upfront against `29` Gaia tables and external archives, and blindly scored `402` `non_single_star = 0` stars (`286` Batch 1 + `116` Batch 2) using the exact frozen five-fold Preprint #19 `SIP-CRN` ensemble with zero retraining, zero feature edits, and zero source-ID overlap with any of the `1,834` stars touched during Preprint #19 development. Independent perturbation checks confirmed `SIP-CRN` remains shortcut-free (`max |Δx_phys| = 0.00` under arbitrary catalog metadata perturbations).
- **Empirical upstream `ipd_gof_harmonic_amplitude < 0.25` precision filter (no model leakage).** Retrospective analysis of Batch 1 (`286` blindly scored stars) showed that `0/98` (`0.0%`) targets with `ipd_gof_harmonic_amplitude >= 0.25` passed orbital vetting, whereas all `35/35` initial `PASS_GOLD` and `25/25` final approved orbits sit strictly below `0.25` (`<= 0.207`). Applying `< 0.25` solely as an upstream TAP target filter in Batch 2 raised primary `SIP-CRN` shortlist precision from `3.1%` (`>= 0.25`) to `40.5%` (`47/116`) and end-to-end orbital vetting yield to `16.4%` (`19/116`).
- **Eight-gate profiled-REML orbital vetting and three independent adversarial audits.** Vetting `141` top-ranked candidates across eight automated gates (G1 `ΔBIC_ast >= 40` & `a0/σ_a0 >= 7`, G2 closed non-pegged `P <= 1850 d` & `e < 0.895`, G3 `2P` and `P/2` alias rejection `ΔBIC >= 6`, G4 leave-one-transit-out stability, G5 leave-one-year-out stability, G6 `ccd_proc_flags` bit-4/9 clean-transit survival, G7 scan-law & PFOV/FFOV hygiene, G8 `EpochPhotometry` EB/VIM check) yielded `35` initial `PASS_GOLD` candidates. Three independent adversarial audits — from-scratch orbital verification and stress-testing (Auditor A), 66-table live prior-claim audit (Auditor B), and zero-leakage/CMD/AMRF physics review (Auditor C) — **killed `10/35` candidates (`28.6%`)** and caught and fixed **three genuine pipeline defects**:
  1. *Circular-boundary `e = 0` optimizer trap:* Reparameterizing `(P, e, M0)` into Cartesian `(log P, e_x, e_y, M0)` freed `Gaia DR4 6784455483225348992` from a circular local trap (`P = 81.47 d, e = 0.0002, ΔBIC = 91.6, χ²_ν = 2.10`) to the global eccentric orbit (`P = 81.39 d, e = 0.711, ΔBIC = 132.7, χ²_ν = 0.75`; `+41.1 ΔBIC`).
  2. *MAD sigma-clipping destroying a real high-`e` periastron RVS transit:* On flagship `Gaia DR4 6774562867873303040` (`e = 0.848`), `5σ`-MAD RV clipping wrongly discarded the valid `+38.491 ± 0.656 km/s` periastron transit taken `0.32 d` from `tp`. Replacing MAD clipping with a physical `|RV - med| > 100 km/s` wild-glitch filter restored all `27` valid RVS epochs, raising `ΔBIC_rv` from `+56.6` to `+100.7`, tightening `σ_K` from `2.28` to `0.38 km/s`, and yielding `κ_phot = 1.004`.
  3. *Pure vs joint `Δω` reporting:* Both independent unconstrained pure-astrometry vs pure-RV mismatch (`Δω_pure = 14.84°` on `6774562867873303040`, `17.93°` on `6170523890043734912`) and joint-fit consistency (`Δω_joint = 1.04°` and `1.50°`) are reported explicitly.
- **500-trial timestamp-permutation null ceiling (`0/500 >= 40`).** Running `500` full nonlinear Keplerian searches on random timestamp permutations of post-5p residuals across five representative stars (`N_ast = 42–85`) produced `median ΔBIC = -8.30`, `p95 = +2.90`, `p99 = +7.63`, and absolute maximum `max ΔBIC_null = 27.18` (`0/500 >= 40`; false-positive rate `< 0.6%` at 95% confidence). All `25` approved orbits sit at `ΔBIC_ast = 100.9–308.8` (`χ²_ν = 0.65–2.96`, median `1.13`), separated from the null ceiling by a `> 73`-unit empty gap.

## Measured

### Complete 25-Orbit Catalog (`16 KEEP_PLATINUM` + `9 KEEP_GOLD`, `0/25` Prior Claims)

| # | Gaia DR4 `source_id` | Tier | Face | RA (deg) | Dec (deg) | G | RUWE | N | P ± σ_P (d) | e ± σ_e | a₀ ± σ_a₀ (mas) | i (°) | ϖ_orb (mas) | ΔBIC_ast | χ²_ν | M2_dk (M☉) | A | Classification |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `3964886797171450368` | G | 6 | 168.84852 | +12.49963 | 14.51 | 3.67 | 85 | 1151.34 ± 8.59 | 0.250 ± 0.038 | 1.337 ± 0.044 | 134.8 | 3.137 | 308.8 | 2.96 | 0.210 | 0.21 | Above-MS binary/triple |
| 2 | `5468208226461585280` | P | 9 | 159.71089 | -26.79788 | 14.07 | 1.61 | 88 | 263.99 ± 0.51 | 0.645 ± 0.119 | 0.740 ± 0.113 | 79.5 | 2.255 | 255.3 | 0.81 | 0.499 | 0.43 | Stellar binary |
| 3 | `733344435768970752` | P | 1 | 163.42632 | +30.18167 | 15.87 | 2.51 | 67 | 1130.68 ± 8.55 | 0.020 ± 0.036 (<0.086) | 1.446 ± 0.030 | 52.6 | 1.384 | 247.7 | 1.10 | 0.641 | 0.52 | AMRF Class II (plx caveat) |
| 4 | `4900723371690503680` | P | 8 | 8.29782 | -63.19623 | 14.32 | 1.95 | 88 | 687.77 ± 3.43 | 0.024 ± 0.059 (<0.136) | 0.653 ± 0.017 | 75.6 | 1.049 | 244.1 | 1.64 | 0.571 | 0.40 | Stellar binary |
| 5 | `6774562867873303040` | P | 11 | 313.29181 | -39.86139 | 12.06 | 2.19 | 61 | 897.70 ± 4.23 | 0.848 ± 0.044 | 0.554 ± 0.021 | 83.9 | 0.789 | 227.8 | 1.21 | 0.623 | 0.34 | Joint 3D RGB (MS/WD deg.) |
| 6 | `4404908807991619328` | P | 7 | 241.15660 | -3.50015 | 14.10 | 2.13 | 65 | 272.59 ± 0.38 | 0.015 ± 0.047 (<0.107) | 0.569 ± 0.016 | 139.7 | 1.488 | 224.5 | 1.04 | 0.642 | 0.47 | Stellar binary |
| 7 | `1739236943408009856` | P | 3 | 321.45354 | +6.73016 | 14.84 | 2.16 | 58 | 1146.40 ± 9.10 | 0.270 ± 0.038 | 0.945 ± 0.021 | 90.0 | 1.429 | 211.7 | 0.77 | 0.372 | 0.31 | Stellar binary |
| 8 | `1664069896126585984` | P | 2 | 200.00192 | +63.15183 | 13.89 | 1.58 | 81 | 314.56 ± 0.69 | 0.496 ± 0.055 | 0.331 ± 0.016 | 144.6 | 0.792 | 205.1 | 1.07 | 0.674 | 0.45 | Stellar binary |
| 9 | `135773369451035392` | G | 0 | 45.95747 | +32.26510 | 14.57 | 1.75 | 72 | 338.39 ± 0.92 | 0.499 ± 0.059 | 0.649 ± 0.044 | 121.0 | 1.085 | 200.6 | 1.17 | 0.999 | 0.63 | AMRF Class II (plx caveat) |
| 10 | `2416878397831633408` | G | 4 | 4.31553 | -14.67878 | 15.18 | 2.54 | 66 | 205.17 ± 0.38 | 0.016 ± 0.053 (<0.111) | 1.122 ± 0.062 | 148.5 | 3.794 | 197.1 | 2.01 | 0.484 | 0.49 | Above-MS binary/triple |
| 11 | `2488908091761540736` | P | 4 | 38.03937 | -5.28975 | 14.30 | 1.98 | 59 | 244.12 ± 0.45 | 0.290 ± 0.048 | 0.504 ± 0.016 | 30.7 | 3.153 | 193.8 | 0.91 | 0.201 | 0.23 | Stellar binary |
| 12 | `4378230635809942272` | G | 7 | 255.21866 | -2.59180 | 14.15 | 2.35 | 56 | 988.09 ± 8.55 | 0.050 ± 0.050 | 0.667 ± 0.022 | 34.0 | 1.169 | 171.5 | 1.77 | 0.415 | 0.27 | Stellar binary |
| 13 | `3567674512102184704` | P | 6 | 182.14518 | -16.66751 | 13.39 | 2.76 | 41 | 669.45 ± 2.46 | 0.308 ± 0.053 | 0.579 ± 0.016 | 33.2 | 1.081 | 165.7 | 1.12 | 0.522 | 0.33 | Stellar binary |
| 14 | `775032865812767744` | G | 1 | 162.40409 | +37.58858 | 14.58 | 1.98 | 73 | 293.91 ± 1.15 | 0.061 ± 0.075 (<0.183) | 0.506 ± 0.024 | 149.5 | 1.203 | 163.7 | 2.01 | 0.664 | 0.50 | AMRF Class II (WD/triple) |
| 15 | `1442042317674542464` | P | 2 | 203.70935 | +22.00114 | 15.56 | 1.56 | 67 | 253.06 ± 0.78 | 0.076 ± 0.074 | 0.644 ± 0.025 | 123.0 | 1.562 | 160.5 | 1.08 | 0.700 | 0.56 | AMRF Class II (WD/triple) |
| 16 | `687607432113782400` | P | 1 | 139.50165 | +24.86990 | 15.20 | 2.53 | 46 | 1089.73 ± 10.95 | 0.266 ± 0.047 | 1.036 ± 0.030 | 48.6 | 1.986 | 160.2 | 1.21 | 0.253 | 0.28 | Stellar binary |
| 17 | `2416919457718810624` | P | 4 | 4.87546 | -14.53318 | 15.44 | 1.50 | 75 | 974.48 ± 13.19 | 0.126 ± 0.090 | 0.586 ± 0.030 | 93.5 | 0.719 | 152.8 | 1.31 | 0.551 | 0.43 | Stellar binary |
| 18 | `4396890344566557184` | G | 7 | 235.46110 | -7.03896 | 13.34 | 2.00 | 50 | 817.35 ± 5.57 | 0.713 ± 0.052 | 0.652 ± 0.027 | 65.9 | 2.140 | 148.3 | 1.49 | 0.203 | 0.18 | Stellar binary |
| 19 | `217370910487123456` | G | 0 | 54.50563 | +31.87014 | 15.50 | 2.05 | 42 | 828.80 ± 7.36 | 0.666 ± 0.075 | 1.344 ± 0.123 | 59.5 | 2.991 | 147.4 | 0.65 | 0.282 | 0.28 | Stellar binary |
| 20 | `3712452808768767744` | P | 6 | 200.24730 | +2.27245 | 13.91 | 1.85 | 47 | 165.65 ± 0.55 | 0.531 ± 0.087 | 0.414 ± 0.016 | 136.9 | 2.331 | 143.2 | 1.05 | 0.343 | 0.31 | Stellar binary |
| 21 | `6784455483225348992` | P | 11 | 320.32889 | -31.25535 | 13.07 | 1.49 | 49 | 81.39 ± 0.06 | 0.711 ± 0.197 | 0.288 ± 0.098 | 147.9 | 1.736 | 132.7 | 0.75 | 0.669 | 0.43 | Stellar + modest RV |
| 22 | `6170523890043734912` | P | 10 | 209.65960 | -33.68686 | 13.36 | 1.46 | 56 | 108.03 ± 0.20 | 0.480 ± 0.094 | 0.285 ± 0.026 | 73.1 | 1.986 | 128.5 | 1.16 | 0.405 | 0.32 | Joint 3D MS (K/M dwarf) |
| 23 | `3569289179287316608` | G | 6 | 184.03409 | -15.76110 | 12.97 | 1.76 | 44 | 1071.04 ± 8.94 | 0.660 ± 0.042 | 0.525 ± 0.027 | 84.0 | 0.815 | 124.0 | 1.13 | 0.435 | 0.30 | Stellar binary |
| 24 | `3567441278198184832` | P | 6 | 181.44574 | -17.79642 | 14.47 | 1.65 | 43 | 646.83 ± 3.53 | 0.366 ± 0.076 | 0.633 ± 0.039 | 109.5 | 1.011 | 122.8 | 0.72 | 0.579 | 0.43 | Stellar binary |
| 25 | `3567049714619710720` | G | 6 | 180.79903 | -18.21405 | 13.58 | 1.58 | 41 | 1081.06 ± 16.93 | 0.391 ± 0.107 | 0.344 ± 0.022 | 134.9 | 1.731 | 100.9 | 1.15 | 0.101 | 0.10 | Stellar binary |

*Notes:* Tier `P` = `KEEP_PLATINUM` (`16`), `G` = `KEEP_GOLD` (`9`). Parenthesized eccentricity values denote profile-likelihood 95% circular upper limits on five low-`e` orbits. `ϖ_orb` is the `tentative_parallax_bias`-corrected orbital parallax. `M2_dk` is the dark-companion minimum mass inferred from `a0`, `ϖ_orb`, `P`, and primary mass `M1` (`0.69–1.43 M☉`). Full 66-column parameters (including `ω`, `Ω`, `tp`, `M1`, LOTO/LOYO/clean-transit metrics, and per-star audit caveats) are bundled in `wave4_final_25_catalog.csv`.

### Three-Dimensional Joint Astrometry + RVS Systems (`3/25` Platinum Orbits)

| Gaia DR4 `source_id` | N_RV | K_obs (km/s) | K_dark (km/s) | κ_phot | ℓ (%) | Δω_pure (°) | Δω_joint (°) | ΔBIC_rv | ΔBIC_joint | M2_dyn (M☉) | Physical Classification |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `6774562867873303040` | 27 | `15.87 ± 0.38` | `15.94` | `1.004` | `-0.1` | `14.84` | `1.04` | `+100.7` | `323.6` | `0.619 ± 0.080` | RGB giant (`M1 = 1.43 M☉, R = 9.31 R☉`): K-dwarf (`ℓ = 0.29%`) / WD degenerate |
| `6170523890043734912` | 29 | `20.05 ± 2.72` | `15.74` | `0.785` | `+8.3` | `17.93` | `1.50` | `+22.6` | `146.1` | `0.551 ± 0.122` | G-dwarf (`M1 = 1.00 M☉`) + luminous K/M-dwarf MS companion |
| `6784455483225348992` | 23 | `12.90 ± 2.64` | `9.76` | `0.757` | `+11.2` | `42.15` | `33.25` | `+13.9` | `141.2` | `0.799` | Eccentric astrometric (`e = 0.711`, primary) + modest RV (`e_joint = 0.609`, `i_joint = 156.1°`) |

The interactive right-hand plot displays all `27` Gaia DR4 `EPOCH_RV` measurements (with error bars) and the exact 3D joint Keplerian RV curve (`P = 897.70 d`, `e = 0.848`, `K = 15.87 km/s`, `γ = 12.09 km/s`) for flagship `Gaia DR4 6774562867873303040`, matching the left-hand sky plate.

## Inferred

- **Flagship 3D RGB Giant Binary (`Gaia DR4 6774562867873303040`, `ΔBIC_joint = 323.6`):** GSP-Phot and FLAME place the primary on the K-type red giant branch (`R = 9.31 R☉`, `Teff = 4536 K`, `log g = 2.69`, `M_G0 = 1.28`, `M1 = 1.43 M☉`, `d = 1,267 pc`). Joint astrometry+RVS yields `M2_dyn = 0.619 ± 0.080 M☉` and `κ_phot = K_dark / K_obs = 1.004` (`ℓ = -0.1%`, indistinguishable from zero). Because an ordinary `0.62 M☉` K-dwarf contributes only `ℓ = 0.29%` (`κ_MS = 0.990`) of the G-band light against this `9.31 R☉` giant, a K-dwarf main-sequence star and a `0.62 M☉` white dwarf are optically degenerate without space-UV photometry or deep spectroscopy.
- **Flagship 3D Luminous Main-Sequence Binary (`Gaia DR4 6170523890043734912`, `ΔBIC_joint = 146.1`):** Around a bright G-dwarf (`M1 = 1.00 M☉`, `Teff = 5668 K`, `log g = 4.38`, `R = 1.05 R☉`), `K_obs = 20.05 ± 2.72 km/s` exceeds `K_dark = 15.74 km/s`, giving `κ_phot = 0.785 ± 0.128` and an optical flux ratio `ℓ = 8.3%` (`1σ`: `3.2%–13.9%`) for `M2_dyn = 0.551 ± 0.122 M☉`. This photocentric dilution proves a luminous K/M-dwarf companion rather than a dark compact remnant.
- **Modest-RV Eccentric Binary (`Gaia DR4 6784455483225348992`, `ΔBIC_ast = 132.7`, `ΔBIC_joint = 141.2`):** Shortest-period orbit (`P = 81.39 ± 0.06 d`, `e = 0.711 ± 0.197`, `χ²_ν = 0.75`) after escaping the pre-audit `e = 0` local trap. Because `23` RVS epochs yield modest confirmation (`ΔBIC_rv = +13.9`, `Δω_joint = 33.25°` at low RV SNR and near-face-on inclination `i = 147.9° ± 18.2°`), the pure-astrometric orbit is adopted as primary.
- **Four Shahaf AMRF Class II Candidates (`A = 0.50–0.63`):** `1442042317674542464` (`A = 0.560`, Platinum, consistent orbital/DR4/DR3 parallaxes `1.562 / 1.570 / 1.465 mas`), `775032865812767744` (`A = 0.497`, Gold, `e < 0.183`), `733344435768970752` (`A = 0.520`, Platinum, `e < 0.086`, orbital parallax `1.384 mas` repairs a `-0.37 mas` DR4 5p parallax bias to match DR3 `1.351 mas`), and `135773369451035392` (`A = 0.628`, Gold, parallax-caveated below). Pure astrometry alone cannot distinguish a white dwarf companion from a tight inner stellar binary (hierarchical triple).
- **Luminous Above-MS & Standard Stellar Binaries:** `3964886797171450368` (`ΔM_G,raw = -1.82`, high-latitude `A_G = 1.51` at `b = +63.2°`) and `2416878397831633408` (`ΔM_G,raw = -0.93`) sit above the raw main sequence and are conservatively classified as luminous binaries or triples. The remaining `16` pure-astrometric systems (`PureAst_StellarBinary_DarkMinMass`) are single-MS or subgiant/turnoff binaries spanning `M2_dk = 0.101–0.674 M☉` (lowest dark-minimum mass `3567049714619710720` at `0.101 ± 0.008 M☉`).

## Confidence

High confidence in orbital reality across all `25/25` systems (`ΔBIC_ast = 100.9–308.8` vs 500-trial permutation null ceiling `max = 27.2`, `0/500 >= 40`; `25/25` pass LOTO, LOYO, bit-4/9 clean-transit, and `2P`/`P/2` alias rejection; `χ²_ν = 0.65–2.96`), with the following explicit caveats:

- **Sky coverage (`11/12` HEALPix faces):** All `12` HEALPix base faces were scouted and harvested in Batch 1 and Batch 2, but zero Face 5 targets survived all eight gates and red-team auditing; **HEALPix Face 5 is absent** from this 25-star catalog.
- **Parallax–orbit covariance on near-1-yr `135773369451035392`:** Its `P = 338.39 d` period lies close to `1 yr`, creating strong parallax–amplitude covariance (`|ρ(ϖ, a0)| = 0.73`). Across DR3 (`1.584 mas`), DR4 (`1.238 mas`), and orbital (`1.085 mas`) parallaxes, `M2_dk` spans `0.42–1.00 M☉` (dropping from Class II `A = 0.628` to Class I `A = 0.431` at the DR3 parallax). Moderate DR3/DR4 parallax shifts are also noted in `wave4_final_25_catalog.csv` for `733344435768970752`, `1664069896126585984`, and `4378230635809942272`.
- **Modest RV confirmation on `6784455483225348992`:** `ΔBIC_rv = +13.9` and `Δω_joint = 33.25°` reflect low RV SNR and near-face-on geometry; pure astrometry (`ΔBIC_ast = 132.7`) carries the detection.
- **Benign non-binary Gaia DR4 variability entries (`6/25`, `0/25` binary/orbital):** Across all `66` Gaia DR4/DR3 multiplicity and variability tables, `0/25` stars have any orbital, eclipsing-binary, acceleration, or companion entry. Six stars appear only in benign non-binary variability/rotation/RV-statistics summary tables (`SOLARLIKE` rotation on five stars, plus `4900723371690503680` in `gaiadr4.vari_short_timescale` with `amp = 0.074 mag`, `freq = 40.42 d^-1` / `P_puls = 35.6 min`, and `prob_ecl = 0.0045` — an unrelated intrinsic short-period pulsator on a `687.77 d` astrometric orbit).

## Left out

- **10/35 Red-Team-Killed Candidates (`5` Unmodeled Hierarchical Triples + `5` Parallax–Orbit Degeneracies):** Every initial `PASS_GOLD` candidate culled by Auditor A is disclosed in full below and preserved in `wave4_final_25_summary.json`:

| Gaia DR4 `source_id` | Batch | P (d) | e | a₀ (mas) | ΔBIC_ast | χ²_ν,12p | Kill Category | Diagnostic |
|---|---|---:|---:|---:|---:|---:|---|---|
| `75987252891195136` | Pool0_Unvetted | 1421.9 | 0.173 | 1.509 | 190.7 | 6.87 | Hierarchical Triple | HIGH_POST_ORBIT_CHI2(chi2nu_12p=6.87, jit_reml/a0=0.09) |
| `5162825434556610176` | Batch1 | 398.7 | 0.705 | 0.790 | 188.7 | 1.41 | Parallax–Orbit Degeneracy | PLX_INSTABILITY_BOTH_DR3_DR4(da0_dr4=43.3%, da0_dr3=85.4%) |
| `1730189646338696960` | Batch1 | 658.9 | 0.256 | 0.789 | 125.1 | 1.67 | Parallax–Orbit Degeneracy | PLX_INSTABILITY_BOTH_DR3_DR4(da0_dr4=47.6%, da0_dr3=70.5%) (also cataloged 5.02" wide binary in El-Badry+21 / Hwang+22) |
| `3567848922134206080` | Batch2 | 1010.1 | 0.585 | 0.926 | 114.4 | 0.93 | Parallax–Orbit Degeneracy | PLX_COLLAPSE(dBIC_dr4=55.3, dBIC_dr3=39.0, lin_dr3=29.2) |
| `1556667779260339456` | Batch1 | 397.8 | 0.147 | 0.711 | 114.0 | 14.80 | Hierarchical Triple | HIGH_POST_ORBIT_CHI2(chi2nu_12p=14.80, jit_reml/a0=0.25) |
| `3569441972748359680` | Batch2 | 1640.6 | 0.723 | 0.553 | 104.8 | 1.50 | Parallax–Orbit Degeneracy | PLX_INSTABILITY_BOTH_DR3_DR4(da0_dr4=55.3%, da0_dr3=50.6%) (killed pre-audit 52.9 M_Jup substellar candidate) |
| `3567119671046938880` | Batch2 | 725.3 | 0.440 | 0.475 | 101.1 | 1.33 | Parallax–Orbit Degeneracy | PLX_HARMONIC_DEGENERACY(lin_dr3=28.5<40, da0_dr3=32.6%, corr_full=0.59) |
| `1586026457708317312` | Batch2 | 905.0 | 0.043 | 0.646 | 84.7 | 22.06 | Hierarchical Triple | HIGH_POST_ORBIT_CHI2(chi2nu_12p=22.06, jit_reml/a0=0.38) |
| `1585401110470055040` | Batch2 | 272.2 | 0.142 | 0.404 | 64.6 | 22.74 | Hierarchical Triple | HIGH_POST_ORBIT_CHI2(chi2nu_12p=22.74, jit_reml/a0=0.40) |
| `2452533086019239040` | Batch1 | 214.4 | 0.598 | 0.604 | 61.5 | 9.76 | Hierarchical Triple | HIGH_POST_ORBIT_CHI2(chi2nu_12p=9.76, jit_reml/a0=0.23) |

- **Corrupted transit & Gate G2 exclusions:** A single corrupted transit (row `89`, `intra_ccd_chi2 = 194.1`) on `3964886797171450368` was excluded by the uniform `intra_ccd_chi2 <= 50` quality gate (`N = 85`, `ΔBIC = 308.81`, `χ²_ν = 2.96`). Unclosed partial arcs (`P > 1850 d`) and pure-astrometry fits with `e >= 0.895` (including optimizer-pegged `e = 0.940` solutions and non-pegged `1225084037581351808` at `e = 0.914`) were excluded uniformly by Gate G2.

## Open questions

- **RGB giant `Gaia DR4 6774562867873303040` (`G = 12.06`):** Space-UV photometry (GALEX/Swift/HST) or deep optical/NIR spectroscopy is needed to break the optical degeneracy between a `0.62 M☉` K-dwarf (`ℓ = 0.29%`) and a `0.62 M☉` white dwarf companion.
- **Spectroscopic triage of AMRF Class II and modest-RV targets:** Multi-epoch radial velocities for `1442042317674542464` (`A = 0.560`), `733344435768970752` (`A = 0.520`), `775032865812767744` (`A = 0.497`), `135773369451035392` (`A = 0.628`, resolving its `|ρ| = 0.73` parallax covariance), and `6784455483225348992` (`P = 81.39 d`) will directly separate white dwarfs from compact inner triples and pin down dynamical masses.
- **Full-sky `SIP-CRN` expansion:** Extending the `OffsetIndex` harvest with the upstream `ipd_gof_harmonic_amplitude < 0.25` pre-filter across the remaining Gaia DR4 CDN chunks (including HEALPix Face 5) can recover hundreds of additional unmodeled `non_single_star = 0` orbits.

## Reproduce

- **Companion preprint (Wave 4 25-Orbit Catalog):** Nikhil Vinay Sharma (2026), *Blind Deployment of SIP-CRN on Gaia DR4 `non_single_star = 0` Stars: 25 Adversarially Verified New Astrometric and Joint Astrometric–Spectroscopic Binary Orbits*, Zenodo Concept DOI https://doi.org/10.5281/zenodo.25173800 · Version 1 https://doi.org/10.5281/zenodo.25173801 (https://zenodo.org/records/25173801).
- **Frozen `SIP-CRN` methods paper (Preprint #19):** Zenodo Concept DOI https://doi.org/10.5281/zenodo.25128057 · Version 1 https://doi.org/10.5281/zenodo.25128058.
- **Self-contained zero-dependency verification (`< 1 s`, Python 3 standard library only):**
  `python3 -I findings/code/sip-crn-gaia-dr4-25-orbits/verify.py`
  Loads `wave4_final_25_catalog.csv` and `wave4_final_25_summary.json` and independently verifies all `25/25` astrometric orbits (pure-Python Newton–Halley Kepler solver, 5p/12p Gaussian-elimination GLS + golden-section ML jitter profiler, exact Thiele–Innes-to-Campbell conversion to `< 1e-12`), all `3/3` RVS-confirmed systems (`ΔBIC_rv`, `K_obs`, `Δω`, `ΔBIC_joint`, `M2_dyn`), campaign funnel invariants, the `< 2 GB` bandwidth ledger (`1,922,525,998 B`), `11/12` HEALPix sky coverage, the `10`-star red-team rejection ledger, and the `500`-trial null ceiling (`0/500 >= 40`, `max = 27.18`).

## Corrections

- 2026-12-14: initial submission of the Wave 4 blind `SIP-CRN` catalog of `25` adversarially verified, unclaimed Gaia DR4 `non_single_star = 0` binary orbits (`16` Platinum, `9` Gold; `11/12` HEALPix faces with Face 5 absent), with complete disclosure of `10/35` red-team rejections, `3` fixed pipeline bugs, optical MS/WD degeneracies, parallax-covariance caveats, and the `40.42 d^-1` unrelated short-timescale pulsator flag on `4900723371690503680`.
