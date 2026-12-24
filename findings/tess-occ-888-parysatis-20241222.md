---
id: tess-occ-888-parysatis-20241222
name: "(888) Parysatis TESS S087 Space-Based Stellar Occultation Candidate"
short_description: "Single 200 s TESS FFI shows a -1.24% (A/MAD=8.7) deficit at the predicted (888) Parysatis occultation, 37.9 R⊕ miss"
subtitle: "TESS Sector 87 (200 s FFI, FFIINDEX 1054002) · 2024-12-22 18:41 UTC · Earth miss 37.87 R⊕ · 2D PRF Δχ² = 14.6"
claim: "Reports an archival space-based stellar occultation candidate of the isolated bright star TIC 202054103 (Gaia DR3 3351221766842135168, G = 10.73, T = 9.76, RUWE = 0.94, f_PSF = 0.991) by the main-belt asteroid (888) Parysatis (NEOWISE D = 44.75 ± 0.37 km) in a single 200 s TESS Sector 87 Full-Frame Image (tess2024357183933-s0087-1-3-0284-s_ffic.fits, FFIINDEX 1054002, TESScut row 1833; exposure start 18:39:31.138 UTC, mid-exposure 18:41:11.128 UTC; QUALITY = 0 across all five stencil frames). Propagating Gaia DR3 proper motion and parallax with JPL Horizons 500@-95 predicts closest approach at 2024-12-22 18:41:17.46 UTC (b = 4.10 km, v_perp = 9.495 km/s; 3.61 km without parallax; independent PySyzygos 4.50 km), placing the event well inside the exposure and ~37.87 R⊕ (241.5 Mm; ICRF parallax 260.45 arcsec) from Earth's center. Under a central 7×7 (49-pixel) 20th-percentile background and four-neighbor cubic 2D-PSF matched filter, row 1833 exhibits a -1.241% template deficit (MAD = 0.143%, A/MAD = 8.70, r_PSF = +0.821 vs. 99th-percentile local null +0.59; 0/9,182 quiet windows deeper than -1.241%, while a fixed A/MAD >= 4.0 and r_PSF >= 0.70 cut selects 1/9,182 additional quiet window at row 5599 with -0.581%, r = +0.728), a local dip in raw 3×3 aperture flux (adjacent frames +1.01% and +0.91% brighter), 0/6 field stars at >=3 MAD, and a correlated 2D forward PRF preference Δχ² = 14.64 (f_occ = 0.95%). Because the single 200 s exposure does not resolve ingress or egress, timing-constrained 1.98 s CRM sensitivity modeling (predicted center at 106.33 s inside the 100–120 s block, sigma_t = 0.29–2.0 s) yields conditional chord quantiles of 37.8–38.0 km (16–84th pct 35.3–40.3 km; vs. 38.7 km, 35.9–48.1 km under an unconstrained 0–200 s uniform-phase prior) and remains subject to unmodeled shape, astrometric, and sub-exposure uncertainties."
claim_type: discovery
status: candidate
kind: asteroid-occultation
uat:
  - "Asteroid occultation"
  - "Main belt asteroids"
  - "Stellar occultation"
moving: false
discoverer: "Wenyao Linxi (@wenyaolinxi)"
discovered_date: "2026-12-23"
viewer: data-plot

images:
  cutout: "findings/assets/tess-occ-888-parysatis-20241222/cutout.webp"
  cutout_label: "TESS S087 25×25 (8.8'×8.8') four-neighbor cubic difference image at row 1833 (blue = -1.24% PSF deficit, r_PSF = +0.821; 0/6 field stars >= 3 MAD)"
  cutouts:
    - src: "findings/assets/tess-occ-888-parysatis-20241222/cutout.webp"
      label: "TESS S087 25×25 cubic difference image (row 1833, r_PSF = +0.821)"
      crosshair: true
    - src: "findings/assets/tess-occ-888-parysatis-20241222/geometry_map.webp"
      label: "Raw 3×3 aperture dip & 37.87 R⊕ cislunar shadow geometry"
      crosshair: false
  crosshair: true
  fov_arcsec: 525
  scale_label: "8.8' × 8.8' (25×25 TESS px, 21\"/px)"

coords:
  ra_deg: 101.409570
  dec_deg: 11.781209
  epoch_mjd: 60666.77867

identifiers:
  - "(888) Parysatis"
  - "TIC 202054103"
  - "Gaia DR3 3351221766842135168"

