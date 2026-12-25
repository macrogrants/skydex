---
parent: tno-2015-gd59-wide-companion-hst-cfht
id: mutual-orbit-elements
title: "2015 GD59: what is the companion’s orbit relative to the primary?"
kind: follow-up
author: "Maia K (@thunkii)"
date: "2026-12-25"
summary: "If bound, the brightness-based model gives a mutual semimajor axis of 106,354 km, eccentricity 0.35, ecliptic inclination 138° and period 27 years (medians). A slow unbound encounter still fits."
repo: https://github.com/Belzedar94/tno-2015-gd59-wide-companion-hst-cfht
evidence:
  - label: "Mutual semimajor axis"
    value: "106,354 km (95%: 82,873–193,557 km)"
  - label: "Eccentricity"
    value: "0.35 (0.07–0.68)"
  - label: "Inclination to the ecliptic"
    value: "138° (29–155°); 86% of bound draws retrograde"
  - label: "Mutual period"
    value: "27.3 years (15.1–72.1 years)"
reproduce:
  command: python3 findings/followups/tno-2015-gd59-wide-companion-hst-cfht/code/mutual-orbit-elements/elements.py
  files:
    - path: findings/followups/tno-2015-gd59-wide-companion-hst-cfht/code/mutual-orbit-elements/elements.py
      label: "Read published quantiles, convert two fitted states and verify the sky offsets"
  data_inputs: "Python 3.10+, NumPy; downloads only results.json and ephem_v3.json from the pinned public release."
---

## Two different orbits

In answer to K Ly: **3.20° is the inclination of GD59’s orbit around the Sun**. The companion’s motion relative to GD59 is more likely **retrograde** if the pair is bound. The **84,427 km** measured by Hubble is the separation projected onto the sky on one date, not the mutual semimajor axis.

## What the observations constrain

David Jiménez Alba’s [published results](https://github.com/Belzedar94/tno-2015-gd59-wide-companion-hst-cfht/blob/a8212155d8bcfe86ddca9317a48efdd5478d7dd9/bundle_p2_v3/outputs/results.json) give the following medians and central 95% intervals for **bound orbits only**. The two columns use the same five relative positions from three observing seasons, but different assumptions about the pair’s total mass.

| Mutual element | Mass estimated from brightness | Uniform prior in log mass |
|---|---:|---:|
| Semimajor axis, km | 106,354 (82,873–193,557) | 130,284 (87,109–207,189) |
| Eccentricity | 0.35 (0.07–0.68) | 0.74 (0.15–0.94) |
| Inclination to J2000 ecliptic | 138° (29–155°) | 146° (14–162°) |
| Period, years | 27.3 (15.1–72.1) | 15.2 (11.9–57.6) |
| Fraction retrograde | 86% | 80% |

These are separate summaries of 159,680 draws per model, **not one set of elements to propagate**. Both prograde and retrograde orbits fit. The percentages do **not** give the probability of binding: a slow unbound encounter also fits the astrometry.

## Two complete example solutions

For readers who need all six elements, these are the discovery analysis’s two individual optimized bound fits, **not** the medians above. I converted the secondary-minus-primary states to the J2000 ecliptic at the Hubble light-emission epoch, **JD 2459001.794739 TDB** (2020 June 1). Ω is the longitude of the ascending node, ω the argument of periapsis and M the mean anomaly at that epoch.

| Fit | a (km) | e | i | Ω | ω | M | Period (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Brightness prior | 110,644 | 0.0110 | 140.48° | 307.25° | 233.48° | 8.12° | 31.56 |
| Free mass | 96,284 | 0.5008 | 147.03° | 285.99° | 52.48° | 180.89° | 17.50 |

The digits identify the solutions, not their precision. For the nearly circular fit, ω and M separately are especially poorly determined. Projecting the unrounded elements back onto the sky reproduces the published astrometric χ² values of 0.610 and 0.474, respectively, before any mass penalty. This checks the conversion, not the detections or binding. No new measurements were added.

Source: [discovery report](https://github.com/Belzedar94/tno-2015-gd59-wide-companion-hst-cfht/blob/a8212155d8bcfe86ddca9317a48efdd5478d7dd9/bundle_p2_v3/REPORT.md), [archived release](https://doi.org/10.5281/zenodo.25617987). The script reads `orbit_summary` and converts `orbit.families.closed_mass_prior` and `closed_free_mass` using the [Hubble viewing geometry](https://github.com/Belzedar94/tno-2015-gd59-wide-companion-hst-cfht/blob/a8212155d8bcfe86ddca9317a48efdd5478d7dd9/bundle_p2_v3/data/ephem_v3.json).
