---
id: roman-at2026annn-transient
name: Roman WFI AT 2026annn
short_description: WIS-TNS AT 2026annn (PSN, F087,F106,F158, 4 dets, 5.93 d, peak 24.509 AB) from Roman
  WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annn (Report No. 337222), submitted
  as possible supernova (PSN) from Roman WFI public data. Photometry (WIS-TNS public photometry): 4 detections
  across F087,F106,F158 over 5.93 d (discovery 2026-12-01 02:59:57 UTC at F106=24.509 AB; peak F106=24.51
  AB, flux ratio 1.64x). Unclassified pending spectroscopy. Note: The 0.16″ offset leaves a nuclear origin
  possible.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 265.010146 +73.069525
  cutouts:
  - src: findings/assets/roman-at2026annn-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annn
coords:
  ra_deg: 265.010146
  dec_deg: 73.069525
  epoch_mjd: 61375.125
identifiers:
- AT 2026annn
- TNS Report 337222
- Roman J174002.44+730410.3
- ICRS 265.010146 +73.069525
summary_rows:
- label: WIS-TNS
  value: AT 2026annn (Report No. 337222)
  dim: 'Category: PSN · Filed 2026-12-16 UTC · First F106=24.509 AB'
- label: Roman WFI
  value: 4 dets · F087,F106,F158 · 5.93 d
  dim: Peak F106=24.51 AB (571 nJy) · ratio 1.64x
- label: First epoch
  value: 2026-12-01 02:59:57 UTC
  dim: MJD 61375.1250 · internal Roman J174002.44+730410.3
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annn (PSN) · 4 F087,F106,F158 dets · 5.93 d · peak 24.51 AB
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
      - - 5.734
        - 518.45
        - 32.57
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 570.93
        - 36.02
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.2098
        - 411.4
        - 38.61
      - - 5.9302
        - 348.65
        - 37.31
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annn-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (4 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annn;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annn (Report No. 337222).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annn (Report No. 337222) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annn; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annn` (Report No. `337222`), https://www.wis-tns.org/object/2026annn, filed `2026-12-16` UTC as `PSN` at J2000 `RA = 265.010146`, `Dec = +73.069525` (`Roman J174002.44+730410.3`).
- **Photometry (WIS-TNS public photometry):** `4` detections across `F087,F106,F158` spanning `5.93 d` from `2026-12-01 02:59:57` UTC (`F106 = 24.509 AB`) with peak `F106 = 24.51 AB` (`570.9 nJy`, flux ratio `1.64x`). Full table in `findings/code/roman-at2026annn-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annn-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
