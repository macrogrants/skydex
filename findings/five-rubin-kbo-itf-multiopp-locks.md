---
id: five-rubin-kbo-itf-multiopp-locks
name: "2025 OT345, 2026 EM127, 2026 GK26, 2026 GF25, and 2025 LE6"
batch_count: 5
short_description: "Archival CFHT, DECam, and Subaru tracklets lock 6–21 year orbits for five 105–322 km Rubin icy worlds"
claim: "Linking five unlinked Minor Planet Center Isolated Tracklet File (ITF) tracklets from CFHT (568), DECam (W84), and Subaru HSC (T09) to one-opposition Vera C. Rubin Observatory (X05) trans-Neptunian candidates extends 2025 OT345, 2026 EM127, 2026 GK26, 2026 GF25, and 2025 LE6 across 5.97–21.24 yr (10-body N-body RMS_1D 0.0496–0.1078″, 0/2,000 shifted-sky nulls each), including raw 2004 CFHTLS pixel verification of 2025 OT345."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Scattered disk objects"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
github:
  - "nnnvs"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 341.4393056
  dec_deg: -9.4247086
  epoch_mjd: 60994.167697
identifiers:
  - "2025 OT345"
  - "K25OY5T"
  - "AK5434"
  - "2026 EM127"
  - "K26EC7M"
  - "S010560"
  - "2026 GK26"
  - "K26G26K"
  - "RL021S7"
  - "2026 GF25"
  - "K26G25F"
  - "RL021PV"
  - "2025 LE6"
  - "K25L06E"
  - "HvvC1ie"
images:
  cutout: findings/assets/five-rubin-kbo-itf-multiopp-locks/hero.webp
  cutout_label: "2025 OT345 raw 2004 CFHTLS (568) moving detections vs blank DR10 sky, plus 5-target RMS and (a, q) summary"
  figure: findings/assets/five-rubin-kbo-itf-multiopp-locks/residuals.webp
  figure_caption: "10-body N-body O − C residuals for all 5 Rubin + ITF linkages (126 obs) and (a, i) inclination context"
  crosshair: false
  fov_arcsec: 22
  scale_label: "22″ × 22″ CFHT 2004 cutouts (North up, East left)"
summary_rows:
  - label: objects
    value: "5 TNOs (105–322 km)"
    dim: "H_V 6.57–7.26 · 2025 OT345, 2026 EM127, 2026 GK26, 2026 GF25, 2025 LE6"
  - label: arc upgrade
    value: "1 → 2 opp (5.97–21.24 yr)"
    dim: "103 Rubin X05 + 23 MPC ITF (568, W84, T09)"
  - label: lead locks
    value: "2025 OT345 (21.24 yr) · 2026 GK26 (a 59.99 AU)"
    dim: "2026 EM127 RMS_1D 0.0496″ (44 obs) · 2026 GK26 Q 88.03 AU"
  - label: astrometry
    value: "RMS_1D 0.0496–0.1078″"
    dim: "10-body N-body · χ²/dof 0.26–1.41 · |Δv| 0.025–0.061″/h"
  - label: null controls
    value: "0 / 2,000 shifted-sky nulls"
    dim: "Local ±45d & global ALL-ITF n>=3 tight · WAMO 100% status I"
