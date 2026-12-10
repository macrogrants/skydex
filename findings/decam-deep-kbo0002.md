---
id: decam-deep-kbo0002
name: "DECam DEEP KBO0002"
batch_count: null
short_description: "Faint KBO-like candidate (VR = 25.83) recovered across 71 DECam exposures (disjoint z_cal = 4.09)"
claim: "Uncataloged faint (VR = 25.83) KBO-like candidate moving at 2.295 arcsec/hr across 71 consecutive DECam VR exposures (2.89 hr, raw S/N = 13.23, covariance-calibrated disjoint z_cal = 4.09 on 37 valid unseen frames, 0.398 arcsec RMS)."
claim_type: new discovery
kind: kuiper belt object candidate
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-10"

viewer: data-plot

images:
  cutout: "findings/assets/decam-deep-kbo0002/cutout.webp"
  cutout_label: "DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-kbo0002/cutout.webp"
      label: "2022-05-27 · 71-frame shifted coadd (S/N = 13.23)"
    - src: "findings/assets/decam-deep-kbo0002/null_20220526.webp"
      label: "2022-05-26 · blank-sky null check (+1.07σ)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (~145,000 km at 50 AU)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.683233
  dec_deg: -12.458527
  epoch_mjd: 59726.053657

identifiers:
  - "KBO0002 (internal)"
  - "NOIRLab 2019A-0337 HDU1/S29"

summary_rows:
  - label: "stacked S/N"
    value: "13.23 (z_cal 4.09)"
    dim: "71f raw · 37f disjoint (sigma_emp 2.035)"
  - label: "apparent mag"
    value: "VR = 25.83"
    dim: "DECam VR band"
  - label: "sky rate"
    value: '2.295"/hr'
    dim: "dRA*cosDec -2.233, dDec +0.532"
  - label: "arc & RMS"
    value: "2.89 hr"
    dim: '6.63" motion · 0.398" RMS'
  - label: "stationary control"
    value: "-0.93σ"
    dim: "71-frame (0,0) vs 13.23σ moving"
  - label: "bound-orbit range"
    value: "38.6–57.4 AU"
    dim: "elong 151.10° (circ 47.1 AU)"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Hours from 2022-05-27 01:05:05 UTC"
    y_label: "3×3 Aperture Flux (ADU)"
    y_ref: 0
    series:
      - label: "71-frame epoch flux (60/71 positive)"
        points:
          - [-1.649, 24.95]
          - [-1.6078, -27.62]
          - [-1.5667, -11.93]
          - [-1.5254, -5.96]
          - [-1.4841, 132.51]
          - [-1.4429, 48.54]
          - [-1.4017, 59.05]
          - [-1.3606, -4.62]
          - [-1.3197, -1.22]
          - [-1.2786, -5.14]
          - [-1.2375, 122.06]
          - [-1.1963, 96.14]
          - [-1.1552, 75.01]
          - [-1.114, 97.24]
          - [-1.0728, 57.45]
          - [-1.0316, 56.69]
          - [-0.9905, 96.38]
          - [-0.9492, 106.49]
          - [-0.9082, 60.55]
          - [-0.8667, -0.75]
          - [-0.8253, 42.03]
          - [-0.7839, 44.24]
          - [-0.7427, 20.69]
          - [-0.7013, 175.01]
          - [-0.6601, 1.77]
          - [-0.6188, 121.92]
          - [-0.5775, 15.81]
          - [-0.5364, 3.42]
          - [-0.4949, 81.17]
          - [-0.4535, 62.72]
          - [-0.4124, 67.72]
          - [-0.3711, -1.89]
          - [-0.3299, 18.4]
          - [-0.2886, 4.66]
          - [-0.2475, 16.07]
          - [-0.2063, -14.43]
          - [-0.165, 14.08]
          - [-0.1237, 97.0]
          - [-0.0825, 21.08]
          - [-0.0411, -3.01]
          - [0.0, 70.35]
          - [0.0419, -6.93]
          - [0.0828, 59.84]
          - [0.1241, 53.43]
          - [0.1654, 4.04]
          - [0.2065, 7.42]
          - [0.2477, 41.07]
          - [0.2889, 89.43]
          - [0.3312, 115.84]
          - [0.3725, 83.28]
          - [0.4137, 62.91]
          - [0.4549, 94.08]
          - [0.4961, 83.16]
          - [0.5373, 119.69]
          - [0.5786, 163.08]
          - [0.6197, 49.78]
          - [0.6609, 93.81]
          - [0.702, 56.12]
          - [0.7436, 65.14]
          - [0.785, 81.76]
          - [0.8261, 103.49]
          - [0.8673, 75.51]
          - [0.9086, 176.24]
          - [0.9498, 120.22]
          - [0.991, 74.86]
          - [1.0321, 80.5]
          - [1.0732, 155.18]
          - [1.1147, 97.39]
          - [1.1558, 124.95]
          - [1.197, 117.68]
          - [1.2382, 80.14]

