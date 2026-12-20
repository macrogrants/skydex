---
id: roman-at2026annh-transient
name: Roman WFI AT 2026annh
short_description: WIS-TNS AT 2026annh (Other, F087,F106,F129,F158, 5 dets, 30.9 d, peak 25.698 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annh (Report No. 337211), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 5 detections
  across F087,F106,F129,F158 over 30.90 d (discovery 2026-11-06 03:13:48 UTC at F129=25.993 AB; peak F087=25.70
  AB, flux ratio 1.77x). Unclassified pending spectroscopy. Note: The excess lies 0.23″ from the center
  of an extended source.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 265.253902 +73.007200
  cutouts:
  - src: findings/assets/roman-at2026annh-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annh
coords:
  ra_deg: 265.253902
  dec_deg: 73.0072
  epoch_mjd: 61350.1346
identifiers:
- AT 2026annh
- TNS Report 337211
- Roman J174100.94+730025.9
- ICRS 265.253902 +73.007200
summary_rows:
- label: WIS-TNS
  value: AT 2026annh (Report No. 337211)
  dim: 'Category: Other · Filed 2026-12-16 UTC · First F129=25.993 AB'
- label: Roman WFI
  value: 5 dets · F087,F106,F129,F158 · 30.90 d
  dim: Peak F087=25.70 AB (191 nJy) · ratio 1.77x
- label: First epoch
  value: 2026-11-06 03:13:48 UTC
  dim: MJD 61350.1346 · internal Roman J174100.94+730025.9
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annh (Other) · 5 F087,F106,F129,F158 dets · 30.90 d · peak 25.70 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61350.13
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 30.7185
        - 190.86
        - 15.12
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 24.9904
        - 183.9
        - 15.82
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0
        - 145.5
        - 14.35
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.105
        - 107.9
        - 15.21
      - - 30.8981
        - 143.54
        - 18.39
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annh-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (5 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annh;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annh (Report No. 337211).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annh (Report No. 337211) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annh; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annh` (Report No. `337211`), https://www.wis-tns.org/object/2026annh, filed `2026-12-16` UTC as `Other` at J2000 `RA = 265.253902`, `Dec = +73.007200` (`Roman J174100.94+730025.9`).
- **Photometry (WIS-TNS public photometry):** `5` detections across `F087,F106,F129,F158` spanning `30.90 d` from `2026-11-06 03:13:48` UTC (`F129 = 25.993 AB`) with peak `F087 = 25.70 AB` (`190.9 nJy`, flux ratio `1.77x`). Full table in `findings/code/roman-at2026annh-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annh-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
