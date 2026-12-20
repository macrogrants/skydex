---
id: roman-at2026anyh-transient
name: Roman WFI AT 2026anyh
short_description: WIS-TNS AT 2026anyh (Other, F087,F106,F158,F184, 10 dets, 28.22 d, peak 24.301 AB)
  from Roman WFI
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anyh (Report No. 337595), submitted
  as other transient (Other) from Roman WFI public data. Photometry (WIS-TNS public photometry): 10 detections
  across F087,F106,F158,F184 over 28.22 d (discovery 2026-10-01 08:11:02 UTC at F184=24.443 AB; peak F158=24.30
  AB, flux ratio 3.55x). Unclassified pending spectroscopy. Note: Five-band fading transient declining
  from Oct 1 through Dec 7. No pre-event limit; persistent source remains.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 264.997529 +73.268639
  cutouts:
  - src: findings/assets/roman-at2026anyh-transient/dr10_cutout.jpg
    label: Archival cutout (15" FOV) · AT 2026anyh
coords:
  ra_deg: 264.997529
  dec_deg: 73.268639
  epoch_mjd: 61314.341
identifiers:
- AT 2026anyh
- TNS Report 337595
- Roman J173959.41+731607.1
- ICRS 264.997529 +73.268639
summary_rows:
- label: WIS-TNS
  value: AT 2026anyh (Report No. 337595)
  dim: 'Category: Other · Filed 2026-12-17 UTC · First F184=24.443 AB'
- label: Roman WFI
  value: 10 dets · F087,F106,F158,F184 · 28.22 d
  dim: Peak F158=24.30 AB (691 nJy) · ratio 3.55x
- label: First epoch
  value: 2026-10-01 08:11:02 UTC
  dim: MJD 61314.3410 · internal Roman J173959.41+731607.1
- label: Source
  value: WIS-TNS public photometry
  dim: Registered on WIS-TNS prior to SkyDex entry; pending spectroscopy
viewer_data:
  export_pill: AT 2026anyh (Other) · 10 F087,F106,F158,F184 dets · 28.22 d · peak 24.30 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61314.34
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F087-band (n=1)
      color: '#0d9488'
      style: points
      points:
      - - 12.874
        - 396.85
        - 23.8
    - label: F106-band (n=2)
      color: '#16a34a'
      style: points
      points:
      - - 9.184
        - 528.19
        - 33.42
      - - 16.293
        - 427.55
        - 31.7
    - label: F158-band (n=4)
      color: '#ea580c'
      style: points
      points:
      - - 0.058
        - 691.3
        - 35.34
      - - 9.27
        - 579.94
        - 34.67
      - - 12.968
        - 527.5
        - 35.81
      - - 28.216
        - 194.96
        - 31.28
    - label: F184-band (n=3)
      color: '#db2777'
      style: points
      points:
      - - 0.0
        - 606.72
        - 40.07
      - - 9.226
        - 459.39
        - 38.67
      - - 12.924
        - 385.54
        - 43.11
reproduce:
  command: null
  files:
  - path: findings/code/roman-at2026anyh-transient/photometry.csv
    label: Photometry table from WIS-TNS public photometry (10 rows)
  data_inputs: Nancy Grace Roman Space Telescope / WFI (public archive); WIS-TNS object record AT 2026anyh;
    archival host cutout.
credit:
  observed_by: Nancy Grace Roman Space Telescope / Wide Field Instrument (public commissioning/survey
    data).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Nancy Grace Roman Space Telescope / WFI (public archive)
  release: Public Level 2 calibrated imaging
  usage_rules: Public data; WIS-TNS object AT 2026anyh (Report No. 337595).
known_check:
  date: '2026-12-17'
  sources:
  - 'WIS-TNS: Registered as AT 2026anyh (Report No. 337595) on 2026-12-17 UTC.'
  - 'SkyDex dedup: Verified absent from macrogrants/skydex main by both TNS designation and 15 arcsec
    coordinate match prior to PR submission.'
  result: Unclaimed prior to AT 2026anyh; classified as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026anyh` (Report No. `337595`), https://www.wis-tns.org/object/2026anyh, filed `2026-12-17` UTC as `Other` at J2000 `RA = 264.997529`, `Dec = +73.268639` (`Roman J173959.41+731607.1`).
- **Photometry (WIS-TNS public photometry):** `10` detections across `F087,F106,F158,F184` spanning `28.22 d` from `2026-10-01 08:11:02` UTC (`F184 = 24.443 AB`) with peak `F158 = 24.30 AB` (`691.3 nJy`, flux ratio `3.55x`). Full table in `findings/code/roman-at2026anyh-transient/photometry.csv`.
- **Host Cutout:** Archival host cutout (`15"` FOV, `findings/assets/roman-at2026anyh-transient/dr10_cutout.jpg`).
- **Caveats:** No spectroscopic classification or host redshift yet.
