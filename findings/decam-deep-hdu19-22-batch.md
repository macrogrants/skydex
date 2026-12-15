---
id: decam-deep-hdu19-22-batch
name: "DECam DEEP HDU 19–22 KBO0006 & Sub-km MBAs (9-Object Batch)"
batch_count: 9
short_description: "One uncataloged KBO (KBO0006 on S10) and eight sub-km MBAs (MBA0035–MBA0042 on S8–S11) verified across 69 DECam exposures"
claim: "One uncataloged Kuiper Belt Object candidate (KBO0006 on S10 / HDU 21; 2.73 arcsec/hr, 69f S/N = 9.72, z_cal = 6.86) and eight uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0035–MBA0042 on S8–S11 / HDU 19–22; 23.78–28.11 arcsec/hr, 69f S/N = 7.11–12.61, z_cal = 5.42–12.84) verified across 69 DECam exposures (2.81 hr), cleared in JPL sb_ident.api (V <= 28), and dry-run validated on MPC /submit_psv_test."
claim_type: new discovery
kind: kuiper belt object and main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-15"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu19-22/kbo0006.webp"
  cutout_label: "KBO0006 (S10) · DECam VR 69-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu19-22/kbo0006.webp"
      label: "KBO0006 (S10, KBO) · 2.73\"/hr · 69f S/N = 9.72 (z_cal = 6.86)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0035.webp"
      label: "MBA0035 (S8, MBA) · 23.89\"/hr · 69f S/N = 12.61 (z_cal = 12.84)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0036.webp"
      label: "MBA0036 (S9, MBA) · 25.98\"/hr · 69f S/N = 11.69 (z_cal = 8.64)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0037.webp"
      label: "MBA0037 (S9, MBA) · 23.88\"/hr · 69f S/N = 10.06 (z_cal = 8.98)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0038.webp"
      label: "MBA0038 (S10, MBA) · 23.80\"/hr · 69f S/N = 10.42 (z_cal = 8.73)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0039.webp"
      label: "MBA0039 (S10, MBA) · 23.78\"/hr · 69f S/N = 7.11 (z_cal = 5.54)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0040.webp"
      label: "MBA0040 (S11, MBA) · 23.81\"/hr · 69f S/N = 9.37 (z_cal = 7.80)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0041.webp"
      label: "MBA0041 (S11, MBA) · 28.11\"/hr · 69f S/N = 11.05 (z_cal = 10.22)"
    - src: "findings/assets/decam-deep-hdu19-22/mba0042.webp"
      label: "MBA0042 (S11, MBA) · 25.78\"/hr · 69f S/N = 8.23 (z_cal = 5.42)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 214.873485
  dec_deg: -13.102135
  epoch_mjd: 59726.045208

identifiers:
  - "KBO0006 (MPC trkSub)"
  - "MBA0035 (MPC trkSub)"
  - "MBA0036 (MPC trkSub)"
  - "MBA0037 (MPC trkSub)"
  - "MBA0038 (MPC trkSub)"
  - "MBA0039 (MPC trkSub)"
  - "MBA0040 (MPC trkSub)"
  - "MBA0041 (MPC trkSub)"
  - "MBA0042 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 19–22 (S8, S9, S10, S11)"

summary_rows:
  - label: "batch & CCDs"
    value: "1 KBO + 8 MBAs (PASS)"
    dim: "HDU 19–22 (S8, S9, S10, S11)"
  - label: "69-frame S/N"
    value: "7.11–12.61"
    dim: "5/5 sub-stacks · 0.03\"–0.15\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.42–12.84"
    dim: "min Z_LOBO 3.78–10.33"
  - label: "sky rates"
    value: '2.73"/hr (KBO) · 23.78–28.11"/hr (MBA)'
    dim: "0 false positives in 84 MBA null velocities/CCD"
  - label: "JPL clearance"
    value: '0 matches < 32"'
    dim: 'V <= 28 (nearest known 32.57"–414.38")'

reproduce:
  command: "python scripts/verify_hdu_batch_gate_ab.py --hdus 19 20 21 22 --tag hdu19_22 && python scripts/package_hdu19_22.py"
  files:
    - path: findings/code/decam-deep-hdu19-22/KBO0006_W84.psv
      label: "Dry-run validated 5-observation MPC ADES PSV (KBO0006, /submit_psv_test ID 2026-12-15T14:22:39.167_000013sj)"
    - path: findings/code/decam-deep-hdu19-22/MBA_HDU19_22_W84.psv
      label: "Dry-run validated 40-observation MPC ADES PSV (MBA0035–MBA0042, /submit_psv_test ID 2026-12-15T14:22:39.941_000013sk)"
    - path: findings/code/decam-deep-hdu19-22/hdu19_22_packaged_summary.csv
      label: "Cleared 9-object catalog with 69-frame S/N, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/cd090f3"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 19–22 (S8, S9, S10, S11), caldat 2022-05-26 (69 consecutive 120 s science frames, 2022-05-26T23:31Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-15"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±0.7x0.4 deg FOV, V <= 28)"
  result: '0 matches within 32.57 arcsec across all 9 candidates in JPL sb_ident.api (nearest known objects are at 32.57"–414.38").'

reported_to: "Minor Planet Center (/submit_psv_test dry-run valid, 2026-12-15, Submission IDs 2026-12-15T14:22:39.167_000013sj & 2026-12-15T14:22:39.941_000013sk; held pending SARC W84 guidance)"
---

## Evidence

Nine uncataloged outer and main-belt moving objects recovered from the DECam Ecliptic Exploration Project (DEEP; NOIRLab 2019A-0337, 2022 May 26/27) across HDU 19–22 (`S8`, `S9`, `S10`, `S11`) and verified over `69` consecutive 120 s `VR`-band exposures (`2.81 hr` arc) with strictly discovery-disjoint held-out Gate A/B recovery (`z_cal = 5.42–12.84`, `min Z_LOBO = 3.78–10.33`) and `0` JPL `sb_ident.api` (`V <= 28`) matches within `32.57"`.
