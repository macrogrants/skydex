---
id: three-3facility-3opp-rubin-tnos
name: "2025 OT342, 2026 DJ69, and 2026 GU27"
batch_count: 3
short_description: "Three-facility archival CFHT, DECam, Subaru, and KPNO recoveries lock 3-to-25-year orbits for three Rubin icy worlds"
claim: "Thirteen newly measured Gaia DR3-anchored archival CFHT/MegaCam (568) and DECam (W84) pixel detections combined with two unlinked MPC Isolated Tracklet File entries (RL021QL from Subaru/HSC T09; RL021WM from KPNO 695) upgrade three single-opposition Rubin (X05) trans-Neptunian worlds (2025 OT342, 2026 DJ69, and 2026 GU27) to three-opposition, three-facility orbits spanning 3.12–25.22 yr (77 observations, 10-body RMS_1D 0.0572–0.0992″)."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
github:
  - "nnnvs"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 328.3393983
  dec_deg: -18.2427540
  epoch_mjd: 60932.29585137
identifiers:
  - "2025 OT342"
  - "K25OY2T"
  - "2026 DJ69"
  - "K26D69J"
  - "RL021QL"
  - "2026 GU27"
  - "K26G27U"
  - "RL021WM"
images:
  cutout: findings/assets/three-3facility-3opp-rubin-tnos/hero.webp
  cutout_label: "Raw archival CFHT (568) and DECam (W84) pixel recoveries versus blank Legacy Survey DR10 sky (18″ × 18″, N-up, E-left)"
  figure: findings/assets/three-3facility-3opp-rubin-tnos/orbits.webp
  figure_label: "Barycentric (a, q), (a, i), and 10-body astrometric residuals across all five observatories (77 observations)"
  crosshair: false
  fov_arcsec: 18
  scale_label: "18″ × 18″ per panel (North up, East left)"
summary_rows:
  - label: objects
    value: "3 TNOs (109–392 km)"
    dim: "H_V 6.15–7.19 · 2025 OT342, 2026 DJ69, 2026 GU27"
  - label: arc upgrade
    value: "1 → 3 opp (3.12–25.22 yr)"
    dim: "59 X05 + 5 ITF (T09/695) + 13 new pixels (568/W84)"
  - label: lead orbits
    value: "q 44.57 AU · i 31.09°"
    dim: "2025 OT342 detached; 2026 GU27 25.22-yr high-i lock"
  - label: astrometry
    value: "RMS_1D 0.0572–0.0992″"
    dim: "10-body N-body · χ²/dof 0.388–1.168"
  - label: controls
    value: "0–1 / 2,000 global nulls"
    dim: "0/814 CFHT sky nulls · 4/4 ADES 2022 dry-run OK"
