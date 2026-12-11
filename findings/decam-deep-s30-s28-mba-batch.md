---
id: decam-deep-s30-s28-mba-batch
name: "DECam DEEP S30 & S28 Sub-km MBAs (5-Object Batch)"
batch_count: 5
short_description: "Five uncataloged faint (VR = 25.47–26.12) MBA-like candidates verified across 71 DECam exposures on CCDs S30 & S28"
claim: "Five uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0007–MBA0011; VR = 25.47–26.12, 24.02–30.43 arcsec/hr) detected on DECam CCDs S30 (HDU 2) and S28 (HDU 7), verified over 71 exposures (2.89 hr, S/N = 12.46–21.49, 0.20 arcsec RMS), passing Gate A/B discovery-disjoint recovery (z_cal = 5.29–17.63), cleared in JPL sb_ident.api (V <= 28), and submitted to the MPC."
claim_type: new discovery
kind: main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-11"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-s30-s28-mba-batch/mba0007.webp"
  cutout_label: "MBA0007 · DECam VR 71-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-s30-s28-mba-batch/mba0007.webp"
      label: "MBA0007 (S30) · VR = 25.47 · S/N = 21.49 (z_cal = 17.63)"
    - src: "findings/assets/decam-deep-s30-s28-mba-batch/mba0008.webp"
      label: "MBA0008 (S30) · VR = 25.62 · S/N = 18.62 (z_cal = 6.25)"
    - src: "findings/assets/decam-deep-s30-s28-mba-batch/mba0009.webp"
      label: "MBA0009 (S30) · VR = 26.02 · S/N = 13.86 (z_cal = 5.29)"
    - src: "findings/assets/decam-deep-s30-s28-mba-batch/mba0010.webp"
      label: "MBA0010 (S30) · VR = 26.12 · S/N = 12.46 (z_cal = 7.05)"
    - src: "findings/assets/decam-deep-s30-s28-mba-batch/mba0011.webp"
      label: "MBA0011 (S28) · VR = 25.72 · S/N = 17.07 (z_cal = 6.30)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.860636
  dec_deg: -12.345309
  epoch_mjd: 59726.045208

identifiers:
  - "MBA0007 (MPC trkSub)"
  - "MBA0008 (MPC trkSub)"
  - "MBA0009 (MPC trkSub)"
  - "MBA0010 (MPC trkSub)"
  - "MBA0011 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU2/S30 & HDU7/S28"

summary_rows:
  - label: "batch & CCDs"
    value: "5 MBAs (PASS)"
    dim: "HDU 2 / S30 & HDU 7 / S28"
  - label: "71-frame S/N"
    value: "12.46–21.49"
    dim: "5/5 sub-stacks · 0.20\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.29–17.63"
    dim: "min Z_LOBO 3.31–13.90 (sigma_emp 1.08–1.11)"
  - label: "apparent mag"
    value: "VR = 25.47–26.12"
    dim: "DECam VR band"
  - label: "sky rates"
    value: '24.02–30.43"/hr'
    dim: "0 false positives in 84 null velocities"
  - label: "JPL clearance"
    value: "0 matches < 77\""
    dim: "V <= 28 (nearest known 77.8\"–199.3\")"

reproduce:
  command: "python -m src.pipeline --mode mba"
  files:
    - path: findings/code/decam-deep-s30-s28-mba-batch/MBA_S30_S28_W84.psv
      label: "Validated 25-observation MPC ADES PSV (5 MBAs x 5 epochs, Submission ID 2026-12-11T16:27:49.170_0000COiS)"
    - path: findings/code/decam-deep-s30-s28-mba-batch/mba_s30_s28_cleared_catalog.csv
      label: "Cleared 5-MBA catalog with 71-frame S/N, VR mag, rate, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/1c8cda1"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 2 (S30) & HDU 7 (S28), caldat 2022-05-25 (3 dark template frames) and 2022-05-26 (71 consecutive 120 s science frames, 2022-05-26T23:26Z–2022-05-27T02:19Z)."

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
  result: "0 matches within 77.8 arcsec across all 5 candidates (nearest known asteroids: 197780 (2004 PW46) at 77.8\" and 103.1\", 231521 (2008 SF43) at 95.6\", 304274 (2006 RF122) at 146.7\", and (2014 WP556) at 199.3\")."

reported_to: "Minor Planet Center (ADES PSV, 2026-12-11, Submission ID 2026-12-11T16:27:49.170_0000COiS, status valid; pending SARC W84 review)"
---

## Evidence

- **15-frame discovery & zero null false positives:** Found in a `15`-frame (`0.58 hr`, `24–46"/hr`) shift-and-stack sweep across `HDU 2–10` (`84` science + `84` `180°-rotated prograde` null velocities per CCD), where all `8` clean CCDs (`HDU 2, 4, 5, 6, 7, 8, 9, 10`) produced **`0` null-control false positives**.
- **71-frame (`2.89 hr`) independent-template recovery:** Extending all `5` candidates across `71` consecutive `120 s` exposures using the independent `2022-05-25` `3`-frame external sky template yielded **`S/N = 12.46–21.49`** (`clipped S/N = 12.03–21.02`), with every object recovered in **`5/5` independent 14-frame sub-stacks** at **`0.20"` astrometric RMS**.
- **56-frame discovery-disjoint Gate A/B verification (`PASS`):** Freezing the `15`-frame discovery tracks and evaluating forced matched-filter fluxes on the `56` completely unseen frames (`49–56` valid per object), calibrated against `466` (`S30`: `sigma_emp = 1.107`) and `456` (`S28`: `sigma_emp = 1.082`) rate-matched blank tracks, gives **`z_cal = 5.29–17.63`** and **`min_z_lobo_cal = 3.31–13.90`** across `5` leave-one-block-out segments:
  - `MBA0007` (`S30`, `VR = 25.47`, `24.02"/hr`): `71f S/N = 21.49`, `z_cal = 17.63`, `min_z_lobo_cal = 13.90`
  - `MBA0008` (`S30`, `VR = 25.62`, `30.43"/hr`): `71f S/N = 18.62`, `z_cal = 6.25`, `min_z_lobo_cal = 4.26`
  - `MBA0009` (`S30`, `VR = 26.02`, `26.92"/hr`): `71f S/N = 13.86`, `z_cal = 5.29`, `min_z_lobo_cal = 3.31`
  - `MBA0010` (`S30`, `VR = 26.12`, `24.38"/hr`): `71f S/N = 12.46`, `z_cal = 7.05`, `min_z_lobo_cal = 4.66`
  - `MBA0011` (`S28`, `VR = 25.72`, `24.88"/hr`): `71f S/N = 17.07`, `z_cal = 6.30`, `min_z_lobo_cal = 3.44`

## Open questions

- **MPC SARC review:** Archival `W84` submissions require Singletons and Archival Observations Committee (SARC) review before master-archive ingestion.
- **Multi-night linking:** Linking these single-night `2.89 hr` tracklets to deeper archival `2021`/`2023` DEEP epochs or Rubin LSST observations is needed for full orbital determination.
