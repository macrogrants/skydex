---
id: decam-deep-aug23-hdu1-5-batch
name: "DECam DEEP 2022-08-23 HDU 1–5 Sub-km MBAs (MBA0084–MBA0088)"
batch_count: 5
short_description: "Five uncataloged sub-km MBAs (MBA0084–MBA0088) verified across 115 DECam exposures (4.71 hr) on S29, S25, and S26"
claim: "Five uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0084–MBA0088 on S29, S25, S26; 24.09–26.17 arcsec/hr, 115f S/N = 11.84–20.17, z_cal = 5.01–14.87, min Z_LOBO = 3.23–11.78) verified across 115 DECam VR exposures (2022-08-24 05:12–09:55 UTC, 4.71 hr, 175.4 deg opposition) and cleared in JPL sb_ident.api (V <= 28)."
claim_type: new discovery
kind: main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-25"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-aug23-hdu1-5/mba0088.webp"
  cutout_label: "MBA0088 (S26) · DECam VR 115-frame shifted coadd · 2022-08-24 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-aug23-hdu1-5/mba0084.webp"
      label: "MBA0084 (S29, MBA) · 25.93\"/hr · 115f S/N = 17.52 (z_cal = 8.27)"
    - src: "findings/assets/decam-deep-aug23-hdu1-5/mba0085.webp"
      label: "MBA0085 (S29, MBA) · 26.17\"/hr · 115f S/N = 11.84 (z_cal = 6.63)"
    - src: "findings/assets/decam-deep-aug23-hdu1-5/mba0086.webp"
      label: "MBA0086 (S25, MBA) · 24.09\"/hr · 115f S/N = 18.72 (z_cal = 7.23)"
    - src: "findings/assets/decam-deep-aug23-hdu1-5/mba0087.webp"
      label: "MBA0087 (S25, MBA) · 24.16\"/hr · 115f S/N = 16.14 (z_cal = 5.01)"
    - src: "findings/assets/decam-deep-aug23-hdu1-5/mba0088.webp"
      label: "MBA0088 (S26, MBA) · 25.80\"/hr · 115f S/N = 20.17 (z_cal = 14.87)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 357.442114
  dec_deg: -1.980806
  epoch_mjd: 59815.217754

identifiers:
  - "MBA0084 (MPC trkSub)"
  - "MBA0085 (MPC trkSub)"
  - "MBA0086 (MPC trkSub)"
  - "MBA0087 (MPC trkSub)"
  - "MBA0088 (MPC trkSub)"
  - "NOIRLab 2019A-0337 2022-08-23 HDU 1–5 (S29, S25, S26)"

summary_rows:
  - label: "batch & CCDs"
    value: "5 MBAs (PASS)"
    dim: "2022-08-23 HDU 1–5 (S29, S25, S26)"
  - label: "115-frame S/N"
    value: "11.84–20.17"
    dim: "5/5 sub-stacks · 0.02\"–0.22\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.01–14.87"
    dim: "min Z_LOBO 3.23–11.78 (95–100f)"
  - label: "sky rates"
    value: '24.09–26.17"/hr'
    dim: "175.4 deg opposition · beta = -1.47 deg"
  - label: "JPL clearance"
    value: '0 matches < 151"'
    dim: 'V <= 28 (nearest known 151.03"–304.45")'

reproduce:
  command: "python -m scripts.package_aug23_hdu1_5"
  files:
    - path: findings/code/decam-deep-aug23-hdu1-5/MBA_AUG23_HDU1_5_W84.psv
      label: "25-observation MPC ADES PSV (MBA0084–MBA0088, pre-checked with check_sarc_readiness.py)"
    - path: findings/code/decam-deep-aug23-hdu1-5/aug23_hdu1_5_packaged_summary.csv
      label: "Cleared 5-object catalog with 115-frame S/N, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/1c1b531"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), 2022-08-23 HDU 1–5 (115 consecutive 120 s science frames, 2022-08-24T05:12Z–09:55Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-25"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-08-24 05:12:22 UTC, ±0.7x0.5 deg FOV, V <= 28)"
  result: '0 matches within 151.03 arcsec across all 5 candidates in JPL sb_ident.api (nearest known objects are at 151.03"–304.45").'

reported_to: "not yet"
---

## Evidence
All five sub-kilometer Main Belt Asteroid candidates (`MBA0084–MBA0088`) are recovered in a `115`-frame (`4.71 hr`) archival DECam `VR` sequence from NOIRLab DEEP (`2019A-0337`, `2022-08-24 05:12–09:55 UTC`, $\beta = -1.47^\circ$, solar elongation `175.40°`) and pass the `100`-frame discovery-disjoint Gate A/B test (`Z_cal = 5.01–14.87`, `min Z_LOBO = 3.23–11.78`, `N = 260` blank tracks per stratum) with zero matches in JPL `sb_ident.api` (`V <= 28`). Published to Skydex per the December 2026 MPC archival queue policy.
