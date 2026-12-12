---
parent: roman-m13-short-brightening-event-null
id: image-level-injections
title: "Image-level injections: the M13 efficiency is about 0.6 of the catalogue-level value"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-12
summary: "Same events injected into the pixels of three strips (core of each date, one outer): after selection and pixel tests the efficiency is 0.61 of the catalogue-level value, so the parent's rate limits rise about 1.6 times; the null result stands."
evidence:
- label: Sample
  value: "the cluster-centre detector of each date (wfi02 on 2026-10-02, wfi14 on 2026-11-04/05) and one outer detector (wfi11 on 2026-10-02), as the rule written before the run asked; strips of 240 to 300 detector rows; 4,782 paired events"
- label: Method
  value: "the same point-lens event is added once to the catalogue fluxes (as in the parent entry) and once to the calibrated pixels with an empirical PSF, measured with the catalogue's estimators, and both go through the frozen selection; the image-level events that pass are then put through the pixel tests"
- label: Image level / catalogue level
  value: "0.76 after the selection, 0.61 after the pixel tests as well (summed over Einstein times)"
- label: By date, 0.1 to 4 h
  value: "after selection and vetting, 0.61 to 0.76 of the catalogue-level efficiency on 2026-10-02 and 0.40 to 0.64 on 2026-11-04/05 (cluster-centre detector only)"
- label: Pixel tests on injected events
  value: "1,086 vetted: difference flux confirmed 94 percent, centred on the star 83 percent, no neighbour with the signal 97 percent; all pass: wfi02 date 0 0.85 (400), wfi11 date 0 0.91 (286), wfi14 date 1 0.71 (400)"
- label: Moving-object test on injected events
  value: "as frozen, 97.7 percent of 1,016 stationary events pass"
- label: Effect on the parent entry
  value: "its efficiencies and star-hours are catalogue level; with the pixel tests included they shrink to about 0.61 of the published values, and its rate limits rise by about 1.6 times. The null result is unchanged"
reproduce:
  command: null
  files:
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/imginj_efficiency.txt
    label: Paired efficiencies, catalogue level against image level, by date and strip, with the vetting of the injected events and the moving-object test on them
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/imginj_summary.json
    label: The summary numbers quoted here
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/imginj_eff_date0.csv
    label: Efficiency table, 2026-10-02 (detectors 2 and 11)
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/imginj_eff_date1.csv
    label: Efficiency table, 2026-11-04/05 (detector 14)
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/leftover_rules.json
    label: Rules written before the checks ran; the image-level rule and its amendment of 04:30 UTC, made before any image-level event was run through the selection
  - path: findings/followups/roman-m13-short-brightening-event-null/code/image-level-injections/scripts.txt
    label: The six scripts, concatenated
  data_inputs: "Calibrated (L2) images of Roman program 1055 in the public bucket, strips of detectors wfi02 and wfi11 (2026-10-02) and wfi14 (2026-11-04/05); light-curve matrices of the M13 search"
---

The parent entry measured its efficiency by adding point-lens events to the catalogue fluxes and asked, as an open question, whether injections into the images would change it in the crowded core. This follow-up answers it. The rule (sample, method and report) was written before the run; one amendment, made before any image-level event was run through the selection, fixed the detector rows and simplified the flux measurement (both dated in `leftover_rules.json`).

## Findings
- **Image-level efficiency is lower, most of all on the cluster-centre detector of the second date.** For the same 4,782 events, the image level keeps 0.76 of the catalogue-level efficiency after the selection and 0.61 after the pixel tests as well. On 2026-10-02 (the core detector and an outer one) the vetted ratio is 0.61 to 0.76 for Einstein times of 0.1 to 4 h; on 2026-11-04/05 (the core detector only) it is 0.40 to 0.64.
- **What the pixel tests remove.** Mostly events whose difference image is not centred on the star (V4b); the catalogue shares blended light between close neighbours, which is the likely reason in a crowded field, but that was not measured star by star. Of the 1,086 image-level events that passed the selection, 83 percent were centred on the star and 81 percent passed all pixel tests (wfi02 date 0: 0.85 of 400, wfi11 date 0: 0.91 of 286, wfi14 date 1: 0.71 of 400). The two levels disagree on 13.5 percent of events with impact parameter below 1.
- **The moving-object test as frozen** passes 97.7 percent of 1,016 injected events, which do not move.
- **For the parent entry**, the efficiency-weighted star-hours shrink to about 0.61 of the published values and the rate limits rise by about 1.6 times. No event was found, so the null result does not change.

*2026-10-02, detectors 2 (core) and 11 (outer)*

| Einstein time (h) | Events | Catalogue level | Image level | Image level and pixel vetting | Ratio, vetted / catalogue |
|---|---|---|---|---|---|
| 0.02 to 0.05 | 343 | 0.000 | 0.000 | not vetted |  |
| 0.05 to 0.1 | 277 | 0.144 | 0.127 | 0.127 | 0.887 |
| 0.1 to 0.2 | 277 | 0.578 | 0.509 | 0.410 | 0.709 |
| 0.2 to 0.5 | 377 | 0.796 | 0.676 | 0.591 | 0.743 |
| 0.5 to 1 | 275 | 0.775 | 0.642 | 0.586 | 0.755 |
| 1 to 2 | 245 | 0.783 | 0.634 | 0.554 | 0.707 |
| 2 to 4 | 239 | 0.499 | 0.371 | 0.306 | 0.614 |
| 4 to 8 | 242 | 0.199 | 0.128 | 0.116 | 0.585 |
| 8 to 16 | 264 | 0.049 | 0.028 | 0.026 | 0.529 |
| 16 to 30 | 255 | 0.012 | 0.003 | 0.003 | 0.285 |

*2026-11-04/05, detector 14 (core)*

| Einstein time (h) | Events | Catalogue level | Image level | Image level and pixel vetting | Ratio, vetted / catalogue |
|---|---|---|---|---|---|
| 0.02 to 0.05 | 220 | 0.000 | 0.000 | not vetted |  |
| 0.05 to 0.1 | 194 | 0.301 | 0.198 | 0.084 | 0.281 |
| 0.1 to 0.2 | 179 | 0.554 | 0.434 | 0.352 | 0.635 |
| 0.2 to 0.5 | 269 | 0.680 | 0.517 | 0.386 | 0.568 |
| 0.5 to 1 | 206 | 0.675 | 0.546 | 0.433 | 0.641 |
| 1 to 2 | 175 | 0.810 | 0.551 | 0.335 | 0.414 |
| 2 to 4 | 178 | 0.488 | 0.276 | 0.193 | 0.396 |
| 4 to 8 | 190 | 0.117 | 0.071 | 0.056 | 0.479 |
| 8 to 16 | 196 | 0.039 | 0.012 | 0.012 | 0.315 |
| 16 to 30 | 181 | 0.012 | 0.003 | not vetted |  |


## Limits
- Three strips of 240 to 300 detector rows, not whole detectors; the outer part of the field is represented by one strip on one date.
- The event is added with an empirical PSF built from isolated stars of the same strip, at the catalogue's per-exposure centroid, and measured with estimators that assume the same PSF; errors of the PSF model and of the centroids are not tested. Neighbours are followed out to 10 pixels.
- Saturation at high magnification is not counted separately here (the summary has no count of events with a saturated exposure).
- The efficiencies are weighted as in the parent entry (impact parameter uniform between 0 and 1).
