---
id: rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188
name: "Eleven Provisional Vera C. Rubin Observatory (X05) COSMOS Asteroids (Led by Hungaria DJA26001) & Archival Recovery of 2024 RN188"
batch_count: 11
short_description: "11 unlinked Rubin (X05) COSMOS Dec 2026 asteroid candidates incl. Hungaria DJA26001 & 2024 RN188 recovery (A·E2)"
claim: "Public Vera C. Rubin Observatory (X05) LSSTCam COSMOS alert-stream astrometry (UTC MJD 61380.27-61393.33, 2026 Dec 6-19; strictly local verification only with signed=False, uploaded=False, and 0/11 Dec 2026 LSST-AP-DS alert tracks eligible for automatic SARC signing under HOLD_ALERT_STREAM) links 2,201 unmodified tracklet-compliant detections across 60 nights into 11 unlinked (ssobjectid=0) provisional moving-object candidates (A · E2 · [POP]), led by high-inclination Hungaria-zone inner-belt candidate DJA26001 (B · E2 · [OBJ]; 170 obs, 5 nights, 9.03 d, heliocentric a_h=1.8868 AU, q_h=1.6760 AU [+0.0100 AU outside q_h=1.666 AU], e_h=0.1117, i_h=23.95 deg, H_V~19.94, chi2/dof=0.8280, RMS=78.6 mas, unseeded LONO median 0.077 arcsec, 5/5 blank-template Fink cutouts, and rotating X05 recovery schedule verified to 0.000002 arcsec/h) plus 10 middle/outer main-belt candidates (B · E2 · [POP]; a_h=2.7875-3.1997 AU, i_h=7.12-10.82 deg, chi2/dof=0.7108-0.8886, RMS=71.5-111.5 mas, LONO medians 0.071-0.159 arcsec, 55/60 blank + 5/60 structured templates audited). All-night (60/60) 9-body MPCORB (1,602,435 orbits) screening, 5 targeted MPC get-orb 6x6 covariance exclusions (102-1,827 sigma), and live SkyDex screening (main 910cff496e83 + 21 open PRs) yield 0/11 matches while deterministically recovering 6 known MPC asteroids (C · E2 / C · E3 · [OBJ]) including 4th-opposition archival recovery 2024 RN188 (ex-DJA26011, MPEC 2026-O72, zero-Rubin median 1.042 arcsec, chi2=76.02/74). A complete blind 437-tracklet x 100-trial 3-stage night-shifted null benchmark (B · E2 · [NULL]) yields 21 connected components (24 real sets) vs 0/100 Stage-3 null passes. All 6/6 Scale v1.0 grades confirmed by GPT-6.3 Astra (max) R3."
claim_type: new discovery
status: candidate
known_host: false
kind: minor-planet-catalog
uat:
  - "Main belt asteroids"
  - "Hungaria asteroids"
  - "Orbit determination"
  - "Solar system astronomy"
moving: true
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188"
coords:
  ra_deg: 148.55817305
  dec_deg: 2.63683797
  epoch_mjd: 61380.2714098
identifiers:
  - "DJA26001"
  - "DJA26002"
  - "DJA26003"
  - "DJA26004"
  - "DJA26005"
  - "DJA26006"
  - "DJA26007"
  - "DJA26008"
  - "DJA26009"
  - "DJA26010"
  - "DJA26012"
  - "2024 RN188"
images:
  figure: findings/assets/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/fig1_rubin_cutout_montage.webp
  crosshair: false
  scale_label: "Real Vera C. Rubin Observatory (X05) LSSTCam Science/Template/Difference cutouts (~6x6 arcsec, 0.2 arcsec/px) for flagship Hungaria DJA26001, 7-night DJA26002, and all 5/5 structured-template nights (amber)"
  cutout_label: "Real LSSTCam Cutouts (incl. All 5 Structured Templates), 9-Body Orbits & Unseeded LONO Residuals, Heliocentric J2000 Phase Space & 4-Band Colors, and Dynamic Validation Matrix + 437-Tracklet Blind Null Test"
  cutouts:
    - src: findings/assets/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/fig1_rubin_cutout_montage.webp
      label: "Real Rubin (X05) LSSTCam Science/Template/Difference cutouts for DJA26001 (5/5 blank, PSF SNR 19.2-25.7), 7n DJA26002, and all 5/5 structured-template nights flagged in amber"
    - src: findings/assets/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/fig2_barycentric_orbits_and_residuals.webp
      label: "COSMOS sky-plane tracks (UTC MJD 61380.27-61393.33), 2,201-detection 9-body (O-C) residual scatter, per-candidate chi2/dof (0.71-0.89), and unseeded LONO blind offsets (med 0.071-0.159 arcsec)"
    - src: findings/assets/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/fig3_orbital_phase_space_and_taxonomy.webp
      label: "Common heliocentric J2000 (a_h, i_h) and (a_h, e_h) phase space placing DJA26001 inside the osculating Hungaria box (+0.0100 AU outside q_h=1.666 AU), non-simultaneous LSSTCam colors with SE error bars, and H_V distribution"
    - src: findings/assets/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/fig4_sarc_validation_controls_and_null_mc.webp
      label: "Dynamic per-rule validation scorecard (11/11 HOLD on SARC alert-stream policy, DJA26011=2024 RN188 quarantined), 6 MPC cross-IDs, 100% blind 437-tracklet 3-stage null test (0/100 vs 21 components), and 1.2 arcsec tracklet separation"
