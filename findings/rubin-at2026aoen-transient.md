---
id: rubin-at2026aoen-transient
name: Rubin LSSTCam AT 2026aoen
short_description: WIS-TNS AT 2026aoen (Other, i,r, 6 dets, 13.02 d, peak 22.943 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoen (Report No. 337886), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (WIS-TNS public photometry): 6
  detections across i,r over 13.02 d (discovery 2026-12-06 06:55:07 UTC at r=23.765 AB; peak i=22.94 AB,
  flux ratio 2.13x). Unclassified pending spectroscopy. Note: Rubin LSSTCam (`ALeRCE 171303969222034025`):
  44 positive dets over 13.02 d in `r`/`i`, stationary (`1.0 mas/d`), clean positive FITS diff PSF on
  compact galaxy.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 149.587525 +3.801547
  cutouts:
  - src: findings/assets/rubin-at2026aoen-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoen
coords:
  ra_deg: 149.587525
  dec_deg: 3.801547
  epoch_mjd: 61380.2883
identifiers:
- AT 2026aoen
- TNS Report 337886
- Rubin J095821.01+034805.6
- ICRS 149.587525 +3.801547
summary_rows:
- label: WIS-TNS
  value: AT 2026aoen (Report No. 337886)
  dim: 'Category: Other · Filed 2026-12-19 UTC · First r=23.765 AB'
- label: Rubin LSSTCam
  value: 6 dets · i,r · 13.02 d
  dim: Peak i=22.94 AB (2414 nJy) · ratio 2.13x
- label: First epoch
  value: 2026-12-06 06:55:07 UTC
  dim: MJD 61380.2883 · internal Rubin J095821.01+034805.6
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoen (Other) · 6 i,r dets · 13.02 d · peak 22.94 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61380.29
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=3)
      color: '#db2777'
      style: points
      points:
      - - 0.9684
        - 2414.49
        - 338.03
      - - 3.0376
        - 1923.21
        - 201.94
      - - 13.0187
        - 1930.31
        - 273.8
    - label: r-band (n=3)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 1132.47
        - 166.89
      - - 1.0002
        - 1331.76
        - 236.74
      - - 9.0008
        - 1232.61
        - 194.14
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoen-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (6 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoen;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoen (Report No. 337886).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoen (Report No. 337886) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoen; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoen` (Report No. `337886`), https://www.wis-tns.org/object/2026aoen, filed `2026-12-19` UTC as `Other` at J2000 `RA = 149.587525`, `Dec = +3.801547` (`Rubin J095821.01+034805.6`).
- **Photometry (WIS-TNS public photometry):** `6` detections across `i,r` spanning `13.02 d` from `2026-12-06 06:55:07` UTC (`r = 23.765 AB`) with peak `i = 22.94 AB` (`2414.5 nJy`, flux ratio `2.13x`). Full table in `findings/code/rubin-at2026aoen-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoen-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
