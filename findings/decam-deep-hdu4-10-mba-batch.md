---
id: decam-deep-hdu4-10-mba-batch
name: "DECam DEEP HDU 4–10 Sub-km MBAs (10-Object Batch)"
batch_count: 10
short_description: "Ten uncataloged faint (VR = 25.38–26.08) MBA-like candidates verified across 71 DECam exposures on 6 CCDs (S25, S26, S27, S20, S21, S22)"
claim: "Ten uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0012–MBA0021; VR = 25.38–26.08, 23.03–27.31 arcsec/hr) detected across DECam CCDs S25, S26, S27, S20, S21, and S22, verified over 71 exposures (2.89 hr, S/N = 12.83–20.20, 0.20 arcsec RMS), passing Gate A/B discovery-disjoint recovery (z_cal = 5.30–11.98), and cleared in JPL sb_ident.api (V <= 28)."
claim_type: new discovery
kind: main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-12"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0012.webp"
  cutout_label: "MBA0012 (S25) · DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0012.webp"
      label: "MBA0012 (S25) · VR = 26.00 · S/N = 14.14 (z_cal = 8.60)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0013.webp"
      label: "MBA0013 (S26) · VR = 25.76 · S/N = 17.43 (z_cal = 11.98)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0014.webp"
      label: "MBA0014 (S26) · VR = 26.08 · S/N = 12.83 (z_cal = 7.16)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0015.webp"
      label: "MBA0015 (S27) · VR = 25.65 · S/N = 17.20 (z_cal = 10.84)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0016.webp"
      label: "MBA0016 (S27) · VR = 25.99 · S/N = 14.27 (z_cal = 5.39)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0017.webp"
      label: "MBA0017 (S20) · VR = 25.69 · S/N = 17.17 (z_cal = 7.78)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0018.webp"
      label: "MBA0018 (S20) · VR = 25.96 · S/N = 14.14 (z_cal = 5.30)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0019.webp"
      label: "MBA0019 (S21) · VR = 25.55 · S/N = 19.43 (z_cal = 8.19)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0020.webp"
      label: "MBA0020 (S22) · VR = 25.38 · S/N = 20.20 (z_cal = 8.57)"
    - src: "findings/assets/decam-deep-hdu4-10-mba-batch/mba0021.webp"
      label: "MBA0021 (S22) · VR = 25.92 · S/N = 14.16 (z_cal = 8.95)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.536919
  dec_deg: -12.616191
  epoch_mjd: 59726.045208

identifiers:
  - "MBA0012 (MPC trkSub)"
  - "MBA0013 (MPC trkSub)"
  - "MBA0014 (MPC trkSub)"
  - "MBA0015 (MPC trkSub)"
  - "MBA0016 (MPC trkSub)"
  - "MBA0017 (MPC trkSub)"
  - "MBA0018 (MPC trkSub)"
  - "MBA0019 (MPC trkSub)"
  - "MBA0020 (MPC trkSub)"
  - "MBA0021 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 4–6, 8–10"

summary_rows:
  - label: "batch & CCDs"
    value: "10 MBAs (PASS)"
    dim: "S25, S26, S27, S20, S21, S22"
  - label: "71-frame S/N"
    value: "12.83–20.20"
    dim: "5/5 sub-stacks · 0.20\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.30–11.98"
    dim: "min Z_LOBO 3.34–10.06 (sigma_emp 1.01–1.23)"
  - label: "apparent mag"
    value: "VR = 25.38–26.08"
    dim: "DECam VR band"
  - label: "sky rates"
    value: '23.03–27.31"/hr'
    dim: "0 false positives in 84 null velocities"
  - label: "JPL clearance"
    value: "0 matches < 44\""
    dim: "V <= 28 (nearest known 44.4\"–260.9\")"