reproduce:
  command: "uv run python -m src.verify_hdu1_candidates"
  files:
    - path: findings/code/decam-deep-kbo0002/KBO0002_W84.psv
      label: "Validated 7-epoch MPC ADES PSV astrometry (W84, Submission ID 2026-12-10T13:44:05.749_0000COX9)"
    - path: findings/code/decam-deep-kbo0002/KBO0002_mpc80.txt
      label: "7-epoch 80-column MPC astrometry (W84, exposure-midpoint MJD)"
    - path: findings/code/decam-deep-kbo0002/lightcurve_71f.json
      label: "Measured 71-frame epoch flux series (hours vs ADU)"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/f9f851e"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 1 (CCD S29), caldat 2022-05-25 (3 dark template frames) and 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-10"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±3 arcmin FOV, V <= 28)"
    - "Community TNO exclusion registry (rpinho/planet-hunt DISC1 & 2026 GM21; NASA Roman Program 1083)"
  result: "0 matches within 62 arcsec and 0 TNOs anywhere in the ±3 arcmin box (same query returned known MBAs 2022 EY10 at 62.7 arcsec, V = 21.0, and 2007 TM430 at 143.8 arcsec, verifying lookup depth and ruling out 2022 EY10 by both brightness and MBA sky rate vs. KBO0002's 2.295 arcsec/hr). Clear of all tracked community discoveries."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-10, Submission ID 2026-12-10T13:44:05.749_0000COX9, ADES schema status valid; single-night tracklet awaiting multi-night follow-up)"
---

## Evidence

- **Independent-template 71-frame detection:** Initially flagged as secondary candidate `sci_0003` in the 20-frame (`0.79 hr`) split-half shift-and-stack sweep of 6 photometric DECam CCDs (`HDU 1–6`, ~0.17 deg², β = +0.61°), then verified across all **71 consecutive 120 s exposures (`2.89 hr`)** using an independent external sky template from the previous night (`2022-05-26 04:33–04:38 UTC`). Full-arc matched-filter significance reaches **`S/N = 13.23`** (`clipped S/N = 12.83`), with **`60/71` positive epochs (`84.5%`)**.
- **On-pixel stationary vs. moving test:** Evaluating the exact 71-frame independent-template stack at stationary velocity `(0, 0)` yields **`-0.93σ`** compared to **`13.23σ`** along the moving track (`+14.16σ` jump), ruling out a stationary background star, galaxy, or static template residual.
- **Discovery-disjoint recovery & blank-track covariance calibration (Gates A/B):** Freezing the discovery track across the strictly disjoint `51` unseen frames (`37` valid unmasked exposures) yields raw forced-flux `z_raw = 8.31`. Calibrating against `260` rate-matched blank tracks on `S29` using the identical 3-frame `2022-05-26` template measures empirical `sigma_emp = 2.035` (`median_lag1_rho = 0.176`), giving calibrated **`z_cal = 4.09`** and `min_z_lobo_cal = 3.04` (below the strict `5σ` Gate A bar; flagged as an unconfirmed `4.09σ` calibrated candidate pending deeper follow-up).
- **Blind recovery in 51 unseen exposures:** The initial `20`-frame sweep used only frames `40–59` (`01:05–01:52 UTC`). Extending backward to frames `0–39` and forward to frames `60–70` recovers the source across **7/7 independent 10-frame sub-stacks** along a `6.63"` (`25.2 px`) track with **`0.398"` empirical astrometric RMS**.
- **Different-night blank-sky null check:** At the `2022-05-27` sky position, the `2022-05-26` external template coadd shows blank sky (**`+1.07σ`**, `max5 = +1.78σ`).
- **Sibling candidate rejection (`sci_0005`):** The other secondary `HDU 1 / S29` candidate (`sci_0005`) was tested with the exact same external-template procedure and **rejected** because it peaked stronger when stationary (`11.69σ`) than when moving (`9.75σ`), showing vertical residual streaks.

