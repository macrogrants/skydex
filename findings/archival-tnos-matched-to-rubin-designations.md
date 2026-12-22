---
id: archival-tnos-matched-to-rubin-designations
name: "61 archival TNOs matched to MPC designations (lead: 2025 VN47 = GCT0335)"
batch_count: 61
short_description: "61 distant worlds already found in archival images are the same bodies as objects newly designated from Rubin data"
claim: "61 trans-Neptunian objects that other Skydex contributors found in archival images are the same bodies as objects the Minor Planet Center has designated: 28 are matched with positions (24 of them by a blind prediction, median miss 0.15 arcsec) and 33 by orbital elements alone. On 2026-12-22 the MPC's records for 52 of the 61 held Rubin (X05) observations only."
claim_type: link
status: identification
kind: trans-neptunian-object-identifications
uat:
  - Trans-Neptunian objects
  - Astrometry
  - Orbit determination
moving: true
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-22"
viewer: solar-orbit
identifiers:
  - "2025 VN47 = GCT0335 = DP2-V001"
  - "2026 ED177 = GCT0025"
  - "2026 EX176 = GCT0011"
  - "2026 EC178 = N1 = n43p = GCT0090"
  - "2026 GW132 = PBFE34"
  - "2025 NP668 = AQR33A = GCT0341"
  - "all 61 pairs: identifications.csv"
summary_rows:
  - label: matched with positions
    value: "28 (24 with a blind prediction)"
    dim: "rms 0.03-0.13 arcsec on MPC positions, 0.05-0.23 arcsec on archival ones"
  - label: matched by elements only
    value: "33"
    dim: "no archival positions are published for these"
  - label: control
    value: "0 rival orbits"
    dim: "in each of 56 element tests the next-best of the 470 catalogue orbits has a chi-square at least 23 times larger"
  - label: largest object
    value: "2025 VN47 (H 4.59)"
    dim: "a 58.406 au, e 0.402, i 14.99 deg, q 34.90 au; 2014-2026"
  - label: biggest orbit changes
    value: "2026 EC178: a 41.2 to 39.50 au; 2026 GW132: a 168 to 151.0 au"
    dim: "MPC orbit to this fit"
viewer_data:
  export_pill: "61 archival TNOs identified with MPC designations"
  orbits_file: findings/code/archival-tnos-matched-to-rubin-designations/identifications.csv
  el:
    a: 58.406377
    e: 0.402366
    i: 14.986135
    node: 80.081499
    peri: 24.825797
    M0: 289.613447
    n: 0.00220955
    epoch: 2461218.901717
  obs_jd: [2456841.81, 2457253.68, 2457258.60, 2458643.92, 2460994.62, 2460995.58, 2460996.60, 2460998.67, 2460999.61, 2461001.63, 2461029.56, 2461218.89, 2461219.86, 2461231.91, 2461352.63, 2461355.63, 2461356.54]
reproduce:
  command: "python3 findings/code/archival-tnos-matched-to-rubin-designations/verify_identifications.py --repo . --distant Distant.txt --obscodes ObsCodes.html --pairs findings/code/archival-tnos-matched-to-rubin-designations/pairs.csv --extra findings/code/archival-tnos-matched-to-rubin-designations/extra_positions.csv --out identifications.csv"
  files:
    - path: findings/code/archival-tnos-matched-to-rubin-designations/identifications.csv
      label: "All 61 pairs: evidence type, fit residuals, blind misses, control values and elements"
    - path: findings/code/archival-tnos-matched-to-rubin-designations/verify_identifications.py
      label: "Joint fits, blind predictions and element tests (about one minute on four cores)"
    - path: findings/code/archival-tnos-matched-to-rubin-designations/pairs.csv
      label: "The pairs tested, with the archival finder of each object"
    - path: findings/code/archival-tnos-matched-to-rubin-designations/extra_positions.csv
      label: "NOIRLab Source Catalog DR2 positions used for 2025 VN47 and 2026 EX176"
  repo: null
  data_inputs: "MPC observations API (get-obs), Distant.txt and ObsCodes.html of 2026-12-22; positions and orbits already published on Skydex; NOIRLab Source Catalog DR2; JPL DE440"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); DECam programmes in the NOIRLab archive (W84) and the other archival observers credited in the parent entries"
  measured_by: "Rubin positions: Rubin Observatory, as published by the MPC. Archival positions: G. Cerati, P. Barbaste, N. Louissi, S. Usatyuk; for 2025 VN47, 43 NOIRLab Source Catalog DR2 positions first published by J. Wolk, W. DePue and L. Farritor; for 2026 EX176, seven from the same catalogue"
  found_by: "Archival discoveries: Gioele Cerati (58 of the 61 are in the GCT catalogue or Cerati's notes), Paul Barbaste (PBFE33, PBFE34, PBFP15), Nassim Louissi (AQR33A), Jinshuo Zhang and Jinbo Zhang (N1), Sergiy Usatyuk (n43p), Joshua Wolk, Will DePue and Luke Farritor (DP2-V001). Identifications: Wentao Li, with analysis by Claude Opus 5.6 (Claude Code)"
data:
  survey: "Minor Planet Center observations (Rubin X05) + DECam archival positions published on Skydex"
  release: "MPC files and API of 2026-12-22; GCT catalogue as posted on Skydex"
  usage_rules: "Published positions only; no Rubin images are shown"
