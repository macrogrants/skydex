---
id: decam-deep-hdu23-30-batch
name: "DECam DEEP HDU 23–30 KBO0007–KBO0009 & Sub-km MBAs (12-Object Batch)"
batch_count: 12
short_description: "Three uncataloged KBOs (KBO0007–KBO0009) and nine sub-km MBAs (MBA0043–MBA0051) verified across 69 DECam exposures on 7 CCDs"
claim: "Three uncataloged Kuiper Belt Object candidates (KBO0007–KBO0009 on S12, S1, S3; 2.28–2.74 arcsec/hr, 69f S/N = 8.41–12.90, z_cal = 6.02–7.85) and nine uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0043–MBA0051 on S13, S1, S2, S3, S5, S6; 23.80–30.06 arcsec/hr, 69f S/N = 7.21–11.14, z_cal = 5.59–11.30) verified across 69 DECam exposures (2.81 hr), cleared in JPL sb_ident.api (V <= 28), and dry-run validated on MPC /submit_psv_test."
claim_type: new discovery
kind: kuiper belt object and main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-16"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu23-30/kbo0007.webp"
  cutout_label: "KBO0007 (S12) · DECam VR 69-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu23-30/kbo0007.webp"
      label: "KBO0007 (S12, KBO) · 2.32\"/hr · 69f S/N = 12.90 (z_cal = 7.47)"
    - src: "findings/assets/decam-deep-hdu23-30/kbo0008.webp"
      label: "KBO0008 (S1, KBO) · 2.74\"/hr · 69f S/N = 12.36 (z_cal = 7.85)"
    - src: "findings/assets/decam-deep-hdu23-30/kbo0009.webp"
      label: "KBO0009 (S3, KBO) · 2.28\"/hr · 69f S/N = 8.41 (z_cal = 6.02)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0043.webp"
      label: "MBA0043 (S13, MBA) · 23.88\"/hr · 69f S/N = 9.10 (z_cal = 6.08)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0044.webp"
      label: "MBA0044 (S1, MBA) · 23.90\"/hr · 69f S/N = 8.59 (z_cal = 7.30)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0045.webp"
      label: "MBA0045 (S2, MBA) · 27.94\"/hr · 69f S/N = 10.32 (z_cal = 9.15)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0046.webp"
      label: "MBA0046 (S3, MBA) · 28.09\"/hr · 69f S/N = 11.14 (z_cal = 11.30)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0047.webp"
      label: "MBA0047 (S3, MBA) · 24.11\"/hr · 69f S/N = 7.21 (z_cal = 6.82)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0048.webp"
      label: "MBA0048 (S5, MBA) · 23.80\"/hr · 69f S/N = 9.28 (z_cal = 8.33)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0049.webp"
      label: "MBA0049 (S5, MBA) · 23.81\"/hr · 69f S/N = 7.31 (z_cal = 5.59)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0050.webp"
      label: "MBA0050 (S6, MBA) · 23.86\"/hr · 69f S/N = 10.46 (z_cal = 7.49)"
    - src: "findings/assets/decam-deep-hdu23-30/mba0051.webp"
      label: "MBA0051 (S6, MBA) · 30.06\"/hr · 69f S/N = 8.74 (z_cal = 6.38)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 215.541506
  dec_deg: -13.093843
  epoch_mjd: 59726.045208

identifiers:
  - "KBO0007 (MPC trkSub)"
  - "KBO0008 (MPC trkSub)"
  - "KBO0009 (MPC trkSub)"
  - "MBA0043 (MPC trkSub)"
  - "MBA0044 (MPC trkSub)"
  - "MBA0045 (MPC trkSub)"
  - "MBA0046 (MPC trkSub)"
  - "MBA0047 (MPC trkSub)"
  - "MBA0048 (MPC trkSub)"
  - "MBA0049 (MPC trkSub)"
  - "MBA0050 (MPC trkSub)"
  - "MBA0051 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 23–30 (S12, S13, S1, S2, S3, S5, S6)"

summary_rows:
  - label: "batch & CCDs"
    value: "3 KBOs + 9 MBAs (PASS)"
    dim: "HDU 23–30 (S12, S13, S1, S2, S3, S5, S6)"
  - label: "69-frame S/N"
    value: "7.21–12.90"
    dim: "5/5 sub-stacks · 0.02\"–0.13\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.59–11.30"
    dim: "min Z_LOBO 3.95–9.18"
  - label: "sky rates"
    value: '2.28–2.74"/hr (KBO) · 23.80–30.06"/hr (MBA)'
    dim: "Gate A/B cleared across 7 CCDs"
  - label: "JPL clearance"
    value: '0 matches < 32"'
    dim: 'V <= 28 (nearest known 32.32"–1,012.21")'

reproduce:
  command: "python scripts/package_hdu23_30.py"
  files:
    - path: findings/code/decam-deep-hdu23-30/KBO0007_0009_W84.psv
      label: "Dry-run validated 15-observation MPC ADES PSV (KBO0007–KBO0009, /submit_psv_test ID 2026-12-16T14:31:07.844_0000147a)"
    - path: findings/code/decam-deep-hdu23-30/MBA_HDU24_30_W84.psv
      label: "Dry-run validated 45-observation MPC ADES PSV (MBA0043–MBA0051, /submit_psv_test ID 2026-12-16T14:31:14.325_0000147b)"
    - path: findings/code/decam-deep-hdu23-30/hdu23_30_packaged_summary.csv
      label: "Cleared 12-object catalog with 69-frame S/N, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/c5ca76f"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 23–30, caldat 2022-05-26 (69 consecutive 120 s science frames, 2022-05-26T23:31Z–2022-05-27T02:19Z)."

credit:
  observed_by: "DECam Ecliptic Exploration Project (DEEP, NOIRLab Proposal 2019A-0337, Blanco 4 m / CTIO W84)"
  measured_by: "David Wilson (@thedavidwilson)"
  found_by: "David Wilson (@thedavidwilson)"

data:
  survey: "NOIRLab Astro Data Archive — DECam (DEEP, 2019A-0337)"
  release: "Public instcal calibrated single-epoch images (ooi/oow/ood)"
  usage_rules: "Public NOIRLab archival data; cutouts and derived astrometry may be shared freely with attribution."

known_check:
  date: "2026-12-16"
  sources:
    - "JPL Small-Body Identification API (sb_ident.api, observatory W84, 2022-05-27 01:05:05 UTC, ±0.7x0.4 deg FOV, V <= 28)"
  result: '0 matches within 32.32 arcsec across all 12 candidates in JPL sb_ident.api (nearest known objects are at 32.32"–1,012.21").'

reported_to: "Minor Planet Center (/submit_psv_test dry-run valid, 2026-12-16, Submission IDs 2026-12-16T14:31:07.844_0000147a & 2026-12-16T14:31:14.325_0000147b; held pending SARC W84 guidance)"
---

## Evidence

Twelve uncataloged outer and main-belt moving objects recovered from the DECam Ecliptic Exploration Project (DEEP; NOIRLab 2019A-0337, 2022 May 26/27) across HDU 23–30 (`S12`, `S13`, `S1`, `S2`, `S3`, `S5`, `S6`) and verified over `69` consecutive 120 s `VR`-band exposures (`2.81 hr` arc) with strictly discovery-disjoint held-out Gate A/B recovery (`z_cal = 5.59–11.30`, `min Z_LOBO = 3.95–9.18`) and `0` JPL `sb_ident.api` (`V <= 28`) matches within `32.32"`.
