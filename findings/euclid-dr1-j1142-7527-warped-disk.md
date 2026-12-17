---
id: "euclid-dr1-j1142-7527-warped-disk"
name: "Euclid DR1 1755049177754606951"
short_description: "Isolated U-type warped edge-on disk candidate (z_phot ~ 0.75) surviving a 15/16 Euclid DR1 outlier audit"
claim: "Candidate isolated U-type warped edge-on disk galaxy Euclid DR1 1755049177754606951 (EUCL J114201.18+752738.5), the sole uncatalogued survivor of a hostile pixel-level audit eliminating 15/16 Euclid DR1 morphological outliers; 2D-resolved in VIS (1.240\" x 0.300\" FWHM, PA = 131.1 deg E of N) with PSF-independent quadratic U-warp (0.20\" spacing: F = 18.57, p = 0.0026, Delta BIC = -10.81), tentative stationary Legacy DR9 r+z counterpart (2.94 sigma empirical), and dusty Balmer-break z_phot ~ 0.75 (90% range 0.45-0.90)."
claim_type: "new discovery"
kind: "warped-disk-galaxy-candidate"
uat:
  - "Disk galaxies"
  - "Galaxy structure"
  - "Galaxy photometry"
  - "Spectral energy distribution"
moving: false
discoverer: "Josh Roberts (@jrobert1430-cyber)"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutouts:
    - src: "findings/assets/euclid-dr1-j1142-7527-warped-disk/euclid_vis.webp"
      label: "Euclid DR1 MER VIS (0.1\"/px) · 6.4\" (N up, E left)"
    - src: "findings/assets/euclid-dr1-j1142-7527-warped-disk/euclid_rgb.webp"
      label: "Euclid DR1 MER JH/Y/VIS color · 6.4\" (N up, E left)"
    - src: "findings/assets/euclid-dr1-j1142-7527-warped-disk/euclid_h.webp"
      label: "Euclid DR1 MER NIR-H (1.6 um) · 6.4\" (N up, E left)"
  cutout_label: "Euclid DR1 MER JH/Y/VIS, VIS & NIR-H · 6.4\" (N up, E left)"
  fov_arcsec: 6.4
  survey: auto
  blink_surveys: ["legacy"]
  scale_label: '6.4"x6.4" (N up, E left)'
coords:
  ra_deg: 175.5049177
  dec_deg: 75.4606951
  epoch_mjd: null
identifiers:
  - "Euclid DR1 1755049177754606951"
  - "EUCL J114201.18+752738.5"
  - "WIDE-175p75"
summary_rows:
  - label: "VIS morphology"
    value: "1.240\" x 0.300\" FWHM (PA 131.1 deg)"
    dim: "7.8x and 1.9x PSF; 2.5-sigma span 2.15\" x 0.66\""
  - label: "U-type warp"
    value: "a2 = +0.0932 arcsec^-1 (F = 18.57, p = 0.0026)"
    dim: "0.20\" PSF-indep. slices; Delta BIC = -10.81 (p = 0.103 excl. NW clump)"
  - label: "outlier audit"
    value: "15 / 16 gated targets eliminated (93.8%)"
    dim: "sole uncatalogued survivor from 96,101-source Euclid DR1 scan"
  - label: "LS DR9 & SED"
    value: "r = 24.98, z = 24.05 (2.94 sigma emp.); z_phot ~ 0.75"
    dim: "0.27\" offset; 90% z range 0.45-0.90 (chi2 = 6.55 vs 29.04 power law)"
  - label: "known check"
    value: "0 matches in SIMBAD (60\"), NED (<22.6\"), Gaia DR3, arXiv, Zenodo"
    dim: "verified 2026-12-16 with M31 positive control"