summary_rows:
  - label: 11-candidate catalog
    value: "2,201 obs · A · E2 · [POP]"
    dim: "60 tracklet nights (X05 COSMOS Dec 2026); 0/11 matches in 60/60-night MPCORB & live SkyDex (main 910cff49 + 21 PRs); 0/11 SARC auto-sign (HOLD)"
  - label: flagship dja26001
    value: "Hungaria · B · E2 · [OBJ]"
    dim: "170 obs (5n, 9.03 d), a_h=1.8868 AU, q_h=1.6760 AU (+0.0100 AU outside Mars), i_h=23.95 deg, RMS=78.6 mas, LONO=0.077 arcsec, 5/5 blank cutouts"
  - label: 10 belt candidates
    value: "a_h 2.79-3.20 AU · B · E2"
    dim: "112-345 obs (4-7n), chi2/dof 0.71-0.89, RMS 72-112 mas, LONO 0.071-0.159 arcsec; 5/60 structured templates explicitly audited"
  - label: blind null & rn188
    value: "0/100 null · 6 MPC controls"
    dim: "437 blind seeds (43,700 trials): 21 real components (24 sets) vs 0/100 Stage-3 nulls (B·E2); 2024 RN188 recovery 1.042 arcsec zero-fit (C·E2/E3)"
---

## Summary

We present an offline-reproducible catalog of **11 provisional, unlinked (`ssobjectid = 0`) Vera C. Rubin Observatory (`X05`) COSMOS Deep Drilling Field moving-object candidates** (`DJA26001`..`DJA26010`, `DJA26012`; `2,201` unmodified LSSTCam detections across `60` tracklet nights, UTC MJD `61380.27-61393.33`, 2026 Dec 6-19) plus a confirmed 4th-opposition **archival recovery of `2024 RN188`** (`K24RI8N`, `MPEC 2026-O72`, quarantined from `DJA26011`).

