---
parent: bd-61-1700
id: neowise-w2-phase
title: BD+61 1700 varies twice per orbit in NEOWISE W2 outside eclipse
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: At Samuel De Queiroz’s TESS period, 847 infrared measurements give a second-harmonic cosine coefficient of +24.5 mmag outside eclipse. The neighboring star shows little comparable modulation on the same frames.
images:
  figure: findings/followups/bd-61-1700/assets/neowise-w2-phase/NEOWISE.webp
  figure_caption: W2 measurements on matched frames after removing visit offsets and the fundamental. Lines show the fitted second harmonic. Shading marks excluded phases. Two extreme comparison points remain in the fit.
evidence:
- label: NEOWISE W2
  value: 847 measurements in 21 visits with eclipse windows removed
- label: Twice-orbital cosine
  value: +24.50 mmag, visit resampling percentiles +20.31 to +28.90
- label: 827 paired frames
  value: Target +24.76 mmag, TIC 219807735 +0.89 mmag
reproduce:
  command: python3 -B findings/followups/bd-61-1700/code/neowise-w2-phase/replay.py
  files:
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/analyze.py
    label: W2 phase fits, visit resampling and sensitivity checks
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/comparison.csv
    label: Comparison star measurements
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/figure.py
    label: Regenerate the figure with Matplotlib and Pillow
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/fits.csv
    label: Alternative fits
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/frequencies.csv
    label: Frequency aliases
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/methods.md
    label: Methods, assumptions and source credits
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/replay.py
    label: Reproduce the measurements and check the bundled data
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/retrieve.py
    label: Query the public IRSA archive
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/target.csv
    label: Target measurements
  - path: findings/followups/bd-61-1700/code/neowise-w2-phase/visits.csv
    label: Results by visit
  data_inputs: NASA NEOWISE-R Single Exposure Source Table from NASA/IPAC IRSA (10.26131/IRSA144). TESS clock from Samuel De Queiroz. See methods.md.
---

## An infrared test of the TESS modulation

Samuel De Queiroz measured a twice-orbital optical modulation in BD+61 1700. We find a similar pattern outside eclipse at 4.6 μm using NEOWISE W2 measurements from 2014–2024. We fixed the period and epoch at the parent values of 21.738665 days and BJD 2459669.2899.

## Measurement

Excluding phases within 0.06 cycles of each conjunction left 847 quality-selected unsaturated measurements in 21 visits. We fit an offset for each visit and sine and cosine terms at the orbital frequency and twice that frequency. The latter cosine coefficient is +24.50 millimagnitudes, with the fitted light brighter near quadrature. The sine coefficient is −1.26 millimagnitudes.

Resampling whole visits 5,000 times gave 2.5th and 97.5th percentiles of +20.31 and +28.90 millimagnitudes for the cosine term. These describe sampling sensitivity only. Adding the second harmonic improved the shape fit in 19 of 21 held-out visits, allowing each its own zero point.

## Checks and scope

For 827 matched frames, the target and nearby TIC 219807735 gave +24.76 and +0.89 millimagnitudes respectively. The target signal persists in both detector orientations, although the amplitudes differ. Strong seasonal aliases limit any independent period inference.

The order of the fitted infrared eclipse depths reverses when we include a third harmonic. We therefore report the broad modulation alone. The stellar temperatures, masses and individual eclipse depths remain open.

The offline replay uses NumPy and Astropy. The methods note includes the IRSA query procedure, cuts, comparison tests and data credits.
