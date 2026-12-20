---
id: rubin-at2026aoca-transient
name: Rubin LSSTCam AT 2026aoca
short_description: WIS-TNS AT 2026aoca (Other, i,r,z, 14 dets, 18.99 d, peak 23.026 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoca (Report No. 337809), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 14 detections across i,r,z over 18.99 d (discovery 2026-11-29 05:24:04 UTC at i=23.815
  AB; peak z=23.03 AB, flux ratio 2.62x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ECDFS
  (`LSST-AP-DO-171273167630237794`); 14 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 53.573838 -26.926338
  cutouts:
  - src: findings/assets/rubin-at2026aoca-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoca
coords:
  ra_deg: 53.573838
  dec_deg: -26.926338
  epoch_mjd: 61373.2251
identifiers:
- AT 2026aoca
- TNS Report 337809
- LSST-AP-DO-171273167630237794
- ICRS 53.573838 -26.926338
summary_rows:
- label: WIS-TNS
  value: AT 2026aoca (Report No. 337809)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First i=23.815 AB'
- label: Rubin LSSTCam
  value: 14 dets · i,r,z · 18.99 d
  dim: Peak z=23.03 AB (2237 nJy) · ratio 2.62x
- label: First epoch
  value: 2026-11-29 05:24:04 UTC
  dim: MJD 61373.2251 · internal LSST-AP-DO-171273167630237794
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoca (Other) · 14 i,r,z dets · 18.99 d · peak 23.03 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61373.23
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=6)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 1081.71
        - 173.74
      - - 7.976
        - 1241.78
        - 177.3
      - - 7.9764
        - 1393.73
        - 186.91
      - - 10.0806
        - 1440.81
        - 243.82
      - - 15.9204
        - 1205.56
        - 221.82
      - - 15.9309
        - 1496.87
        - 227.26
    - label: r-band (n=6)
      color: '#ea580c'
      style: points
      points:
      - - 0.9985
        - 1731.8
        - 284.31
      - - 6.9988
        - 1273.06
        - 97.46
      - - 6.9992
        - 1494.67
        - 96.17
      - - 8.9834
        - 1373.75
        - 167.41
      - - 8.9838
        - 1249.93
        - 143.01
      - - 18.992
        - 853.15
        - 160.2
    - label: z-band (n=2)
      color: '#2563eb'
      style: points
      points:
      - - 7.0012
        - 1220.88
        - 230.42
      - - 8.9886
        - 2237.28
        - 360.84
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoca-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (14 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoca;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoca (Report No. 337809).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoca (Report No. 337809) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoca; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoca` (Report No. `337809`), https://www.wis-tns.org/object/2026aoca, filed `2026-12-18` UTC as `Other` at J2000 `RA = 53.573838`, `Dec = -26.926338` (`LSST-AP-DO-171273167630237794`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `14` detections across `i,r,z` spanning `18.99 d` from `2026-11-29 05:24:04` UTC (`i = 23.815 AB`) with peak `z = 23.03 AB` (`2237.3 nJy`, flux ratio `2.62x`). Full table in `findings/code/rubin-at2026aoca-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoca-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
