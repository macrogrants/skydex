---
id: roman-at2026anyo-transient
name: Roman WFI AT 2026anyo
short_description: WIS-TNS AT 2026anyo (Other, F087,F106,F129,F158,F184, 6 dets, 5.89 d, peak 24.955 AB)
  from Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anyo (Report No. 337602), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 6 detections
  across F087,F106,F129,F158,F184 over 5.89 d (discovery 2026-12-01 03:11:31 UTC at F106=25.616 AB; peak
  F087=24.95 AB, flux ratio 3.21x). Unclassified pending spectroscopy. Note: Five-band December brightening
  across four detectors after a flat Oct–Nov baseline. Sits 0.06″ from a persistent source.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-18'
viewer: data-plot
images:
  crosshair: true
  fov_arcsec: 15.0
  scale_label: 3" (40 pixels)
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 263.635654 +73.294786
  cutouts:
  - src: findings/assets/roman-at2026anyo-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anyo
coords:
  ra_deg: 263.635654
  dec_deg: 73.294786
  epoch_mjd: 61375.133
identifiers:
- AT 2026anyo
- TNS Report 337602
- Roman J173432.56+731741.2
- ICRS 263.635654 +73.294786
summary_rows:
- label: WIS-TNS
  value: AT 2026anyo (Report No. 337602)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First F106=25.616 AB'
- label: Roman WFI
  value: 6 dets · F087,F106,F129,F158,F184 · 5.89 d
  dim: Peak F087=24.95 AB (379 nJy) · ratio 3.21x
- label: First epoch
  value: 2026-12-01 03:11:31 UTC
  dim: MJD 61375.1330 · internal Roman J173432.56+731741.2
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anyo (Other) · 6 F087,F106,F129,F158,F184 dets · 5.89 d · peak 24.95 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.13
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 5.708
        - 378.6
        - 14.58
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 205.98
        - 16.7
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.049
        - 143.78
        - 12.77
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.185
        - 117.98
        - 13.65
      - - 5.888
        - 264.52
        - 15.89
    - label: F184-band (n=1)
      color: '#db2777'
      style: points
      points:
      - - 0.118
        - 124.77
        - 21.54
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anyo-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (6 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anyo;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anyo (Report No. 337602).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026anyo (Report No. 337602) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anyo; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anyo` (Report No. `337602`), https://www.wis-tns.org/object/2026anyo, filed `2026-12-18` UTC as `Other` at J2000 `RA = 263.635654`, `Dec = +73.294786` (`Roman J173432.56+731741.2`).
- **Photometry (WIS-TNS public photometry):** `6` detections across `F087,F106,F129,F158,F184` spanning `5.89 d` from `2026-12-01 03:11:31` UTC (`F106 = 25.616 AB`) with peak `F087 = 24.95 AB` (`378.6 nJy`, flux ratio `3.21x`). Full table in `findings/code/roman-at2026anyo-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anyo-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