viewer_data:
  export_pill: "5 Rubin TNOs · 5.97–21.24 yr · 568 / W84 / T09"
  orbits_file: findings/code/five-rubin-kbo-itf-multiopp-locks/orbits_5tnos.csv
  el:
    a: 45.137295
    e: 0.142782
    i: 1.48764
    node: 84.62382
    peri: 143.80265
    M0: 96.08368
    n: 0.00325231
    epoch: 2460931.001186
  obs_jd: [2453236.846920, 2453236.874010, 2453236.904990, 2460875.796948, 2460878.751095, 2460878.772731, 2460878.773216, 2460901.883157, 2460901.894430, 2460904.685032, 2460904.711229, 2460904.869724, 2460914.851601, 2460914.862786, 2460914.870949, 2460914.886973, 2460914.894091, 2460915.682215, 2460994.667697]
  nights:
    - [2453236.846920, 0, "568"]
    - [2453236.874010, 0, "568"]
    - [2453236.904990, 0, "568"]
    - [2460875.796948, 1, "X05"]
    - [2460878.751095, 1, "X05"]
    - [2460878.772731, 1, "X05"]
    - [2460878.773216, 1, "X05"]
    - [2460901.883157, 1, "X05"]
    - [2460901.894430, 1, "X05"]
    - [2460904.685032, 1, "X05"]
    - [2460904.711229, 1, "X05"]
    - [2460904.869724, 1, "X05"]
    - [2460914.851601, 1, "X05"]
    - [2460914.862786, 1, "X05"]
    - [2460914.870949, 1, "X05"]
    - [2460914.886973, 1, "X05"]
    - [2460914.894091, 1, "X05"]
    - [2460915.682215, 1, "X05"]
    - [2460994.667697, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/five-rubin-kbo-itf-multiopp-locks/verify.py"
  repo: null
  data_inputs: "Public MPC get-obs (X05) and Isolated Tracklet File (568, W84/807, T09), live MPC WAMO, CADC CFHT/MegaCam cutouts (758324p/340p/357p, CFHTLS Very_Wide), ESA Gaia DR3, Legacy Survey DR10, IMCCE SkyBoT, and G. Cerati (2026, arXiv:2611.38833v1 Table 2)."
  files:
    - path: findings/code/five-rubin-kbo-itf-multiopp-locks/verify.py
      label: "Self-contained stdlib 10-body N-body propagator and verifier recomputing all 5 orbits, residuals, rates, and H_V"
    - path: findings/code/five-rubin-kbo-itf-multiopp-locks/orbits_5tnos.csv
      label: "Barycentric 10-body elements (a, e, i, q, Q, node, peri, M), uncertainties, RMS, H_V, and null controls"
    - path: findings/code/five-rubin-kbo-itf-multiopp-locks/astrometry_5tnos.csv
      label: "All 126 primary observations (103 X05 + 23 ITF) with exact 10-body O − C residuals"
    - path: findings/code/five-rubin-kbo-itf-multiopp-locks/audit_summary.json
      label: "Forensic pixel/WCS/null receipts, live WAMO status I checks, 807 duplicate comparison, and prior-art cross-check"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); CFHT/MegaCam CFHTLS Very_Wide observers (568, AK5434); CTIO Blanco 4 m / DECam archival observers (W84/807, S010560, RL021S7, HvvC1ie); Subaru/HSC archival observers (T09, RL021PV)"
  measured_by: "Public MPC X05, 568, W84/807, and T09 ITF astrometry as archived; independent 2004 CFHTLS pixel verification and 10-body orbit linkages by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "MPC Vera C. Rubin Observatory (X05) + MPC ITF (568 CFHT, W84/807 DECam, T09 Subaru HSC) + CADC CFHTLS + Legacy Survey DR10"
  release: "Live MPC get-obs/WAMO/ITF/distant_extended.json.gz, CADC CFHT/MegaCam, Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public archival data (MPC, CADC CFHT, Gaia DR3, Legacy Survey DR10, IMCCE SkyBoT)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs and distant_extended.json.gz (9,697 distant objects): all 5 targets strictly 1-opp X05 only; 0 other known distant objects within 120″"
    - "Live MPC WAMO on AK5434 (568), S010560 (W84), RL021S7 (W84 & 807), RL021PV (T09), and HvvC1ie (W84): 100% status 'I' with iau_desig null"
    - "IMCCE SkyBoT 300″ cones at all 5 archival epochs (0 known TNO interlopers)"
    - "SkyDex main and PRs (incl. PR #2200), GCT-407 (467 rows, exact 1-parameter M0 check), arXiv:2611.14330v4/v5 (incl. 23 ADES PSVs), arXiv:2611.38833v1 (all 6 ancillary CSVs), live arXiv API, and Zenodo API"
  result: "0 archival precovery claims across all sources; all 5 targets remain 1-opp in MPC and all 5 ITF tracklets remain status 'I'. Prior-art note: G. Cerati (2026, arXiv:2611.38833v1 Table 2) listed 4 unsubmitted June 2026 Rubin/Fink alerts for 2025 OT345 with no pre-2025 archival data."
