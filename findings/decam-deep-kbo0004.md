---
id: decam-deep-kbo0004
name: "DECam DEEP KBO0004 (2-Night Linked)"
batch_count: null
short_description: "Two-night linked ~35–55 km Kuiper Belt Object recovered across 2022-05-25 N24 and 2022-05-26 S25 DECam exposures"
claim: "Uncataloged faint (VR = 25.54) two-night Kuiper Belt Object linked across 20 DECam exposures on HDU 55 / N24 (2022-05-25, S/N = 9.49) and 71 completely unseen exposures on HDU 4 / S25 (2022-05-26, S/N = 18.67, z_cal = 12.48, 26.93 hr arc, 2.801 arcsec/hr)."
claim_type: new discovery
kind: kuiper belt object candidate
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-13"

viewer: data-plot

images:
  cutout: "findings/assets/decam-deep-kbo0004/cutout.webp"
  cutout_label: "DECam VR 71-frame shifted coadd · 2022-05-26 S25 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-kbo0004/cutout.webp"
      label: "2022-05-26 S25 · 71-frame shifted coadd (S/N = 18.67)"
    - src: "findings/assets/decam-deep-kbo0004/n24_20220525.webp"
      label: "2022-05-25 N24 · 20-frame discovery coadd (S/N = 9.49)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (~109,000 km at 37.6 AU)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.439386
  dec_deg: -12.579839
  epoch_mjd: 59725.976524

identifiers:
  - "KBO0004 (internal)"
  - "NOIRLab 2019A-0337 HDU55/N24 + HDU4/S25"

summary_rows:
  - label: "S25 71f S/N"
    value: "18.67"
    dim: "stationary -1.38σ (71 unseen frames)"
  - label: "N24 → S25 z_cal"
    value: "12.48σ"
    dim: "N24 discovery S/N = 9.49 (20f)"
  - label: "apparent mag"
    value: "VR = 25.54"
    dim: "DECam VR band"
  - label: "sky rate"
    value: '2.801"/hr'
    dim: "2-night 26.93 hr arc"
  - label: "sub-stacks"
    value: "10/10"
    dim: "3/3 N24 + 7/7 S25"
  - label: "joint RMS"
    value: '0.643", 0.246"'
    dim: "26.93 hr quadratic fit"
  - label: "inferred distance"
    value: "~37.6 AU"
    dim: "30.8–45.9 AU bound range"

viewer_data:
  plot:
    mode: timeseries
    x_label: "Hours from 2022-05-25 23:12:22 UTC (MJD 59724.966920)"
    y_label: "Sub-Stack S/N"
    y_ref: 0
    series:
      - label: "2022-05-25 N24 (3/3 sub-stacks)"
        points:
          - [0.0000, 4.62]
          - [0.2882, 3.95]
          - [0.5571, 7.25]
      - label: "2022-05-26 S25 (7/7 sub-stacks)"
        points:
          - [24.4358, 7.96]
          - [24.8679, 7.65]
          - [25.2808, 8.45]
          - [25.6933, 8.83]
          - [26.1064, 6.32]
          - [26.5193, 5.24]
          - [26.9317, 3.29]

reproduce:
  command: "python -m src.run_multiccd_kbo --hdus 4 --max-exposures 71"
  files:
    - path: findings/code/decam-deep-kbo0004/KBO0004_2night_W84.psv
      label: "Live-submitted 10-epoch 2-night MPC ADES PSV astrometry (W84, Submission ID 2026-12-13T04:43:25.386_0000COxX)"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/019fdb6"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 55 (CCD N24, 20 frames on 2022-05-25) and HDU 4 (CCD S25, 71 frames on 2022-05-26/27)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-13"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-25 23:29:39 UTC and 2022-05-27 00:29:12 UTC, ±3 arcmin FOV, V <= 28)"
    - "Community TNO exclusion registry (rpinho/planet-hunt DISC1 & 2026 GM21; NASA Roman Program 1083)"
  result: "0 matches within 96.62 arcsec (2022-05-25) or 151.2 arcsec (2022-05-26) in JPL sb_ident.api (nearest known objects are fast MBAs at -20 to -26 arcsec/hr). Clear of all tracked community discoveries."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-13, Submission ID 2026-12-13T04:43:25.386_0000COxX, accepted: true; pending SARC W84 review)"
---

## Evidence

- **True two-night cross-CCD link (`2022-05-25 N24` → `2022-05-26 S25`):** Discovered blindly in a 20-frame (`0.8 hr`) split-half shift-and-stack search of `2022-05-25` DEEP pointing `(213.75°, -11.96°)` on `HDU 55 / N24` (`S/N = 9.49` at `214.456670°, -12.588595°`). Propagating the track `+24 hr` onto the overlapping `2022-05-26` DEEP pointing `(214.95°, -13.30°)` `HDU 4 / S25` (`71` completely unseen frames) recovered the object at `peak_snr = 16.45` (`z_cal = 12.48` with `sigma_emp = 1.319`) within `10.04"` of the coarse-grid prediction.
- **Refined 71-frame `S25` detection (`S/N = 18.67`):** Refining the velocity on the 71 `S25` exposures yields **`S/N = 18.67`** vs. **`-1.38σ` stationary `(0,0)`**, ruling out any static-sky residual.
- **10/10 independent sub-stacks across both nights:** Splitting `N24` into `3` sub-stacks and `S25` into `7` sub-stacks recovers positive point-source detections in **10/10 epochs** (`4.62, 3.95, 7.25` on `2022-05-25`; `7.96, 7.65, 8.45, 8.83, 6.32, 5.24, 3.29` on `2022-05-26`) with a joint `26.93 hr` linear RMS of `(0.879", 0.281")` and quadratic RMS of `(0.643", 0.246")`.

## Measured

- **N24 anchor (`MJD_mid`):** `59724.966920` (`214.456646°, -12.588575°`)
- **S25 anchor (`MJD_mid`):** `59725.976524` (`214.439386°, -12.579839°`)
- **Sky-plane motion:** `2.801"/hr` over `26.93 hr` (`10` epochs across `2` nights)
- **Photometry:** `VR = 25.54` (median across `10` sub-stacks, calibrated to DECam `MAGZERO = 31.42`)

## Inferred

- **Heliocentric distance:** `~37.6 AU` circular (`30.8–45.9 AU` bound-orbit range) at `150.98°` solar elongation.
- **Diameter:** `~35–55 km`, assuming `VR = 25.54` at `37.6 AU` and typical KBO geometric albedos of `4%–12%`.

## Confidence

High confidence (independent two-night, two-CCD recovery at `S/N = 9.49` on `N24` and `S/N = 18.67` / `z_cal = 12.48` on `S25`, `10/10` sub-stack detections, `-1.38σ` stationary check, and `0` JPL matches within `96.62"` / `151.2"`).

## Open questions

- **MPC SARC review:** Although `KBO0004` spans two consecutive nights (`26.93 hr`), `W84` archival submissions remain subject to MPC SARC review before master-archive ingestion.
