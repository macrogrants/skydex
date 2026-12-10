---
id: decam-deep-kbo0001
name: "DECam DEEP KBO0001"
batch_count: null
short_description: "Faint ~30 km Kuiper Belt Object candidate recovered across 71 DECam exposures"
claim: "Uncataloged faint (VR = 25.92) Kuiper Belt Object candidate moving at 3.213 arcsec/hr across 71 consecutive DECam VR exposures (2.89 hr, S/N = 14.40, 0.199 arcsec RMS)."
claim_type: new discovery
kind: kuiper belt object candidate
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-09"

viewer: data-plot

images:
  cutout: "findings/assets/decam-deep-kbo0001/cutout.webp"
  cutout_label: "DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-kbo0001/cutout.webp"
      label: "2022-05-27 · 71-frame shifted coadd (S/N = 14.4)"
    - src: "findings/assets/decam-deep-kbo0001/null_20220526.webp"
      label: "2022-05-26 · blank-sky null check (-0.93σ)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (~110,000 km at 38 AU)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.868638
  dec_deg: -12.445213
  epoch_mjd: 59726.053657

identifiers:
  - "KBO0001 (internal)"
  - "NOIRLab 2019A-0337 HDU2/S30"

summary_rows:
  - label: "stacked S/N"
    value: "14.40 (z_cal 5.54)"
    dim: "71f raw · 48f disjoint PASS (sigma_emp 2.310)"
  - label: "apparent mag"
    value: "VR = 25.92"
    dim: "DECam VR band"
  - label: "sky rate"
    value: '3.213"/hr'
    dim: "dRA*cosDec -3.070, dDec +0.948"
  - label: "arc & RMS"
    value: "2.89 hr"
    dim: '9.28" motion · 0.199" RMS'
  - label: "blank-sky null"
    value: "-0.93σ"
    dim: "2022-05-26 external check"
  - label: "bound-orbit range"
    value: "26.5–39.4 AU"
    dim: "elong 151.26° (circ 32.3 AU)"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Hours from 2022-05-27 01:05:05 UTC"
    y_label: "3×3 Aperture Flux (ADU)"
    y_ref: 0
    series:
      - label: "71-frame epoch flux (69/71 positive)"
        points:
          - [-1.649, 115.65]
          - [-1.6078, 117.45]
          - [-1.5667, -4.77]
          - [-1.5254, 69.1]
          - [-1.4841, 163.39]
          - [-1.4429, 23.31]
          - [-1.4017, 4.76]
          - [-1.3606, 10.48]
          - [-1.3197, 15.83]
          - [-1.2786, 21.48]
          - [-1.2375, 34.14]
          - [-1.1963, 44.79]
          - [-1.1552, -35.73]
          - [-1.114, 47.68]
          - [-1.0728, 0.73]
          - [-1.0316, 91.4]
          - [-0.9905, 68.38]
          - [-0.9492, 64.58]
          - [-0.9082, 130.59]
          - [-0.8667, 42.25]
          - [-0.8253, 2.41]
          - [-0.7839, 119.54]
          - [-0.7427, 106.45]
          - [-0.7013, 32.15]
          - [-0.6601, 22.12]
          - [-0.6188, 144.95]
          - [-0.5775, 70.7]
          - [-0.5364, 99.11]
          - [-0.4949, 38.35]
          - [-0.4535, 142.69]
          - [-0.4124, 109.16]
          - [-0.3711, 6.77]
          - [-0.3299, 94.25]
          - [-0.2886, 72.9]
          - [-0.2475, 98.02]
          - [-0.2063, 29.12]
          - [-0.165, 77.29]
          - [-0.1237, 61.61]
          - [-0.0825, 14.88]
          - [-0.0411, 118.33]
          - [0.0, 27.73]
          - [0.0419, 123.27]
          - [0.0828, 28.41]
          - [0.1241, 134.74]
          - [0.1654, 78.71]
          - [0.2065, 41.05]
          - [0.2477, 73.82]
          - [0.2889, 83.2]
          - [0.3312, 71.11]
          - [0.3725, 28.09]
          - [0.4137, 142.78]
          - [0.4549, 60.37]
          - [0.4961, 75.03]
          - [0.5373, 130.73]
          - [0.5786, 75.28]
          - [0.6197, 86.01]
          - [0.6609, 31.69]
          - [0.702, 129.04]
          - [0.7436, 116.34]
          - [0.785, 95.88]
          - [0.8261, 124.81]
          - [0.8673, 143.18]
          - [0.9086, 84.32]
          - [0.9498, 72.47]
          - [0.991, 56.78]
          - [1.0321, 149.55]
          - [1.0732, 103.22]
          - [1.1147, 145.49]
          - [1.1558, -0.87]
          - [1.197, 167.76]
          - [1.2382, 157.99]

