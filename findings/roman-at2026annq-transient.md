---
id: roman-at2026annq-transient
name: Roman WFI AT 2026annq
short_description: WIS-TNS AT 2026annq (PSN, F087,F106,F129,F158, 5 dets, 5.91 d, peak 23.372 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annq (Report No. 337225), submitted
  as possible supernova (PSN) from Roman WFI public data. Photometry (WIS-TNS public photometry): 5 detections
  across F087,F106,F129,F158 over 5.91 d (discovery 2026-12-01 02:59:57 UTC at F106=23.905 AB; peak F087=23.37
  AB, flux ratio 2.33x). Unclassified pending spectroscopy. Note: F158 persisted at a second telescope
  orientation. A nearby bright source may affect subtraction.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 265.264097 +73.107026
  cutouts:
  - src: findings/assets/roman-at2026annq-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annq
coords:
  ra_deg: 265.264097
  dec_deg: 73.107026
  epoch_mjd: 61375.125
identifiers:
- AT 2026annq
- TNS Report 337225
- Roman J174103.38+730625.3
- ICRS 265.264097 +73.107026
summary_rows:
- label: WIS-TNS
  value: AT 2026annq (Report No. 337225)
  dim: 'Category: PSN · Filed 2026-12-16 UTC · First F106=23.905 AB'
- label: Roman WFI
  value: 5 dets · F087,F106,F129,F158 · 5.91 d
  dim: Peak F087=23.37 AB (1627 nJy) · ratio 2.33x
- label: First epoch
  value: 2026-12-01 02:59:57 UTC
  dim: MJD 61375.1250 · internal Roman J174103.38+730625.3
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annq (PSN) · 5 F087,F106,F129,F158 dets · 5.91 d · peak 23.37 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.12
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 5.7261
        - 1627.0
        - 50.65
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 995.56
        - 45.67
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0627
        - 806.54
        - 51.93
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.1987
        - 699.24
        - 54.49
      - - 5.9077
        - 931.25
        - 60.47
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annq-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (5 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annq;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annq (Report No. 337225).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annq (Report No. 337225) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annq; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annq` (Report No. `337225`), https://www.wis-tns.org/object/2026annq, filed `2026-12-16` UTC as `PSN` at J2000 `RA = 265.264097`, `Dec = +73.107026` (`Roman J174103.38+730625.3`).
- **Photometry (WIS-TNS public photometry):** `5` detections across `F087,F106,F129,F158` spanning `5.91 d` from `2026-12-01 02:59:57` UTC (`F106 = 23.905 AB`) with peak `F087 = 23.37 AB` (`1627.0 nJy`, flux ratio `2.33x`). Full table in `findings/code/roman-at2026annq-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annq-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
