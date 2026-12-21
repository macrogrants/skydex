---
parent: roman-pfac-changing-sources-2026
id: tns-at2026aobl-registration
title: WIS-TNS Registration AT 2026aobl and 5-Band L2 Difference Photometry for P1084_F19
kind: follow-up
author: '@pmcao'
date: '2026-12-18'
summary: Registered P1084_F19 (Roman J173108.30+725533.8) as WIS-TNS AT 2026aobl (Report 337790) with
  9 PSF-fitted L2 difference detections across 5 filters (35.5-116.8 sigma), 0/45 persistence hits, and
  0/72 control rings on Dec 1-7.
images:
  figure: findings/followups/roman-pfac-changing-sources-2026/assets/tns-at2026aobl-registration/p1084_f19_l2_montage.webp
  figure_caption: P1084_F19 (AT 2026aobl) L2 reference, active epoch, and PSF-matched difference panels
    in F087 (116.8s) and F158 (61.2s).
plot:
  mode: timeseries
  x_label: Days since 2026-10-01 UT
  y_label: Excess flux above ref (nJy)
  y_ref: 0
  legend_pos: top-left
  series:
  - label: F087-Roman excess (0.20" L2 diff)
    color: '#0284c7'
    style: points
    points:
    - - 66.84
      - 1055.6
      - 9.0
  - label: F106-Roman excess (0.20" L2 diff)
    color: '#2563eb'
    style: points
    points:
    - - 61.15
      - 1053.7
      - 11.6
  - label: F129-Roman excess (0.20" L2 diff)
    color: '#16a34a'
    style: points
    points:
    - - 61.17
      - 427.3
      - 11.6
  - label: F158-Roman excess (0.20" L2 diff)
    color: '#ea580c'
    style: points
    points:
    - - 28.55
      - 260.8
      - 8.7
    - - 36.27
      - 397.8
      - 10.3
    - - 67.01
      - 744.9
      - 12.2
  - label: F184-Roman excess (0.20" L2 diff)
    color: '#dc2626'
    style: points
    points:
    - - 28.6
      - 178.3
      - 16.7
    - - 36.19
      - 244.2
      - 12.2
    - - 61.25
      - 553.9
      - 15.6
evidence:
- label: WIS-TNS Record
  value: AT 2026aobl (Report No. 337790, received 2026-12-18 15:21:11 UT, 9 published photometry rows)
- label: 5-Band L2 Diff Peaks
  value: F087 1055.6±9.0 nJy (116.8s), F106 1053.7±11.6 (90.6s), F129 427.3±11.6 (36.9s), F158 744.9±12.2
    (61.2s), F184 553.9±15.6 (35.5s)
- label: Persistence & Controls
  value: 0/45 L4+Gaia predecessor hits (12/12 positive controls detected); 0/72 control rings >= target
    on Dec 1-7 across all 5 bands
- label: Astrometry & Caveat
  value: Peak offsets 0.0007-0.021" from compact Oct 14 source (261.7 nJy F158); ZTF 945 rows all >=3.06";
    0 ALeRCE alerts in 10"
reproduce:
  command: null
  files:
  - path: findings/followups/roman-pfac-changing-sources-2026/code/tns-at2026aobl-registration/p1084_f19_l2_stacks.csv
    label: PSF-matched L2 difference photometry and control-ring stats across 9 band-epochs
  - path: findings/followups/roman-pfac-changing-sources-2026/code/tns-at2026aobl-registration/p1084_f19_persistence.csv
    label: Exposure-level L4 and Gaia DR3 predecessor persistence log
  data_inputs: Roman WFI programs 1084 & 1088 L2 calibrated exposures, Gaia DR3, IRSA ZTF, ALeRCE, PS1
    DR2, WIS-TNS certificate 337790.
---

## Findings
- Registered `P1084_F19` (`RA = 262.784575`, `Dec = +72.926046`, `Roman J173108.30+725533.8`) on WIS-TNS as **`AT 2026aobl`** (Report No. `337790`, https://www.wis-tns.org/object/2026aobl; AstroNote `#2026-393`, https://www.wis-tns.org/astronotes/astronote/2026-393) with 9 PSF-fitted L2 difference detections spanning `2026-10-29` through `2026-12-07` across 3 roll angles (`234.8`, `208.6`, `176.6 deg`) and 4 detectors (`WFI01, 12, 16, 18`).
- Independent predecessor-persistence audit (`0/45` L4 + Gaia hits across all non-reference cutouts, `12/12` positive controls recovered) and `72`-aperture control rings (`0/72 >= target` in all 5 filters on Dec 1–7) confirm a stationary transient excess (`0.0007–0.021 arcsec` from the Oct 14 compact source).
- **Standing caveat:** Coincidence with the persistent `261.7 nJy` (`F158`) Oct 14 compact source leaves nuclear AGN/TDE variability open; outside Euclid DR1 (`0` rows in `180"`), `0` ALeRCE alerts within `10"`.
