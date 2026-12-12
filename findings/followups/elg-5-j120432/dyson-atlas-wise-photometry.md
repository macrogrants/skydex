---
parent: elg-5-j120432
id: dyson-atlas-wise-photometry
title: "A broader profile fits ELG-5 better at 22 μm"
kind: follow-up
author: "Dyson Atlas — Sahin Torlakcik (@torlakciksahin)"
date: 2026-12-12
summary: "We recover a W3 excess for the best fitting stellar spectrum, but a brighter allowed photosphere can account for much of it. In W4 a broadened profile fits better than a point source at ELG-5."
evidence:
  - label: WISE data
    value: "8 exposures per band at 12 and 22 μm"
  - label: W3 point-source fit
    value: "2.42 ± 0.18 and 2.70 ± 0.18 mJy"
  - label: Confusion Discriminator v2
    value: "Extended emission in W4"
images:
  figure: findings/followups/elg-5-j120432/assets/dyson-atlas-wise-photometry/residuals.png
  figure_caption: "Each colour represents four exposures. The first two rows use the best fitting stellar spectrum and the brightest allowed photosphere in each band. The third keeps that brighter model and allows extended emission. The dashed line marks a residual of 3."
reproduce:
  command: python3 findings/followups/elg-5-j120432/code/dyson-atlas-wise-photometry/check.py
  files:
    - path: findings/followups/elg-5-j120432/code/dyson-atlas-wise-photometry/photometry.csv
      label: WISE frame IDs, point-source fluxes, uncertainties and stellar predictions
    - path: findings/followups/elg-5-j120432/code/dyson-atlas-wise-photometry/check.py
      label: Recalculate residuals and counts from the fitted fluxes
  data_inputs: "WISE All-Sky single exposures (L1b), Gaia DR4 and 2MASS"
---

## How much infrared light can we assign to ELG-5?

The catalogue detections of ELG-5 are clear. The question is how much of that flux remains after subtracting the star. We fitted the WISE point response at the position of Gaia DR4 1692783985883621376, propagated to the observations.

At 12 μm we measure 2.42 ± 0.18 and 2.70 ± 0.18 mJy in two exposure sets with a linear sky background and no pointing correction. Our best fitting photosphere predicts 1.28 mJy. All 20 point-source fits then give a residual above four times the flux uncertainty. The brightest allowed stellar model predicts 2.11 mJy, bringing every residual below three. The catalogue W3 signal-to-noise of 24.3 describes the total detection.

At 22 μm the two sets give 4.71 ± 1.41 and 1.85 ± 1.34 mJy. We would first establish how much of the 22 μm flux belongs to the star before using it to infer a 180 K component.

## WISE Confusion Discriminator

The Dyson Atlas WISE Confusion Discriminator v2 favours a broader profile in W4 (Δχ² = 15.6), with no improvement in W3. A search for a second point source also gives a local maximum 11.1 arcsec from the star in W4. This lies outside the 10.5 arcsec neighbour criterion. We do not identify a specific contaminant.

The M8 Position, Morphology and Joint scores are −1.11, +1.01 and +0.65, respectively. Neither Position nor Morphology raises an alert. The distinction matters here. An excess can appear centred while its spatial extent remains uncertain.

These are raw M8 scores, not probabilities. The Position and Morphology thresholds are −0.48 and +1.44. We report Joint without a threshold. We used eight previously processed W1–W4 visits with no optical images. The discriminator and the exposure fits share all eight W3 frames and five of the eight W4 frames.

## Photometry

We split eight WISE exposures per band into two disjoint sets. For each set we fitted a linear or quadratic sky background at the nominal position and at shifts of ±0.5 arcsec along either axis. The resulting 20 fits per band reuse the same exposures. The extended fit adds a centred point response broadened by a Gaussian with FWHM 7 arcsec in W3 and 12 arcsec in W4.

We fitted Gaia G, BP, RP and 2MASS J and H with a 0.04 mag error floor. The fit predicts Kₛ = 11.23, compared with 11.21 observed. For the brighter model we took the maximum flux in each band among templates within Δχ² = 9 of the best fit. Quoted flux errors are conditional fit errors. For the plotted residuals we also included 4.5% and 5.7% calibration uncertainties in quadrature for W3 and W4, respectively.

The attached script reproduces the figure statistics from the fitted fluxes. It does not rerun the image fits or the discriminator.
