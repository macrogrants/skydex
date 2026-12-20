---
id: roman-at2026anng-transient
name: Roman WFI AT 2026anng
short_description: WIS-TNS AT 2026anng (Other, F087,F106,F129,F158, 7 dets, 30.89 d, peak 23.553 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anng (Report No. 337210), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 7 detections
  across F087,F106,F129,F158 over 30.89 d (discovery 2026-11-06 03:24:32 UTC at F129=26.035 AB; peak F106=23.55
  AB, flux ratio 9.83x). Unclassified pending spectroscopy. Note: F158 rose between November 6 and December
  1 and persisted on December 7.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 263.947281 +73.043463
  cutouts:
  - src: findings/assets/roman-at2026anng-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anng
coords:
  ra_deg: 263.947281
  dec_deg: 73.043463
  epoch_mjd: 61350.142
identifiers:
- AT 2026anng
- TNS Report 337210
- Roman J173547.35+730236.5
- ICRS 263.947281 +73.043463
summary_rows:
- label: WIS-TNS
  value: AT 2026anng (Report No. 337210)
  dim: 'Category: Other · Filed 2026-12-16 UTC · First F129=26.035 AB'
- label: Roman WFI
  value: 7 dets · F087,F106,F129,F158 · 30.89 d
  dim: Peak F106=23.55 AB (1376 nJy) · ratio 9.83x
- label: First epoch
  value: 2026-11-06 03:24:32 UTC
  dim: MJD 61350.1420 · internal Roman J173547.35+730236.5
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anng (Other) · 7 F087,F106,F129,F158 dets · 30.89 d · peak 23.55 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61350.14
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 30.703
        - 1368.95
        - 32.15
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 25.0113
        - 1376.15
        - 33.08
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0
        - 140.03
        - 13.67
    - label: F158-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.141
        - 190.49
        - 15.12
      - - 1.4893
        - 275.49
        - 16.54
      - - 25.1649
        - 527.26
        - 20.11
      - - 30.8868
        - 495.75
        - 19.59
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anng-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (7 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anng;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anng (Report No. 337210).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026anng (Report No. 337210) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anng; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anng` (Report No. `337210`), https://www.wis-tns.org/object/2026anng, filed `2026-12-16` UTC as `Other` at J2000 `RA = 263.947281`, `Dec = +73.043463` (`Roman J173547.35+730236.5`).
- **Photometry (WIS-TNS public photometry):** `7` detections across `F087,F106,F129,F158` spanning `30.89 d` from `2026-11-06 03:24:32` UTC (`F129 = 26.035 AB`) with peak `F106 = 23.55 AB` (`1376.2 nJy`, flux ratio `9.83x`). Full table in `findings/code/roman-at2026anng-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anng-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
