---
id: rubin-at2026aocc-transient
name: Rubin LSSTCam AT 2026aocc
short_description: WIS-TNS AT 2026aocc (Other, g,i,r,z, 16 dets, 19.01 d, peak 23.019 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aocc (Report No. 337811), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 16 detections across g,i,r,z over 19.01 d (discovery 2026-11-28 01:23:45 UTC at r=23.345
  AB; peak r=23.02 AB, flux ratio 4.73x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ELAIS-S1
  (`LSST-AP-DO-171268734400856111`); 16 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 9.870917 -44.399961
  cutouts:
  - src: findings/assets/rubin-at2026aocc-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aocc
coords:
  ra_deg: 9.870917
  dec_deg: -44.399961
  epoch_mjd: 61372.0582
identifiers:
- AT 2026aocc
- TNS Report 337811
- LSST-AP-DO-171268734400856111
- ICRS 9.870917 -44.399961
summary_rows:
- label: WIS-TNS
  value: AT 2026aocc (Report No. 337811)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First r=23.345 AB'
- label: Rubin LSSTCam
  value: 16 dets · g,i,r,z · 19.01 d
  dim: Peak r=23.02 AB (2251 nJy) · ratio 4.73x
- label: First epoch
  value: 2026-11-28 01:23:45 UTC
  dim: MJD 61372.0582 · internal LSST-AP-DO-171268734400856111
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aocc (Other) · 16 g,i,r,z dets · 19.01 d · peak 23.02 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61372.06
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: g-band (n=5)
      color: '#16a34a'
      style: points
      points:
      - - 0.9864
        - 717.52
        - 102.83
      - - 2.9914
        - 736.19
        - 81.94
      - - 2.9918
        - 638.97
        - 67.11
      - - 9.0193
        - 475.83
        - 66.74
      - - 9.0198
        - 576.42
        - 71.39
    - label: i-band (n=7)
      color: '#db2777'
      style: points
      points:
      - - 0.9832
        - 1768.5
        - 202.52
      - - 0.9838
        - 1782.97
        - 220.28
      - - 2.9937
        - 1813.77
        - 136.61
      - - 2.9941
        - 2018.24
        - 130.57
      - - 9.0119
        - 2104.48
        - 130.62
      - - 9.0123
        - 1907.01
        - 131.65
      - - 19.0054
        - 1942.85
        - 159.22
    - label: r-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 1667.19
        - 143.5
      - - 2.0148
        - 2251.0
        - 358.33
    - label: z-band (n=2)
      color: '#2563eb'
      style: points
      points:
      - - 0.0023
        - 1799.42
        - 356.74
      - - 18.9778
        - 1570.75
        - 306.17
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aocc-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (16 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aocc;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aocc (Report No. 337811).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aocc (Report No. 337811) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aocc; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aocc` (Report No. `337811`), https://www.wis-tns.org/object/2026aocc, filed `2026-12-18` UTC as `Other` at J2000 `RA = 9.870917`, `Dec = -44.399961` (`LSST-AP-DO-171268734400856111`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `16` detections across `g,i,r,z` spanning `19.01 d` from `2026-11-28 01:23:45` UTC (`r = 23.345 AB`) with peak `r = 23.02 AB` (`2251.0 nJy`, flux ratio `4.73x`). Full table in `findings/code/rubin-at2026aocc-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aocc-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
