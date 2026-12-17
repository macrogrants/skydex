---
id: rl00k6w-decam-3opp-tno
name: "RL00k6W (7.1-yr High-i TNO Linkage)"
short_description: "Unlinked Rubin Kuiper Belt object locked across 7.1 years on a tilted 60 AU orbit"
claim: "Candidate 3-opposition (2019, 2020, 2026; 7.13-yr arc) linkage connecting the unlinked Rubin Observatory ITF tracklet RL00k6W (10 X05 observations) to 3 archival DECam W84 precovery detections on a high-inclination detached/scattered orbit (a = 60.24 AU, e = 0.372, q = 37.85 AU, i = 28.15 deg; 2D RMS = 0.1424 arcsec)."
claim_type: link
status: candidate
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Scattered disk objects
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-17"
viewer: figure
images:
  cutouts:
    - src: "findings/assets/rl00k6w-decam-3opp-tno/epoch_2020a_f1.webp"
      label: "2020-01-27 07:17 UTC · DECam S3 VR (17.7σ)"
    - src: "findings/assets/rl00k6w-decam-3opp-tno/epoch_2020b_f2.webp"
      label: "2020-01-27 09:03 UTC · DECam S3 VR (8.9σ)"
    - src: "findings/assets/rl00k6w-decam-3opp-tno/epoch_2019_n11.webp"
      label: "2019-02-24 05:11 UTC · DECam N11 i (5.55σ)"
  crosshair: false
  fov_arcsec: 16
  scale_label: '5" (Sci | Ref | Diff, N up, E left)'
  figure: "findings/assets/rl00k6w-decam-3opp-tno/rl00k6w_diagnostic_2x2.webp"
  figure_caption: "3-opposition N-body astrometric residuals (A), blind 2019 LOV needle bullseye (B), (a, i) outer Solar System context among MPC Distant objects (C), and multi-epoch band-matched photometry parity (D)."
coords:
  ra_deg: 135.1586129
  dec_deg: 5.9877246
  epoch_mjd: 58875.30344736
identifiers:
  - "MPC ITF RL00k6W"
summary_rows:
  - label: arc
    value: "7.13 yr (3 opp)"
    dim: "13 obs (3 W84 + 10 X05)"
  - label: orbit
    value: "a = 60.24 AU, q = 37.85 AU"
    dim: "e = 0.372, i = 28.15°"
  - label: residuals
    value: 'RMS 2D = 0.1424"'
    dim: 'W84 ≤ 0.033"/axis, max 0.3021"'
  - label: blind LOOO
    value: 'cross-LOV +0.041" (0.21σ)'
    dim: "2D Mahalanobis 0.42σ"
  - label: photometry
    value: "H_V ≈ 7.03 (H_r = 6.78)"
    dim: "D = 117–261 km (p_V = 0.20–0.04)"
  - label: null control
    value: "0 / 2,000 (2020 S3)"
    dim: "p < 0.0005; 2019 BF > 10,000:1"
viewer_data: {}
reproduce:
  command: "python3 -I -W error findings/code/rl00k6w-decam-3opp-tno/verify.py"
  files:
    - path: findings/code/rl00k6w-decam-3opp-tno/verify.py
      label: Stdlib-only consistency verification script
    - path: findings/code/rl00k6w-decam-3opp-tno/astrometry_13obs.csv
      label: 13-observation astrometry and residuals (3 W84 + 10 X05)
    - path: findings/code/rl00k6w-decam-3opp-tno/rl00k6w_w84_ades2022.psv
      label: ADES 2022 PSV astrometry for the 3 archival W84 detections
    - path: findings/code/rl00k6w-decam-3opp-tno/orbit_and_audit.json
      label: Unrounded N-body orbit, LOOO, null controls, and photometry audit
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal exposures 826990 (2019A-0272), 927033 & 927048 (2019B-0408), Gaia DR3, Legacy Survey DR10 Tractor/coadds, and public MPC ITF tracklet RL00k6W (X05)."
credit:
  observed_by: "DECam programs 2019A-0272 (PI A. Zenteno; obs. A. Diaz, A. Zenteno) and 2019B-0408 (PI S. Sheppard; obs. C. Trujillo) at CTIO (W84); Vera C. Rubin Observatory (X05, MPC ITF RL00k6W)"
  measured_by: "Nikhil Vinay Sharma (@nnnvs) for W84 PSF astrometry/photometry; Vera C. Rubin Observatory for public X05 ITF observations"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84), Legacy Survey DR10, Gaia DR3, and MPC Isolated Tracklet File (Rubin X05)"
  release: "Public DECam InstCal frames 826990, 927033, 927048; MPC ITF public dump (2026)"
  usage_rules: "All archival DECam cutouts, Gaia DR3 astrometry, Legacy Survey DR10 references, and MPC ITF observations are public domain / open-access archive data."
