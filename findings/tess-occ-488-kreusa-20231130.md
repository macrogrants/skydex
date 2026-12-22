---
id: tess-occ-488-kreusa-20231130
name: "(488) Kreusa TESS S072 Space-Based Stellar Occultation Candidate"
short_description: "Single-cadence -7.16% (A/MAD=30.1, r_PSF=+0.954) space occultation by (488) Kreusa in TESS S072, 40 R_Earth from Earth"
subtitle: "TESS Sector 72 (200 s FFI) · 2023-11-30 18:22:11 UTC · Earth miss 40.0 R_Earth · 2D PRF Δχ² = 495.2 (GLS 1,279.5)"
claim: "Reports a high-confidence archival space-based stellar occultation candidate of Gaia DR3 3424757959203232512 (TIC 269561393, G = 12.12, T = 10.72) by main-belt asteroid (488) Kreusa (D = 168.1 ± 2.1 km, NEOWISE) in TESS Sector 72 200 s Full-Frame Images at 2023-11-30 18:22:11 UTC (spacecraft-aligned row 8064, QUALITY = 0). Under a unified central 7×7 (49-pixel) 20th-percentile background and curvature-free four-neighbor cubic 2D-PSF matched filter, the target cadence exhibits a -7.161% flux deficit (MAD = 0.238%, A/MAD = 30.06, 0/8,959 quiet-frame exceedances, p_emp = 1.12e-4), a 2D difference-image PSF correlation r_PSF = +0.954 (99th-percentile sector null +0.69; 0/8,959 event-specific joint exceedances; 1/8,959 full-sector and 0/1,795 stride-5 non-overlapping hits at fixed A/MAD >= 4.0 and r_PSF >= 0.70), and 0/9 matching dips among bright (>100 e-/s) field stars in the same 25×25 frame. A 2D pixel-level forward PRF model comparison favors an occultation (H1) over a pointing-jitter + smooth-continuum null (H0) by Δχ² = 495.2 (independent pixels; Δχ²_cov = 1,279.5 under full 25×25 empirical covariance; variance-inflated Δχ²_cal = 64.0) vs. max 7.73 (10.01 GLS) across 54 near-miss controls, 0.17 on a same-CCD field star at the identical cadence, and zero positive dips across 12 matched close-appulse moving-PRF controls (f_occ = -2.09% to -0.18%). Calibrated with exact 2 s on-board cosmic-ray mitigation (CRMITEN=True, CRBLKSZ=10), the model-conditional chord is 174 ± 32 km (15.1 ± 2.8 s), consistent with NEOWISE D = 168.1 km and DAMIT 3D Models 16430/16431. Geocentric cross-track Earth miss distance is 40.0 R_Earth (255 Mm at 15:10 UTC; TESS projected distance 44.9 R_Earth at 18:22 UTC; ICRF parallax 192.96 arcsec), confirming strict ground unobservability."
claim_type: discovery
status: candidate
kind: asteroid-occultation
uat:
  - "Asteroid occultation"
  - "Main belt asteroids"
  - "Stellar occultation"
moving: false
discoverer: "Wenyao Linxi (@wenyaolinxi)"
discovered_date: "2026-12-22"
viewer: data-plot

images:
  cutout: "findings/assets/tess-occ-488-kreusa-20231130/cutout.webp"
  cutout_label: "TESS S072 25×25 (8.8'×8.8') curvature-free difference image at 2023-11-30 18:22 UTC (blue = -7.16% PSF dip, r_PSF = +0.954; 0/9 bright field stars dipped)"
  cutouts:
    - src: "findings/assets/tess-occ-488-kreusa-20231130/cutout.webp"
      label: "TESS S072 25×25 difference image (idx 8064, r_PSF = +0.954)"
      crosshair: true
    - src: "findings/assets/tess-occ-488-kreusa-20231130/geometry_map.webp"
      label: "Besselian fundamental-plane cislunar geometry & DAMIT Model 16430 3D chord"
      crosshair: false
  crosshair: true
  fov_arcsec: 525
  scale_label: "8.8' × 8.8' (25×25 TESS px, 21\"/px)"

coords:
  ra_deg: 89.804293
  dec_deg: 23.401918
  epoch_mjd: 60278.76541

identifiers:
  - "(488) Kreusa"
  - "TIC 269561393"
  - "Gaia DR3 3424757959203232512"

