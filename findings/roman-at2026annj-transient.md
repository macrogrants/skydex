---
id: roman-at2026annj-transient
name: Roman WFI AT 2026annj
short_description: WIS-TNS AT 2026annj (Other, F106,F158, 3 dets, 5.89 d, peak 25.814 AB) from Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annj (Report No. 337213), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 3 detections
  across F106,F158 over 5.89 d (discovery 2026-12-01 02:45:24 UTC at F106=25.998 AB; peak F158=25.81 AB,
  flux ratio 1.19x). Unclassified pending spectroscopy. Note: The compact source persisted on December
  7. Local background affected F129.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 263.969403 +73.303720
  cutouts:
  - src: findings/assets/roman-at2026annj-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annj
coords:
  ra_deg: 263.969403
  dec_deg: 73.30372
  epoch_mjd: 61375.1149
identifiers:
- AT 2026annj
- TNS Report 337213
- Roman J173552.66+731813.4
- ICRS 263.969403 +73.303720
summary_rows:
- label: WIS-TNS
  value: AT 2026annj (Report No. 337213)
  dim: 'Category: Other · Filed 2026-12-16 UTC · First F106=25.998 AB'
- label: Roman WFI
  value: 3 dets · F106,F158 · 5.89 d
  dim: Peak F158=25.81 AB (172 nJy) · ratio 1.19x
- label: First epoch
  value: 2026-12-01 02:45:24 UTC
  dim: MJD 61375.1149 · internal Roman J173552.66+731813.4
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annj (Other) · 3 F106,F158 dets · 5.89 d · peak 25.81 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.11
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 144.75
        - 14.01
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.2144
        - 165.21
        - 16.01
      - - 5.8914
        - 171.61
        - 15.66
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annj-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annj;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annj (Report No. 337213).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annj (Report No. 337213) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annj; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annj` (Report No. `337213`), https://www.wis-tns.org/object/2026annj, filed `2026-12-16` UTC as `Other` at J2000 `RA = 263.969403`, `Dec = +73.303720` (`Roman J173552.66+731813.4`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `F106,F158` spanning `5.89 d` from `2026-12-01 02:45:24` UTC (`F106 = 25.998 AB`) with peak `F158 = 25.81 AB` (`171.6 nJy`, flux ratio `1.19x`). Full table in `findings/code/roman-at2026annj-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annj-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
