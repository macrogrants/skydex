---
id: rubin-at2026aoep-transient
name: Rubin LSSTCam AT 2026aoep
short_description: WIS-TNS AT 2026aoep (Other, i,r,z, 3 dets, 2.73 d, peak 22.34 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoep (Report No. 337888), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (WIS-TNS public photometry): 3
  detections across i,r,z over 2.73 d (discovery 2026-12-14 07:45:49 UTC at r=22.498 AB; peak z=22.34
  AB, flux ratio 1.16x). Unclassified pending spectroscopy. Note: Rubin LSSTCam (`ALeRCE 171339190904553543`):
  3 `r/i/z-LSST` dets (`22.50→22.34 AB`, `12.3–13.7σ`), crisp positive PSF centered on spiral/edge-on
  galaxy nucleus.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 56.727642 -49.719819
  cutouts:
  - src: findings/assets/rubin-at2026aoep-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoep
coords:
  ra_deg: 56.727642
  dec_deg: -49.719819
  epoch_mjd: 61388.3235
identifiers:
- AT 2026aoep
- TNS Report 337888
- Rubin J034654.63-494311.4
- ICRS 56.727642 -49.719819
summary_rows:
- label: WIS-TNS
  value: AT 2026aoep (Report No. 337888)
  dim: 'Category: Other · Filed 2026-12-19 UTC · First r=22.498 AB'
- label: Rubin LSSTCam
  value: 3 dets · i,r,z · 2.73 d
  dim: Peak z=22.34 AB (4208 nJy) · ratio 1.16x
- label: First epoch
  value: 2026-12-14 07:45:49 UTC
  dim: MJD 61388.3235 · internal Rubin J034654.63-494311.4
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoep (Other) · 3 i,r,z dets · 2.73 d · peak 22.34 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61388.32
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: i-band (n=1)
      color: '#db2777'
      style: points
      points:
      - - 0.8334
        - 3840.84
        - 290.09
    - label: r-band (n=1)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 3637.69
        - 268.04
    - label: z-band (n=1)
      color: '#2563eb'
      style: points
      points:
      - - 2.7281
        - 4207.52
        - 329.41
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoep-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoep;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoep (Report No. 337888).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoep (Report No. 337888) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoep; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoep` (Report No. `337888`), https://www.wis-tns.org/object/2026aoep, filed `2026-12-19` UTC as `Other` at J2000 `RA = 56.727642`, `Dec = -49.719819` (`Rubin J034654.63-494311.4`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `i,r,z` spanning `2.73 d` from `2026-12-14 07:45:49` UTC (`r = 22.498 AB`) with peak `z = 22.34 AB` (`4207.5 nJy`, flux ratio `1.16x`). Full table in `findings/code/rubin-at2026aoep-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoep-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
