---
id: euclid-edfs-j040600-transient
name: EUCL J040600.31-482034.9
short_description: "Extragalactic nuclear transient candidate (z_phz ~ 0.4-0.6) fading monotonically across 10 Euclid visits over 161 d"
claim: "EUCL J040600.31-482034.9 (Euclid DR1 -615012979483430387) is an uncatalogued extragalactic nuclear transient candidate in an elongated galaxy (z_phz ~ 0.4-0.6; deep_survey 0.59 affected by +43% co-added transient flux) in Euclid Deep Field South: it brightened by ~1.2 mag above its pre-2024 DECam/DES/NSC quiescent host baseline (2013-2018 r = 23.37-23.87; DES DR2 r = 23.67, i = 23.29) to VIS = 22.242 ± 0.015 on 2024-08-14 and decayed strictly monotonically across all 10 unflagged Euclid visits over 161 days (Spearman rho = +1.000 in VIS, p = 2.8e-7; +0.988 in H; r(VIS, H) = +0.988) back to VIS = 23.373 ± 0.034 while its measured ellipticity recovered from 0.297 to 0.526 as the central point source faded."
claim_type: new discovery
kind: extragalactic-nuclear-transient-candidate
moving: false
discoverer: "Pedro (@pedrosansons), with Antigravity (AI agent)"
discovered_date: "2026-12-14"
viewer: data-plot
coords:
  ra_deg: 61.50129795
  dec_deg: -48.34303879
identifiers:
  - "EUCL J040600.31-482034.9"
  - "Euclid DR1 -615012979483430387"
images:
  cutouts:
    - src: findings/assets/euclid-edfs-j040600-transient/euclid_vis.webp
      label: "ESA Euclid Q1 VIS · 2024 bright state (21.6\" FoV, N up E left)"
    - src: findings/assets/euclid-edfs-j040600-transient/des_dr2.webp
      label: "Pre-2024 DES DR2 ColorIRG · quiet host baseline (21.6\" FoV)"
  fov_arcsec: 21.6
  scale_label: '5" (~33 kpc at z = 0.59)'