summary_rows:
  - label: template deficit
    value: "-1.241% (A/MAD = 8.70)"
    dim: "MAD = 0.143% · r_PSF = +0.821 (99th pct +0.59) · 0/9,182 deeper (1/9,182 fixed cut at row 5599)"
  - label: 2d prf & raw 3×3
    value: "Δχ² = 14.64 (f_occ = 0.95%)"
    dim: "Same-frame correlated estimate · raw 3×3 neighbors +1.01%/+0.91% · 0/6 field stars >= 3 MAD"
  - label: crm sensitivity
    value: "37.8–38.0 km (timed 1.98 s)"
    dim: "16–84th pct 35.3–40.3 km (σ_t=0.29–2 s at 106.3 s) · uniform prior 38.7 (35.9–48.1) km · NEOWISE 44.75 km"
  - label: cislunar geometry
    value: "Earth miss 37.87 R⊕ (241.5 Mm)"
    dim: "FFIINDEX 1054002 · b = 4.10 km (with Gaia parallax) · absent from MIT S87 2m/20s target lists"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Time from TESS-centric Predicted CA (minutes)"
    y_label: "Cubic 2D-PSF Matched-Filter Residual (%)"
    y_ref: 0.0
    highlight_x: -0.1
    series:
      - label: "TESS S087 200 s FFI Cubic 2D-PSF Residual (%)"
        color: "#dc2626"
        points:
          - [-46.77, 0.054, 0.143]
          - [-43.43, 0.082, 0.143]
          - [-40.1, -0.173, 0.143]
          - [-36.77, 0.119, 0.143]
          - [-33.43, 0.013, 0.143]
          - [-30.1, -0.118, 0.143]
          - [-26.77, 0.193, 0.143]
          - [-23.43, -0.177, 0.143]
          - [-20.1, 0.036, 0.143]
          - [-16.77, 0.106, 0.143]
          - [-13.43, -0.159, 0.143]
          - [-10.1, 0.173, 0.143]
          - [-6.77, -0.392, 0.143]
          - [-3.43, 0.946, 0.143]
          - [-0.1, -1.241, 0.143]
          - [3.23, 0.793, 0.143]
          - [6.57, -0.164, 0.143]
          - [9.9, -0.07, 0.143]
          - [13.23, 0.018, 0.143]
          - [16.57, 0.074, 0.143]
          - [19.9, -0.072, 0.143]
          - [23.23, 0.012, 0.143]
          - [26.57, -0.003, 0.143]
          - [29.9, 0.021, 0.143]
          - [33.23, 0.079, 0.143]
          - [36.57, -0.167, 0.143]
          - [39.9, 0.153, 0.143]
          - [43.23, -0.101, 0.143]
          - [46.57, 0.001, 0.143]

reproduce:
  command: "python3 findings/code/tess-occ-888-parysatis-20241222/reproduce_parysatis_occ.py --download"
  files:
    - path: "findings/code/tess-occ-888-parysatis-20241222/reproduce_parysatis_occ.py"
      label: "Self-contained MAST TESScut downloader, 49-px cubic 2D-PSF filter, 2D PRF fit, and 1.98 s CRM timing sensitivity"
    - path: "findings/code/tess-occ-888-parysatis-20241222/parysatis_v5_audit.json"
      label: "Machine-readable audit ledger (photometry, sector nulls, 2D PRF fit, Gaia forensics, CRM sensitivity, geometry)"
  data_inputs: "MAST TESScut Sector 87 25×25 FFI cutout centered on RA=101.409570, Dec=+11.781209 (FFI tess2024357183933-s0087-1-3-0284-s_ffic.fits, FFIINDEX 1054002); TIC 202054103 / Gaia DR3 3351221766842135168; JPL Horizons 500@-95 and 500@399 for SPKID 20000888"

credit:
  observed_by: "NASA TESS Mission (Sector 87, 200 s FFI)"
  measured_by: "Wenyao Linxi (@wenyaolinxi) with AI-assisted analysis and independent verification"
  found_by: "Wenyao Linxi (@wenyaolinxi)"

data:
  survey: "TESS (MAST TESScut 200 s FFI)"
  release: "Sector 87 (Cycle 7, Extended Mission 2)"
  usage_rules: "Public MAST / NASA TESS archival data; CC BY 4.0 (finding) / MIT (code)"

known_check:
  date: "2026-12-24"
  sources:
    - "arXiv"
    - "OpenAlex"
    - "Zenodo (strict boolean AND)"
    - "MAST TIC v8.2"
    - "MIT TESS Sector 87 2-min (13,000 targets) and 20-sec (3,000 targets) target lists"
    - "Skydex internal corpus (1,989 findings)"
  result: "Zero matches for a 2024-12-22 TESS occultation of TIC 202054103 / Gaia DR3 3351221766842135168 by (888) Parysatis in arXiv, OpenAlex, strict-AND Zenodo queries, or Skydex (SIMBAD TAP returned HTTP 404 on 2026-12-24 and is omitted). TIC 202054103 does not appear in either the MIT Sector 87 2-min (13,000 stars) or 20-sec (3,000 stars) target lists."

reported_to: "not yet"
---

## Plain-language summary

