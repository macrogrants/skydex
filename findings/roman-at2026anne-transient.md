---
id: roman-at2026anne-transient
name: Roman WFI AT 2026anne
short_description: WIS-TNS AT 2026anne (Other, F087,F129,F158, 6 dets, 30.91 d, peak 22.612 AB) from Roman
  WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anne (Report No. 337208), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 6 detections
  across F087,F129,F158 over 30.91 d (discovery 2026-11-06 03:13:48 UTC at F129=25.220 AB; peak F087=22.61
  AB, flux ratio 14.98x). Unclassified pending spectroscopy. Note: F158 peaked on December 1 and declined
  by December 7.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 264.490200 +73.152998
  cutouts:
  - src: findings/assets/roman-at2026anne-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anne
coords:
  ra_deg: 264.4902
  dec_deg: 73.152998
  epoch_mjd: 61350.1346
identifiers:
- AT 2026anne
- TNS Report 337208
- Roman J173757.65+730910.8
- ICRS 264.490200 +73.152998
summary_rows:
- label: WIS-TNS
  value: AT 2026anne (Report No. 337208)
  dim: 'Category: Other · Filed 2026-12-16 UTC · First F129=25.220 AB'
- label: Roman WFI
  value: 6 dets · F087,F129,F158 · 30.91 d
  dim: Peak F087=22.61 AB (3276 nJy) · ratio 14.98x
- label: First epoch
  value: 2026-11-06 03:13:48 UTC
  dim: MJD 61350.1346 · internal Roman J173757.65+730910.8
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anne (Other) · 6 F087,F129,F158 dets · 30.91 d · peak 22.61 AB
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
      - - 30.7224
        - 3275.72
        - 70.0
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0
        - 296.47
        - 16.25
    - label: F158-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.136
        - 218.69
        - 16.38
      - - 1.4967
        - 255.92
        - 17.37
      - - 25.1686
        - 864.54
        - 25.88
      - - 30.9093
        - 613.69
        - 20.97
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anne-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (6 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anne;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anne (Report No. 337208).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026anne (Report No. 337208) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anne; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anne` (Report No. `337208`), https://www.wis-tns.org/object/2026anne, filed `2026-12-16` UTC as `Other` at J2000 `RA = 264.490200`, `Dec = +73.152998` (`Roman J173757.65+730910.8`).
- **Photometry (WIS-TNS public photometry):** `6` detections across `F087,F129,F158` spanning `30.91 d` from `2026-11-06 03:13:48` UTC (`F129 = 25.220 AB`) with peak `F087 = 22.61 AB` (`3275.7 nJy`, flux ratio `14.98x`). Full table in `findings/code/roman-at2026anne-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anne-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