summary_rows:
  - label: VIS fade (10/10 visits)
    value: "22.242 → 23.373 mag"
    dim: "+1.131 mag over 161.0 d (Spearman rho = 1.000)"
  - label: 4-band simultaneous fade
    value: "Y +1.02 · J +1.01 · H +0.85"
    dim: "r(VIS, H) = +0.988; 4-FWHM VIS +1.08, H +1.05"
  - label: pre-2024 DES host baseline
    value: "r = 23.63, i = 23.43, z = 23.18"
    dim: "g = 24.50 AB; matches Jan 2025 faded floor"
  - label: host photo-z & peak M
    value: "z_phz ~ 0.4-0.6 (biased 0.59)"
    dim: "+43% transient flux in deep_survey; faded PHZ 0.39-0.51"
  - label: morphology & nuclear lock
    value: "ell 0.297 → 0.526 (rho = 0.89)"
    dim: "centroid within 26 mas (< 180 pc) across all 10 visits"
  - label: 33-neighbor control (< 90")
    value: "max |net fade| = 0.067 mag"
    dim: "median peak-to-peak 0.064 mag (17x smaller)"
viewer_data:
  plot:
    mode: timeseries
    x_label: "MJD (2024-08-14 to 2025-01-22)"
    y_label: "AB Magnitude (2-FWHM aperture)"
    invert_y: true
    series:
      - label: "Euclid VIS (0.55-0.90 um)"
        color: "#38bdf8"
        points:
          - [60536.735, 22.242, 0.015]
          - [60548.065, 22.497, 0.017]
          - [60560.014, 22.639, 0.018]
          - [60567.078, 22.714, 0.020]
          - [60580.372, 22.880, 0.021]
          - [60656.925, 23.243, 0.044]
          - [60667.167, 23.270, 0.029]
          - [60676.916, 23.281, 0.029]
          - [60690.261, 23.351, 0.030]
          - [60697.696, 23.373, 0.034]
      - label: "Euclid NISP Y"
        color: "#22c55e"
        points:
          - [60536.735, 21.882, 0.045]
          - [60548.065, 22.162, 0.057]
          - [60560.014, 22.078, 0.050]
          - [60567.078, 22.239, 0.053]
          - [60580.372, 22.303, 0.054]
          - [60656.925, 22.774, 0.086]
          - [60667.167, 22.817, 0.080]
          - [60676.916, 22.686, 0.071]
          - [60690.261, 22.792, 0.074]
          - [60697.696, 22.899, 0.106]
      - label: "Euclid NISP J"
        color: "#f59e0b"
        points:
          - [60536.735, 21.920, 0.040]
          - [60548.065, 21.993, 0.043]
          - [60560.014, 22.060, 0.045]
          - [60567.078, 22.140, 0.043]
          - [60580.372, 22.236, 0.044]
          - [60656.925, 22.821, 0.080]
          - [60667.167, 22.700, 0.062]
          - [60676.916, 22.846, 0.069]
          - [60690.261, 22.836, 0.068]
          - [60697.696, 22.926, 0.091]
      - label: "Euclid NISP H"
        color: "#ef4444"
        points:
          - [60536.735, 22.112, 0.045]
          - [60548.065, 22.223, 0.051]
          - [60560.014, 22.288, 0.054]
          - [60567.078, 22.401, 0.053]
          - [60580.372, 22.476, 0.055]
          - [60656.925, 22.802, 0.077]
          - [60667.167, 22.942, 0.075]
          - [60676.916, 22.878, 0.070]
          - [60690.261, 22.955, 0.074]
          - [60697.696, 22.962, 0.095]
reproduce:
  command: "python3 findings/code/euclid-edfs-j040600-transient/analyze_transient.py --out results.json"
  files:
    - path: findings/code/euclid-edfs-j040600-transient/analyze_transient.py
      label: Self-contained ESA Euclid DR1 TAP light-curve, host-SED, and 33-neighbor control script
    - path: findings/code/euclid-edfs-j040600-transient/results.json
      label: Exact 10-epoch 4-band photometry, host metadata, and local null control summary
  repo: null
  data_inputs: "ESA Euclid DR1 TAP (eas.esac.esa.int): dr1.mer_catalogue_deep_visits, dr1.mer_catalogue_deep_survey, dr1.phz_photo_z_deep_survey, dr1.mosaic_product; CDS HiPS2FITS (CDS/P/Euclid/Q1/VIS and CDS/P/DES-DR2/ColorIRG)."
credit:
  observed_by: "ESA Euclid Consortium (EDF-S); Dark Energy Survey (DES DR2 / DECam)"
  measured_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
  found_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
data:
  survey: "ESA Euclid DR1 (EDF-S) & DES DR2"
  release: "Euclid DR1 (2026); DES DR2"
  usage_rules: "Public ESA Euclid DR1 TAP catalogs and public CDS HiPS2FITS cutouts."
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex llms.txt (1,023 entries checked on 2026-12-14)"
    - "VizieR J/A+A/711/A38 (Duffy et al. 2026, Euclid Q1 known transients, 60\" cone)"
    - "Transient Name Server (wis-tns.org)"
    - "VizieR B/sn/sncat (Asiago SN), J/A+A/682/A34 (eROSITA eRASS1), II/328/allwise, I/355/gaiadr3 (10\" cone)"
    - "OpenAlex literature search"
  result: "0 matches in all checked transient, X-ray, stellar, and literature catalogs (nearest TNS transient AT 2026alpw is 3.2 arcminutes away from Dec 2026)."
reported_to: "not yet"
---

## Evidence
- **10-for-10 monotonic 4-band space light curve:** Across all 10 independent EDF-S Euclid DR1 visits (`patches (62), (67), (71), (74), (78), (107), (111), (115), (123), (126)` spanning **2024-08-14 to 2025-01-22**, `160.96 days`), `EUCL J040600.31-482034.9` fades strictly monotonically in every single VIS visit (`Spearman rho = +1.0000`, exact permutation `p = 1/10! = 2.76e-7`), simultaneously across all four space bands (`VIS +1.131 mag`, `Y +1.017 mag`, `J +1.006 mag`, `H +0.850 mag`; `Pearson r(VIS, H) = +0.9878`, `Spearman rho_H = +0.9879`). All 10 visits have zero quality flags (`flag_vis = flag_y = flag_j = flag_h = det_quality_flag = 0`, `deblended_flag = 0`).
- **Aperture-independent confirmation:** The fade is identical in both 2-FWHM and 4-FWHM apertures (`VIS 4-FWHM: +1.075 mag`; `H 4-FWHM: +1.046 mag`; `VIS Sersic: 22.060 → 23.063`, `+1.003 mag`), ruling out PSF or aperture-centering artifacts.
- **Pre-2024 DECam/DES/NSC/LS DR10 host baseline:** Archival pre-2024 DECam/DES template-fit photometry in `dr1.mer_catalogue_deep_survey` gives `g = 24.504`, `r = 23.628`, `i = 23.430`, `z = 23.180 AB`—independently confirmed via NOIRLab Data Lab in **DES DR2** (`1456829728`: `g = 24.30 ± 0.15, r = 23.67 ± 0.11, i = 23.29 ± 0.15, z = 22.91 ± 0.19`, `spread_model_i = 0.0051` extended galaxy), **NSC DR2** (`171372_10376`: 3 pre-2024 `r`-band detections across 2013–2018 at `23.37 ± 0.12`, `23.87 ± 0.20`, `23.57 ± 0.21` confirming >5 yr quiescence), and **Legacy Surveys DR10** (`10995204490271880`: `type = REX` extended host, WISE non-detections `snr_w1 = 0.45, snr_w2 = 1.53` ruling out a bright mid-IR AGN torus). This matches the Jan 2025 Euclid floor (`VIS = 23.373 ± 0.034`) and proves the source brightened by `~1.2–1.4 mag` above its quiescent host prior to August 2024.
- **Morphological & color evolution:** Measured ellipticity increases monotonically from `0.297` (Aug 2024, point-source dominated) to `0.526` (Jan 2025, `Spearman rho = +0.891`) as the nuclear point source fades and the elongated host galaxy (`ell = 0.504` in deep stack) re-emerges. Simultaneously, `VIS - H` reddens smoothly from `+0.130 mag` to `+0.411 mag`, consistent with a cooling transient fading onto a redder host.
- **Global & local empirical null controls:** Across ~19,500 field sources per patch in EDF-S, all 10 patch zero-points are stable to `0.9995-1.0004` in VIS and H. Among all **33** unflagged 10-visit sources within `90"` of the target, the median peak-to-peak `dVIS` is `0.064 mag` (max `0.168 mag`) and the maximum `|Aug → Jan net fade|` is `0.067 mag`—**17x smaller** than the target's `+1.131 mag` fade.

## Measured
- **Position (ICRS, Euclid DR1 deep stack):** `RA = 61.50129795 deg`, `Dec = -48.34303879 deg` (`04h06m00.31s -48d20m34.9s`). Across all 10 visits, astrometric offsets relative to the deep stack remain `|dRA| <= 11.3 mas`, `|dDec| <= 25.6 mas`.
- **Visit 1 (2024-08-14, MJD 60536.735, patch 62):** `VIS = 22.242 ± 0.015`, `Y = 21.882 ± 0.045`, `J = 21.920 ± 0.040`, `H = 22.112 ± 0.045`, `ell = 0.297`.
- **Visit 5 (2024-09-27, MJD 60580.372, patch 78):** `VIS = 22.880 ± 0.021`, `Y = 22.303 ± 0.054`, `J = 22.236 ± 0.044`, `H = 22.476 ± 0.055`, `ell = 0.325`.
- **Visit 10 (2025-01-22, MJD 60697.696, patch 126):** `VIS = 23.373 ± 0.034`, `Y = 22.899 ± 0.106`, `J = 22.926 ± 0.091`, `H = 22.962 ± 0.095`, `ell = 0.526`.
- **Host photo-z (`dr1.phz_photo_z_deep_survey` & transient-contamination caveat):** `dr1.phz_photo_z_deep_survey` lists `phz_median = 0.590`, `phz_mode_1 = 0.592`, formal 90% interval `[0.580, 0.610]`, `phz_classification = 1`. However, the deep-stack Euclid VIS flux (`2.322 uJy`, `22.99 mag`) is **`+43%` (`+0.38 mag`) brighter** than the faded quiescent host (`1.625 uJy`, `23.37 mag` in `p=126`) because the deep stack co-adds all 10 bright transient epochs while DECam `g, r, i, z` are pre-2024 quiescent—making `[0.58, 0.61]` artificially narrow. In `dr1.phz_photo_z_deep_visits`, faded visits (`p=107..126`) drop to **`0.39–0.51`** (90% interval `[0.11, 0.74]`), so both `z_phz` and `M_rest` carry broader systematic uncertainty (`z ~ 0.4–0.6`) pending a quiescent-only SED fit or host spectrum.

## Inferred
- Assuming flat LambdaCDM (`H0 = 70 km/s/Mpc`, `Omega_m = 0.3`) and `z = 0.59` (`d_L ≈ 3.47 Gpc`, distance modulus `42.70 mag`, scale `6.64 kpc/"`), the 161-day observer-frame baseline corresponds to **~101 rest-frame days**, the `< 26 mas` centroid lock corresponds to **`< 180 pc`** projected from the host nucleus, and subtracting the Jan 2025 host floor (`1.62 uJy`) from the Aug 2024 VIS flux (`4.60 uJy`) gives an observed transient flux of `~2.98 uJy` (`m_VIS ≈ 22.71`), or **`M_rest ≈ -19.5 mag`** (rest-frame ~4500 A, ignoring host extinction and exact K-correction).
- The luminosity (`M_rest ~ -19.5`), ~100-day rest-frame fade (`~0.011 mag/day` in VIS), cooling color, and `< 180 pc` nuclear alignment are consistent with a **luminous nuclear supernova (Type Ia / Type IIn / SLSN-tail), a nuclear tidal disruption event (TDE), or a flaring AGN**. Without an epoch spectrum, we classify it strictly as an **extragalactic nuclear transient candidate**.

## Confidence
High for astrophysical reality (10/10 monotonic unflagged 4-band fade, `p = 2.76e-7`, 17x above local 33-neighbor max, confirmed by pre-2024 DES baseline and morphological ellipticity recovery). Classification among SN / TDE / flaring AGN remains open pending spectroscopy or post-2025 Roman/Rubin photometry.

## Left out
- Patch `(53)` (2024-07-29) does not overlap this coordinate in `dr1.mer_catalogue_deep_visits`, so the rising phase prior to 2024-08-14 is unobserved in Euclid DR1.
- No Euclid DR1 `SPE` spectroscopic redshift is assigned to `-615012979483430387`.

## Open questions
- Checking **2026 NASA Roman WFI EDF-S commissioning** and **Rubin/LSST** images at `61.501298, -48.343039` will verify whether the source returned permanently to the `~23.4 mag` host floor (favoring a one-off SN or TDE) or rebrightened (favoring an AGN).
- A deep optical/NIR spectrum of the `i = 23.43` host will lock the exact spectroscopic redshift and test for narrow AGN emission lines or post-starburst TDE host signatures.

## Reproduce
Run `python3 findings/code/euclid-edfs-j040600-transient/analyze_transient.py --out results.json` (requires Python 3 and `requests`). All 10 epochs, host magnitudes, and 33-neighbor control statistics match `findings/code/euclid-edfs-j040600-transient/results.json`.

## Corrections
- 2026-12-14: Initial discovery entry created.
- 2026-12-22: Correction following independent self-audit: flagged that `dr1.phz_photo_z_deep_survey` (`0.59 [0.58–0.61]`) mixes `+43%` (`+0.38 mag`) co-added transient-bright Euclid flux with pre-2024 quiescent DECam bands (faded-visit PHZ drops to `0.39–0.51`, 90% `[0.11, 0.74]`), relaxed `z_phz` / `M_rest` precision accordingly, and added independent NOIRLab Data Lab confirmation from DES DR2, NSC DR2 (2013–2018 quiescent baseline), and Legacy Surveys DR10 (`type = REX`, no WISE AGN excess).
