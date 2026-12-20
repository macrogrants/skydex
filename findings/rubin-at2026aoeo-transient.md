---
id: rubin-at2026aoeo-transient
name: Rubin LSSTCam AT 2026aoeo
short_description: WIS-TNS AT 2026aoeo (PSN, g, 3 dets, 1.96 d, peak 22.29 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoeo (Report No. 337887), submitted
  as possible supernova (PSN) from Rubin LSSTCam public data. Photometry (WIS-TNS public photometry):
  3 detections across g over 1.96 d (discovery 2026-12-15 02:21:00 UTC at g=22.333 AB; peak g=22.29 AB,
  flux ratio 1.05x). Unclassified pending spectroscopy. Note: Rubin LSSTCam (`ALeRCE 171343497593880591`):
  3 `g-LSST` dets (`22.29 AB`, `29.2σ`, `SNoffnuclear=1.00`), textbook off-nuclear PSF `~1.0″` NE of Legacy
  DR10 galaxy.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 9.037112 -42.742606
  cutouts:
  - src: findings/assets/rubin-at2026aoeo-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoeo
coords:
  ra_deg: 9.037112
  dec_deg: -42.742606
  epoch_mjd: 61389.0979
identifiers:
- AT 2026aoeo
- TNS Report 337887
- Rubin J003608.91-424433.4
- ICRS 9.037112 -42.742606
summary_rows:
- label: WIS-TNS
  value: AT 2026aoeo (Report No. 337887)
  dim: 'Category: PSN · Filed 2026-12-19 UTC · First g=22.333 AB'
- label: Rubin LSSTCam
  value: 3 dets · g · 1.96 d
  dim: Peak g=22.29 AB (4406 nJy) · ratio 1.05x
- label: First epoch
  value: 2026-12-15 02:21:00 UTC
  dim: MJD 61389.0979 · internal Rubin J003608.91-424433.4
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoeo (PSN) · 3 g dets · 1.96 d · peak 22.29 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61389.10
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: g-band (n=3)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 4234.74
        - 214.53
      - - 1.9632
        - 4176.63
        - 150.03
      - - 1.9637
        - 4405.81
        - 150.15
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoeo-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoeo;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoeo (Report No. 337887).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoeo (Report No. 337887) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoeo; classified as PSN pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoeo` (Report No. `337887`), https://www.wis-tns.org/object/2026aoeo, filed `2026-12-19` UTC as `PSN` at J2000 `RA = 9.037112`, `Dec = -42.742606` (`Rubin J003608.91-424433.4`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `g` spanning `1.96 d` from `2026-12-15 02:21:00` UTC (`g = 22.333 AB`) with peak `g = 22.29 AB` (`4405.8 nJy`, flux ratio `1.05x`). Full table in `findings/code/rubin-at2026aoeo-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoeo-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
