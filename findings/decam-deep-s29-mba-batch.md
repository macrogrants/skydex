---
id: decam-deep-s29-mba-batch
name: "DECam DEEP S29 Sub-km MBAs (6-Object Batch)"
batch_count: 6
short_description: "Six uncataloged faint (VR = 25.13–25.96) MBA-like candidates verified across 71 DECam exposures"
claim: "Six uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0001–MBA0006; VR = 25.13–25.96, 22.47–30.28 arcsec/hr) detected on DECam CCD S29, verified over 71 exposures (2.89 hr, S/N = 13.04–22.61), passing Gate A/B discovery-disjoint recovery (z_cal = 8.90–15.84), cleared in JPL sb_ident.api (V <= 28), and submitted to the MPC."
claim_type: new discovery
kind: main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-10"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-s29-mba-batch/mba0001.webp"
  cutout_label: "MBA0001 · DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0001.webp"
      label: "MBA0001 · VR = 25.13 · S/N = 22.61 (z_cal = 15.80)"
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0002.webp"
      label: "MBA0002 · VR = 25.18 · S/N = 21.68 (z_cal = 15.84)"
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0003.webp"
      label: "MBA0003 · VR = 25.64 · S/N = 16.25 (z_cal = 11.38)"
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0004.webp"
      label: "MBA0004 · VR = 25.96 · S/N = 13.04 (z_cal = 9.12)"
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0005.webp"
      label: "MBA0005 · VR = 25.87 · S/N = 13.24 (z_cal = 8.90)"
    - src: "findings/assets/decam-deep-s29-mba-batch/mba0006.webp"
      label: "MBA0006 · VR = 25.91 · S/N = 13.55 (z_cal = 10.17)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.576231
  dec_deg: -12.385207
  epoch_mjd: 59726.045208

identifiers:
  - "MBA0001 (MPC trkSub)"
  - "MBA0002 (MPC trkSub)"
  - "MBA0003 (MPC trkSub)"
  - "MBA0004 (MPC trkSub)"
  - "MBA0005 (MPC trkSub)"
  - "MBA0006 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU1/S29"

summary_rows:
  - label: "batch & area"
    value: "6 MBAs (PASS)"
    dim: "0.0347 deg² unmasked S29"
  - label: "71-frame S/N"
    value: "13.04–22.61"
    dim: "87%–97% positive epochs"
  - label: "disjoint Gate A"
    value: "z_cal 8.90–15.84"
    dim: "min Z_LOBO 6.73–13.77 (sigma_emp 1.093)"
  - label: "apparent mag"
    value: "VR = 25.13–25.96"
    dim: "63% completeness at VR = 25.8"
  - label: "sky rates"
    value: '22.47–30.28"/hr'
    dim: "0 false positives in 84 null velocities"
  - label: "JPL clearance"
    value: "0 matches < 65\""
    dim: "26 known bodies in ±0.2° (V <= 28)"

reproduce:
  command: "uv run python -m src.clear_package_mbas && uv run python -m src.referee_gates"
  files:
    - path: findings/code/decam-deep-s29-mba-batch/MBA_S29_W84.psv
      label: "Validated 30-observation MPC ADES PSV (6 MBAs x 5 epochs, Submission ID 2026-12-10T14:38:01.663_0000COXM)"
    - path: findings/code/decam-deep-s29-mba-batch/mpc_MBA_S29.obs
      label: "30-line 80-column MPC astrometry (W84)"
    - path: findings/code/decam-deep-s29-mba-batch/mba_cleared_catalog.csv
      label: "Cleared 6-MBA catalog with 71-frame S/N, RMS, and JPL nearest-neighbor separations"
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
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±0.2 deg FOV, V <= 28)"
  result: "0 matches within 65 arcsec across all 6 candidates (26 known small bodies recovered in the ±0.2 deg field, including (2014 WC171) at 65.23 arcsec, (2022 EY10) at 77.76 arcsec, (2016 UF219) at 157.20 arcsec, and 44910 (1999 VX24) at 278.29 arcsec)."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-10, Submission ID 2026-12-10T14:38:01.663_0000COXM, ADES schema status valid)"
---

## Evidence

- **Discovery & null-control separation:** Searching the initial 15 frames (`0.58 hr`) of DECam CCD `S29` (`HDU 1`, `0.0347 deg²` unmasked) across `84` retrograde MBA velocities (`24–46"/hr`) yielded `6` spatially unique moving-object candidates vs. `0` detections in the `180°`-rotated prograde null-control cone.
- **71-frame independent-template recovery (`2.89 hr`):** All `6/6` candidates were blindly recovered across the full `71`-frame sequence (`23:26–02:19 UTC`) using the previous-night (`2022-05-26`) 3-frame external template, reaching `S/N = 13.04–22.61` (`62–69/71` positive epochs, `87%–97%`) vs. `-1.95σ` to `+3.44σ` at stationary `(0,0)`.
- **Discovery-disjoint Gate A/B calibration (all `6/6` PASS):** Freezing the 15-frame discovery tracks across the remaining `46` unseen frames (`30–46` valid) and calibrating against `260` rate-matched blank tracks on `S29` (`sigma_emp = 1.093`, `median_lag1_rho = 0.012`) yields `z_cal = 8.90–15.84` and `min_z_lobo_cal = 6.73–13.77`.
- **Raw-frame completeness (Gate C):** `1,400` synthetic trajectories injected into raw `S29` frames prior to bright-star masking and subtraction give `63%` completeness at `VR = 25.8` (95% Wilson CI `53.2%–71.8%`) for fast MBA tracks (`26"/hr`).

