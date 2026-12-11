---
id: decam-deep-kbo0003
name: "DECam DEEP KBO0003"
batch_count: null
short_description: "Faint ~30–45 km Kuiper Belt Object candidate recovered across 71 DECam exposures on CCD S28"
claim: "Uncataloged faint (VR = 25.86) Kuiper Belt Object candidate moving at 2.630 arcsec/hr across 71 consecutive DECam VR exposures (2.89 hr, S/N = 15.52, 0.468 arcsec RMS, Gate A z_cal = 5.09)."
claim_type: new discovery
kind: kuiper belt object candidate
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-10"

viewer: data-plot

images:
  cutout: "findings/assets/decam-deep-kbo0003/cutout.webp"
  cutout_label: "DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-kbo0003/cutout.webp"
      label: "2022-05-27 · 71-frame shifted coadd (S/N = 15.52)"
    - src: "findings/assets/decam-deep-kbo0003/null_20220525.webp"
      label: "2022-05-25 · blank-sky null check (+0.29σ)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (~106,000 km at 36.6 AU)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 215.542809
  dec_deg: -12.578056
  epoch_mjd: 59726.045208

identifiers:
  - "KBO0003 (internal)"
  - "NOIRLab 2019A-0337 HDU7/S28"

summary_rows:
  - label: "stacked S/N"
    value: "15.52"
    dim: "71 frames (clipped 15.13)"
  - label: "Gate A z_cal"
    value: "5.09σ"
    dim: "51 unseen frames (min LOBO 3.88σ)"
  - label: "apparent mag"
    value: "VR = 25.86"
    dim: "DECam VR band"
  - label: "sky rate"
    value: '2.630"/hr'
    dim: "dRA*cosDec -0.847, dDec -2.483"
  - label: "arc & RMS"
    value: "2.89 hr"
    dim: '7.60" motion · 0.468" RMS'
  - label: "blank-sky null"
    value: "+0.29σ"
    dim: "2022-05-25 external check"
  - label: "inferred distance"
    value: "~36.6 AU"
    dim: "30.0–44.6 AU bound range"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Hours from 2022-05-27 01:05:05 UTC"
    y_label: "10-frame Sub-Stack S/N"
    y_ref: 0
    series:
      - label: "7/7 independent 10-frame sub-stacks"
        points:
          - [-1.4637, 4.47]
          - [-1.0522, 3.50]
          - [-0.6394, 3.29]
          - [-0.2268, 7.36]
          - [0.1861, 5.73]
          - [0.5992, 9.68]
          - [1.0322, 7.68]

reproduce:
  command: "python -m src.run_multiccd_kbo --hdus 7 8 9 10 --max-exposures 20"
  files:
    - path: findings/code/decam-deep-kbo0003/KBO0003_W84.psv
      label: "Validated 7-epoch MPC ADES PSV astrometry (W84, Submission ID 2026-12-11T04:07:31.809_0000COce)"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/9a47898"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 7 (CCD S28), caldat 2022-05-25 (3 dark template frames) and 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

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
  result: "0 matches within 102.8 arcsec in JPL sb_ident.api (nearest known objects in field are MBAs at 102.8–157.1 arcsec). Clear of all tracked community discoveries."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-11, Submission ID 2026-12-11T04:07:31.809_0000COce, status valid; pending SARC W84 review)"
---

## Evidence

- **Independent-template 71-frame detection:** Initially found in a 20-frame (`0.79 hr`) split-half shift-and-stack search of 4 additional DECam CCDs (`HDU 7–10`, expanding our `2019A-0337` footprint to 10 CCDs / ~0.28 deg², β = +0.61°), then verified across all **71 consecutive 120 s exposures (`2.89 hr`)** on `HDU 7 / S28` using an independent external sky template from the previous night (`2022-05-26 04:33–04:38 UTC`). Full-arc matched-filter significance reaches **`S/N = 15.52`** (`clipped S/N = 15.13`).
- **Discovery-disjoint 51-frame Gate A/B recovery (`PASS`):** Freezing the 20-frame discovery track (`01:05–01:52 UTC`) and evaluating forced matched-filter flux on the **51 completely unseen exposures** (`23:26–01:02 UTC` and `01:54–02:19 UTC`) yielded `z_raw = 9.38` in `51/51` valid unseen frames. Calibrating against `470` rate- and CCD-matched blank tracks (`sigma_emp = 1.841`, `mean_z = -0.208`) gives **`z_cal = 5.09`** and **`min_z_lobo_cal = 3.88`** across 5 leave-one-block-out segments (`[4.92, 4.94, 5.08, 3.93, 3.88]`), passing our strict `5σ` Gate A bar.
- **7/7 independent sub-stacks:** Splitting the 71-frame sequence into 7 non-overlapping 10-frame sub-stacks blindly recovers the object in **7/7 epochs** (`S/N = 4.47, 3.50, 3.29, 7.36, 5.73, 9.68, 7.68`) with **`0.468"` total astrometric RMS** (`0.271"` RA, `0.382"` Dec).
- **Different-night blank-sky null & 180°-rotated control checks:** At the exact `2022-05-27` discovery position (`RA = 215.542809°, Dec = -12.578056°`), the `2022-05-25` external template shows pure blank sky (**`S/N = +0.29σ`**). The `180°-rotated prograde` null-control search across all 4 new CCDs (`HDU 7–10`) yielded **`0` null-control peaks**.

## Measured

- **Anchor epoch (`MJD_mid`, exposure-midpoint UTC):** `59726.045208` (`2022-05-27 01:05:06 UTC`)
- **ICRS coordinates at anchor:** `RA = 215.542809°`, `Dec = -12.578056°`
- **Sky-plane motion:** `2.630"/hr` (`vx = -3.30`, `vy = -9.44` px/hr) over `2.89 hr` (`7.60"` / `28.9 px` total displacement)
- **7-epoch astrometric RMS:** `0.468"` (`0.271"` RA, `0.382"` Dec)
- **Photometry:** `VR = 25.86` (calibrated to DECam Community Pipeline `MAGZERO = 31.42`, seeing `FWHM = 3.30 px` / `0.87"`)

## Inferred

- **Heliocentric distance:** `~36.6 AU` circular (`30.0–44.6 AU` bound-orbit range), inferred from the sky-plane retrograde rate (`2.630"/hr`) at `151.92°` solar elongation.
- **Diameter:** `~25–45 km`, assuming `VR = 25.86` at `36.6 AU` and typical KBO geometric albedos of `4%–12%`.

## Confidence

High confidence (supported by `S/N = 15.52`, Gate A `PASS` with `z_cal = 5.09` and `min_z_lobo_cal = 3.88` on `51/51` unseen frames, `7/7` sub-stack detections, `+0.29σ` previous-night blank-sky null, and `0` null-control peaks across `HDU 7–10`) that the moving source is astrophysically real. Orbital classification remains candidate until a second night or opposition is linked.

## Open questions

- **MPC SARC review:** Archival `W84` submissions require Singletons and Archival Observations Committee (SARC) review before master-archive ingestion.
- **Multi-night linking:** Deeper archival `2021`/`2023` DEEP or Rubin LSST observations are needed to link a second night and fit a full barycentric orbit.
