---
id: roman-at2026anno-transient
name: Roman WFI AT 2026anno
short_description: WIS-TNS AT 2026anno (PSN, F087,F106,F129,F158, 5 dets, 5.9 d, peak 25.554 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anno (Report No. 337223), submitted
  as possible supernova (PSN) from Roman WFI public data. Photometry (WIS-TNS public photometry): 5 detections
  across F087,F106,F129,F158 over 5.90 d (discovery 2026-12-01 03:14:35 UTC at F106=25.694 AB; peak F158=25.55
  AB, flux ratio 2.32x). Unclassified pending spectroscopy. Note: The excess persisted in F158. The change
  from December 1 to 7 is uncertain.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-16'
viewer: data-plot
images:
  crosshair: true
  fov_arcsec: 15.0
  scale_label: 3" (40 pixels)
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 264.218758 +72.974491
  cutouts:
  - src: findings/assets/roman-at2026anno-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anno
coords:
  ra_deg: 264.218758
  dec_deg: 72.974491
  epoch_mjd: 61375.1351
identifiers:
- AT 2026anno
- TNS Report 337223
- Roman J173652.50+725828.2
- ICRS 264.218758 +72.974491
summary_rows:
- label: WIS-TNS
  value: AT 2026anno (Report No. 337223)
  dim: 'Category: PSN · Filed 2026-12-16 UTC · First F106=25.694 AB'
- label: Roman WFI
  value: 5 dets · F087,F106,F129,F158 · 5.90 d
  dim: Peak F158=25.55 AB (218 nJy) · ratio 2.32x
- label: First epoch
  value: 2026-12-01 03:14:35 UTC
  dim: MJD 61375.1351 · internal Roman J173652.50+725828.2
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anno (PSN) · 5 F087,F106,F129,F158 dets · 5.90 d · peak 25.55 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.14
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 5.7159
        - 94.06
        - 16.28
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 191.6
        - 15.34
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0444
        - 195.63
        - 13.03
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.1885
        - 136.48
        - 20.69
      - - 5.9013
        - 217.9
        - 15.33
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anno-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (5 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anno;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anno (Report No. 337223).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026anno (Report No. 337223) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anno; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anno` (Report No. `337223`), https://www.wis-tns.org/object/2026anno, filed `2026-12-16` UTC as `PSN` at J2000 `RA = 264.218758`, `Dec = +72.974491` (`Roman J173652.50+725828.2`).
- **Photometry (WIS-TNS public photometry):** `5` detections across `F087,F106,F129,F158` spanning `5.90 d` from `2026-12-01 03:14:35` UTC (`F106 = 25.694 AB`) with peak `F158 = 25.55 AB` (`217.9 nJy`, flux ratio `2.32x`). Full table in `findings/code/roman-at2026anno-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anno-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
