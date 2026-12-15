---
id: decam-deep-hdu15-18-batch
name: "DECam DEEP HDU 15–18 KBO0005 & Sub-km MBAs (6-Object Batch)"
batch_count: 6
short_description: "One uncataloged KBO (KBO0005 on S16) and five sub-km MBAs (MBA0030–MBA0034 on S17–S19) verified across 69 DECam exposures"
claim: "One uncataloged Kuiper Belt Object candidate (KBO0005 on S16 / HDU 15; 3.00 arcsec/hr, 69f S/N = 10.72, z_cal = 9.82) and five uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0030–MBA0034 on S17–S19 / HDU 16–18; 23.86–27.88 arcsec/hr, 69f S/N = 8.00–12.22, z_cal = 5.51–11.25) verified across 69 DECam exposures (2.81 hr), cleared in JPL sb_ident.api (V <= 28), and dry-run validated on MPC /submit_psv_test."
claim_type: new discovery
kind: kuiper belt object and main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-15"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu15-18/kbo0005.webp"
  cutout_label: "KBO0005 (S16) · DECam VR 69-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu15-18/kbo0005.webp"
      label: "KBO0005 (S16, KBO) · 3.00\"/hr · 69f S/N = 10.72 (z_cal = 9.82)"
    - src: "findings/assets/decam-deep-hdu15-18/mba0030.webp"
      label: "MBA0030 (S17, MBA) · 26.07\"/hr · 69f S/N = 11.03 (z_cal = 7.37)"
    - src: "findings/assets/decam-deep-hdu15-18/mba0031.webp"
      label: "MBA0031 (S17, MBA) · 24.10\"/hr · 69f S/N = 8.00 (z_cal = 5.51)"
    - src: "findings/assets/decam-deep-hdu15-18/mba0032.webp"
      label: "MBA0032 (S17, MBA) · 27.88\"/hr · 69f S/N = 9.53 (z_cal = 8.13)"
    - src: "findings/assets/decam-deep-hdu15-18/mba0033.webp"
      label: "MBA0033 (S18, MBA) · 24.10\"/hr · 69f S/N = 10.57 (z_cal = 10.94)"
    - src: "findings/assets/decam-deep-hdu15-18/mba0034.webp"
      label: "MBA0034 (S19, MBA) · 23.86\"/hr · 69f S/N = 12.22 (z_cal = 11.25)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.747492
  dec_deg: -12.849132
  epoch_mjd: 59726.045208

identifiers:
  - "KBO0005 (MPC trkSub)"
  - "MBA0030 (MPC trkSub)"
  - "MBA0031 (MPC trkSub)"
  - "MBA0032 (MPC trkSub)"
  - "MBA0033 (MPC trkSub)"
  - "MBA0034 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 15–18 (S16, S17, S18, S19)"

summary_rows:
  - label: "batch & CCDs"
    value: "1 KBO + 5 MBAs (PASS)"
    dim: "HDU 15–18 (S16, S17, S18, S19)"
  - label: "69-frame S/N"
    value: "8.00–12.22"
    dim: "5/5 sub-stacks · 0.03\"–0.17\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.51–11.25"
    dim: "min Z_LOBO 3.58–8.60 (sigma_emp 0.764–0.871)"
  - label: "sky rates"
    value: '3.00"/hr (KBO) · 23.86–27.88"/hr (MBA)'
    dim: "0 false positives in 84 MBA null velocities/CCD"
  - label: "JPL clearance"
    value: '0 matches < 75"'
    dim: 'V <= 28 (nearest known 75.43"–200.35")'

reproduce:
  command: "python scripts/verify_hdu15_18_gate_ab.py && python scripts/package_hdu15_18.py"
  files:
    - path: findings/code/decam-deep-hdu15-18/KBO0005_W84.psv
      label: "Dry-run validated 5-observation MPC ADES PSV (KBO0005, /submit_psv_test ID 2026-12-15T00:28:24.548_000013ji)"
    - path: findings/code/decam-deep-hdu15-18/MBA_HDU16_18_W84.psv
      label: "Dry-run validated 25-observation MPC ADES PSV (MBA0030–MBA0034, /submit_psv_test ID 2026-12-15T00:28:25.085_000013jj)"
    - path: findings/code/decam-deep-hdu15-18/hdu15_18_packaged_summary.csv
      label: "Cleared 6-object catalog with 69-frame S/N, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/0f7b9e7"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 15–18 (S16, S17, S18, S19), caldat 2022-05-26 (69 consecutive 120 s science frames, 2022-05-26T23:31Z–2022-05-27T02:19Z)."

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
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±0.6x0.3 deg FOV, V <= 28)"
  result: '0 matches within 75.43 arcsec across all 6 candidates in JPL sb_ident.api (nearest known objects are at 75.43"–200.35").'

reported_to: "Minor Planet Center (/submit_psv_test dry-run valid, 2026-12-15, Submission IDs 2026-12-15T00:28:24.548_000013ji & 2026-12-15T00:28:25.085_000013jj; held pending SARC W84 guidance)"
---

## Evidence

Six uncataloged outer and main-belt moving objects recovered from the DECam Ecliptic Exploration Project (DEEP; NOIRLab 2019A-0337, 2022 May 26/27) across HDU 15–18 (`S16`, `S17`, `S18`, `S19`) and verified over `69` consecutive 120 s `VR`-band exposures (`2.81 hr` arc) with strictly discovery-disjoint held-out Gate A/B recovery (`z_cal = 5.51–11.25`, `min Z_LOBO = 3.58–8.60`) and `0` JPL `sb_ident.api` (`V <= 28`) matches within `75.43"`.
