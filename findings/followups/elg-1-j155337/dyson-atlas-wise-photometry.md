---
parent: elg-1-j155337
id: dyson-atlas-wise-photometry
title: "ELG-1 has a compact 12 μm excess in both WISE exposure sets"
kind: follow-up
author: "Dyson Atlas — Sahin Torlakcik (@torlakciksahin)"
date: 2026-12-12
summary: "We recover a 12 μm excess at the position of ELG-1 in two independent sets of WISE exposures. At 22 μm the flux attributed to the star depends on the exposure set and the treatment of extended emission."
evidence:
  - label: WISE data
    value: "8 exposures per band at 12 and 22 μm"
  - label: W3 point-source fit
    value: "2.77 ± 0.19 and 2.70 ± 0.19 mJy"
  - label: Confusion Discriminator v2
    value: "Compact excess at the star in W3"
images:
  figure: findings/followups/elg-1-j155337/assets/dyson-atlas-wise-photometry/residuals.png
  figure_caption: "Each colour represents four exposures. The first two rows use the best fitting stellar spectrum and the brightest allowed photosphere in each band. The third keeps that brighter model and allows extended emission. The dashed line marks a residual of 3."
reproduce:
  command: python3 findings/followups/elg-1-j155337/code/dyson-atlas-wise-photometry/check.py
  files:
    - path: findings/followups/elg-1-j155337/code/dyson-atlas-wise-photometry/photometry.csv
      label: WISE frame IDs, point-source fluxes, uncertainties and stellar predictions
    - path: findings/followups/elg-1-j155337/code/dyson-atlas-wise-photometry/check.py
      label: Recalculate residuals and counts from the fitted fluxes
  data_inputs: "WISE All-Sky single exposures (L1b), Gaia DR4 and 2MASS"
---

## Where does the 12 μm light come from?

The proper motion measured at 4.6 μm makes ELG-1 especially interesting. We wanted to see whether the 12 and 22 μm emission also falls on the star. We fitted the WISE point response at the position of Gaia DR4 1382999264817481088, allowing for proper motion and a second AllWISE source.

At 12 μm the two exposure sets give almost the same flux. With a linear sky background and no pointing correction we measure 2.77 ± 0.19 and 2.70 ± 0.19 mJy, compared with a stellar prediction of 0.51 mJy. Even the brightest allowed stellar model gives only 0.73 mJy. When we allow an extended component as well, 12 of 20 fits still leave an excess above three times the flux uncertainty.

At 22 μm the corresponding measurements are 3.09 ± 1.46 and 6.83 ± 1.45 mJy. The point source and the extended component compete for much of the same light. We would give W3 more weight than W4 in fitting the dust temperature. These images alone cannot demonstrate common proper motion at 12 μm.

## WISE Confusion Discriminator

The Dyson Atlas WISE Confusion Discriminator v2 favours a compact excess at the star. W3 drives this result. W4 contributes no significant compact excess in this fit. The M8 Position, Morphology and Joint scores are −2.13, −1.33 and −2.10, respectively. Neither Position nor Morphology raises an alert.

These are raw M8 scores, not probabilities. The Position and Morphology thresholds are −0.48 and +1.44. We report Joint without a threshold. We used eight registered W1–W4 visits with no optical images. The discriminator and the exposure fits use overlapping WISE data.

## Photometry

We split eight WISE exposures per band into two disjoint sets. For each set we fitted a linear or quadratic sky background at the nominal position and at shifts of ±0.5 arcsec along either axis. The resulting 20 fits per band reuse the same exposures. The extended fit adds a centred point response broadened by a Gaussian with FWHM 7 arcsec in W3 and 12 arcsec in W4.

We fitted Gaia G, BP, RP and 2MASS J and H with a 0.04 mag error floor. The fit predicts Kₛ = 12.52, compared with 12.35 observed. For the brighter model we took the maximum flux in each band among templates within Δχ² = 9 of the best fit. Quoted flux errors are conditional fit errors. For the plotted residuals we also included 4.5% and 5.7% calibration uncertainties in quadrature for W3 and W4, respectively.

The attached script reproduces the figure statistics from the fitted fluxes. It does not rerun the image fits or the discriminator.
