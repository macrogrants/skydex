---
parent: roman-cosmos-distant-object-ct1
id: third-epoch-search-null
title: "No third epoch: no other Roman coverage; Rubin alerts add nothing and caution the one reported alert"
kind: follow-up
author: "@pmcao"
date: 2026-12-11
summary: "Searched all 53 Roman programs and Rubin alerts since 2026-09-01 along the allowed orbits: no further detection. A simple depth model expects about 5.7 Rubin alerts where 1 is seen (P = 0.02), so the single alert in the entry may not be this object."
evidence:
  - label: Roman coverage
    value: "17,035 exposures in 6,670 visits of 53 programs (2026-09-12 to 2026-12-09): only program 1049 comes within 2 degrees of the track; the 12 exposures already used are the only ones containing it"
  - label: Rubin alerts, 2026-09-01 to 12-11
    value: "102 nights queried, alerts near the prediction on 6; 1 on-track detection (the 2026-12-08 alert already in the entry, recovered blind), 0 in 16 displaced control tracks; no multi-night link"
  - label: Expected versus seen
    value: "about 5.7 alerts expected for assumed r 24.5, i 24.2 (an upper bound), 1 seen, Poisson P = 0.02; 0.9 expected if the object is 0.3 mag fainter"
  - label: Rubin alerts, 2025-12 to 2026-05
    value: "2 on-track detections in one visit against 2 to 8 in each of 7 control tracks: chance level, not evidence"
  - label: Orbit
    value: "unchanged: 12 Roman positions, distance 31 to 44 au, orbit class not established"
reproduce:
  command: null
  files:
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_roman.txt
      label: Roman coverage search over all programs
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_fall.txt
      label: Rubin alert search along the Roman-only orbit family, with displaced control tracks
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_fall_depth.txt
      label: Per-night visit depth and expected number of alerts
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_fall_inject.txt
      label: Injected-orbit recovery (6 of 6)
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_early.txt
      label: Early-2026 search, conditional on the 12-08 alert
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_early_hypotheses.txt
      label: Follow-through of the two early-2026 detections
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_third_rubin_datapath_control.txt
      label: Check that published Rubin positions of known objects appear in the alert service
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/CT1_recovery_tolerances.txt
      label: Rules declared before each search, with dated amendments
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/41_roman_visit_index.py
      label: Visit index of all Roman programs
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/42_ct1_roman_coverage.py
      label: Coverage of the predicted track
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/43_ct1_rubin_alerts.py
      label: Alert search, controls and linking
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/44_ct1_rubin_depth.py
      label: Visit depth and expected alerts
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/45_ct1_rubin_hypotheses.py
      label: Orbit follow-through for single detections
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/third-epoch-search-null/46_rubin_datapath_control.py
      label: Data-path control on known objects
  data_inputs: "Roman public bucket (all programs, visit headers); Rubin alert stream through the public ALeRCE API; Minor Planet Center isolated-tracklet file of 2026-12-11"
---

## Findings
- **No other Roman exposure covers the object.** The first and last exposure header of every visit in the release was compared with both orbit families. Only program 1049 comes near; its visit of 2026-10-24 misses the predicted position by 0.15 degrees. The next nearest program is 9.75 degrees away.
- **Rubin alerts along the Roman-only orbits add no detection.** The search is independent of the alert reported in the entry and recovers it blind (delta chi-square 1.7). No other night has an on-track alert, so there is no multi-night link. None of 16 displaced control tracks with comparable alert density has an on-track detection. Six of six injected orbits were recovered as three-night links.
- **Caution on the reported alert.** Per-visit depths from forced photometry of nearby reference objects give about 5.7 expected alerts over the nights with alert data (4.1 on 2026-12-08 alone) for assumed magnitudes r 24.5 and i 24.2. One is seen. The model is an upper bound: it ignores detector gaps, the alert stream's reliability cut and the unknown pass rate for faint point sources, and the magnitudes are assumed, not measured. A source 0.3 mag fainter gives 0.9. Either the object is fainter in Rubin's bands than assumed or that alert is not this object; the search cannot tell which. The entry's orbit does not use the alert and is unchanged.
- **One night could not be searched.** Forced photometry shows 151 Rubin visits on 2026-12-07, but no alert objects from them are in the alert service.
- **Early 2026.** Using the orbit conditional on the alert, two detections in one visit lie on the track, against 2 to 8 in each of seven control tracks. Neither has a second alert at its predicted position at any of 101 later visit times.
- **Rubin's own linking.** The isolated-tracklet file has no observation from any station near the track after 2026-05. The alert field for known Solar System objects is zero on every alert fetched, but that tests nothing: alerts of known asteroids do not appear in the service's position search.

## Limits
- The expected-alert rule was changed after seeing the result: the first noise estimate was biased high by bright reference stars. Both versions are kept in the rules file, dated.
- Detection efficiency could not be calibrated on known faint asteroids, for the reason above.
- The Roman-only family was not searched in early 2026, where it is tens of arcmin across.
- The steps were run one by one; the sequence was not re-executed end to end.
