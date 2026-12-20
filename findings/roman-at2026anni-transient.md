---
id: roman-at2026anni-transient
name: Roman WFI AT 2026anni
short_description: WIS-TNS AT 2026anni (Other, F106,F129,F158, 4 dets, 5.86 d, peak 24.397 AB) from Roman
  WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anni (Report No. 337212), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 4 detections
  across F106,F129,F158 over 5.86 d (discovery 2026-12-01 03:32:05 UTC at F106=24.427 AB; peak F158=24.40
  AB, flux ratio 1.06x). Unclassified pending spectroscopy. Note: F158 rose at similar telescope orientations
  between November 7 and December 1.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 263.494723 +73.049992
  cutouts:
  - src: findings/assets/roman-at2026anni-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anni
coords:
  ra_deg: 263.494723
  dec_deg: 73.049992
  epoch_mjd: 61375.1473
identifiers:
- AT 2026anni
- TNS Report 337212
- Roman J173358.73+730300.0
- ICRS 263.494723 +73.049992
summary_rows:
- label: WIS-TNS
  value: AT 2026anni (Report No. 337212)
  dim: 'Category: Other · Filed 2026-12-16 UTC · First F106=24.427 AB'
- label: Roman WFI
  value: 4 dets · F106,F129,F158 · 5.86 d
  dim: Peak F158=24.40 AB (633 nJy) · ratio 1.06x
- label: First epoch
  value: 2026-12-01 03:32:05 UTC
  dim: MJD 61375.1473 · internal Roman J173358.73+730300.0
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anni (Other) · 4 F106,F129,F158 dets · 5.86 d · peak 24.40 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.15
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 615.27
        - 28.51
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.02
        - 598.06
        - 27.98
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.1652
        - 628.79
        - 33.65
      - - 5.8589
        - 632.8
        - 32.7
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anni-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (4 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anni;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anni (Report No. 337212).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026anni (Report No. 337212) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anni; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anni` (Report No. `337212`), https://www.wis-tns.org/object/2026anni, filed `2026-12-16` UTC as `Other` at J2000 `RA = 263.494723`, `Dec = +73.049992` (`Roman J173358.73+730300.0`).
- **Photometry (WIS-TNS public photometry):** `4` detections across `F106,F129,F158` spanning `5.86 d` from `2026-12-01 03:32:05` UTC (`F106 = 24.427 AB`) with peak `F158 = 24.40 AB` (`632.8 nJy`, flux ratio `1.06x`). Full table in `findings/code/roman-at2026anni-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anni-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