known_check:
  date: "2026-12-17"
  sources:
    - "MPC WAMO (live)"
    - "MPC MPChecker (15 arcmin)"
    - "IMCCE SkyBoT (900 arcsec)"
    - "MPC Distant.txt & Unusual.txt"
    - "MPC CometEls.txt"
    - "MPC ITF crossmatch (8.96M lines)"
    - "arXiv & Rubin Community Forum"
  result: "10/10 X05 observations of RL00k6W confirmed unlinked in MPC ITF (WAMO status I, iau_desig null); zero matching known TNOs, comets, or prior claims across 2019, 2020, and 2026 epochs."
reported_to: "not yet"
---

## Plain-language summary
We traced an unlinked icy world spotted by the Vera C. Rubin Observatory in spring 2026 back seven years into public Dark Energy Camera images from 2019 and 2020. Locking its path across three oppositions reveals a tilted 60 AU orbit and a body roughly 120–260 km wide.

## Introduction
Single-opposition tracklets in the Minor Planet Center Isolated Tracklet File (ITF) leave distant trans-Neptunian orbits degenerate. Linking public Rubin (X05) tracklets to archival DECam (W84) exposures collapses that degeneracy and probes high-inclination worlds near the detached–scattered boundary.

## Methods
We combined the 10 public MPC ITF X05 observations of RL00k6W (2026 March 9–April 11, 33.88 d) with archival DECam frames re-anchored to Gaia DR3 astrometry (WCS RMS 0.017″–0.051″) via independent empirical PSF fitting. Orbits used an 8-planet barycentric N-body integrator validated by cold-start leave-one-opposition-out (LOOO) predictions, Legacy Survey DR10 static-source vetting, DR10-calibrated photometry, and 2,000 shifted-orbit nulls (`findings/code/rl00k6w-decam-3opp-tno/`).

## Results
Three archival W84 detections lock RL00k6W across 7.13 yr (13 observations) onto an orbit with a=60.2369±0.0224 AU, e=0.37171±0.00035, q=37.8465±0.0148 AU, i=28.1529°±0.0004°, Ω=155.5525°, ω=46.414°, and 2D RMS 0.1424″ (RA 0.0875″, Dec 0.1124″, max 0.3021″; all W84 ≤0.033″/axis), with zero branch shift from 2020+2026 (a=60.11 AU, RMS 0.1466″).

| UTC Midpoint | Exp / Band | SNR | Mag (DR10/exp) | O−C (RA, Dec) |
| --- | --- | --- | --- | --- |
| 2019-02-24T05:10:55.02Z | 826990 N11 i 82s | 5.55σ | 23.25/23.24 | (+0.004″, −0.021″) |
| 2020-01-27T07:16:57.85Z | 927033 S3 VR 390s | 17.69σ | 23.45/23.50 | (+0.028″, −0.008″) |
| 2020-01-27T09:02:59.92Z | 927048 S3 VR 390s | 8.85σ | 23.37/23.50 | (−0.032″, +0.030″) |

Cold-start LOOO recovers held-out 2019 to 1.702″ (along-LOV −1.702″ [0.37σ], cross-LOV +0.041″ [0.21σ], Mahalanobis 0.42σ) and 2020 to 1.23″ and 1.29″. Shifted-orbit nulls yield 0/2,000 false moving pairs on 2020 S3 (p<0.0005; FWHM/star 1.06, 1.09), while 2019 N11 (5σ depth 23.43) is the sole ≥3σ DR10-absent source in the 40″×4″ LOV strip (p≈3×10⁻⁵, 0.01 mag parity, Bayes factor >10,000:1). Rubin medians (r=23.34, i=23.06, z=22.80) give H_r=6.78, H_i=6.49, H_z=6.30, H_V≈7.03, and D=117–261 km (p_V=0.20–0.04).

## Discussion
Both 2020 VR frames show stellar PSFs and 5.15″ intra-night motion over 1.77 hr (5σ depths 24.98, 24.24), whereas the fainter 2019 N11 detection has a noisy, compact core (FWHM 0.56× star, 7×7 reduced χ²=1.70) and is a strong probabilistic lock rather than a standalone high-SNR discovery. An earlier 2018-11-11 N27 frame was omitted because the prediction sits 0.24″ from static DR10 galaxy objid 3282. Recovering RL00k6W during its 2027 opposition in Rubin or archival deep imaging will decisively test the 2019 lock and dynamical class.
