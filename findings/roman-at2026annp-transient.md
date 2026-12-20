---
id: roman-at2026annp-transient
name: Roman WFI AT 2026annp
short_description: WIS-TNS AT 2026annp (PSN, F106,F129, 4 dets, 44.59 d, peak 24.167 AB) from Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026annp (Report No. 337224), submitted
  as possible supernova (PSN) from Roman WFI public data. Photometry (WIS-TNS public photometry): 4 detections
  across F106,F129 over 44.59 d (discovery 2026-10-17 14:26:39 UTC at F106=25.241 AB; peak F129=24.17
  AB, flux ratio 2.69x). Unclassified pending spectroscopy. Note: F129 faded from November 6 to December
  1. Nearby galaxy light may bias the measurement.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 264.495269 +73.287588
  cutouts:
  - src: findings/assets/roman-at2026annp-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026annp
coords:
  ra_deg: 264.495269
  dec_deg: 73.287588
  epoch_mjd: 61330.6018
identifiers:
- AT 2026annp
- TNS Report 337224
- Roman J173758.86+731715.3
- ICRS 264.495269 +73.287588
summary_rows:
- label: WIS-TNS
  value: AT 2026annp (Report No. 337224)
  dim: 'Category: PSN · Filed 2026-12-16 UTC · First F106=25.241 AB'
- label: Roman WFI
  value: 4 dets · F106,F129 · 44.59 d
  dim: Peak F129=24.17 AB (782 nJy) · ratio 2.69x
- label: First epoch
  value: 2026-10-17 14:26:39 UTC
  dim: MJD 61330.6018 · internal Roman J173758.86+731715.3
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026annp (PSN) · 4 F106,F129 dets · 44.59 d · peak 24.17 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61330.60
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F106-band (n=2)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 290.79
        - 35.65
      - - 44.511
        - 336.56
        - 34.97
    - label: F129-band (n=2)
      color: '#ca8a04'
      style: points
      points:
      - - 19.5339
        - 781.96
        - 39.25
      - - 44.5941
        - 381.86
        - 35.03
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026annp-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (4 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026annp;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026annp (Report No. 337224).
known_check:
  date: '2026-12-16'
  sources:
  - 'WIS-TNS: Registered as AT 2026annp (Report No. 337224) on 2026-12-16 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026annp; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026annp` (Report No. `337224`), https://www.wis-tns.org/object/2026annp, filed `2026-12-16` UTC as `PSN` at J2000 `RA = 264.495269`, `Dec = +73.287588` (`Roman J173758.86+731715.3`).
- **Photometry (WIS-TNS public photometry):** `4` detections across `F106,F129` spanning `44.59 d` from `2026-10-17 14:26:39` UTC (`F106 = 25.241 AB`) with peak `F129 = 24.17 AB` (`782.0 nJy`, flux ratio `2.69x`). Full table in `findings/code/roman-at2026annp-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026annp-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
