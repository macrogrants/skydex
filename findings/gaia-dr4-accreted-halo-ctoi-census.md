---
id: gaia-dr4-accreted-halo-ctoi-census
name: "Gaia DR4 x TESS Accreted-Halo Census: 3 Novel Single-Transit CTOIs & TOI-324.01 12.7s EB Confirmation"
batch_count: 3
short_description: "11,473-host Gaia DR4 x TESS census finds 3 novel accreted-halo single-transit CTOIs and confirms TOI-324.01 as an EB"
claim: >-
  An all-sky 6D kinematic and live TESS transit-vetting census of 11,473 unique Gaia DR4 exoplanet
  and transit-candidate hosts (from 16,751 NASA Exoplanet Archive pscomppars/toi/k2pandc and
  ExoFOP-TESS ctoi entries) confirms 0 confirmed transiting planets around metal-poor accreted-halo
  stars and identifies three novel, live-recovered accreted-halo single-transit CTOIs with clean
  single-star Gaia DR4 astrometry (RUWE = 0.95-1.04, zero NSS/EB flags on exact int64 source_ids)
  and zero prior Skydex or ExoFOP follow-up coverage: CTOI-233190203.01 (TIC 233190203, extreme
  radial GSE e = 0.978, Gaia DR4 ap_rvs [M/H] = -1.51, [alpha/Fe] = +0.434, QLP S15 2,159-3,152 ppm
  V-shaped transit at 6.6-8.2 sigma), CTOI-434307868.01 (TIC 434307868, 42.2 pc strongly retrograde
  V_phi = -105.8 km/s subdwarf, SPOC S33 8,863-8,929 ppm transit at 10.7-11.2 sigma with crowding
  caveat contratio = 0.579), and CTOI-62632191.01 (TIC 62632191, isolated GSE halo star with 0 Gaia
  neighbors <25 arcsec, [M/H] = -1.38, SPOC S35 flat-bottomed 41,703 ppm U-transit at 21.0 sigma).
  We also report a 5-sector SPOC 12.7-sigma secondary eclipse (2,032 +/- 160 ppm at phase 0.502) on
  TOI-324.01, independently confirming ExoFOP's 2026-08-13 EB retirement and Skydex PR #1695's Gaia
  DR4 RVS refutation while flagging that NASA Exoplanet Archive tfopwg_disp still lags as PC.
claim_type: new discovery
kind: exoplanet-candidate
moving: false
known_host: true
hunt: extragalactic-origin-host-planets
discoverer: "Ricardo Pinho (@rpinho)"
discovered_date: "2026-12-15"
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  figure: "findings/assets/gaia-dr4-accreted-halo-ctoi-census/figure.webp"
  figure_caption: >-
    Top: Galactocentric (L_z, E) halo-substructure map for 11,473 Gaia DR4 exoplanet and candidate
    hosts with 1,000-draw covariance error bars and GSE, Thamnos, and Sequoia kinematic regions.
    Bottom: Live MAST TESS light curves for the three novel accreted-halo single-transit CTOIs
    (CTOI-233190203.01, CTOI-434307868.01, CTOI-62632191.01) and phase-folded SPOC secondary-eclipse
    confirmation of TOI-324.01 (12.2-12.7 sigma at phase 0.502).
coords:
  ra_deg: 225.867332
  dec_deg: 68.551487
  epoch_mjd: null
identifiers:
  - "CTOI-233190203.01"
  - "TIC 233190203"
  - "Gaia DR4 1693818007850161024"
  - "CTOI-434307868.01"
  - "TIC 434307868"
  - "Gaia DR4 3345752830365960320"
  - "CTOI-62632191.01"
  - "TIC 62632191"
  - "Gaia DR4 3837682132290919296"
  - "CTOI-272575113.01"
  - "TIC 272575113"
  - "Gaia DR4 1563904489916251008"
  - "doi:10.5281/zenodo.25243730"
