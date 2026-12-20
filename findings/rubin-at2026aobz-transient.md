---
id: rubin-at2026aobz-transient
name: Rubin LSSTCam AT 2026aobz
short_description: WIS-TNS AT 2026aobz (Other, i,r,z, 15 dets, 17.98 d, peak 23.013 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aobz (Report No. 337808), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 15 detections across i,r,z over 17.98 d (discovery 2026-11-29 05:24:04 UTC at i=23.456
  AB; peak z=23.01 AB, flux ratio 1.96x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ECDFS
  (`LSST-AP-DO-171273167622373473`); 15 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
  p=1.0`).'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 54.416122 -27.193961
  cutouts:
  - src: findings/assets/rubin-at2026aobz-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aobz
coords:
  ra_deg: 54.416122
  dec_deg: -27.193961
  epoch_mjd: 61373.2251
identifiers:
- AT 2026aobz
- TNS Report 337808
- LSST-AP-DO-171273167622373473
- ICRS 54.416122 -27.193961
summary_rows:
- label: WIS-TNS
  value: AT 2026aobz (Report No. 337808)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First i=23.456 AB'
- label: Rubin LSSTCam
  value: 15 dets · i,r,z · 17.98 d
  dim: Peak z=23.01 AB (2263 nJy) · ratio 1.96x
- label: First epoch
  value: 2026-11-29 05:24:04 UTC
  dim: MJD 61373.2251 · internal LSST-AP-DO-171273167622373473
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aobz (Other) · 15 i,r,z dets · 17.98 d · peak 23.01 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61373.23
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=7)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 1505.17
        - 182.21
      - - 7.976
        - 1364.76
        - 181.68
      - - 7.9764
        - 2107.21
        - 202.67
      - - 10.0811
        - 1769.36
        - 238.07
      - - 15.9204
        - 1278.73
        - 226.07
      - - 17.98
        - 1387.51
        - 202.5
      - - 17.9804
        - 1459.88
        - 226.15
    - label: r-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.9985
        - 1944.66
        - 310.71
      - - 8.9834
        - 1233.72
        - 170.98
      - - 8.9838
        - 1662.75
        - 145.26
      - - 16.9602
        - 1156.76
        - 215.51
    - label: z-band (n=4)
      color: '#2563eb'
      style: points
      points:
      - - 7.0012
        - 1491.21
        - 257.35
      - - 7.0016
        - 1966.08
        - 270.42
      - - 8.989
        - 2262.93
        - 395.91
      - - 16.9621
        - 2009.7
        - 360.95
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aobz-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (15 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aobz;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aobz (Report No. 337808).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aobz (Report No. 337808) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aobz; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aobz` (Report No. `337808`), https://www.wis-tns.org/object/2026aobz, filed `2026-12-18` UTC as `Other` at J2000 `RA = 54.416122`, `Dec = -27.193961` (`LSST-AP-DO-171273167622373473`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `15` detections across `i,r,z` spanning `17.98 d` from `2026-11-29 05:24:04` UTC (`i = 23.456 AB`) with peak `z = 23.01 AB` (`2262.9 nJy`, flux ratio `1.96x`). Full table in `findings/code/rubin-at2026aobz-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aobz-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
