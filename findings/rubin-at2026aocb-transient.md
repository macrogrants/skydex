---
id: rubin-at2026aocb-transient
name: Rubin LSSTCam AT 2026aocb
short_description: WIS-TNS AT 2026aocb (Other, i,r,z, 21 dets, 18.99 d, peak 22.862 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aocb (Report No. 337810), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 21 detections across i,r,z over 18.99 d (discovery 2026-11-29 05:23:17 UTC at i=23.683
  AB; peak z=22.86 AB, flux ratio 2.20x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ECDFS
  (`LSST-AP-DO-171273167518040224`); 21 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 52.541443 -26.730089
  cutouts:
  - src: findings/assets/rubin-at2026aocb-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aocb
coords:
  ra_deg: 52.541443
  dec_deg: -26.730089
  epoch_mjd: 61373.2245
identifiers:
- AT 2026aocb
- TNS Report 337810
- LSST-AP-DO-171273167518040224
- ICRS 52.541443 -26.730089
summary_rows:
- label: WIS-TNS
  value: AT 2026aocb (Report No. 337810)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First i=23.683 AB'
- label: Rubin LSSTCam
  value: 21 dets · i,r,z · 18.99 d
  dim: Peak z=22.86 AB (2600 nJy) · ratio 2.20x
- label: First epoch
  value: 2026-11-29 05:23:17 UTC
  dim: MJD 61373.2245 · internal LSST-AP-DO-171273167518040224
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aocb (Other) · 21 i,r,z dets · 18.99 d · peak 22.86 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61373.22
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=10)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 1220.77
        - 173.61
      - - 0.0005
        - 1184.34
        - 177.63
      - - 7.9765
        - 1702.56
        - 180.78
      - - 7.9769
        - 2002.23
        - 196.87
      - - 10.0812
        - 1519.24
        - 255.13
      - - 10.0816
        - 1277.32
        - 231.75
      - - 15.921
        - 1985.09
        - 242.89
      - - 15.9314
        - 2238.48
        - 240.75
      - - 17.9805
        - 1563.66
        - 197.74
      - - 17.9809
        - 1527.63
        - 228.57
    - label: r-band (n=7)
      color: '#ea580c'
      style: points
      points:
      - - 6.9994
        - 1597.75
        - 116.22
      - - 6.9998
        - 1584.25
        - 105.79
      - - 8.984
        - 1814.06
        - 186.67
      - - 8.9844
        - 1929.74
        - 166.53
      - - 16.9603
        - 2092.17
        - 295.39
      - - 16.9607
        - 2171.58
        - 228.2
      - - 18.9925
        - 1815.59
        - 158.08
    - label: z-band (n=4)
      color: '#2563eb'
      style: points
      points:
      - - 7.0017
        - 1301.05
        - 235.82
      - - 8.9892
        - 2214.76
        - 374.31
      - - 8.9896
        - 2260.69
        - 399.67
      - - 16.9627
        - 2600.39
        - 395.53
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aocb-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (21 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aocb;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aocb (Report No. 337810).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aocb (Report No. 337810) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aocb; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aocb` (Report No. `337810`), https://www.wis-tns.org/object/2026aocb, filed `2026-12-18` UTC as `Other` at J2000 `RA = 52.541443`, `Dec = -26.730089` (`LSST-AP-DO-171273167518040224`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `21` detections across `i,r,z` spanning `18.99 d` from `2026-11-29 05:23:17` UTC (`i = 23.683 AB`) with peak `z = 22.86 AB` (`2600.4 nJy`, flux ratio `2.20x`). Full table in `findings/code/rubin-at2026aocb-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aocb-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
