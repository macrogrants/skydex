---
id: tess-dtn0003
name: DTN0003 (= TESS TNO-5)
short_description: "Independent detection of TESS TNO-5 (Han et al. 2026, MIT) in TESS images from three sectors"
subtitle: "Independent detection of a known TNO · a = 44.7 AU · e = 0.30 · i = 24.3 deg · TESS 2019-2023 · first found by MIT"
claim: "Independent detection of TESS TNO-5, first reported by Han et al. 2026 (MIT; arXiv:2611.18452). Our blind shift-and-stack search of TESS full-frame images found the same object in sectors 19, 60 and 73 (2019-2023) without knowing of it; one orbit fits all three: a = 44.7 +/- 1.9 AU, e = 0.301 +/- 0.023, i = 24.32 +/- 0.01 deg. MIT found it first."
claim_type: "independent recovery"
status: published
kind: trans-neptunian-object
moving: true
discoverer: "Te Han, Jeroen Audenaert, Avi Shporer, Daniel Muthukrishna and George R. Ricker (MIT), Han et al. 2026; independent detection by Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-11-13"
viewer: solar-orbit
coords:
  ra_deg: 90.08452
  dec_deg: 47.22917
  epoch_mjd: 58821.53107
identifiers:
  - "TESS TNO-5"
  - DTN0003
  - "arXiv:2611.18452"
  - "Zenodo doi:10.5281/zenodo.25420941"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/tess-dtn0003/stamp_s60_half1.webp
      label: "TESS sector 60 (January 2023) · first half · full-frame images stacked along the motion · object in the circle"
    - src: findings/assets/tess-dtn0003/stamp_s60_half2.webp
      label: "TESS sector 60 (January 2023) · second half · full-frame images stacked along the motion · object in the circle"
  cutout_label: "TESS full-frame images, sector 60, all frames of each half-sector stacked along the fitted motion · 31 x 31 TESS pixels (21\" each) · red circle marks the predicted place"
  fov_arcsec: 651
summary_rows:
  - label: first found by
    value: "Han et al. 2026 (MIT), TESS TNO-5"
    dim: "arXiv:2611.18452, 13 Nov 2026"
  - label: orbit (ours)
    value: "a 44.7 AU · e 0.30 · i 24.32 deg"
    dim: "q 31.3 AU · fit of 6 half-sector detections in sectors 19, 60, 73 · chi2 11.8 for 18 dof"
  - label: data
    value: "TESS sectors 19 (2019), 60 (2023), 73 (2023)"
    dim: "two half-sector detections per sector · S/N 5.8-12.0 each"
  - label: brightness
    value: "V ~ 21.2, H ~ 6.2 (Han et al.)"
    dim: "roughly 150-380 km (Han et al.); we did not measure brightness"
  - label: identification
    value: "same three sectors, inclination within 0.02 deg, perihelion, distance and rate"
    dim: "the paper gives no positions, so positions were not compared"
viewer_data:
  export_pill: "TESS TNO-5 · a = 44.7 AU · e = 0.30 · i = 24.3 deg"
  el:
    a: 44.7415
    e: 0.30121
    i: 24.3157
    node: 340.1785
    peri: 101.5408
    M0: 6.8293
    n: 0.003293358
    epoch: 2459943.47166
  obs_jd:
    - 2458822.031068
    - 2458835.055517
    - 2459943.471661
    - 2459958.890463
    - 2460297.534796
    - 2460309.427242
  nights:
    - [2458822.031068, 0, TESS]
    - [2458835.055517, 0, TESS]
    - [2459943.471661, 0, TESS]
    - [2459958.890463, 0, TESS]
    - [2460297.534796, 0, TESS]
    - [2460309.427242, 0, TESS]
reproduce:
  command: null
  files:
    - path: findings/code/tess-dtn0003/tess_measurements.csv
      label: "Our TESS measurements: per half-sector time, position (stored WCS), sky rate, S/N, track score"
    - path: findings/code/tess-dtn0003/orbit.json
      label: "Joint orbit fit of all six detections: barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25420941"
  data_inputs: "TESS full-frame images (MAST), sectors 19, 60 and 73, camera 1"
credit:
  observed_by: "NASA TESS"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Han et al. 2026 (MIT), first; independent detection by Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "NASA TESS full-frame images"
  release: "TESS FFIs via MAST"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-14"
  sources:
    - 'Han, T., Audenaert, J., Shporer, A., Muthukrishna, D., & Ricker, G. R. 2026, "Eleven Trans-Neptunian Objects and Eight Candidates Discovered by TESS", arXiv:2611.18452'
  result: "Matches TESS TNO-5: same three TESS sectors (19, 60, 73), inclination 24.30 vs 24.32 deg, perihelion 31.50 vs 31.3 AU, similar a and e. Not new."
