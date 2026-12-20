---
id: roman-at2026anyg-transient
name: Roman WFI AT 2026anyg
short_description: WIS-TNS AT 2026anyg (Other, F087,F106,F129,F158, 9 dets, 38.47 d, peak 24.182 AB) from
  Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anyg (Report No. 337594), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 9 detections
  across F087,F106,F129,F158 over 38.47 d (discovery 2026-10-29 13:13:26 UTC at F158=24.969 AB; peak F106=24.18
  AB, flux ratio 2.41x). Unclassified pending spectroscopy. Note: Brightened in four bands from Oct 29
  through Dec 7 across six detectors. Sits on a bright persistent source.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 263.926495 +73.223388
  cutouts:
  - src: findings/assets/roman-at2026anyg-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anyg
coords:
  ra_deg: 263.926495
  dec_deg: 73.223388
  epoch_mjd: 61342.551
identifiers:
- AT 2026anyg
- TNS Report 337594
- Roman J173542.36+731324.2
- ICRS 263.926495 +73.223388
summary_rows:
- label: WIS-TNS
  value: AT 2026anyg (Report No. 337594)
  dim: 'Category: Other · Filed 2026-12-17 UTC · First F158=24.969 AB'
- label: Roman WFI
  value: 9 dets · F087,F106,F129,F158 · 38.47 d
  dim: Peak F106=24.18 AB (771 nJy) · ratio 2.41x
- label: First epoch
  value: 2026-10-29 13:13:26 UTC
  dim: MJD 61342.5510 · internal Roman J173542.36+731324.2
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anyg (Other) · 9 F087,F106,F129,F158 dets · 38.47 d · peak 24.18 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61342.55
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 38.286
        - 640.01
        - 31.42
    - label: F106-band (n=1)
      color: '#16a34a'
      style: points
      points:
      - - 32.566
        - 771.45
        - 39.65
    - label: F129-band (n=3)
      color: '#ca8a04'
      style: points
      points:
      - - 0.393
        - 485.36
        - 41.75
      - - 7.587
        - 569.57
        - 44.12
      - - 32.651
        - 319.91
        - 40.31
    - label: F158-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.0
        - 373.51
        - 49.78
      - - 7.734
        - 539.79
        - 52.06
      - - 9.08
        - 465.01
        - 52.17
      - - 38.467
        - 433.78
        - 53.14
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anyg-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (9 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anyg;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anyg (Report No. 337594).
known_check:
  date: '2026-12-17'
  sources:
  - 'WIS-TNS: Registered as AT 2026anyg (Report No. 337594) on 2026-12-17 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anyg; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anyg` (Report No. `337594`), https://www.wis-tns.org/object/2026anyg, filed `2026-12-17` UTC as `Other` at J2000 `RA = 263.926495`, `Dec = +73.223388` (`Roman J173542.36+731324.2`).
- **Photometry (WIS-TNS public photometry):** `9` detections across `F087,F106,F129,F158` spanning `38.47 d` from `2026-10-29 13:13:26` UTC (`F158 = 24.969 AB`) with peak `F106 = 24.18 AB` (`771.5 nJy`, flux ratio `2.41x`). Full table in `findings/code/roman-at2026anyg-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anyg-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
