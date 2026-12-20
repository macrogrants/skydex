---
id: rubin-at2026aocd-transient
name: Rubin LSSTCam AT 2026aocd
short_description: WIS-TNS AT 2026aocd (Other, i,r,z, 12 dets, 17.98 d, peak 22.72 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aocd (Report No. 337812), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 12 detections across i,r,z over 17.98 d (discovery 2026-11-29 05:23:17 UTC at i=23.094
  AB; peak i=22.72 AB, flux ratio 1.81x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ECDFS
  (`LSST-AP-DO-171273167493398658`); 12 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 53.087588 -27.591988
  cutouts:
  - src: findings/assets/rubin-at2026aocd-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aocd
coords:
  ra_deg: 53.087588
  dec_deg: -27.591988
  epoch_mjd: 61373.2245
identifiers:
- AT 2026aocd
- TNS Report 337812
- LSST-AP-DO-171273167493398658
- ICRS 53.087588 -27.591988
summary_rows:
- label: WIS-TNS
  value: AT 2026aocd (Report No. 337812)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First i=23.094 AB'
- label: Rubin LSSTCam
  value: 12 dets · i,r,z · 17.98 d
  dim: Peak i=22.72 AB (2964 nJy) · ratio 1.81x
- label: First epoch
  value: 2026-11-29 05:23:17 UTC
  dim: MJD 61373.2245 · internal LSST-AP-DO-171273167493398658
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aocd (Other) · 12 i,r,z dets · 17.98 d · peak 22.72 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61373.22
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=8)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 2100.44
        - 171.5
      - - 0.0005
        - 2011.52
        - 177.75
      - - 7.9765
        - 2283.4
        - 178.85
      - - 7.9769
        - 2562.15
        - 189.33
      - - 10.0812
        - 2449.93
        - 236.9
      - - 15.921
        - 2656.28
        - 226.75
      - - 15.9314
        - 2964.15
        - 229.26
      - - 17.9809
        - 2192.82
        - 213.98
    - label: r-band (n=3)
      color: '#ea580c'
      style: points
      points:
      - - 6.9994
        - 1634.74
        - 92.22
      - - 8.984
        - 2011.72
        - 161.1
      - - 8.9844
        - 1857.88
        - 135.95
    - label: z-band (n=1)
      color: '#2563eb'
      style: points
      points:
      - - 7.0017
        - 2004.8
        - 246.19
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aocd-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (12 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aocd;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aocd (Report No. 337812).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aocd (Report No. 337812) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aocd; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aocd` (Report No. `337812`), https://www.wis-tns.org/object/2026aocd, filed `2026-12-18` UTC as `Other` at J2000 `RA = 53.087588`, `Dec = -27.591988` (`LSST-AP-DO-171273167493398658`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `12` detections across `i,r,z` spanning `17.98 d` from `2026-11-29 05:23:17` UTC (`i = 23.094 AB`) with peak `i = 22.72 AB` (`2964.2 nJy`, flux ratio `1.81x`). Full table in `findings/code/rubin-at2026aocd-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aocd-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