viewer_data:
  export_pill: "U-type warped disk candidate · Euclid DR1 · F = 18.57 (p = 0.0026)"
  plot:
    mode: scatter
    title: "Euclid VIS transverse ridge-line centroid p(s) at 0.20\" PSF-independent spacing"
    x_label: "Major-axis offset s along PA 131.1 deg (arcsec, SE to NW)"
    y_label: "Transverse ridge centroid p (arcsec)"
    series:
      - label: "VIS ridge centroid (0.20\" slices)"
        color: "#2563eb"
        style: "points"
        points:
          - [-1.0, 0.0208]
          - [-0.8, 0.0269]
          - [-0.6, 0.0005]
          - [-0.4, 0.0105]
          - [-0.2, -0.0291]
          - [0.0, -0.018]
          - [0.2, -0.0335]
          - [0.4, -0.0441]
          - [0.6, -0.0126]
          - [0.8, 0.0744]
          - [1.0, 0.0882]
      - label: "Quadratic U-warp fit (a2 = +0.0932 arcsec^-1, Delta BIC = -10.81)"
        color: "#dc2626"
        style: "line"
        points:
          - [-1.0, 0.0466]
          - [-0.9, 0.0306]
          - [-0.8, 0.0164]
          - [-0.7, 0.0041]
          - [-0.6, -0.0063]
          - [-0.5, -0.0149]
          - [-0.4, -0.0215]
          - [-0.3, -0.0264]
          - [-0.2, -0.0293]
          - [-0.1, -0.0304]
          - [0.0, -0.0297]
          - [0.1, -0.027]
          - [0.2, -0.0225]
          - [0.3, -0.0162]
          - [0.4, -0.0079]
          - [0.5, 0.0022]
          - [0.6, 0.0141]
          - [0.7, 0.0279]
          - [0.8, 0.0436]
          - [0.9, 0.0612]
          - [1.0, 0.0806]
      - label: "Linear baseline (flat disk)"
        color: "#64748b"
        style: "line"
        points:
          - [-1.0, -0.0094]
          - [-0.5, -0.0009]
          - [0.0, 0.0076]
          - [0.5, 0.0161]
          - [1.0, 0.0246]
reproduce:
  command: "python3 findings/code/euclid-dr1-j1142-7527-warped-disk/reproduce.py"
  files:
    - path: "findings/code/euclid-dr1-j1142-7527-warped-disk/reproduce.py"
      label: "Zero-dependency verifier emitting all quoted audit and morphology metrics"
    - path: "findings/code/euclid-dr1-j1142-7527-warped-disk/audit_5a_raw.json"
      label: "Full 16-target catalog-gated Euclid DR1 outlier audit ledger"
    - path: "findings/code/euclid-dr1-j1142-7527-warped-disk/verification_receipt.json"
      label: "Deterministic FITS-level verification receipt (ALL_CONTROLS_PASSED: true)"
  repo: "https://github.com/jrobert1430-cyber/euclid-dr1-warped-disk-audit/tree/c2bd39c"
  data_inputs: "ESA Euclid DR1 MER VIS/NIR_Y/NIR_J/NIR_H FITS cutouts (WIDE-175p75) and DESI Legacy Surveys DR9 60\" grz cutout; full raw-FITS verify.py (< 5 s) archived in the companion repository."
credit:
  observed_by: "ESA Euclid / Euclid Consortium (DR1) and DESI Legacy Imaging Surveys (DR9)"
  measured_by: "Josh Roberts (@jrobert1430-cyber)"
  found_by: "Josh Roberts (@jrobert1430-cyber)"
data:
  survey: "Euclid DR1 + DESI Legacy Surveys DR9"
  release: "Euclid DR1 (MER VIS/NISP) and Legacy Surveys DR9 (MzLS/BASS)"
  usage_rules: "Public archival data; Euclid DR1 and Legacy Surveys DR9 cutouts permitted for redistribution with mission credit."
known_check:
  date: "2026-12-16"
  sources:
    - "SIMBAD TAP (CfA mirror, 60\" cone; M31 positive control returned 63 matches)"
    - "NED Near Position Search (60\" cone; nearest object at 22.6\")"
    - "Gaia DR3 & VizieR (5\" cone archived in audit_5a_raw.json)"
    - "arXiv API (ID and coordinate queries)"
    - "Zenodo API (ID query)"
    - "Skydex llms.txt"
  result: "Not found in SIMBAD (0 within 60\"), NED (0 within 22.6\"), Gaia DR3 (0), VizieR (0), arXiv (0), Zenodo (0), or Skydex (0) as of 2026-12-16. Note: live VizieR TAP timed out and OpenAlex returned HTTP 429 on 2026-12-16; VizieR 0-catalog check was verified on 2026-12-14."
reported_to: "not yet"
---