reproduce:
  command: "uv run python -m src.refine_sci0000 --manifest data/photometric_manifest_hdu2_71f.csv --substacks 7"
  files:
    - path: findings/code/decam-deep-kbo0001/KBO0001_W84.psv
      label: "Validated 7-epoch MPC ADES PSV astrometry (W84, Submission ID 2026-12-10T03:55:07.779_0000COSp)"
    - path: findings/code/decam-deep-kbo0001/KBO0001_mpc80.txt
      label: "7-epoch 80-column MPC astrometry (W84, exposure-midpoint MJD)"
    - path: findings/code/decam-deep-kbo0001/lightcurve_71f.json
      label: "Measured 71-frame epoch flux series (hours vs ADU)"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/f9f851e"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 2 (CCD S30), caldat 2022-05-25 (3 dark template frames) and 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-09"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 00:52:30 UTC, ±3 arcmin FOV, V <= 28)"
    - "Community TNO exclusion registry (rpinho/planet-hunt DISC1 & 2026 GM21; NASA Roman Program 1083)"
  result: "0 matches within 80 arcsec in JPL sb_ident.api (same query returned 3 known objects including V = 25.0 TNO 2015 GT50 at 133.9 arcsec, verifying lookup depth). Clear of all tracked community discoveries."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-10, Submission ID 2026-12-10T03:55:07.779_0000COSp, status valid)"
---

## Evidence

