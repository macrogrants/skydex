---
id: rubin-at2026aonq-transient
name: Rubin LSSTCam AT 2026aonq
short_description: WIS-TNS AT 2026aonq (Other, i,z, 3 dets, 0.08 d, peak 21.991 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aonq (Report No. 338170), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (WIS-TNS public photometry): 3
  detections across i,z over 0.08 d (discovery 2026-12-19 03:15:44 UTC at z=22.031 AB; peak z=21.99 AB,
  flux ratio 1.05x). Unclassified pending spectroscopy. Note: Rubin LSSTCam (`ALeRCE 171361109835513987`):
  3 `i/z-LSST` dets (`1.90 h`, peak `z=21.99 AB`, `rel=0.997`, `SNR=19.6`, `SatChecker` glint-free), `2.15″`
  from `1eRASS J041528.0-574324` (`1.72e-14 erg/s/cm²`), Gaia DR4 `G=20.61` (`0.036″`, `0` Milliquas).'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 63.865806 -57.723650
  cutouts:
  - src: findings/assets/rubin-at2026aonq-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aonq
coords:
  ra_deg: 63.865806
  dec_deg: -57.72365
  epoch_mjd: 61393.1359
identifiers:
- AT 2026aonq
- TNS Report 338170
- Rubin J041527.79-574325.1
- ICRS 63.865806 -57.723650
summary_rows:
- label: WIS-TNS
  value: AT 2026aonq (Report No. 338170)
  dim: 'Category: Other · Filed 2026-12-19 UTC · First z=22.031 AB'
- label: Rubin LSSTCam
  value: 3 dets · i,z · 0.08 d
  dim: Peak z=21.99 AB (5803 nJy) · ratio 1.05x
- label: First epoch
  value: 2026-12-19 03:15:44 UTC
  dim: MJD 61393.1359 · internal Rubin J041527.79-574325.1
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aonq (Other) · 3 i,z dets · 0.08 d · peak 21.99 AB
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
        - 5505.87
        - 273.85
    - label: z-band (n=2)
      color: '#2563eb'
      style: points
      points:
      - - 0.0
        - 5592.76
        - 417.25
      - - 0.0793
        - 5802.65
        - 416.88
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aonq-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (3 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aonq;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aonq (Report No. 338170).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aonq (Report No. 338170) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aonq; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aonq` (Report No. `338170`), https://www.wis-tns.org/object/2026aonq, filed `2026-12-19` UTC as `Other` at J2000 `RA = 63.865806`, `Dec = -57.723650` (`Rubin J041527.79-574325.1`).
- **Photometry (WIS-TNS public photometry):** `3` detections across `i,z` spanning `0.08 d` from `2026-12-19 03:15:44` UTC (`z = 22.031 AB`) with peak `z = 21.99 AB` (`5802.6 nJy`, flux ratio `1.05x`). Full table in `findings/code/rubin-at2026aonq-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aonq-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
