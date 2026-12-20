---
id: roman-at2026annm-transient
name: Roman WFI AT 2026annm
short_description: WIS-TNS AT 2026annm (PSN, F087,F106,F129,F158, 5 dets, 5.92 d, peak 24.59 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annm (Report No. 337221), submitted
  as possible supernova (PSN) from Roman WFI public data. Photometry (WIS-TNS public photometry): 5 detections
  across F087,F106,F129,F158 over 5.92 d (discovery 2026-12-01 03:05:43 UTC at F106=24.590 AB; peak F106=24.59
  AB, flux ratio 1.42x). Unclassified pending spectroscopy. Note: The excess lies 0.22″ north of the peak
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 265.292987 +73.238120
  cutouts:
  - src: findings/assets/roman-at2026annm-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annm
coords:
  ra_deg: 265.292987
  dec_deg: 73.23812
  epoch_mjd: 61375.129
identifiers:
- AT 2026annm
- TNS Report 337221
- Roman J174110.32+731417.2
- ICRS 265.292987 +73.238120
summary_rows:
- label: WIS-TNS
  value: AT 2026annm (Report No. 337221)
  dim: 'Category: PSN · Filed 2026-12-16 UTC · First F106=24.590 AB'
- label: Roman WFI
  value: 5 dets · F087,F106,F129,F158 · 5.92 d
  dim: Peak F106=24.59 AB (529 nJy) · ratio 1.42x
- label: First epoch
  value: 2026-12-01 03:05:43 UTC
  dim: MJD 61375.1290 · internal Roman J174110.32+731417.2
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annm (PSN) · 5 F087,F106,F129,F158 dets · 5.92 d · peak 24.59 AB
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
      - - 5.7267
        - 470.62
        - 17.25
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 529.45
        - 18.53
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0607
        - 439.49
        - 19.07
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.2002
        - 371.69
        - 18.04
      - - 5.9225
        - 416.36
        - 18.52
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annm-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (5 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annm;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annm (Report No. 337221).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annm (Report No. 337221) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annm; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annm` (Report No. `337221`), https://www.wis-tns.org/object/2026annm, filed `2026-12-16` UTC as `PSN` at J2000 `RA = 265.292987`, `Dec = +73.238120` (`Roman J174110.32+731417.2`).
- **Photometry (WIS-TNS public photometry):** `5` detections across `F087,F106,F129,F158` spanning `5.92 d` from `2026-12-01 03:05:43` UTC (`F106 = 24.590 AB`) with peak `F106 = 24.59 AB` (`529.5 nJy`, flux ratio `1.42x`). Full table in `findings/code/roman-at2026annm-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annm-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