## Measured

- **`MBA0001` (`sci_0000`):** `RA = 214.576231°`, `Dec = -12.385207°`, `27.79"/hr` (`dRA*cosDec = -22.77`, `dDec = +15.94`), `VR = 25.13`, `S/N = 22.61`, `z_cal = 15.80` (`min Z_LOBO = 13.77`), `0.118"` 5-epoch RMS, nearest JPL `(2016 UF219)` at `212.84"`.
- **`MBA0002` (`sci_0003`):** `RA = 214.624927°`, `Dec = -12.445986°`, `23.37"/hr` (`dRA*cosDec = -22.07`, `dDec = +7.68`), `VR = 25.18`, `S/N = 21.68`, `z_cal = 15.84` (`min Z_LOBO = 13.30`), `0.288"` 5-epoch RMS, nearest JPL `(2022 EY10)` at `168.62"`.
- **`MBA0003` (`sci_0008`):** `RA = 214.664765°`, `Dec = -12.424265°`, `25.25"/hr` (`dRA*cosDec = -22.23`, `dDec = +11.97`), `VR = 25.64`, `S/N = 16.25`, `z_cal = 11.38` (`min Z_LOBO = 9.45`), `0.204"` 5-epoch RMS, nearest JPL `(2022 EY10)` at `77.76"`.
- **`MBA0004` (`sci_0011`):** `RA = 214.590549°`, `Dec = -12.378408°`, `30.28"/hr` (`dRA*cosDec = -30.17`, `dDec = +2.54`), `VR = 25.96`, `S/N = 13.04`, `z_cal = 9.12` (`min Z_LOBO = 7.26`), `0.166"` 5-epoch RMS, nearest JPL `(2016 UF219)` at `157.20"`.
- **`MBA0005` (`sci_0021`):** `RA = 214.741290°`, `Dec = -12.362747°`, `24.22"/hr` (`dRA*cosDec = -23.18`, `dDec = +7.04`), `VR = 25.87`, `S/N = 13.24`, `z_cal = 8.90` (`min Z_LOBO = 6.73`), `0.407"` 5-epoch RMS, nearest JPL `44910 (1999 VX24)` at `278.29"`.
- **`MBA0006` (`sci_0026`):** `RA = 214.651661°`, `Dec = -12.358875°`, `22.47"/hr` (`dRA*cosDec = -21.24`, `dDec = +7.33`), `VR = 25.91`, `S/N = 13.55`, `z_cal = 10.17` (`min Z_LOBO = 7.99`), integer-pixel `0.000"` offset across 5 sub-stacks (floored at `0.20"` in ADES PSV), nearest JPL `(2014 WC171)` at `65.23"`.

## Inferred

- **Sub-kilometer size regime:** At typical Main Belt distances (`~2.0–3.2 AU`) and albedos (`6%–25%`), `VR = 25.13–25.96` corresponds to absolute magnitudes `H_VR ~ 21.5–23.0` and indicative diameters `~100–300 m`.

## Confidence

High confidence across all `6/6` detections (`S/N = 13.04–22.61`, `z_cal = 8.90–15.84` on strictly unseen frames, `0` matches in JPL `sb_ident.api` to `V <= 28`). Single-night `2.89 hr` arcs leave orbital `(a, e, i)` unconstrained pending multi-night follow-up.

## Left out

- The MBA velocity cone (`24–46"/hr`) was run only on `HDU 1 / S29` (`0.0347 deg²` unmasked), not on `HDU 2–6`.

## Open questions

- **Multi-night linking:** Single-night `2.89 hr` tracklets submitted to the MPC (`2026-12-10T14:38:01.663_0000COXM`, ADES schema `valid`) require second-night or archival recovery to compute barycentric orbits.

## Reproduce

Repository pinned to commit `f9f851e` (`https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/f9f851e`):

```bash
uv sync
uv run python -m src.clear_package_mbas
uv run python -m src.referee_gates
```

## Corrections

- 2026-12-10: Initial 6-object batch submission with validated 30-observation MPC ADES PSV (`MBA_S29_W84.psv`, `mode=CCD`, `photCat=Gaia2`, `notes=K`, Submission ID `2026-12-10T14:38:01.663_0000COXM`, ADES schema status `valid`).
