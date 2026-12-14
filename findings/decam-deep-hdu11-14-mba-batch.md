---
id: decam-deep-hdu11-14-mba-batch
name: "DECam DEEP HDU 11–14 Sub-km MBAs (8-Object Batch)"
batch_count: 8
short_description: "Eight uncataloged faint (VR = 25.43–26.08) MBA-like candidates verified across 71 DECam exposures on CCDs S23, S24, S14, and S15"
claim: "Eight uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0022–MBA0029; VR = 25.43–26.08, 23.51–26.29 arcsec/hr) detected on DECam CCDs S23 (HDU 11), S24 (HDU 12), S14 (HDU 13), and S15 (HDU 14), verified over 71 exposures (2.89 hr, S/N = 11.95–19.47), passing Gate A/B discovery-disjoint recovery (z_cal = 6.18–11.69), cleared in JPL sb_ident.api (V <= 28), and dry-run validated on MPC /submit_psv_test."
claim_type: new discovery
kind: main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-14"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu11-14-mbas/mba0024.webp"
  cutout_label: "MBA0024 (S24) · DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0022.webp"
      label: "MBA0022 (S23) · VR = 25.98 · S/N = 15.24 (z_cal = 8.44)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0023.webp"
      label: "MBA0023 (S23) · VR = 25.76 · S/N = 11.95 (z_cal = 6.18)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0024.webp"
      label: "MBA0024 (S24) · VR = 25.43 · S/N = 19.47 (z_cal = 8.58)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0025.webp"
      label: "MBA0025 (S24) · VR = 25.61 · S/N = 18.21 (z_cal = 7.74)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0026.webp"
      label: "MBA0026 (S24) · VR = 25.81 · S/N = 16.97 (z_cal = 11.69)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0027.webp"
      label: "MBA0027 (S14) · VR = 25.52 · S/N = 18.90 (z_cal = 9.13)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0028.webp"
      label: "MBA0028 (S14) · VR = 26.08 · S/N = 12.20 (z_cal = 6.96)"
    - src: "findings/assets/decam-deep-hdu11-14-mbas/mba0029.webp"
      label: "MBA0029 (S15) · VR = 26.05 · S/N = 14.89 (z_cal = 8.18)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 215.506873
  dec_deg: -12.682316
  epoch_mjd: 59726.045208

identifiers:
  - "MBA0022 (MPC trkSub)"
  - "MBA0023 (MPC trkSub)"
  - "MBA0024 (MPC trkSub)"
  - "MBA0025 (MPC trkSub)"
  - "MBA0026 (MPC trkSub)"
  - "MBA0027 (MPC trkSub)"
  - "MBA0028 (MPC trkSub)"
  - "MBA0029 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 11–14 (S23, S24, S14, S15)"

summary_rows:
  - label: "batch & CCDs"
    value: "8 MBAs (PASS)"
    dim: "HDU 11–14 (S23, S24, S14, S15)"
  - label: "71-frame S/N"
    value: "11.95–19.47"
    dim: "5/5 sub-stacks · 0.03\"–0.40\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 6.18–11.69"
    dim: "min Z_LOBO 3.60–8.85 (sigma_emp 0.928–1.117)"
  - label: "apparent mag"
    value: "VR = 25.43–26.08"
    dim: "DECam VR band"
  - label: "sky rates"
    value: '23.51–26.29"/hr'
    dim: "0 false positives in 84 null velocities/CCD"
  - label: "JPL clearance"
    value: "0 matches < 65\""
    dim: "V <= 28 (nearest known 65.29\"–217.2\")"

reproduce:
  command: "python -m src.pipeline --mode mba"
  files:
    - path: findings/code/decam-deep-hdu11-14-mbas/MBA_HDU11_14_W84.psv
      label: "Dry-run validated 40-observation MPC ADES PSV (8 MBAs x 5 epochs, /submit_psv_test ID 2026-12-14T15:04:55.502_000013KW, valid)"
    - path: findings/code/decam-deep-hdu11-14-mbas/mba_hdu11_14_summary.csv
      label: "Cleared 8-MBA catalog with 71-frame S/N, VR mag, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/98b1fbb"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 11–14 (S23, S24, S14, S15), caldat 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-14"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±3 arcmin FOV, V <= 28)"
  result: "0 matches within 65.29 arcsec across all 8 candidates in JPL sb_ident.api (nearest known objects are at 65.29\"–217.2\")."