A single 200 s TESS exposure shows a 1.24% stellar-template deficit at the predicted time of a possible occultation of **TIC 202054103** by the main-belt asteroid **(888) Parysatis**. The spacecraft geometry is consistent with a space-only occultation (~37.9 Earth radii from Earth), but the single exposure does not resolve ingress or egress.

## Introduction

Archival wide-field space surveys access cislunar asteroid shadows that miss Earth completely. Extending TESS 200 s Full-Frame Image (FFI) occultation searches from large bodies (`D > 100 km`, e.g. `(488) Kreusa`) down to `D ~ 45 km` tests single-frame detection and on-board 2 s cosmic-ray mitigation (CRM) modeling near TESS's short-chord sensitivity floor.

## Methods

From a 44-sector (`S056–S099`) TESS FFI search cross-matching JPL SBDB orbits against Gaia DR3 (`G <= 14.0`, independently cross-checked with PySyzygos v1.11.1), JPL Horizons `500@-95` with Gaia DR3 proper motion and parallax predicts closest approach of **(888) Parysatis** (NEOWISE `D = 44.75 ± 0.37 km`) to **TIC 202054103** at **`2024-12-22 18:41:17.46 UTC`** (`b = 4.10 km`, `v_perp = 9.495 km/s`; `3.61 km` without parallax; PySyzygos `4.50 km`; geocentric Earth miss `241,515 km = 37.87 R⊕`). This falls inside Sector 87 FFI `tess2024357183933-s0087-1-3-0284-s_ffic.fits` (`FFIINDEX 1054002`, Cam 1, CCD 3, TESScut row `1833`, `QUALITY = 0` across all five stencil frames; BARYCORR-corrected exposure start `18:39:31.138 UTC`, mid-exposure `18:41:11.128 UTC`, UTC `MJD 60666.77867`). On the `25×25` TESScut cube, we subtract the 20th-percentile background of the central `7×7` stamp, apply a four-neighbor cubic 2D-PSF matched filter (which strictly cancels local polynomials up to cubic order, though not arbitrary moving-source profiles), fit a correlated same-frame `5×5` forward PRF model (`H1` vs. pointing-jitter + continuum `H0`), and test `9,182` quiet `Q = 0` sector windows and six field stars.

## Results

Row `1833` exhibits a **`-1.241%`** stellar-template deficit (`1.4826 × MAD = 0.143%`, **`A/MAD = 8.70`**, **`r_PSF = +0.821`** vs. 99th-percentile local null `+0.59`). Across `9,182` overlapping quiet windows, `0/9,182` are deeper than `-1.241%` (`1/9,183` single-star local empirical fraction, not the 44-sector global false-alarm rate), while a fixed `A/MAD >= 4.0, r_PSF >= 0.70` threshold selects one additional quiet window (row `5599`: `-0.581%`, `r = +0.728`). Un-filtered `3×3` aperture photometry also dips locally (adjacent frames `+1.01%` and `+0.91%` brighter), `0/6` field stars reach `>= 3 MAD` (max `2.09`), Gaia DR3 confirms an isolated target (`RUWE = 0.94`, `f_PSF = 0.991`), and the correlated 2D PRF fit yields `Δχ² = 14.64` (`f_occ = 0.95%`). Because the predicted center falls at `106.33 s` inside the `100–120 s` CRM block (`INT_TIME = 1.98 s`, `DEADC = 0.792`), timing-constrained `1.98 s` CRM sensitivity modeling (uniform `0.5–10 s` prior, square-wave occultation) gives conditional chord quantiles of **`37.3 km`** (`16–84th pct 33.8–39.9 km`, `5th pct 31.3 km`) fixed at `106.06 s`, and **`37.8–38.0 km`** (`35.3–40.3 km`, `5th pct 33.1–34.1 km`) for Gaussian timing uncertainties `σ_t = 0.29–2.0 s` around `106.33 s` (compared with `38.7 km`, `35.9–48.1 km` under an unconstrained `0–200 s` uniform-phase sensitivity prior).

## Discussion

At fixed predicted phase, a `4.65 s` nominal NEOWISE chord predicts a `~1.63%` CRM drop versus the observed `1.24%` (`~0.39%` difference), which lies well within plausible non-spherical shape, impact-parameter, sub-exposure noise, finite stellar diameter, and astrometric timing uncertainties—so the CRM quantiles above represent conditional sensitivity bounds rather than a definitive diameter measurement. `TIC 202054103` is absent from both MIT Sector 87 short-cadence target lists (`2-min`: `13,000` stars; `20-sec`: `3,000` stars), leaving the 200 s FFI as the sole TESS record examined here. Independent ground-based multi-chord occultations of `(888) Parysatis` and pixel-level injection modeling with realistic timing and sub-exposure noise are the decisive next steps.