reproduce:
  command: "python -m src.pipeline --mode mba"
  files:
    - path: findings/code/decam-deep-hdu4-10-mba-batch/MBA_HDU4_10_W84.psv
      label: "Validated 50-observation MPC ADES PSV (10 MBAs x 5 epochs, dry-run valid 2026-12-12T23:22:18.561_000012sf)"
    - path: findings/code/decam-deep-hdu4-10-mba-batch/mba_hdu4_10_cleared_catalog.csv
      label: "Cleared 10-MBA catalog with 71-frame S/N, VR mag, rate, Gate A/B metrics, and JPL separations"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/2fe3862"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDUs 4, 5, 6, 8, 9, 10, caldat 2022-05-25 (3 dark template frames) and 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-11"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±0.2 deg FOV, V <= 28)"
  result: "0 matches within 44.4 arcsec across all 10 candidates (nearest known asteroids 44.4\"–260.9\" away)."

reported_to: "MPC ADES PSV dry-run valid (2026-12-12T23:22:18.561_000012sf); held from live MPC/SARC submission pending multi-night linkage per SARC single-night MBA guidance"
---

## Evidence

- **15-frame discovery & zero null false positives:** Found in a `15`-frame (`0.58 hr`, `24–46"/hr`) shift-and-stack sweep across `HDU 4, 5, 6, 8, 9, 10` (`84` science + `84` `180°-rotated prograde` null velocities per CCD), with **`0` null-control false positives** across all 6 CCDs.
- **71-frame (`2.89 hr`) independent-template recovery:** Extending all `10` candidates across `71` consecutive `120 s` exposures using the independent `2022-05-25` `3`-frame external sky template yielded **`S/N = 12.83–20.20`** (`clipped S/N = 12.44–19.45`), with every object recovered in **`5/5` independent 14-frame sub-stacks** at **`0.20"` astrometric RMS**.
- **56-frame discovery-disjoint Gate A/B verification (`PASS`):** Freezing the `15`-frame discovery tracks and evaluating forced matched-filter fluxes on the `56` completely unseen frames (`38–56` valid per object), calibrated against `478–494` rate-matched blank tracks per CCD (`sigma_emp = 1.013–1.228`), gives **`z_cal = 5.30–11.98`** and **`min_z_lobo_cal = 3.34–10.06`** across `5` leave-one-block-out segments:
  - `MBA0012` (`S25`, `VR = 26.00`, `26.21"/hr`): `71f S/N = 14.14`, `z_cal = 8.60`, `min_z_lobo_cal = 6.70`
  - `MBA0013` (`S26`, `VR = 25.76`, `24.07"/hr`): `71f S/N = 17.43`, `z_cal = 11.98`, `min_z_lobo_cal = 10.06`
  - `MBA0014` (`S26`, `VR = 26.08`, `23.54"/hr`): `71f S/N = 12.83`, `z_cal = 7.16`, `min_z_lobo_cal = 5.23`
  - `MBA0015` (`S27`, `VR = 25.65`, `23.52"/hr`): `71f S/N = 17.20`, `z_cal = 10.84`, `min_z_lobo_cal = 8.75`
  - `MBA0016` (`S27`, `VR = 25.99`, `23.03"/hr`): `71f S/N = 14.27`, `z_cal = 5.39`, `min_z_lobo_cal = 3.34`
  - `MBA0017` (`S20`, `VR = 25.69`, `23.35"/hr`): `71f S/N = 17.17`, `z_cal = 7.78`, `min_z_lobo_cal = 5.79`
  - `MBA0018` (`S20`, `VR = 25.96`, `24.83"/hr`): `71f S/N = 14.14`, `z_cal = 5.30`, `min_z_lobo_cal = 3.71`
  - `MBA0019` (`S21`, `VR = 25.55`, `23.23"/hr`): `71f S/N = 19.43`, `z_cal = 8.19`, `min_z_lobo_cal = 5.96`
  - `MBA0020` (`S22`, `VR = 25.38`, `27.31"/hr`): `71f S/N = 20.20`, `z_cal = 8.57`, `min_z_lobo_cal = 6.50`
  - `MBA0021` (`S22`, `VR = 25.92`, `23.58"/hr`): `71f S/N = 14.16`, `z_cal = 8.95`, `min_z_lobo_cal = 6.66`

## Open questions

- **Multi-night linking for SARC/MPC:** Per MPC SARC guidelines, single-night `2.89 hr` ordinary MBA tracklets are held from live MPC/SARC submission until linked across multiple nights (`>= 2–3` nights with $\chi^2/\text{dof} \le 2$).
