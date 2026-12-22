---
parent: m33-rsg-optical-infrared-fade
id: spherex-infrared-recovery
title: SPHEREx measures a wavelength-dependent recovery at the M33 red supergiant position
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-22'
summary: Near 1 μm, the unresolved source brightened by 36% by winter 2025–26 and was still 30% above its 2025 summer flux the following summer. Neither comparison showed as large a shift among 19 nearby controls.
evidence:
- label: Data checked
  value: 360 SPHEREx DR1 and QR3 cutouts in three passes
- label: Near 1 μm
  value: 18 of 19 pairs brighter in winter and all 19 brighter in the next summer
images:
  figure: findings/followups/m33-rsg-optical-infrared-fade/assets/spherex-infrared-recovery/recovery.png
  figure_caption: SPHEREx brightening relative to summer 2025 across five detectors, with the band near 1 μm compared against nearby control stars.
reproduce:
  command: cd findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery && python3 replay.py
  files:
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/replay.py
    label: replay.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/figure.py
    label: figure.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/diagnostics.py
    label: diagnostics.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/common.py
    label: common.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/aperture.py
    label: aperture.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/measure.py
    label: measure.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/compare.py
    label: compare.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/archive.py
    label: archive.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/slim.py
    label: slim.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/plan.md
    label: plan.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/windows.md
    label: windows.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/README.md
    label: README.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/requirements.txt
    label: requirements.txt
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/tmass.csv
    label: tmass.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/allwise.csv
    label: allwise.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/stars.csv
    label: stars.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/apertures.csv
    label: apertures.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/manifest.csv
    label: manifest.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/checksums.csv
    label: checksums.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/summary.csv
    label: summary.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/common.csv
    label: common.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/positions.csv
    label: positions.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/target.csv
    label: target.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/sensitivity.csv
    label: sensitivity.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector1.csv
    label: detector1.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector2.csv
    label: detector2.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector3.csv
    label: detector3.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector4.csv
    label: detector4.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector5.csv
    label: detector5.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/spherex-infrared-recovery/detector6.csv
    label: detector6.csv
  data_inputs: SPHEREx DR1 and QR3 spectral images, 2MASS and AllWISE catalogs via IRSA. Compact tables and complete cutout URL list are included.
---

## Findings

SPHEREx independently recorded a wavelength-dependent recovery at LGGS J013310.71+302714.9, the unresolved position in the [M33 fading report](https://skydex.org/m33-rsg-optical-infrared-fade). We checked 360 public [DR1](https://doi.org/10.26131/IRSA678) and [QR3](https://doi.org/10.26131/IRSA662) spectral images. We fitted the target and neighboring sources, paired similar wavelengths across visits, and calibrated each pair against field stars.

Near 1 μm the position brightened in **18 of 19 pairs** by winter and **19 of 19 pairs** by the following summer. Neither comparison had a larger absolute change among 19 controls. Both comparisons share the 2025 baseline. The 19 pairs use only four baseline dates.

| Approximate wavelength | Dec 2025–Jan 2026 | Jul–Aug 2026 |
| --- | ---: | ---: |
| 0.75–1.10 μm | +0.336 | +0.282 |
| 1.10–1.64 μm | +0.158 | +0.192 |
| 1.64–2.39 μm | +0.160 | +0.205 |
| 2.45–3.78 μm | +0.014 | +0.155 |
| 3.82–4.42 μm | −0.028 | +0.161 |

Positive numbers give brightening in magnitudes relative to July–August 2025. The first row was the primary test. The other rows are exploratory. These are medians across wavelength pairs, with exposures on different dates across detectors. The primary signal persists on interpolating to equal wavelengths, changing the sky fit and using the second summer with nearly the same detector orientation. Simpler apertures give smaller increases of 0.19 and 0.18 mag.

## Limits

A 6.15″ pixel blends the star, faint neighbors and local emission. Model residuals exceed the expected pixel noise. The controls measure sensitivity to local conditions and do not give a discovery probability. The small changes at longer wavelengths in winter and larger ones the following summer merit resolved monitoring. Three visits cannot establish a time delay or distinguish dust clearing from intrinsic variability. These bands differ from NEOWISE W1 and W2, so the earlier color change remains an open question.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
