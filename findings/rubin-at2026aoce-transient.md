---
id: rubin-at2026aoce-transient
name: Rubin LSSTCam AT 2026aoce
short_description: WIS-TNS AT 2026aoce (Other, g,i,r, 15 dets, 19.0 d, peak 22.888 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoce (Report No. 337813), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 15 detections across g,i,r over 19.00 d (discovery 2026-11-28 01:24:23 UTC at r=23.158
  AB; peak g=22.89 AB, flux ratio 1.95x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ELAIS-S1
  (`LSST-AP-DO-171268734520918097`); 15 clean DIA detections via ALeRCE (`stamp_sn_offnuclear_rubin_beta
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 9.784458 -42.457148
  cutouts:
  - src: findings/assets/rubin-at2026aoce-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoce
coords:
  ra_deg: 9.784458
  dec_deg: -42.457148
  epoch_mjd: 61372.0586
identifiers:
- AT 2026aoce
- TNS Report 337813
- LSST-AP-DO-171268734520918097
- ICRS 9.784458 -42.457148
summary_rows:
- label: WIS-TNS
  value: AT 2026aoce (Report No. 337813)
  dim: 'Category: Other · Filed 2026-12-18 UTC · First r=23.158 AB'
- label: Rubin LSSTCam
  value: 15 dets · g,i,r · 19.00 d
  dim: Peak g=22.89 AB (2540 nJy) · ratio 1.95x
- label: First epoch
  value: 2026-11-28 01:24:23 UTC
  dim: MJD 61372.0586 · internal LSST-AP-DO-171268734520918097
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoce (Other) · 15 g,i,r dets · 19.00 d · peak 22.89 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61372.06
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: g-band (n=9)
      color: '#16a34a'
      style: points
      points:
      - - 0.9854
        - 2360.26
        - 127.37
      - - 0.9859
        - 1928.1
        - 124.3
      - - 2.9909
        - 2205.8
        - 113.72
      - - 2.9914
        - 2113.18
        - 88.27
      - - 9.0189
        - 2144.38
        - 87.28
      - - 17.0393
        - 2226.27
        - 204.12
      - - 17.0397
        - 2539.5
        - 215.7
      - - 19.0026
        - 2111.61
        - 136.57
      - - 19.003
        - 2261.56
        - 145.99
    - label: i-band (n=5)
      color: '#db2777'
      style: points
      points:
      - - 2.9932
        - 1299.48
        - 170.24
      - - 2.9937
        - 1902.51
        - 175.55
      - - 9.0114
        - 1736.91
        - 159.06
      - - 9.0119
        - 1496.61
        - 168.55
      - - 19.0049
        - 1962.73
        - 193.28
    - label: r-band (n=1)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 1980.29
        - 179.54
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoce-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (15 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoce;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoce (Report No. 337813).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoce (Report No. 337813) on 2026-12-18 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoce; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoce` (Report No. `337813`), https://www.wis-tns.org/object/2026aoce, filed `2026-12-18` UTC as `Other` at J2000 `RA = 9.784458`, `Dec = -42.457148` (`LSST-AP-DO-171268734520918097`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `15` detections across `g,i,r` spanning `19.00 d` from `2026-11-28 01:24:23` UTC (`r = 23.158 AB`) with peak `g = 22.89 AB` (`2539.5 nJy`, flux ratio `1.95x`). Full table in `findings/code/rubin-at2026aoce-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoce-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