known_check:
  date: "2026-12-22"
  sources:
    - "MPC observations API: all observations filed under each of the 61 designations (last queried 03:28 UTC)"
    - "Skydex repository at commit 640b84c8 (03:59 UTC) and the pull requests then open: searched for every designation, packed designation and Rubin tracklet label"
    - "arXiv:2611.14330, arXiv:2611.38833 and arXiv:2612.01499 with their data files, and the Skydex catalogue of 526 archival precoveries (rubin-discoveries-decam-precoveries)"
  result: "Of the 61 designations only 2025 VN47 was already on Skydex, in a DECam precovery page posted the same day (2025-vn47-decam-precovery) that did not link it to GCT0335 or DP2-V001 when this was checked. The other 60 appear in no Skydex file, and none of the 61 in those papers or that catalogue. The MPC held non-Rubin observations for 9 of the 61 (2014 HB209, 2014 HJ210, 2014 KG177, 2015 HE197, 2015 HK198, 2015 HN196, 2015 KG176, 2017 FN262, 2017 FP262). 2014 XU61 = GCT0084 is left out because the MPC already lists Cerati's positions for it."
reported_to: "not yet. Cerati's catalogue marks 41 of these objects as already submitted to the MPC and Barbaste reports submitting three more, so the MPC may publish the same links itself."
---

## Plain-language summary
Skydex contributors searching old telescope images have found hundreds of icy bodies beyond Neptune that had no official name. The Rubin Observatory's new survey has since led to official designations for many distant objects, and 61 of them turn out to be bodies those contributors had already found. Joining the two records stretches orbits known from months of data to as much as 13 years.

## Introduction
These are identifications, not discoveries. The archival discoveries belong to the finders credited above, and the designations rest on Rubin observations. Cerati has already published archival positions for 526 other designated objects, nearly all of them Rubin discoveries ([entry](https://skydex.org/rubin-discoveries-decam-precoveries), arXiv:2611.38833). The 61 here are newer: their MPC orbits date from the circulars of 17-20 December 2026.

Two of the 61 had already been tied to Rubin data by their finders. DP2-V001 was found in Rubin's Data Preview 2 and AQR33A in Rubin alerts, so for those two only the designation is new. 2025 VN47 also has [a DECam precovery page](https://skydex.org/2025-vn47-decam-precovery) under its MPC name, posted the same day. This entry adds that it is GCT0335 and DP2-V001.

## Methods
For 28 objects with archival positions, one orbit (Sun and planets, DE440) was fitted to those positions and to the MPC's observations. Where the archival positions span more than 300 days, they were also fitted alone and used to predict the Rubin positions. For 56 of the 57 objects in the GCT catalogue (2025 NP668 was tested with positions only), the Rubin positions were fitted twice, once freely and once held to the published elements, and every other orbit in the catalogue served as the control.

## Results
- **Positions:** all 28 joint fits leave residuals of 0.03-0.13 arcsec on the MPC positions. The 24 blind predictions miss by 0.08-1.14 arcsec, median 0.15.
- **Independent check:** the 17 DECam positions on the separate 2025 VN47 page were not used here. They fall within 0.20 arcsec of the orbit in the table, median 0.08. Nine of them come from images whose published positions the fit did use. The other eight, four of them on nights the fit has no data for, agree equally well: within 0.20 arcsec, median 0.08.
- **Elements:** holding the published orbit raises the median Rubin residual only from 0.067 to 0.086 arcsec. The next-best catalogue orbit has a chi-square above 27,000 in every case, against at most 5,995 for the paired one, which is under 100 in 47 of the 56 tests.

| Object | Archival name | H (MPC) | a, MPC (au) | a, this fit (au) | q (au) | Arc |
|---|---|---|---|---|---|---|
| 2025 VN47 | GCT0335, DP2-V001 | 4.59 | 58.94 | 58.406 ± 0.004 | 34.90 | 2014-2026 |
| 2026 ED177 | GCT0025 | 5.86 | 45.69 | 45.763 ± 0.008 | 40.04 | 2022-2026 |
| 2026 EX176 | GCT0011 | 5.91 | 45.51 | 45.714 ± 0.001 | 37.34 | 2015-2026 |
| 2026 EC178 | N1, n43p, GCT0090 | 7.01 | 41.23 | 39.498 ± 0.001 | 35.13 | 2013-2026 |
| 2026 GW132 | PBFE34 | 7.71 | 167.71 | 151.02 ± 0.02 | 31.94 | 2013-2026 |

## Discussion
- The 33 matches made on elements alone need the finders' positions for a full orbit fit. They are marked "elements" in the table file.
- The weakest cases are 2025 OR908 (its archival positions fall in the same season as Rubin's, and its published elements fit worst) and 2026 EX177 (eight Rubin positions with 0.18 arcsec scatter even in a free fit).
- Quoted orbit errors are formal. 2026 EC178 now lies near Neptune's 3:2 resonance, but resonance was not tested.
- The decisive check is the MPC publishing these links with the archival positions attached.

## Corrections

- 2026-12-22: Added that nine of the 17 positions in the independent check share images with the fit. The other eight agree equally well, and no result changed.
