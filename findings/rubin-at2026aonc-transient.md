---
id: rubin-at2026aonc-transient
name: Rubin LSSTCam AT 2026aonc
short_description: WIS-TNS AT 2026aonc (Other, i,z, 3 dets, 0.08 d, peak 21.487 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aonc (Report No. 338122), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (WIS-TNS public photometry): 3
  detections across i,z over 0.08 d (discovery 2026-12-19 03:15:44 UTC at z=21.606 AB; peak z=21.49 AB,
  flux ratio 2.51x). Unclassified pending spectroscopy. Note: Rubin LSSTCam (`ALeRCE 171361109836562499`):
  3 `i/z-LSST` dets (`1.90 h`, peak `z=21.49 AB`, `SNR=17.1`, `SatChecker` glint-free) on blue galaxy
  core `5.94″` from `1eRASS J041435.9-573610`.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-19'
viewer: data-plot
images:
  crosshair: true
  fov_arcsec: 15.0
  scale_label: 3" (40 pixels)
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 63.647200 -57.601981
  cutouts:
  - src: findings/assets/rubin-at2026aonc-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aonc
coords:
  ra_deg: 63.6472
  dec_deg: -57.601981
  epoch_mjd: 61393.1359
identifiers:
- AT 2026aonc
- TNS Report 338122
- Rubin J041435.33-573607.1
- ICRS 63.647200 -57.601981
summary_rows:
- label: WIS-TNS
  value: AT 2026aonc (Report No. 338122)
  dim: 'Category: Other · Filed 2026-12-19 UTC · First z=21.606 AB'
- label: Rubin LSSTCam
  value: 3 dets · i,z · 0.08 d
  dim: Peak z=21.49 AB (9231 nJy) · ratio 2.51x
- label: First epoch
  value: 2026-12-19 03:15:44 UTC
  dim: MJD 61393.1359 · internal Rubin J041435.33-573607.1
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aonc (Other) · 3 i,z dets · 0.08 d · peak 21.49 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61393.14
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=1)
      color: '#db2777'
      style: points
      points:
      - - 0.0736
        - 3674.74
        - 365.54
    - label: z-band (n=2)
      color: '#2563eb'
      style: points
      points:
      - - 0.0
        - 8272.3
        - 525.73
      - - 0.0793
        - 9230.52
        - 527.12
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aonc-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aonc;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aonc (Report No. 338122).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aonc (Report No. 338122) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aonc; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aonc` (Report No. `338122`), https://www.wis-tns.org/object/2026aonc, filed `2026-12-19` UTC as `Other` at J2000 `RA = 63.647200`, `Dec = -57.601981` (`Rubin J041435.33-573607.1`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `i,z` spanning `0.08 d` from `2026-12-19 03:15:44` UTC (`z = 21.606 AB`) with peak `z = 21.49 AB` (`9230.5 nJy`, flux ratio `2.51x`). Full table in `findings/code/rubin-at2026aonc-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aonc-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
