---
parent: tic-353151196-gaia-dr4-4515264384911734016-triple
id: sector-80-recovery
title: DM Sge has 14 recoverable TESS Sector 80 eclipse times with a shared delay
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: Six primary and eight secondary eclipses in Sector 80 arrive about 34 seconds later than the prediction with an orbit term. The trend within the sector follows the model more closely than its absolute timing does.
plot:
  mode: timeseries
  x_label: Calculated eclipse time (BTJD)
  y_label: Observed or predicted timing offset (s)
  series:
  - label: Primary
    color: '#036e93'
    style: points
    points:
    - - 3482.281344633
      - 296.464
    - - 3490.607297801
      - 253.287
    - - 3496.157933247
      - 222.401
    - - 3498.933250969
      - 214.543
    - - 3501.708568692
      - 206.8
    - - 3504.483886415
      - 185.499
  - label: Secondary
    color: '#bf480f'
    style: points
    points:
    - - 3480.893685771
      - 307.018
    - - 3483.669003494
      - 293.607
    - - 3489.21963894
      - 270.914
    - - 3491.994956662
      - 262.018
    - - 3494.770274385
      - 240.24
    - - 3497.545592108
      - 232.77
    - - 3503.096227554
      - 212.758
    - - 3505.871545276
      - 185.426
  - label: Orbit prediction
    color: '#788390'
    style: points
    points:
    - - 3480.893685771
      - 275.86
    - - 3482.281344633
      - 259.209
    - - 3483.669003494
      - 261.952
    - - 3489.21963894
      - 234.014
    - - 3490.607297801
      - 217.474
    - - 3491.994956662
      - 220.616
    - - 3494.770274385
      - 208.002
    - - 3496.157933247
      - 192.298
    - - 3497.545592108
      - 196.446
    - - 3498.933250969
      - 181.355
    - - 3501.708568692
      - 171.814
    - - 3503.096227554
      - 177.427
    - - 3504.483886415
      - 163.852
    - - 3505.871545276
      - 170.315
evidence:
- label: Sector 80 median lag
  value: 34.1 s primary and 33.8 s secondary
- label: Within-sector trend
  value: −4.70 s/day measured, −4.31 predicted with the orbit term
- label: Sector 81 check
  value: −0.66 s/day measured, +0.88 predicted with the orbit term
reproduce:
  command: python3 -B findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/recover.py
  files:
  - path: findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/METHODS.md
    label: Observing clock, timing fit and controls
  - path: findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/clocks.csv
    label: Clock comparison by sector and cadence range
  - path: findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/inputs.json
    label: Source product identifiers and download URLs
  - path: findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/predicted.csv
    label: Predicted and measured eclipse timings
  - path: findings/followups/tic-353151196-gaia-dr4-4515264384911734016-triple/code/sector-80-recovery/recover.py
    label: Verify the summaries or repeat the full timing extraction
  data_inputs: Project Aletheia timing table, NASA TESS full-frame images, MIT QLP v01, JPL Horizons and ESA Gaia DR4. See inputs.json.
---

## Checking the clock

Project Aletheia excluded the original Quick-Look Pipeline (QLP) timestamps for this sector. We checked that decision by comparing the target’s v01 QLP file with the corresponding TESS full-frame cutout. We removed the cutout time correction, then projected the JPL Horizons barycentric spacecraft position toward the Gaia coordinates in the same reference frame.

QLP minus reconstructed times range from +95.8 to +103.9 seconds in Sector 80, compared with about +1.94 seconds in Sector 81. This supports excluding the original Sector 80 clock.

## Recovering Sector 80

After reconstructing the times, we measured six primary and eight secondary eclipses by matching the eclipse wings in full-frame photometry. Their median delays relative to the prediction with the orbit term are 34.1 and 33.8 seconds respectively. Widening the aperture from 1.5 to 2.2 pixels gives 32.0 and 32.8 seconds. The pooled median absolute errors are 34.09 seconds for the orbital prediction and 37.44 seconds for the two linear clocks.

With a free zero point for each eclipse type the Sector 80 timing slope is −4.70 s/day, compared with −4.31 for the orbit model and +0.07 for the linear model. The adjacent Sector 81 control overlaps the parent data and gives −0.66 versus +0.88 s/day for the orbital prediction. The Sector 80 trend is interesting, but the offset and control mismatch remain unexplained.

## Scope and reproduction

The [MIT advisory](https://tess.mit.edu/qlp/) describes sectors 74–79. Our measurements apply only to these target files. They do not identify a software cause or establish a sector-wide error.

The primary and secondary timing series use the same TESS exposures as the corresponding QLP products. Our orbit and linear benchmarks use Project Aletheia’s original timing table, excluding the recovered sector. We fit separate linear clocks with and without a shared timing term fixed in shape by the Gaia orbit. No parameters were refit on the recovered events for the absolute-error comparison. The within-sector trend test subtracts a separate offset for each eclipse type.

Run the attached Python script for the offline tables. Add `--download` to repeat the extraction using the software listed in METHODS.md. Credits to NASA TESS, MIT QLP, MAST, JPL Horizons, ESA Gaia and DPAC.
