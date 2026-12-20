---
id: roman-at2026anyf-transient
name: Roman WFI AT 2026anyf
short_description: WIS-TNS AT 2026anyf (Other, F087,F106,F158,F184, 5 dets, 5.91 d, peak 25.923 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anyf (Report No. 337593), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 5 detections
  across F087,F106,F158,F184 over 5.91 d (discovery 2026-12-01 03:02:52 UTC at F106=26.177 AB; peak F184=25.92
  AB, flux ratio 1.74x). Unclassified pending spectroscopy. Note: Four-band brightening in December across
  three detectors, 0.22″ from an extended source. Marginal Nov 7 F158 rise.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-17'
viewer: data-plot
images:
  crosshair: true
  fov_arcsec: 15.0
  scale_label: 3" (40 pixels)
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 265.451377 +73.128682
  cutouts:
  - src: findings/assets/roman-at2026anyf-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anyf
coords:
  ra_deg: 265.451377
  dec_deg: 73.128682
  epoch_mjd: 61375.127
identifiers:
- AT 2026anyf
- TNS Report 337593
- Roman J174148.33+730743.3
- ICRS 265.451377 +73.128682
summary_rows:
- label: WIS-TNS
  value: AT 2026anyf (Report No. 337593)
  dim: 'Category: Other · Filed 2026-12-17 UTC · First F106=26.177 AB'
- label: Roman WFI
  value: 5 dets · F087,F106,F158,F184 · 5.91 d
  dim: Peak F184=25.92 AB (155 nJy) · ratio 1.74x
- label: First epoch
  value: 2026-12-01 03:02:52 UTC
  dim: MJD 61375.1270 · internal Roman J174148.33+730743.3
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anyf (Other) · 5 F087,F106,F158,F184 dets · 5.91 d · peak 25.92 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61375.13
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 5.726
        - 89.02
        - 11.88
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 0.0
        - 122.86
        - 17.52
    - label: F158-band (n=2)
      color: '#ea580c'
      style: points
      points:
      - - 0.18
        - 92.83
        - 14.01
      - - 5.909
        - 141.17
        - 14.82
    - label: F184-band (n=1)
      color: '#db2777'
      style: points
      points:
      - - 0.119
        - 155.16
        - 22.04
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anyf-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (5 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anyf;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anyf (Report No. 337593).
known_check:
  date: '2026-12-17'
  sources:
  - 'WIS-TNS: Registered as AT 2026anyf (Report No. 337593) on 2026-12-17 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anyf; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anyf` (Report No. `337593`), https://www.wis-tns.org/object/2026anyf, filed `2026-12-17` UTC as `Other` at J2000 `RA = 265.451377`, `Dec = +73.128682` (`Roman J174148.33+730743.3`).
- **Photometry (WIS-TNS public photometry):** `5` detections across `F087,F106,F158,F184` spanning `5.91 d` from `2026-12-01 03:02:52` UTC (`F106 = 26.177 AB`) with peak `F184 = 25.92 AB` (`155.2 nJy`, flux ratio `1.74x`). Full table in `findings/code/roman-at2026anyf-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anyf-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
