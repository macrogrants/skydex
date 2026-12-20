---
id: rubin-at2026aoel-transient
name: Rubin LSSTCam AT 2026aoel
short_description: WIS-TNS AT 2026aoel (Other, g,i, 6 dets, 9.99 d, peak 23.145 AB) from Rubin LSSTCam
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoel (Report No. 337884), submitted
  as other transient (Other) from Rubin LSSTCam public data. Photometry (ALeRCE LSST clean positive detections
  (S/N >= 5)): 6 detections across g,i over 9.99 d (discovery 2026-12-07 01:40:50 UTC at i=24.023 AB;
  peak g=23.14 AB, flux ratio 2.74x). Unclassified pending spectroscopy. Note: Rubin LSSTCam ELAIS-S1
  (`LSST-AP-DO-171308318399660191`); 6 clean rising `g,i` detections over 9.99 d (`0` Gaia/SkyBoT/ZTF).'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 10.208142 -44.486419
  cutouts:
  - src: findings/assets/rubin-at2026aoel-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026aoel
coords:
  ra_deg: 10.208142
  dec_deg: -44.486419
  epoch_mjd: 61381.07
identifiers:
- AT 2026aoel
- TNS Report 337884
- LSST-AP-DO-171308318399660191
- ICRS 10.208142 -44.486419
summary_rows:
- label: WIS-TNS
  value: AT 2026aoel (Report No. 337884)
  dim: 'Category: Other · Filed 2026-12-19 UTC · First i=24.023 AB'
- label: Rubin LSSTCam
  value: 6 dets · g,i · 9.99 d
  dim: Peak g=23.14 AB (2005 nJy) · ratio 2.74x
- label: First epoch
  value: 2026-12-07 01:40:50 UTC
  dim: MJD 61381.0700 · internal LSST-AP-DO-171308318399660191
- label: Source
  value: ALeRCE LSST clean positive detections (S/N >= 5)
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026aoel (Other) · 6 g,i dets · 9.99 d · peak 23.14 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61381.07
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: g-band (n=3)
      color: '#16a34a'
      style: points
      points:
      - - 0.0079
        - 1394.25
        - 75.12
      - - 9.9911
        - 1973.99
        - 118.78
      - - 9.9916
        - 2004.61
        - 123.27
    - label: i-band (n=3)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 893.07
        - 125.68
      - - 0.0004
        - 732.38
        - 128.94
      - - 9.9935
        - 1953.28
        - 159.23
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoel-transient/photometry.csv
    label: Photometry table from ALeRCE LSST clean positive detections (S/N >= 5) (6 rows)
  data_inputs: Vera C. Rubin Observatory / LSST (ALeRCE alert broker); WIS-TNS object record AT 2026aoel;
    archival host cutout.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via ALeRCE).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (ALeRCE alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoel (Report No. 337884).
known_check:
  date: '2026-12-19'
  sources:
  - 'WIS-TNS: Registered as AT 2026aoel (Report No. 337884) on 2026-12-19 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026aoel; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoel` (Report No. `337884`), https://www.wis-tns.org/object/2026aoel, filed `2026-12-19` UTC as `Other` at J2000 `RA = 10.208142`, `Dec = -44.486419` (`LSST-AP-DO-171308318399660191`).
- **Photometry (ALeRCE LSST clean positive detections (S/N >= 5)):** `6` detections across `g,i` spanning `9.99 d` from `2026-12-07 01:40:50` UTC (`i = 24.023 AB`) with peak `g = 23.14 AB` (`2004.6 nJy`, flux ratio `2.74x`). Full table in `findings/code/rubin-at2026aoel-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/rubin-at2026aoel-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
