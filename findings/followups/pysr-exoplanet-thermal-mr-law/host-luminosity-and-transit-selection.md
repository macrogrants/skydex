---
parent: pysr-exoplanet-thermal-mr-law
id: host-luminosity-and-transit-selection
title: The orbital-period term tracks host-star luminosity, and transit selection can produce part of it
kind: follow-up
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: At fixed insolation, orbital period is a stand-in for host-star luminosity (R² = 0.998). The law's accuracy survives every baseline tried here, but a transit-depth limit alone can produce up to about half of the period term.
reproduce:
  command: python3 findings/followups/pysr-exoplanet-thermal-mr-law/code/host-luminosity-and-transit-selection/host_luminosity_checks.py --data-csv ./exo_law_data/nasa_ps_dynamical.csv --out results.json
  files:
  - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/host-luminosity-and-transit-selection/host_luminosity_checks.py
    label: Kepler's-third-law decomposition, alternative models, freed constants, transit-depth mock
  - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/host-luminosity-and-transit-selection/results.json
    label: All numbers quoted here
  data_inputs: NASA Exoplanet Archive table downloaded by the finding's reproduce_exo_law.py (N = 1,019).
images:
  figure: findings/followups/pysr-exoplanet-thermal-mr-law/assets/host-luminosity-and-transit-selection/figure.webp
  figure_caption: Host-luminosity coefficient recovered from mock planets that have no stellar term, as a function of the transit depth limit, compared with the coefficient measured on the real planets.
evidence:
- label: log P from L*, S, M*
  value: R² = 0.998, coefficients +0.74, −0.74, −0.47
- label: Host-grouped CV RMSE
  value: law 0.0934 dex, insolation and L* instead of P 0.0935, insolation only 0.1083
- label: Generic sigmoid in mass plus insolation
  value: 0.1108 dex (CV), 0.1059 on 2022 and later against 0.0960 for the law
- label: Mock L* coefficient
  value: +0.040 at 200 ppm, +0.059 at 300 ppm, against +0.129 measured
---

## What the period term measures

The law contains both period $P$ and insolation $S$. Kepler's third law ties them together through the star, so $\log P$ is almost exactly a combination of host luminosity, insolation and stellar mass ($R^2 = 0.998$ on the 1,019 planets). Once $S$ is in the law, the period term says that planets of the same mass and insolation are larger around more luminous stars. Replacing $\log P$ with $\log S$ and $\log L_*$ gives the same accuracy (0.0935 against 0.0934 dex). Dropping either one costs 0.015 to 0.018 dex.

The page reads the positive period slope as consistent with envelope stripping. That reading is not specific, because the same slope is equally a statement about host stars.

## How much selection can explain

A small planet is harder to detect in transit around a large, luminous star, so the known planets around such stars are biased towards large radii. In a mock with the real stars, masses and periods and no stellar term in the true relation, a transit-depth limit produces a false luminosity coefficient of +0.040 at 200 ppm and +0.059 at 300 ppm. The measured value is +0.129. The shallowest real transits of planets below about $30\,M_\oplus$ (5th to 16th percentile) are 184 to 332 ppm deep. A single depth limit is a crude model of many surveys, so this is a rough upper estimate of up to about half.

Selection does not reproduce the improvement in fit. The law beats the insolation-only model by 0.0094 dex on the real planets and loses to it by 0.003 to 0.012 dex in every mock.

## What holds

The law beats every alternative tried here on BIC and on planets announced from 2022 onwards. Its built-in constants are also close to what the data choose when freed: ceiling 0.96 [0.92, 1.00] against 1, mass zero point 0.17 [−0.03, 0.30] against 0. The period zero point prefers 0.26 [0.08, 0.42] over 0. Freeing all three does not improve the later planets (0.0989 against 0.0960 dex).