reported_to: "Not reported to the MPC: the object was already published by Han et al. 2026."
---

## Evidence
- First found by Han et al. 2026 (MIT), who list it as TESS TNO-5, detected in TESS sectors 19, 60 and 73 and confirmed in archival ground-based images. This entry is an independent detection, not a discovery.
- Our blind search (Claude, Anthropic, working under my direction) stacked TESS full-frame images along trial paths. On 14 Dec 2026 it found a slow mover in sector 60 (January 2023) and linked it to a track in sector 19 (November-December 2019) and one in sector 73 (December 2023), before we checked the paper.
- One orbit fits all six half-sector detections: chi2 11.8 for 18 degrees of freedom. The two 2019+2023 sectors alone give chi2 3.0 for 10.
- In sector 60 the stack along the path gives S/N 13.0 and 7.7 in the two halves; six control paths (reversed, turned 90 deg, shifted) give -2.3 to 1.6.

## Measured
Our TESS detections (camera 1). Each row is one half-sector: all full-frame images of that half stacked along a straight path; the position is the path's place at the reference time, converted with the stored WCS of that segment. Positions are good to about 0.7 TESS pixel (about 15"). Times are TDB converted to UTC.

| UTC | sector | half | RA (deg) | Dec (deg) | rate E ("/h) | rate N ("/h) | S/N | track score |
|---|---|---|---|---|---|---|---|---|
| 2019-12-04T12:43:35Z | 19 | 1 | 90.08452 | +47.22917 | -3.67 | +0.51 | 10.8 | 15.8 |
| 2019-12-17T13:18:47Z | 19 | 2 | 89.59235 | +47.25409 | -4.04 | +0.10 | 11.5 | 15.8 |
| 2022-12-29T23:18:02Z | 60 | 1 | 99.37295 | +45.84628 | -4.05 | -0.08 | 12.0 | 16.2 |
| 2023-01-14T09:21:06Z | 60 | 2 | 98.79628 | +45.82309 | -3.87 | -0.63 | 10.8 | 16.2 |
| 2023-12-19T00:48:57Z | 73 | 1 | 103.05551 | +45.16044 | -3.45 | +0.84 | 5.8 | 13.3 |
| 2023-12-30T22:14:04Z | 73 | 2 | 102.62024 | +45.18816 | -4.09 | -0.03 | 12.0 | 13.3 |

Match with Han et al. 2026 (their Table of confirmed objects, TESS TNO-5):

| quantity | this work | Han et al. 2026 |
|---|---|---|
| sectors | 19, 60, 73 | 19, 60, 73 |
| a (AU) | 44.7 +/- 1.9 | 46.1087 |
| e | 0.301 +/- 0.023 | 0.3168 |
| i (deg) | 24.32 +/- 0.01 | 24.2988 |
| perihelion q (AU) | 31.3 +/- 0.3 | 31.500 |
| distance r (AU) | 31.5 (Jan 2023) | 31.6 |
| TESS signal | track S/N 5.8-12.0 per half-sector | S/N 20.3 (combined) |

## Inferred
- Orbit (our fit of the six detections, heliocentric osculating): a = 44.74 +/- 1.90 AU, e = 0.301 +/- 0.023, i = 24.32 +/- 0.01 deg, perihelion 31.3 AU. Han et al. have the better orbit, from longer ground-based arcs.
- Size: Han et al. give V = 21.2, H = 6.2 and roughly 150-380 km. We did not measure brightness, so we have no independent size.

## Confidence
Identification as TESS TNO-5: 95%, a judgment. It rests on the same three sectors, the inclination (within 0.02 deg), similar a, e and perihelion, the distance and the rate, not on positions: the paper gives no positions to compare. First to find it: 0%. Han et al. (MIT) reported it on 13 Nov 2026, a month before our detection.

## Left out
- Sector 73: the 14 Dec closer look did not pass the sector 60 + 73 pair on its own (that pair alone fits a wide orbit, a ~ 100 AU, e ~ 0.77, and the sector-73 half sits where weak tracks also appear a year earlier). With sector 19 added, all three fit one orbit (11.8 for 18 dof), so it is included here.
- Brightness: not measured.
- No MPC report: the object was already published.

## Open questions
- A comparison of positions once Han et al. or the MPC publish astrometry for TESS TNO-5.

## Reproduce
`findings/code/tess-dtn0003/tess_measurements.csv` holds our measurements; `orbit.json` the joint fit with covariance. The TESS full-frame images are public at MAST. Code, all fits (sectors 19+60, 60+73, all three), the control test and stamps: Zenodo doi:10.5281/zenodo.25420941.

## Corrections