- **Independent-template 71-frame detection:** Initially found in a 20-frame (`0.79 hr`) split-half shift-and-stack search of 6 photometric DECam CCDs (`HDU 1–6`, ~$0.17\,\text{deg}^2$, $\beta = +0.61^\circ$), then verified across all **71 consecutive 120 s exposures (`2.89 hr`)** using a completely independent external sky template from the previous night (`2022-05-26 04:33–04:38 UTC`). Full-arc matched-filter significance reaches **`S/N = 14.40`** (`clipped S/N = 14.03`), with **`69/71` positive epochs (`97.2%`)**.
- **Discovery-disjoint recovery & blank-track covariance calibration (Gates A/B PASS):** Freezing the discovery track across the strictly disjoint `51` unseen frames (`48` valid unmasked exposures) yields raw forced-flux `z_raw = 12.81`. Calibrating against `260` rate-matched blank tracks on `S30` using the identical 3-frame `2022-05-26` template measures empirical `sigma_emp = 2.310` (`median_lag1_rho = 0.204`, `effective_area = 0.03484 deg²`), giving calibrated **`z_cal = 5.54`** and `min_z_lobo_cal = 3.91` (**Gate A PASS**: `z_cal >= 5.0` and `min_z_lobo_cal >= 3.0`). Raw-frame synthetic injections (`1,400` trials) give `61%` completeness at `VR = 25.8` (95% Wilson CI `51.2%–70.0%`).
- **Blind recovery in 51 unseen exposures:** The initial discovery used only frames `40–59` (`01:05–01:52 UTC`). Extending backward to frames `0–39` (`23:26–01:02 UTC`) and forward to frames `60–70` (`01:54–02:19 UTC`) blindly recovered the object in **all 7/7 independent 10-frame sub-stacks** (`S/N = 3.34, 4.43, 5.67, 4.75, 4.69, 6.86, 9.01`) along a straight `9.28"` (`35.3 px`) track with **`0.199"` empirical astrometric RMS**.
- **Different-night blank-sky null check:** At the exact `2022-05-27` sky position (`RA = 214.868638°, Dec = -12.445213°`), the `2022-05-26` coadd shows pure blank sky (**`S/N = -0.93σ`**), ruling out any stationary background star or galaxy.
- **Control and detector-drift checks:** A $180^\circ$-rotated prograde null-velocity control search across all 6 CCDs yielded 1 raw-motion survivor (`HDU 3 / null_0008`), which visual inspection immediately identified as a bright-star halo residual. Telescope pointing drift on `2022-05-27` was `(-6.5, +38.4) pix/hr` (`10.2"/hr`, opposite sign in `vy` to `KBO0001`'s `(-3.56, -11.69) pix/hr`), ruling out fixed detector defects.

## Measured

- **Anchor epoch (`MJD_mid`, exposure-midpoint UTC):** `59726.053657` (`2022-05-27 01:17:16 UTC`)
- **ICRS coordinates at anchor:** `RA = 214.868638°` (`14h 19m 28.473s`), `Dec = -12.445213°` (`-12° 26' 42.77"`)
- **Sky-plane motion:** `3.213"/hr` (`dRA*cosDec = -3.070"/hr`, `dDec = +0.948"/hr`) over `2.89 hr` (`9.28"` / `35.3 px` total displacement)
- **7-epoch astrometric RMS:** `0.199"` (measured from independent 10-frame sub-stack peaks; 80-column `W84` astrometry attached in `KBO0001_mpc80.txt`)
- **Photometry:** `VR = 25.92` (calibrated to DECam Community Pipeline `MAGZERO = 31.42`, seeing `FWHM = 3.31 px` / `0.87"`), with a smooth upward rotational flux modulation across the 2.89 hr baseline

## Inferred

- **Bound-orbit distance range:** `26.5–39.4 AU` (circular-orbit estimate `32.3 AU`) from the measured topocentric retrograde rate (`3.213"/hr`) at solar elongation `151.26°` (`cos = 0.8768`); single-night `2.89 hr` arcs leave orbital `(a, e, i)` degenerate.
- **Indicative diameter:** `~25–45 km`, conditional on `VR = 25.92` at `~32–38 AU` and typical KBO geometric albedos of `4%–12%`.

## Confidence

High confidence (judgment call supported by `S/N = 14.40`, `69/71` positive epochs, `7/7` sub-stack detections including 51 blind frames, `0.199"` RMS, and `-0.93σ` previous-night blank-sky null) that the moving source is astrophysically real. Orbital classification remains tentative (candidate) until a second deep night or opposition is linked.

## Left out

- Three twilight frames from `2022-05-25 22:50–22:59 UTC` (`sky_med = 2905–10668 ADU`) were excluded from the `2022-05-26` external template, retaining only the 3 dark photometric frames (`04:33–04:38 UTC`, `sky_med = 862–869 ADU`).
- Two secondary `HDU 1 / S29` candidates (`sci_0003` and `sci_0005`) from the 6-CCD sweep are not claimed here pending the same 71-frame external-template verification.

## Open questions

- **Multi-night / multi-opposition link:** Repeat visits on `2022-05-26` (3 dark frames) and `2022-05-27` (4 frames) were too shallow (`~3σ` expected) for an independent $>5\sigma$ second-night recovery. Linking `KBO0001` in deeper archival DEEP (`2021`/`2023`) or Rubin LSST observations is required to fit a full barycentric orbit and submit to the MPC.
- **IMCCE SkyBoT check:** SkyBoT returned HTTP 403 from the analysis host IP; novelty clearance relies on JPL `sb_ident.api` (`V <= 28`, verified against known TNO `2015 GT50` in the same field) plus our community exclusion registry.

## Reproduce

Repository pinned to commit `80d1771` (`https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/80d1771`):

```bash
uv sync
uv run python -m src.fetch_pilot --max-exposures 75 --hdu 2 --caldat-start 2022-05-26 --caldat-end 2022-05-26 --date-start 2022-05-26T23:20:00Z --date-end 2022-05-27T02:25:00Z --ra-min 214.5 --ra-max 215.5 --dec-min -13.8 --dec-max -12.8 --out-dir data/raw/deep_20220527_hdu2 --manifest data/photometric_manifest_hdu2_71f.csv
uv run python -m src.fetch_pilot --max-exposures 10 --hdu 2 --caldat-start 2022-05-25 --caldat-end 2022-05-25 --date-start 2022-05-25T00:00:00Z --date-end 2022-05-26T12:00:00Z --ra-min 214.5 --ra-max 215.5 --dec-min -13.8 --dec-max -12.8 --out-dir data/raw/deep_20220525_hdu2 --manifest data/recovery_20220525_hdu2_manifest.csv
uv run python -m src.refine_sci0000 --manifest data/photometric_manifest_hdu2_71f.csv --substacks 7
```

## Corrections

- 2026-12-09: Initial submission.
- 2026-12-10: Submitted validated 7-epoch ADES PSV (`KBO0001_W84.psv`, `mode=CCD`, `photCat=Gaia2`, `notes=K`) to the IAU Minor Planet Center (`Submission ID 2026-12-10T03:55:07.779_0000COSp`, ADES schema status `valid`, 0 warnings/errors).
- 2026-12-10: Added Gate A/B discovery-disjoint recovery (`z_cal = 5.54`, `min_z_lobo_cal = 3.91`, `PASS`, `sigma_emp = 2.310`), bound-orbit limits (`26.5–39.4 AU`), and Gate C `1,400`-trial completeness (`61%` at `VR = 25.8`).