summary_rows:
  - label: occultation dip
    value: "-7.161% (A/MAD = 30.06)"
    dim: "MAD = 0.238% · r_PSF = +0.954 (99th pct +0.69) · 0/8,959 event joint null"
  - label: 2d forward prf
    value: "Δχ² = 495.2 (GLS 1,279.5)"
    dim: "var.-scaled 64.0 · f_occ = 6.80–7.57% (cond.) · 54 near-miss max 7.73 · 12 close-appulse 0 dips"
  - label: crm-calibrated chord
    value: "174 ± 32 km (15.1 ± 2.8 s)"
    dim: "Exact 2 s CRM (CRBLKSZ=10) · NEOWISE D = 168.1 ± 2.1 km · DAMIT Model 16430 consistent"
  - label: cislunar geometry
    value: "Earth miss 40.0 R⊕ (255 Mm)"
    dim: "TESS intercept at 44.9 R⊕ (18:22 UTC) · ICRF parallax 192.96\" · 100% ground-invisible"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Time from TESS-centric Mid-CA (minutes)"
    y_label: "Cubic 2D-PSF Matched-Filter Residual (%)"
    y_ref: 0.0
    highlight_x: 1.25
    series:
      - label: "TESS S072 200 s FFI Cubic 2D-PSF Residual (%)"
        color: "#dc2626"
        points:
          - [-45.42, -0.284, 0.238]
          - [-42.08, 0.09, 0.238]
          - [-38.75, 0.229, 0.238]
          - [-35.42, -0.274, 0.238]
          - [-32.08, 0.009, 0.238]
          - [-28.75, 0.257, 0.238]
          - [-25.42, -0.456, 0.238]
          - [-22.08, 0.639, 0.238]
          - [-18.75, -0.651, 0.238]
          - [-15.42, 0.505, 0.238]
          - [-12.08, -0.41, 0.238]
          - [-8.75, 0.389, 0.238]
          - [-5.42, -1.488, 0.238]
          - [-2.08, 4.885, 0.238]
          - [1.25, -7.161, 0.238]
          - [4.58, 4.759, 0.238]
          - [7.92, -1.277, 0.238]
          - [11.25, 0.209, 0.238]
          - [14.58, -0.166, 0.238]
          - [17.92, 0.013, 0.238]
          - [21.25, 0.124, 0.238]
          - [24.58, -0.152, 0.238]
          - [27.92, 0.093, 0.238]
          - [31.25, -0.089, 0.238]
          - [34.58, 0.322, 0.238]
          - [37.92, -0.663, 0.238]
          - [41.25, 0.898, 0.238]
          - [44.58, -0.919, 0.238]
          - [47.92, 0.688, 0.238]

reproduce:
  command: "python3 findings/code/tess-occ-488-kreusa-20231130/reproduce_kreusa_occ.py --download"
  files:
    - path: "findings/code/tess-occ-488-kreusa-20231130/reproduce_kreusa_occ.py"
      label: "Self-contained MAST TESScut downloader, unified 49-px cubic 2D-PSF filter, 2D PRF fit, and 2 s CRM simulator"
    - path: "findings/code/tess-occ-488-kreusa-20231130/kreusa_v4p1_audit.json"
      label: "Machine-readable v4.1 audit ledger (photometry, dual nulls, 25×25 GLS, moving-PRF controls, DAMIT 3D)"
  data_inputs: "MAST TESScut Sector 72 25×25 FFI cutout centered on RA=89.804293, Dec=+23.401918; Gaia DR3 3424757959203232512; JPL Horizons 500@-95 and 500@399 for SPKID 20000488; DAMIT Models 16430/16431"

credit:
  observed_by: "NASA TESS Mission (Sector 72, 200 s FFI)"
  measured_by: "Wenyao Linxi (@wenyaolinxi) with AI-assisted analysis & multi-agent peer review"
  found_by: "Wenyao Linxi (@wenyaolinxi)"

data:
  survey: "TESS (MAST TESScut 200 s FFI)"
  release: "Sector 72 (Cycle 6, Extended Mission 2)"
  usage_rules: "Public MAST / NASA TESS archival data; CC BY 4.0 (finding) / MIT (code)"

known_check:
  date: "2026-12-22"
  sources:
    - "arXiv"
    - "OpenAlex"
    - "NASA ADS"
    - "Zenodo"
    - "SIMBAD"
    - "Minor Planet Bulletin / IOTA"
    - "Skydex internal corpus (1,989 findings)"
  result: "No prior report of a 2023-11-30 TESS space-based stellar occultation of TIC 269561393 / Gaia DR3 3424757959203232512 by (488) Kreusa (only an unrelated 2023-09-04 ground-based Kreusa occultation appears in MPB; zero matches in arXiv, ADS, OpenAlex, Zenodo, SIMBAD, or Skydex)."

reported_to: "not yet"
---

## Plain-language summary