summary_rows:
  - label: "All-sky 6D Gaia DR4 census"
    value: "11,473 unique hosts -> 20 strict halo -> 0 confirmed"
    dim: "From 16,751 NASA Exoplanet Archive (pscomppars, toi, k2pandc) + ExoFOP ctoi rows"
  - label: "CTOI-233190203.01 (TIC 233190203)"
    value: "Extreme GSE (e = 0.978) · QLP 6.6-8.2s"
    dim: "Gaia DR4 1693818007850161024 · ap_rvs [M/H] = -1.51, [a/Fe] = +0.434 · V-shaped caveat"
  - label: "CTOI-434307868.01 (TIC 434307868)"
    value: "Retrograde (V_phi = -105.8) · SPOC 10.7-11.2s"
    dim: "Gaia DR4 3345752830365960320 · 42.2 pc subdwarf · dil-corr Rp = 3.26 Re · cr = 0.579 caveat"
  - label: "CTOI-62632191.01 (TIC 62632191)"
    value: "Isolated GSE (v_T = 432.5) · SPOC 21.0s U-shape"
    dim: "Gaia DR4 3837682132290919296 · [M/H] = -1.38 · 41,703 ppm · 0 Gaia neighbors <25 arcsec"
  - label: "CTOI-272575113.01 (Splash [M/H])"
    value: "Retrograde+GSE · P = 6.464 d (2.0-4.8s)"
    dim: "Gaia DR4 1563904489916251008 · Lafarga+2026 RAVEN · ap_xp [M/H] = -0.19 (needs spec)"
  - label: "TOI-324.01 (prior EB confirmed)"
    value: "5-sector SPOC sec eclipse 12.7s (2,032 ppm)"
    dim: "Confirms ExoFOP 2026-08-13 EB + Skydex PR #1695 RVS (K=43.8); NEA tfopwg_disp lags as PC"
reproduce:
  command: "pytest -v && python src/make_plots.py"
  files: []
  repo: "https://github.com/rpinho/gaia-dr4-accreted-halo-planets-2026"
  data_inputs: "NASA Exoplanet Archive (pscomppars, toi, k2pandc), ExoFOP-TESS (ctoi), MAST TIC v8.2 & SPOC/QLP light curves, ESA Gaia DR4 TAP"
credit:
  observed_by: "NASA TESS Mission, ESA Gaia Mission (DR4), and ExoFOP-TESS TFOPWG community submitters"
  discovered_by: "Ricardo Pinho (@rpinho)"
  measured_by: "Ricardo Pinho (@rpinho), with AI agents (Antigravity / Gemini)"
data:
  survey: "ESA Gaia DR4 x NASA TESS"
  release: "Gaia DR4 (2026-12-02), NASA Exoplanet Archive, ExoFOP-TESS, and MAST SPOC/QLP (2026-12-15)"
  usage_rules: "Public archive data (ESA Gaia Archive, NASA Exoplanet Archive, ExoFOP-TESS, MAST)"
known_check:
  date: "2026-12-15"
  sources:
    - "macrogrants/skydex (findings/ and all PRs, explicitly crediting PR #1695 and PR #1686)"
    - "ExoFOP-TESS live JSON (target.php?id=<TIC>&json) and NASA Exoplanet Archive toi table"
    - "arXiv API (TIC and TOI/CTOI designations)"
    - "ESA Gaia DR4 nss_* and vari_eclipsing_binary on exact int64 source_ids"
  result: "0 Skydex hits, 0 arXiv hits, and 0 ExoFOP follow-up observations for CTOI-233190203.01, CTOI-434307868.01, and CTOI-62632191.01. TOI-324.01 was previously retired on ExoFOP (2026-08-13) and refuted via Gaia DR4 RVS in Skydex PR #1695 (credited)."
reported_to: "Zenodo, DOI 10.5281/zenodo.25243730"
---

## Evidence

