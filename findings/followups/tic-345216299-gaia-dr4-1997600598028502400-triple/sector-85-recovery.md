---
parent: tic-345216299-gaia-dr4-1997600598028502400-triple
id: sector-85-recovery
title: V0361 Cas has 15 recoverable eclipse times in TESS Sector 85
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: Eight primary and seven secondary eclipses in full-frame images agree with the published timing level. The preceding sector also predicts the absolute level well. The new timings alone cannot select a unique orbit.
plot:
  mode: timeseries
  x_label: Calculated eclipse time (BTJD)
  y_label: Observed or predicted timing offset (s)
  series:
  - label: Primary
    color: '#036e93'
    style: points
    points:
    - - 3611.119856682
      - -119.569
    - - 3613.577809527
      - -99.273
    - - 3618.493715217
      - -106.841
    - - 3620.951668062
      - -111.69
    - - 3625.867573751
      - -71.877
    - - 3630.783479441
      - -89.809
    - - 3633.241432286
      - -89.98
    - - 3635.699385131
      - -90.191
  - label: Secondary
    color: '#bf480f'
    style: points
    points:
    - - 3612.348833105
      - -89.537
    - - 3614.80678595
      - -95.658
    - - 3619.722691639
      - -73.631
    - - 3622.180644484
      - -100.982
    - - 3624.638597329
      - -105.63
    - - 3632.012455864
      - -93.656
    - - 3634.470408708
      - -85.916
  - label: Orbit prediction
    color: '#788390'
    style: points
    points:
    - - 3611.119856682
      - -94.431
    - - 3612.348833105
      - -87.505
    - - 3613.577809527
      - -94.166
    - - 3614.80678595
      - -87.227
    - - 3618.493715217
      - -93.663
    - - 3619.722691639
      - -86.698
    - - 3620.951668062
      - -93.424
    - - 3622.180644484
      - -86.447
    - - 3624.638597329
      - -86.205
    - - 3625.867573751
      - -92.975
    - - 3630.783479441
      - -92.562
    - - 3632.012455864
      - -85.533
    - - 3633.241432286
      - -92.369
    - - 3634.470408708
      - -85.327
    - - 3635.699385131
      - -92.185
evidence:
- label: Sector 85
  value: 8 primary and 7 secondary times
- label: Median absolute timing error
  value: 8.43 s with the orbit term, 168.34 s with two linear clocks
- label: Local comparison
  value: 10.07 s using the preceding sector medians
reproduce:
  command: python3 -B findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/recover.py
  files:
  - path: findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/METHODS.md
    label: Observing clock, timing fit and controls
  - path: findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/clocks.csv
    label: Clock comparison by sector and cadence range
  - path: findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/inputs.json
    label: Source product identifiers and download URLs
  - path: findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/predicted.csv
    label: Predicted and measured eclipse timings
  - path: findings/followups/tic-345216299-gaia-dr4-1997600598028502400-triple/code/sector-85-recovery/recover.py
    label: Verify the summaries or repeat the full timing extraction
  data_inputs: Project Aletheia timing table, NASA TESS full-frame images, MIT QLP v01, JPL Horizons and ESA Gaia DR4. See inputs.json.
---

## Checking the clock

Project Aletheia excluded the original Quick-Look Pipeline (QLP) timestamps for this sector. We checked that decision by comparing the target’s v01 QLP file with the corresponding TESS full-frame cutout. We removed the cutout time correction, then projected the JPL Horizons barycentric spacecraft position toward the Gaia coordinates in the same reference frame.

QLP minus reconstructed times are about +2 seconds in Sector 84 and the first part of Sector 85. From cadence 1035065 in Sector 85 the difference ranges from −139 to −117 seconds. This supports excluding the unadjusted times.

## Recovering Sector 85

From full-frame photometry we timed eight primary and seven secondary eclipses by matching the eclipse wings. The median absolute difference from the orbital prediction is 9.1 and 8.4 seconds respectively. Across all 15 events the median absolute errors are 8.43 seconds with the shared orbit term and 168.34 seconds with two linear clocks.

A simpler local predictor, carrying forward the primary and secondary medians from Sector 84, gives 10.07 seconds. After fitting separate zero points for the two types within Sector 85, the orbital and linear models give residual RMS values of 12.00 and 13.16 seconds. Most of the separation comes from the absolute timing level. The new measurements support that level without uniquely identifying the longer orbit.

## Scope and reproduction

The [MIT advisory](https://tess.mit.edu/qlp/) describes sectors 74–79. Our measurements apply only to these target files. They do not identify a software cause or establish a sector-wide error.

The primary and secondary timing series use the same TESS exposures as the corresponding QLP products. Our orbit and linear benchmarks use Project Aletheia’s original timing table, excluding the recovered sector. We fit separate linear clocks with and without a shared timing term fixed in shape by the Gaia orbit. No parameters were refit on the recovered events for the absolute-error comparison. The within-sector trend test subtracts a separate offset for each eclipse type.

Run the attached Python script for the offline tables. Add `--download` to repeat the extraction using the software listed in METHODS.md. Credits to NASA TESS, MIT QLP, MAST, JPL Horizons, ESA Gaia and DPAC.