reported_to: "not yet"
---

## Plain-language summary

Early Vera C. Rubin Observatory surveys are discovering icy worlds beyond Neptune, but single-season arcs leave their long-term orbits uncertain. Matching five unlinked archival tracklets from CFHT, DECam, and Subaru locks 6-to-21-year orbits for five 105–322 km worlds, including a pixel-verified 2004 CFHT recovery and an eccentric body reaching 88 AU.

## Introduction

Single-opposition Rubin (X05) arcs cannot separate cold classical Kuiper Belt objects from excited or scattering populations. Pairing X05 astrometry with unlinked Minor Planet Center Isolated Tracklet File (ITF) tracklets across archival 4–8 m telescopes tests multi-year orbit stability before further Rubin seasons arrive.

## Methods

We linked one-opposition Rubin X05 candidates to slow ITF tracklets confirmed unlinked by live MPC WAMO (`status = I`, `iau_desig = null`). All five orbits were refitted with a self-contained 10-body (Sun, eight planets, Pluto) N-body integrator with 1PN relativity and 4-step light-time correction (`verify.py`). Every lock cleared SkyBoT and 9,697-object MPC interloper screens, intra-night rate checks (`|Δv| = 0.025–0.061″/h`), and 2,000-trial non-wrapping local (`±45 d`) and global ALL-ITF shifted-sky nulls. For 2025 OT345, we verified raw 2004 CFHTLS MegaCam cutouts (`758324p`, `758340p`, `758357p`) against Legacy Survey DR10.

## Results

All five linkages lock across 5.97–21.24 yr with 10-body `RMS_1D = 0.0496–0.1078″`, `χ²/dof(0.10″) = 0.26–1.41`, and `0/2,000` local and global `n >= 3` tight nulls.

| Object (ITF, Stn) | Arc (N) | Bary. a, e, q, i | RMS_1D (χ²/dof) | H_V (D, km) |
| :--- | :--- | :--- | :--- | :--- |
| 2025 OT345 (AK5434, 568) | 21.24 yr (19) | 45.137, 0.1428, 38.692, 1.488° | 0.1008″ (1.21) | 7.00 (118–264) |
| 2026 EM127 (S010560, W84) | 12.26 yr (44) | 46.238, 0.0970, 41.752, 19.523° | 0.0496″ (0.26) | 6.57 (144–322) |
| 2026 GK26 (RL021S7, W84) | 13.23 yr (16) | 59.991, 0.4674, 31.953, 15.372° | 0.0691″ (0.59) | 7.14 (111–248) |
| 2026 GF25 (RL021PV, T09) | 6.38 yr (17) | 43.514, 0.0639, 40.732, 6.104° | 0.1078″ (1.41) | 7.26 (105–234) |
| 2025 LE6 (HvvC1ie, W84) | 5.97 yr (30) | 46.368, 0.1176, 40.916, 3.689° | 0.0869″ (0.84) | 7.26 (105–235) |

2026 EM127 reaches `0.0496″` 1D RMS (44 obs), while 2026 GK26 occupies a scattering orbit (`Q = 88.03 AU`). Raw 2004 CFHTLS `g.MP9401` cutouts confirm 2025 OT345 at `7.4–8.9σ` (`g = 23.77`, `ΔH = −0.39 mag`) over blank DR10 sky, explaining MPC's `r`-band label (`p_V = 0.20–0.04` diameters above).

## Discussion

G. Cerati (2026, arXiv:2611.38833v1 Table 2) independently associated four unsubmitted June 2026 Rubin/Fink alerts with 2025 OT345 (no pre-2025 data); projecting that 2025+2026 orbit back 21.24 yr validates our 2004 CFHT AK5434 link to `+0.19″` (`0.11σ`) cross-track (`3-opp RMS_1D = 0.1078″`, `a = 45.332 AU`, `q = 39.54 AU`). On 2026 GK26, RL021S7 appears under both `W84` (primary, `0.0691″`) and `807` (`0.0728″`, `a = 60.014 AU`) from the same 2013-03-17 DECam exposures and should be linked together. Formal MPC linkage submission and third-opposition pixel recovery are next.