While orbiting two-thirds of the way to the Moon, NASA's TESS space telescope caught the 168-km main-belt asteroid **(488) Kreusa** blocking the 12th-magnitude star **TIC 269561393** on 30 November 2023, imprinting a sharp 7.16% single-frame dip in a 200-second Full-Frame Image. Because Kreusa's shadow missed Earth's center by 40 Earth radii (255,000 km), this space-based occultation was completely invisible from Earth.

## Photometric & Pixel-Level Verification

From a 13-sector archival TESS FFI search (`3,118,536` on-silicon Gaia DR3 `G <= 13.0` star-sectors cross-matched against `7,341` JPL SBDB small bodies via a 7-planet RK4 N-body pre-filter and `500@-95` Horizons refinement; `11` nominal direct impacts `b <= R_ast`), **(488) Kreusa** (`S072`, `2023-11-30 18:22:11 UTC`, spacecraft-aligned `TIME - TIMECORR` row `8064`, `dt_sc = +75.0 s`, `QUALITY = 0`) is our sole Tier 1 flagship candidate:

- **Unified 49-px cubic 2D-PSF matched filter:** Subtracting the 20th-percentile background of the central `7×7` stamp and evaluating the curvature-free four-neighbor cubic residual (annihilating Kreusa's smooth `+44.7%` brightening bell up to cubic order) yields **`r_k = -7.161%`**, `MAD = 0.238%`, dimensionless **`A/MAD = 30.06`** (not Gaussian sigma), `0 / 8,959` quiet-frame exceedances (`p_emp = 1.12e-4`), and **`r_PSF = +0.954`** (sector 99th-pct null `+0.69`). Event-specific joint `(dip & r_PSF)` exceedances are **`0 / 8,959`** (`0 / 1,795` stride-5); fixed-threshold (`A/MAD >= 4.0, r_PSF >= 0.70`) hits are `1 / 8,959` (`row 2489`) and `0 / 1,795` stride-5. In the same `25×25` frame, **`0 / 9`** bright (`>100 e-/s`) and **`0 / 11`** moderate (`>30 e-/s`) field stars dipped.
- **2D forward PRF comparison (`H1` vs. `H0`):** On the `5×5` core, adding an occultation term improves over a pointing-jitter + tilted-sky + smooth-continuum null (`H0`) by **`Delta-chi2 = 495.2`** (`chi2: 642.2 -> 147.1`, `rchi2 = 7.74`, `f_occ = 6.80%`, `|dx|,|dy| < 0.002 px`) under independent pixels and **`Delta-chi2_cov = 1,279.5`** (`f_occ = 7.40%`) under the full `25×25` empirical quiet-frame covariance (`N_cov = 4,455`). Because `rchi2(H1) = 7.74` reflects TESS's undersampled `21"/px` PRF rather than an exact absolute fit, `f_occ` and the chord are explicitly model-conditional; inflating pixel variance to force `rchi2 = 1.0` still leaves **`Delta-chi2_cal = 64.0`** (`125.8` GLS). Across 54 near-miss controls, max `Delta-chi2 = 7.73` (`10.01` GLS); a same-CCD field star at exact cadence `8064` gives `0.17` (`flanking max 4.70`); and 12 matched close-appulse moving-PRF controls (`0.19-0.61 px`) yield **zero positive dips** (`f_occ = -2.09%` to `-0.18%` vs. `+7.57%` at `8064`).

## 2 s CRM Calibration, Geometry & Context

FITS headers confirm `CRMITEN=True`, `CRBLKSZ=10`, and `DEADC=0.792`. Exact `2 s` CRM Monte Carlo simulation predicts a `b = 0` drop of `6.84%` (ceiling `7.85%`) for NEOWISE `D = 168.1 ± 2.1 km`, inverting `-7.16%` to a model-conditional chord of **`174 ± 32 km` (`15.1 ± 2.8 s`)**, matching DAMIT Models 16430/16431 (`max 3D chord = 193 km`). Own-field blind injection (`N = 400` in Kreusa's cube; `N = 2,000` across 5 cubes) yields `0 / 2,000` null false alarms (conditional i.i.d. 95% upper bound `0.150%/trial`, noting S072 cross-field overlaps). JPL Horizons `500@399` (`REF_PLANE='FRAME'`) confirms an **Earth CA miss of `40.0 R_Earth` (`255 Mm`, `15:10 UTC`)** and a **TESS intercept distance of `44.9 R_Earth` (`286 Mm`, `18:22 UTC`; parallax `192.96"`)**. Full audit ledgers are in `findings/code/tess-occ-488-kreusa-20231130/kreusa_v4p1_audit.json`.