- **Unified 11,473-Host Gaia DR4 6D Census:** Cross-matching 16,751 unified hosts (`pscomppars`, `toi`, `ctoi`, `k2pandc`) against MAST TIC v8.2 and live `gaiadr4.gaia_source` yields **11,473 unique stars** with 6D phase-space coordinates. Independent Astropy + adaptive `DOP853` 2 Gyr orbit integration confirms **20 hosts** pass strict accreted-halo kinematics (`v_Toomre > 210 km/s`, `V_phi < 0 km/s`, or GSE `|L_z| < 500 kpc km/s` & `e > 0.7`), with **0 confirmed transiting planets** surviving around metal-poor accreted-halo stars.
- **Exact `int64` Gaia DR4 Auxiliary Vetting:** Our independent blind clean-room referee caught a pandas `float64` `source_id` rounding bug (`±128`) in the initial run. Restoring exact 19-digit `int64` `source_id`s and re-querying live Gaia DR4 `nss_*`, `vari_eclipsing_binary`, `ap_xp`, and `ap_rvs` confirmed **0 binary/EB flags** on all surviving candidates and uncovered clean `gaiadr4.ap_rvs` halo chemistry for `CTOI-233190203.01` (`[M/H]_calib = -1.51`, `[alpha/Fe]_calib = +0.434`).
- **Prior-Art Credit (`TOI-324.01` & PR `#1695`):** Live 5-sector SPOC 2-min photometry of `TOI-324.01` (`TIC 156002449`, `Gaia DR4 4926216270336265088`) detects a **`2,032 +/- 160 ppm` (`12.7 sigma`) secondary eclipse at phase 0.502** (`5.2–6.4 sigma` in every sector 29, 69, 103, 104, 105; `12.2 sigma` in 4-sector pipeline). We explicitly credit ExoFOP-TESS (retired `2026-08-13` as `disp_tess = "EB"`) and J. Wolk's Skydex PR `#1695` (`gaia-dr4-accreted-halo-planet-audit`, Gaia DR4 RVS `K = 43.8 km/s`), noting that NASA Exoplanet Archive's `tfopwg_disp` still lags as `PC`.

## Novel Accreted-Halo Single-Transit Candidates

| Candidate (`TIC`) | Exact Gaia DR4 `source_id` | `V_phi` (km/s) | `v_Toomre` (km/s) | `e` (`DOP853`) | `[M/H]` / `[a/Fe]` (Gaia DR4) | RUWE / NSS | Live TESS Vetting & Caveats |
|---|---|---:|---:|---:|---|---|---|
| **`CTOI-233190203.01`** (`233190203`) | `1693818007850161024` | +4.3 +/- 0.4 | 289.4 | 0.978 | **-1.51 / +0.434** (`ap_rvs`) | 0.949 / None | QLP S15 `2,159–3,152 ppm` (`6.6–8.2s`), `cr = 0.077`, V-shaped (`core/wing = 5228/1374 ppm`) |
| **`CTOI-434307868.01`** (`434307868`) | `3345752830365960320` | -105.8 +/- 0.4 | 387.0 | 0.717 | -0.65 (`ap_xp`) | 1.044 / None | SPOC S33 `8,863–8,929 ppm` (`10.7–11.2s`), dil-corr `Rp = 3.26 Re`, `cr = 0.579` (2 neighbors `<9"`) |
| **`CTOI-62632191.01`** (`62632191`) | `3837682132290919296` | +2.3 +/- 8.0 | 432.5 | 0.710 | -1.38 (`ap_xp`) | 1.011 / None | SPOC S35 flat-bottom U-shape `41,703 ppm` (`21.0s`), `Rp = 15.8 Re`, **0 Gaia neighbors `<25"`** |
| *`CTOI-272575113.01`* (`272575113`) | `1563904489916251008` | -10.2 +/- 1.3 | 280.5 | 0.713 | -0.19 (`ap_xp`, Splash) | 1.007 / None | Periodic `P = 6.464 d` (Lafarga+2026 RAVEN), `421–949 ppm` (`2.0–4.8s`), clean oe/sec |

## Required Follow-Up

- **High-resolution optical spectroscopy (`[Fe/H]`, `[Mg/Mn]`, `[Al/Fe]`):** Immediately feasible on bright `TIC 233190203` (`G = 11.42`) to distinguish accreted GSE from heated thick disk / Splash.
- **RV mass limits:** Needed to separate giant planets from brown-dwarf / M-dwarf companions, especially for deep `CTOI-62632191.01` (`4.17%`) and V-shaped `CTOI-233190203.01`.
- **Pixel-level centroid / high-resolution imaging:** Required for `CTOI-434307868.01` (`cr = 0.579`, neighbors at `3.71"` and `8.38"`).
- Full code, data, 4/4 passing pytest suite, and blind clean-room referee report (`REFEREE.md`): [rpinho/gaia-dr4-accreted-halo-planets-2026](https://github.com/rpinho/gaia-dr4-accreted-halo-planets-2026) · Zenodo DOI [10.5281/zenodo.25243730](https://doi.org/10.5281/zenodo.25243730).