- **Non-Negotiable Safety & Rubin SARC Policy:** **LOCAL VERIFICATION ONLY (`signed = False`, `uploaded = False`, `0/11` auto-sign eligible).** Under `lsst-ssp/sarc-guidance` `RULES.md` and `cli.py`, `DP2` covers Apr 2025-Jan 2026 only and `--this-is-urgent` is local-only and incompatible with `--sign`, so all `11/11` December 2026 `LSST-AP-DS` alert-stream tracks carry `HOLD_ALERT_STREAM`. No data was signed or uploaded to Rubin SARC or MPC.
- **Permanent Zenodo Archive (`v1.0.0`, 16 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25473383](https://doi.org/10.5281/zenodo.25473383)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/releases/tag/v1.0.0](https://github.com/Belzedar94/rubin-x05-cosmos-11-provisional-asteroids-and-2024-rn188/releases/tag/v1.0.0)

## Key Audited Results (`GPT-6.3 Astra max` R3 Confirmed Grades: 6/6)

| Claim ID | Audited Grade | Summary & Exact Boundaries |
|---|---|---|
| **`RUBIN_X05_11_CANDIDATE_CATALOG`** | **`A · E2 · [POP]`** | `11` unlinked COSMOS Dec 2026 moving-object candidates (`2,201` ADES 2022 rows, `60` tracklet nights, `4` LSST bands `Lg/Lr/Li/Lz`), `fileformat.validate()` PASS (`2` non-blocking warnings across `3` low-SNR rows), `known("jpl")` `0/11` (full CLI `rc = 1` due to missing `_layup_cpp`), 9-body RK4 `chi2/dof = 0.7108-0.8886`, RMS `71.5-111.5 mas`, unseeded LONO medians `0.071"-0.159"` (max row `0.581"`), `60/60` real Fink cutouts (`55/60` blank, `5/60` structured/blended explicitly audited & plotted), and `0/11` matches across all `60/60` nights of `1,602,435` `MPCORB` orbits, `5` targeted `MPC get-orb` `6x6` covariance exclusions (`102-1,827 sigma`), and live SkyDex (`main = 910cff496e83`, `21` open PRs). |
| **`DJA26001_HUNGARIA_CANDIDATE`** | **`B · E2 · [OBJ]`** | High-inclination Hungaria-zone inner-belt candidate (`170` obs, `5` nights, `9.03 d`; heliocentric `a_h = 1.8868 AU [1.8864, 1.8871]`, `q_h = 1.6760 AU [1.6759, 1.6761]`, `+0.010017 AU` outside `q_h = 1.666 AU`, `e_h = 0.1117`, `i_h = 23.95 deg`, `H_V ~ 19.94`, `D ~ 273 m` at assumed `p_V = 0.25`; `chi2/dof = 0.8280`, RMS `78.6 mas`, LONO median `0.077"`, `5/5` blank cutouts `PSF SNR 19.2-25.7`). Rotating Cerro Pachon `X05` recovery schedule (`2026-12-25` to `2027-02-05` UTC) verified within `0.000002"/h` across all `44/44` predictions by Astra R3. Permanent orbital identity, stability, and E/X taxonomy remain provisional pending external recovery. |
| **`DJA26002_TO_DJA26012_BELT_CANDIDATES_10`** | **`B · E2 · [POP]`** | Ten single-opposition (`5.00-13.06 d`, `112-345` obs, `4-7` nights) middle/outer main-belt candidates (`a_h = 2.7875-3.1997 AU`, `i_h = 7.12-10.82 deg`; individual permanent identities provisional `B · E1 · [OBJ]`). |
| **`BLIND_437_TRACKLET_NULL_MC_100`** | **`B · E2 · [NULL]`** | Complete blind 437-tracklet x 100-trial 3-stage night-shifted null benchmark (`43,700` seed-trials; zero discovery injection, zero conditional abort) independently reproduced by Astra R3: `24` real Stage-3 sets (`21` connected components, `4/11` catalog intersections) vs `0/100` Stage-3 null passes (`0.0300`/trial descriptive Garwood 95% UL). Targeted TNO cadence: `4/12` met 6 nights (completeness claim withdrawn). |
| **`MPC_CONTROLS_AND_2024_RN188_RECOVERY_6_LOCAL`** & **`MPC_JPL_PUBLIC_CONTROL_IDENTITY_6`** | **`C · E2 · [OBJ]`** / **`C · E3 · [OBJ]`** | Six verified COSMOS MPC cross-identifications (`2026 XS7`, `2026 XT8`, `2015 XC476`, `2026 XU7`, `2025 RD51`, and quarantined 4th-opposition recovery **`2024 RN188`** ex-`DJA26011`, `MPEC 2026-O72`, reproduced from zero-Rubin published state & `6x6` covariance to median `1.042"`, `chi2 = 76.02/74`). |

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` Solar System referee audits (`R1-R3`, archived verbatim in GitHub/Zenodo) verified that all astrophysical results withstand scrutiny and confirmed all `6/6` Scale v1.0 grades, `44/44` rotating `X05` recovery predictions within `0.000002"/h`, `43,700` blind null seed-trials, `16/16` byte-exact cold 1T & 4T replays (`rc = 0`, `0` warnings, `0 B` stderr), `17/17` intended semantic tamper tests, `5/5` structured templates in Figure 1, and `0` live overlaps across `macrogrants/skydex` (`main = 910cff496e83` + `21` open PRs).

Three minor R3 implementation/reporting notes from `ASTRA_R3_REFEREE_AUDIT.md` are disclosed transparently (leaving all 16 manifest-sealed hashes untouched): (1) the upstream Gate V0 builder compared nominal rates over slightly different intervals and projected rival covariances at closest approach, while Astra R3's corrected independent calculation confirmed `0/11` matches, `6/6` recoveries, and all `5/5` rival exclusions; (2) beyond the `17/17` R2 semantic tests (all `rc = 2`), Astra R3 constructed 15 new synthetic verifier probes (e.g. modifying cached Stage-3 count from `24` to `97` with refreshed hashes) while independently reproducing exact `24` sets / `21` components / `0/100` null counts from raw inputs; and (3) `95/96` cells of Figure 4A are computed dynamically while the single quarantined `DJA26011*` `ADES Format = N/A` cell is marked explicitly as not applicable.
