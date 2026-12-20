---
id: roman-at2026anyl-transient
name: Roman WFI AT 2026anyl
short_description: WIS-TNS AT 2026anyl (Other, F158, 4 dets, 30.75 d, peak 26.179 AB) from Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anyl (Report No. 337599), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 4 detections
  across F158 over 30.75 d (discovery 2026-11-06 06:17:16 UTC at F158=26.330 AB; peak F158=26.18 AB, flux
  ratio 1.27x). Unclassified pending spectroscopy. Note: Faint rising F158 source across four dates and
  four detectors, 0.26″ SW of a faint host. Marginal Oct 29 F158 excess.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 264.272397 +73.420074
  cutouts:
  - src: findings/assets/roman-at2026anyl-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anyl
coords:
  ra_deg: 264.272397
  dec_deg: 73.420074
  epoch_mjd: 61350.262
identifiers:
- AT 2026anyl
- TNS Report 337599
- Roman J173705.38+732512.3
- ICRS 264.272397 +73.420074
summary_rows:
- label: WIS-TNS
  value: AT 2026anyl (Report No. 337599)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First F158=26.330 AB'
- label: Roman WFI
  value: 4 dets · F158 · 30.75 d
  dim: Peak F158=26.18 AB (123 nJy) · ratio 1.27x
- label: First epoch
  value: 2026-11-06 06:17:16 UTC
  dim: MJD 61350.2620 · internal Roman J173705.38+732512.3
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anyl (Other) · 4 F158 dets · 30.75 d · peak 26.18 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61350.26
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F158-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 106.69
        - 14.34
      - - 1.369
        - 96.5
        - 14.45
      - - 25.045
        - 116.1
        - 16.57
      - - 30.752
        - 122.63
        - 14.08
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anyl-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (4 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anyl;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anyl (Report No. 337599).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026anyl (Report No. 337599) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anyl; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anyl` (Report No. `337599`), https://www.wis-tns.org/object/2026anyl, filed `2026-12-18` UTC as `Other` at J2000 `RA = 264.272397`, `Dec = +73.420074` (`Roman J173705.38+732512.3`).
- **Photometry (WIS-TNS public photometry):** `4` detections across `F158` spanning `30.75 d` from `2026-11-06 06:17:16` UTC (`F158 = 26.330 AB`) with peak `F158 = 26.18 AB` (`122.6 nJy`, flux ratio `1.27x`). Full table in `findings/code/roman-at2026anyl-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anyl-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
