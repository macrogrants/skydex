---
id: decam-deep-hdu31-38-batch
name: "DECam DEEP HDU 31–38 KBO0010–KBO0011 & Sub-km MBAs (11-Object Batch)"
batch_count: 11
short_description: "Two uncataloged KBOs (KBO0010–KBO0011) and nine sub-km MBAs (MBA0052–MBA0060) verified across 69 DECam exposures on 5 clean CCDs"
claim: "Two uncataloged Kuiper Belt Object candidates (KBO0010–KBO0011 on N1 and N6; 2.74 arcsec/hr, 69f S/N = 10.39–12.92, z_cal = 6.30–8.55) and nine uncataloged sub-kilometer Main Belt Asteroid candidates (MBA0052–MBA0060 on N1, N2, N5, N6, N7; 23.89–27.91 arcsec/hr, 69f S/N = 7.49–13.18, z_cal = 5.28–11.63) verified across 69 DECam exposures (2.81 hr) and cleared in JPL sb_ident.api (V <= 28)."
claim_type: new discovery
kind: kuiper belt object and main belt asteroid candidates
moving: true

discoverer: "David Wilson (@thedavidwilson)"
discovered_date: "2026-12-16"

viewer: sky-cutout

images:
  cutout: "findings/assets/decam-deep-hdu31-38/kbo0010.webp"
  cutout_label: "KBO0010 (N1) · DECam VR 69-frame shifted coadd · 2022-05-27 (N up, E left)"
  cutouts:
    - src: "findings/assets/decam-deep-hdu31-38/kbo0010.webp"
      label: "KBO0010 (N1, KBO) · 2.74\"/hr · 69f S/N = 12.92 (z_cal = 8.55)"
    - src: "findings/assets/decam-deep-hdu31-38/kbo0011.webp"
      label: "KBO0011 (N6, KBO) · 2.74\"/hr · 69f S/N = 10.39 (z_cal = 6.30)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0052.webp"
      label: "MBA0052 (N1, MBA) · 24.23\"/hr · 69f S/N = 9.03 (z_cal = 7.44)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0053.webp"
      label: "MBA0053 (N2, MBA) · 24.18\"/hr · 69f S/N = 11.71 (z_cal = 11.63)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0054.webp"
      label: "MBA0054 (N5, MBA) · 24.00\"/hr · 69f S/N = 10.50 (z_cal = 8.63)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0055.webp"
      label: "MBA0055 (N5, MBA) · 24.08\"/hr · 69f S/N = 10.52 (z_cal = 8.07)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0056.webp"
      label: "MBA0056 (N6, MBA) · 27.91\"/hr · 69f S/N = 8.21 (z_cal = 5.28)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0057.webp"
      label: "MBA0057 (N6, MBA) · 26.10\"/hr · 69f S/N = 7.49 (z_cal = 5.77)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0058.webp"
      label: "MBA0058 (N7, MBA) · 23.92\"/hr · 69f S/N = 9.67 (z_cal = 6.10)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0059.webp"
      label: "MBA0059 (N7, MBA) · 23.99\"/hr · 69f S/N = 13.18 (z_cal = 10.88)"
    - src: "findings/assets/decam-deep-hdu31-38/mba0060.webp"
      label: "MBA0060 (N7, MBA) · 23.89\"/hr · 69f S/N = 9.82 (z_cal = 8.41)"
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: '4" (DECam VR, N up, E left)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 213.906970
  dec_deg: -13.401066
  epoch_mjd: 59726.039198

identifiers:
  - "KBO0010 (MPC trkSub)"
  - "KBO0011 (MPC trkSub)"
  - "MBA0052 (MPC trkSub)"
  - "MBA0053 (MPC trkSub)"
  - "MBA0054 (MPC trkSub)"
  - "MBA0055 (MPC trkSub)"
  - "MBA0056 (MPC trkSub)"
  - "MBA0057 (MPC trkSub)"
  - "MBA0058 (MPC trkSub)"
  - "MBA0059 (MPC trkSub)"
  - "MBA0060 (MPC trkSub)"
  - "NOIRLab 2019A-0337 HDU 32, 33, 36, 37, 38 (N1, N2, N5, N6, N7)"

summary_rows:
  - label: "batch & CCDs"
    value: "2 KBOs + 9 MBAs (PASS)"
    dim: "HDU 32–33, 36–38 (N1, N2, N5, N6, N7; S7, N3, N4 excluded)"
  - label: "69-frame S/N"
    value: "7.49–13.18"
    dim: "5/5 sub-stacks · 0.02\"–0.19\" RMS"
  - label: "disjoint Gate A"
    value: "z_cal 5.28–11.63"
    dim: "min Z_LOBO 4.13–9.64"
  - label: "sky rates"
    value: '2.74"/hr (KBO) · 23.89–27.91"/hr (MBA)'
    dim: "Gate A/B cleared across 5 clean CCDs"
  - label: "JPL clearance"
    value: '0 matches < 30"'
    dim: 'V <= 28 (nearest known 30.96"–318.46")'

reproduce:
  command: "python -m scripts.package_hdu31_38"
  files:
    - path: findings/code/decam-deep-hdu31-38/KBO0010_0011_W84.psv
      label: "10-observation MPC ADES PSV (KBO0010–KBO0011, pre-checked with check_sarc_readiness.py)"
    - path: findings/code/decam-deep-hdu31-38/MBA_HDU32_38_W84.psv
      label: "45-observation MPC ADES PSV (MBA0052–MBA0060, pre-checked with check_sarc_readiness.py)"
    - path: findings/code/decam-deep-hdu31-38/hdu31_38_packaged_summary.csv
      label: "Cleared 11-object catalog with 69-frame S/N, rate, Gate A/B metrics, and astrometric RMS"
  repo: "https://github.com/thedavidwilson/Deep-Shift-and-Stack-for-Faint-KBOs/tree/82cee62"
  data_inputs: "NOIRLab Astro Data Archive public DECam instcal VR exposures, proposal 2019A-0337 (DEEP), HDU 31–38 (clean N1, N2, N5, N6, N7), caldat 2022-05-26 (69 consecutive 120 s science frames, 2022-05-26T23:31Z–2022-05-27T02:19Z)."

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
  result: '0 matches within 30.96 arcsec across all 11 candidates in JPL sb_ident.api (nearest known objects are at 30.96"–318.46").'

reported_to: "not yet"
---

## Evidence
All 11 candidates pass the 69-frame discovery-disjoint Gate A/B verification (`Z_cal = 5.28–11.63`, `min Z_LOBO = 4.13–9.64`) across five clean DECam CCDs (`N1, N2, N5, N6, N7`; artifact-contaminated `S7`, `N3`, and `N4` excluded) and have zero matches in JPL `sb_ident.api` (`V <= 28`). Published to Skydex ahead of MPC submission per the 11 Dec 2026 MPC archival queue policy.