## Measured

- **Anchor epoch (`MJD_mid`, exposure-midpoint UTC):** `59726.053657` (`2022-05-27 01:17:16 UTC`)
- **ICRS coordinates at anchor:** `RA = 214.683233°` (`14h 18m 43.976s`), `Dec = -12.458527°` (`-12° 27' 30.70"`)
- **Sky-plane motion:** `2.295"/hr` (`dRA*cosDec = -2.233"/hr`, `dDec = +0.532"/hr`) over `2.89 hr` (`6.63"` / `25.2 px` total displacement)
- **7-epoch astrometric RMS:** `0.398"` (measured from independent 10-frame sub-stack peaks; ADES PSV and 80-column `W84` astrometry attached)
- **Photometry:** `VR = 25.83` (calibrated to DECam Community Pipeline `MAGZERO = 31.42`, seeing `FWHM = 3.40 px` / `0.89"`), `60/71` positive frames (`84.5%`)

## Inferred

- **Bound-orbit distance range:** `38.6–57.4 AU` (circular-orbit estimate `47.1 AU`) from the measured topocentric retrograde rate (`2.295"/hr`) at solar elongation `151.10°` (`cos = 0.8755`); single-night `2.89 hr` arcs leave orbital `(a, e, i)` degenerate.
- **Indicative diameter:** `~35–60 km`, conditional on `VR = 25.83` at `47–50 AU` and typical KBO geometric albedos of `4%–12%`.

## Confidence

Moderate-to-high confidence as a real short-arc moving-source candidate (supported by `13.23σ` raw 71-frame S/N, `-0.93σ` stationary vs. `13.23σ` moving, `+1.07σ` previous-night blank-sky check, and `0.398"` RMS), but **flagged below the strict `5σ` Gate A bar** after shared-template covariance calibration (`z_cal = 4.09`, `60/71 = 84.5%` positive epochs). Deeper or second-night follow-up is required before promoting `KBO0002` from candidate status.

## Left out

- Three twilight frames from `2022-05-25 22:50–22:59 UTC` were excluded from the `2022-05-26` external template, retaining only the 3 dark photometric frames (`04:33–04:38 UTC`).
- Secondary `HDU 1 / S29` candidate `sci_0005` was explicitly rejected (`11.69σ` stationary vs. `9.75σ` moving).

## Open questions

- **Multi-night / multi-opposition link:** Linking `KBO0002` in deeper archival DEEP (`2021`/`2023`) or Rubin LSST observations is required to fit a full barycentric orbit beyond the 2.89 hr single-night arc.
- **IMCCE SkyBoT check:** SkyBoT returned HTTP 403 from the analysis host IP; novelty clearance relies on JPL `sb_ident.api` (`V <= 28`) plus our community exclusion registry.

## Reproduce

Repository pinned to commit `f9f851e` (`https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/f9f851e`):

```bash
uv sync
uv run python -m src.verify_hdu1_candidates
uv run python -m src.referee_gates
uv run python -m src.export_ades
```

## Corrections

- 2026-12-10: Initial submission with validated 7-epoch MPC ADES PSV (`KBO0002_W84.psv`, `mode=CCD`, `photCat=Gaia2`, `notes=K`, Submission ID `2026-12-10T13:44:05.749_0000COX9`, ADES schema status `valid`, 0 warnings/errors).
- 2026-12-10: Updated with Gate A/B shared-template blank-track covariance calibration (`z_cal = 4.09`, `sigma_emp = 2.035`), solar elongation (`151.10°`), bound-orbit limits (`38.6–57.4 AU`), and `2022 EY10` rate/magnitude exclusion.