## Plain-language summary
We scanned 96,101 galaxies in the European Space Agency's Euclid DR1 release for unusual stretched shapes and ran strict pixel-level artifact tests that eliminated 15 of 16 shortlisted candidates. The sole uncatalogued survivor, Euclid DR1 1755049177754606951, is a faint edge-on disk galaxy candidate (~7 billion light-years away, $z_{\mathrm{phot}} \approx 0.75$) that bends into a gentle U-shape with a bright clump near one end, despite sitting alone in an empty patch of sky.

## Introduction
High-resolution space-based morphological outlier searches routinely suffer from high false-positive rates caused by bright-star halos, mosaic tile edges, and catalog blending. Auditing every outlier directly at the FITS pixel level separates genuine peculiar morphologies—such as isolated U-type warped disks—from pipeline artifacts.

## Methods
From an upstream scan of 96,101 Euclid DR1 Deep and Wide sources (74,470 pre-gated; 34 visually audited), we subjected all 16 catalog-gated outliers (`audit_5a_raw.json`) to pixel-level FITS forensics across Euclid VIS and NISP (`Y, J, H`) plus archival DESI Legacy Surveys DR9 (`g, r, z`). To prevent correlated-noise inflation from overstating color gradients or optical counterparts, we calibrated empirical sky noise using exactly $N = 300$ source-masked clean sky apertures in both Euclid NISP and matched-annulus Legacy DR9, and tested ridge-line curvature at PSF-independent slice spacings ($0.20''$ and $0.30''$).

## Results
Pixel-level forensics killed 15/16 gated targets (93.8%): sub-threshold bright-star halos in EDF-N (6/6), wide-tile borders/streaks/noise halos (6/7), a DECam external-flux glitch (1/3), and known HST/DR1 edge-on disks in EDF-F (2/3). The sole uncatalogued survivor (`RA = 175.5049177 deg`, `Dec = +75.4606951 deg`) is 2D-resolved in Euclid VIS (`1.240" x 0.300"` FWHM, `PA = 131.1 deg` E of N) with a centered core (`s = 0.00"`, NW/SE flux ratio `1.01`), a discrete NW clump at `s = +0.80"` (relative flux `0.51` after a `0.39` saddle), and a quadratic U-type warp surviving PSF-independent sampling (`0.20"`: `F = 18.57`, `p = 0.0026`, `Delta BIC = -10.81`; `0.30"`: `F = 35.96`, `p = 0.0039`, `Delta BIC = -14.17`).

| Quantity | Measured Value | Control / Uncertainty |
|---|---|---|
| Euclid VIS FWHM & PA | `1.240" x 0.300"`, `PA = 131.1 deg` | `7.8x` & `1.9x` `0.16"` PSF; `2.5 sigma` span `2.15" x 0.66"` |
| U-warp (`0.20"` / `0.30"`) | `a2 = +0.0932` / `+0.1081 arcsec^-1` | `p = 0.0026` / `0.0039`; `p = 0.103` excluding NW clump |
| Legacy DR9 `r`, `z`, `g` | `r = 24.98`, `z = 24.05`, `g > 24.64` | Paired `r+z` = `2.94 sigma` empirical (`4.71 sigma` naive), `0.27"` offset |
| 7-band SED (`g,r,VIS,z,Y,J,H`) | `z_phot = 0.75` (`1 sigma`: `0.55-0.80`) | `90%`: `0.45-0.90`; `chi2 = 6.55` vs `29.04` power law |

## Discussion
Two caveats bound this candidate: excluding the NW clump (`s > +0.5"`) drops the U-warp significance to `p = 0.103`, showing the clump drives much of the curvature (consistent with an asymmetric warped disk, minor-merger clump, or chance projection), and our $N = 300$ clean-sky control reveals `3.37x` correlated-noise inflation in NISP `H`, reducing the SE blue-wing color offset to `1.5 sigma` (`-0.231 +/- 0.158 mag` empirical vs `+/- 0.058 mag` naive). All 15 rejected candidates are retained in `audit_5a_raw.json`. The decisive next test is northern 8-10 m slit spectroscopy (`Dec = +75.46 deg`) to measure a secure spectroscopic redshift and distinguish rotating-disk kinematics from a projected pair or ram-pressure stripping.