viewer_data:
  export_pill: "3 Rubin TNOs · 3-facility 3-opp · 3.12–25.22 yr"
  orbits_file: findings/code/three-3facility-3opp-rubin-tnos/orbits_3tnos.csv
  el:
    a: 47.533426
    e: 0.062444
    i: 19.636271
    node: 339.018926
    peri: 289.323552
    M0: 49.748641
    n: 0.00300952
    epoch: 2460885.889727
  obs_jd: [2459792.886162, 2459792.887370, 2459792.888582, 2460532.626827, 2460544.612976, 2460544.666877, 2460547.607473, 2460874.703672, 2460875.882143, 2460875.884355, 2460875.889567, 2460876.725886, 2460876.892967, 2460876.893436, 2460877.608634, 2460877.642246, 2460877.644527, 2460879.597864, 2460879.600579, 2460879.633834, 2460885.848617, 2460885.872241, 2460885.888702, 2460885.889150, 2460894.867509, 2460894.869396, 2460894.884100, 2460901.857652, 2460901.868713, 2460901.879145, 2460901.890418, 2460904.740902, 2460904.808627, 2460904.839660, 2460904.851056, 2460921.741985, 2460921.748782, 2460921.751101, 2460932.795851]
  nights:
    - [2459792.886162, 0, "568"]
    - [2459792.887370, 0, "568"]
    - [2459792.888582, 0, "568"]
    - [2460532.626827, 0, "W84"]
    - [2460544.612976, 0, "W84"]
    - [2460544.666877, 0, "W84"]
    - [2460547.607473, 0, "W84"]
    - [2460874.703672, 1, "X05"]
    - [2460875.882143, 1, "X05"]
    - [2460875.884355, 1, "X05"]
    - [2460875.889567, 1, "X05"]
    - [2460876.725886, 1, "X05"]
    - [2460876.892967, 1, "X05"]
    - [2460876.893436, 1, "X05"]
    - [2460877.608634, 1, "X05"]
    - [2460877.642246, 1, "X05"]
    - [2460877.644527, 1, "X05"]
    - [2460879.597864, 1, "X05"]
    - [2460879.600579, 1, "X05"]
    - [2460879.633834, 1, "X05"]
    - [2460885.848617, 1, "X05"]
    - [2460885.872241, 1, "X05"]
    - [2460885.888702, 1, "X05"]
    - [2460885.889150, 1, "X05"]
    - [2460894.867509, 1, "X05"]
    - [2460894.869396, 1, "X05"]
    - [2460894.884100, 1, "X05"]
    - [2460901.857652, 1, "X05"]
    - [2460901.868713, 1, "X05"]
    - [2460901.879145, 1, "X05"]
    - [2460901.890418, 1, "X05"]
    - [2460904.740902, 1, "X05"]
    - [2460904.808627, 1, "X05"]
    - [2460904.839660, 1, "X05"]
    - [2460904.851056, 1, "X05"]
    - [2460921.741985, 1, "X05"]
    - [2460921.748782, 1, "X05"]
    - [2460921.751101, 1, "X05"]
    - [2460932.795851, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/three-3facility-3opp-rubin-tnos/verify.py"
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam (568, program 22AH99), NOIRLab DECam InstCal single-CCD FITS (W84; programs 2024A-755342, 2019A-0913, 2013A-0611), live MPC get-obs (X05) and Isolated Tracklet File (T09 RL021QL, 695 RL021WM), Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/three-3facility-3opp-rubin-tnos/verify.py
      label: "Pure-stdlib 10-body N-body verifier recomputing orbits, residuals, LOOpO holdouts, photometry, and ADES checks"
    - path: findings/code/three-3facility-3opp-rubin-tnos/orbits_3tnos.csv
      label: "Barycentric elements (a, e, q, Q, i, node, peri, M0), uncertainties, RMS, H_V, and diameter bounds"
    - path: findings/code/three-3facility-3opp-rubin-tnos/astrometry_3tnos.csv
      label: "All 77 observations across X05, 568, W84, T09, and 695 with 10-body O − C residuals and observer vectors"
    - path: findings/code/three-3facility-3opp-rubin-tnos/audit_summary.json
      label: "LOOpO holdouts, multi-Delta cold starts, null tests, WAMO receipts, and MPC dry-run receipts"
    - path: findings/code/three-3facility-3opp-rubin-tnos/2025_OT342_568_fixed.psv
      label: "ADES 2022 PSV for 3 Gaia-DR3-anchored CFHT 568 detections of 2025 OT342 (dry-run validated)"
    - path: findings/code/three-3facility-3opp-rubin-tnos/2025_OT342_W84_2024.psv
      label: "ADES 2022 PSV for 4 Gaia-DR3-anchored DECam W84 detections of 2025 OT342 (dry-run validated)"
    - path: findings/code/three-3facility-3opp-rubin-tnos/2026_DJ69_W84_2019.psv
      label: "ADES 2022 PSV for 4 Gaia-DR3-anchored DECam W84 detections of 2026 DJ69 (dry-run validated)"
    - path: findings/code/three-3facility-3opp-rubin-tnos/2026_GU27_W84_2013.psv
      label: "ADES 2022 PSV for 2 Gaia-DR3-anchored DECam W84 detections of 2026 GU27 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); CFHT/MegaCam (568, program 22AH99 PI R. Wainscoat, QSO Team); CTIO Blanco 4 m / DECam (W84; programs 2024A-755342 PI Y. Shen, 2019A-0913 PI J. Carballo-Bello, 2013A-0611 PI D. Mackey); Subaru/HSC (T09, RL021QL); KPNO 4 m (695, RL021WM)"
  measured_by: "Public MPC X05, T09, and 695 astrometry as archived; 13 newly measured Gaia DR3-anchored CFHT (568) and DECam (W84) pixel detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CADC CFHT/MegaCam (568) + NOIRLab DECam (W84) + MPC Rubin Observatory (X05) & ITF (T09/695) + Gaia DR3 + Legacy Survey DR10"
  release: "Public CFHT/MegaCam and DECam InstCal CCDs, live MPC get-obs/WAMO/ITF/distant_extended.json.gz, Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public open-archive data (CADC, NOIRLab, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs, query-identifier, and distant_extended.json.gz (9,697 distant bodies): all three targets strictly 1-opp X05 only; 0 other known TNOs within 120″"
    - "Live MPC WAMO on RL021QL (T09, n=3) and RL021WM (695, n=2): 5/5 lines strictly status 'I' with iau_desig null"
    - "IMCCE SkyBoT 300″ cones at all archival epochs (0 other TNO interlopers)"
    - "SkyDex repository (16,093 files) and 200+ PRs (incl. PR #2200), GCT-407 (467 rows, exact 1-param M0 test), arXiv:2611.14330v4-v5 (all MRTs and 23 PSVs), arXiv:2611.38833v1 (all 6 CSVs), and live arXiv/Zenodo APIs"
  result: "0 prior claims across all checked catalogs, preprints, and repositories; all three targets remain single-opposition at the MPC and both ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Short single-season Rubin Observatory arcs leave newly discovered icy worlds beyond Neptune with uncertain paths. Combining archival Canada-France-Hawaii Telescope and Dark Energy Camera exposures with two unlinked Subaru and Kitt Peak sightings locks three-opposition, three-facility orbits spanning 3 to 25 years for three 109–392 km trans-Neptunian worlds.

## Introduction

Two-opposition outer Solar System linkages can mask radial-velocity degeneracies or survey magnitude offsets. Adding an independent third opposition from a third observatory confirms each linkage physically and pins down perihelion, inclination, and dynamical class.

## Methods

We linked public Rubin (X05) astrometry to archival sightings from CFHT/MegaCam (568), CTIO/DECam (W84), Subaru/HSC (T09), and KPNO 4 m (695) using a 10-body (Sun, eight planets, and Pluto) barycentric N-body integrator with IAU 2006A topocentric parallax and light-time iteration. Each newly measured CFHT and DECam CCD was re-anchored to proper-motion-propagated Gaia DR3 stars (quadratic WCS, leave-one-out scatter 0.0149–0.0588″) at mid-exposure UTC, removing a ~0.35″ MegaCam corner distortion on 2025 OT342 and a ~0.25″ pre-Gaia offset on 2013 DECam. All locks passed cold-start Leave-One-Opposition-Out (LOOpO) holdouts, Legacy Survey DR10 blank-sky checks, and non-wrapping empirical nulls (3,000 CFHT sky shifts; 2,000 global ALL-ITF shifts).

## Results

All three worlds lock across three oppositions and three facilities with 0.0572–0.0992″ 1D RMS and multi-Δ cold-start convergence within 10⁻⁵ AU.

| Object (ITF) | Facilities (Arc) | N | Bary. a / e / q / i | RMS_1D (χ²/dof) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2025 OT342 | 568+W84+X05 (3.12 yr) | 39 | 47.5334 / 0.06244 / 44.565 / 19.636° | 0.0970″ (1.019) | 6.15 (175–392 km) |
| 2026 DJ69 (RL021QL) | T09+W84+X05 (10.06 yr) | 19 | 47.6453 / 0.15467 / 40.276 / 7.752° | 0.0572″ (0.388) | 6.46 (152–340 km) |
| 2026 GU27 (RL021WM) | 695+W84+X05 (25.22 yr) | 19 | 46.1861 / 0.14007 / 39.717 / 31.091° | 0.0992″ (1.168) | 7.19 (109–243 km) |

On 2025 OT342, three 2022 CFHT frames (18.9–21.4σ, 0/814 mag-gated nulls) and four 2024 DECam frames (3.8–15.5σ) lock a detached orbit (q = 44.565 ± 0.013 AU; LOOpO 2024 miss 0.209″). On 2026 DJ69 and 2026 GU27, blind 2019 (13.3–17.0σ, W84 RMS 0.0306″) and 2013 (8.1–10.2σ) DECam detections confirm T09 (1/2,000 nulls) and 695 (0/2,000 nulls) at 3.81″ and 6.41″ LOOpO accuracy, matching Rubin Lupton H_V to +0.02 and +0.12 mag. All four ADES 2022 PSVs pass MPC test validation; `verify.py` reproduces every 10-body orbit, LOOpO holdout, and PSV offline.

## Discussion

Two 2024-08-22 DECam frames of 2025 OT342 had shallower transparency (3.8σ, 6.7σ), though bracketing 13.1σ and 15.5σ nights anchor 2024 firmly. Rough historical survey magnitudes on 2016 T09 (+1.06 mag) and 2001 695 (+0.93 mag) plus up to 0.26″ pre-Gaia astrometric scatter on 2001 695 are resolved by the Gaia-calibrated DECam middle oppositions. Formal MPC submission and multi-Myr resonant integrations (near the 2:1 Neptune resonance for 2025 OT342 and 2026 DJ69) are the next steps.
