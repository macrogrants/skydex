---
id: roman-at2026aobp-transient
name: Roman WFI AT 2026aobp
short_description: WIS-TNS AT 2026aobp (Other, F087,F129,F158, 3 dets, 0.08 d, peak 26.473 AB) from Roman
  WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aobp (Report No. 337795), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 3 detections
  across F087,F129,F158 over 0.08 d (discovery 2026-10-11 19:54:20 UTC at F129=26.473 AB; peak F129=26.47
  AB, flux ratio 1.78x). Unclassified pending spectroscopy. Note: Faint hostless 3-band source emerging
  on Oct 11 from blank Sep 29 sky across two dithered WFI03 visits (0/96 persistence). Single active date.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 58.808250 -49.319055
  cutouts:
  - src: findings/assets/roman-at2026aobp-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aobp
coords:
  ra_deg: 58.80825
  dec_deg: -49.319055
  epoch_mjd: 61324.8294
identifiers:
- AT 2026aobp
- TNS Report 337795
- Roman J035513.98-491908.6
- ICRS 58.808250 -49.319055
summary_rows:
- label: WIS-TNS
  value: AT 2026aobp (Report No. 337795)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First F129=26.473 AB'
- label: Roman WFI
  value: 3 dets · F087,F129,F158 · 0.08 d
  dim: Peak F129=26.47 AB (94 nJy) · ratio 1.78x
- label: First epoch
  value: 2026-10-11 19:54:20 UTC
  dim: MJD 61324.8294 · internal Roman J035513.98-491908.6
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aobp (Other) · 3 F087,F129,F158 dets · 0.08 d · peak 26.47 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61324.83
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 0.0757
        - 52.39
        - 10.42
    - label: F129-band (n=1)
      color: '#ca8a04'
      style: points
      points:
      - - 0.0
        - 93.5
        - 10.59
    - label: F158-band (n=1)
      color: '#ea580c'
      style: points
      points:
      - - 0.0392
        - 81.89
        - 11.77
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026aobp-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026aobp;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026aobp (Report No. 337795).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aobp (Report No. 337795) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aobp; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aobp` (Report No. `337795`), https://www.wis-tns.org/object/2026aobp, filed `2026-12-18` UTC as `Other` at J2000 `RA = 58.808250`, `Dec = -49.319055` (`Roman J035513.98-491908.6`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `F087,F129,F158` spanning `0.08 d` from `2026-10-11 19:54:20` UTC (`F129 = 26.473 AB`) with peak `F129 = 26.47 AB` (`93.5 nJy`, flux ratio `1.78x`). Full table in `findings/code/roman-at2026aobp-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026aobp-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