reported_to: "Minor Planet Center (/submit_psv_test dry-run valid, 2026-12-14, Submission ID 2026-12-14T15:04:55.502_000013KW; held pending SARC W84 guidance)"
---

## Evidence

- **Zero null-control false positives across `HDU 11–14`:** Searching the `15`-frame (`0.58 hr`) MBA velocity cone (`24–46"/hr`, `84` science + `84` `180°-rotated prograde` null velocities per CCD) across `HDU 11–14` (`S23, S24, S14, S15`) yielded `20` unique spatial MBA candidates vs. **`0` null-control peaks**.
- **Discovery-disjoint `71`-frame Gate A/B verification (`8` `PASS`):** Freezing each `15`-frame discovery track and evaluating forced matched-filter flux on `22–36` valid unseen exposures from the same night (`sigma_emp = 0.928–1.117` across `260` rate-matched blank tracks per CCD) confirmed `8` Gate A `PASS` sub-km MBAs (`z_cal = 6.18–11.69`, `min_z_lobo_cal = 3.60–8.85`), bringing the total `71`-frame Gate A-verified MBA tally across `13` clean DECam CCDs to `29` (`MBA0001`–`MBA0029`).
- **5/5 sub-stack detections & MPC ADES PSV dry-run:** Splitting all `71` frames into `5` contiguous sub-stacks recovers `5/5` epochs for every object (`71f S/N = 11.95–19.47`, `VR = 25.43–26.08`, linear RMS `0.029"–0.396"`). All `40` observations pass MPC `/submit_psv_test` (`2026-12-14T15:04:55.502_000013KW`, `valid`).

## Measured

- **MBA0022 (`S23 / sci_0000`):** `215.2276°, -12.6973°`, `71f S/N = 15.24`, `VR = 25.98`, `23.57"/hr`, `z_cal = 8.44` (`min Z_LOBO = 5.86`), RMS `(0.047", 0.102")`, nearest JPL `87.33"`
- **MBA0023 (`S23 / sci_0001`):** `215.1585°, -12.7716°`, `71f S/N = 11.95`, `VR = 25.76`, `23.51"/hr`, `z_cal = 6.18` (`min Z_LOBO = 3.60`), RMS `(0.236", 0.225")`, nearest JPL `217.2"`
- **MBA0024 (`S24 / sci_0000`):** `215.5069°, -12.6823°`, `71f S/N = 19.47`, `VR = 25.43`, `23.58"/hr`, `z_cal = 8.58` (`min Z_LOBO = 6.13`), RMS `(0.078", 0.047")`, nearest JPL `115.0"`
- **MBA0025 (`S24 / sci_0003`):** `215.7050°, -12.7107°`, `71f S/N = 18.21`, `VR = 25.61`, `25.71"/hr`, `z_cal = 7.74` (`min Z_LOBO = 5.39`), RMS `(0.087", 0.051")`, nearest JPL `165.2"`
- **MBA0026 (`S24 / sci_0012`):** `215.5973°, -12.6667°`, `71f S/N = 16.97`, `VR = 25.81`, `24.43"/hr`, `z_cal = 11.69` (`min Z_LOBO = 8.85`), RMS `(0.045", 0.073")`, nearest JPL `108.2"`
- **MBA0027 (`S14 / sci_0000`):** `214.2018°, -12.9071°`, `71f S/N = 18.90`, `VR = 25.52`, `26.29"/hr`, `z_cal = 9.13` (`min Z_LOBO = 6.88`), RMS `(0.319", 0.136")`, nearest JPL `149.4"`
- **MBA0028 (`S14 / sci_0013`):** `214.1092°, -12.8819°`, `71f S/N = 12.20`, `VR = 26.08`, `23.93"/hr`, `z_cal = 6.96` (`min Z_LOBO = 5.41`), RMS `(0.137", 0.029")`, nearest JPL `174.8"`
- **MBA0029 (`S15 / sci_0000`):** `214.5045°, -12.9061°`, `71f S/N = 14.89`, `VR = 26.05`, `23.78"/hr`, `z_cal = 8.18` (`min Z_LOBO = 5.05`), RMS `(0.142", 0.396")`, nearest JPL `65.29"`

## Confidence

High confidence (`71`-frame `S/N = 11.95–19.47`, Gate A `PASS` with `z_cal = 6.18–11.69`, `5/5` sub-stack detections, `0` null-control peaks, and `0` JPL matches within `65.29"`).
