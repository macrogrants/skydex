---
parent: tic-220598107-vultur-confirmation
id: sector30-pixel-audit
title: Sector 30 pixel fits favor TIC 220598107 in both halves of the dip
kind: follow-up
author: Logan Jacobs (@thelifeoflogn)
date: 2026-12-13
summary: The missing light at BTJD 2138.199 centers 0.15 pixel from TIC 220598107 and 0.85 from TIC 220598108. Both halves favor the faint star. A small offset remains unresolved.
evidence:
  - label: Missing light
    value: "39 event cadences in 144 clean exposures, TESS Sector 30 camera 3 CCD 1"
  - label: Controls
    value: "0/22 off-event windows matched the amplitude. All 22 bright-blend injections localized nearer TIC 220598108."
images:
  figure: findings/followups/tic-220598107-vultur-confirmation/assets/sector30-pixel-audit/pixels.png
  figure_caption: "Independent intensity scales. The plus marks the Gaussian center in each panel. The square and circle show Gaia positions propagated to 2020.79."
reproduce:
  command: python3 findings/followups/tic-220598107-vultur-confirmation/code/sector30-pixel-audit/audit.py
  data_inputs: "MAST TESSCut s0030-3-1, 15x15 at 58.813865, -44.223788 deg. VizieR I/355/gaiadr3 within 65 arcsec and IV/39/tic82 within 30 arcsec."
  files:
    - path: findings/followups/tic-220598107-vultur-confirmation/code/sector30-pixel-audit/audit.py
      label: Pixel regression, centroid fits and injection tests
    - path: findings/followups/tic-220598107-vultur-confirmation/code/sector30-pixel-audit/controls.csv
      label: Event and matched windows
---

## Findings

Gilang Adam recovered the dip in the QLP light curve of TIC 220598108. I tested the source assignment from [minimumnz's original report](https://skydex.org/tic-220598107-eclipse) with a separate extraction and fit to the same TESS exposures. This is one event.

I removed the median outer border from each finite, quality-zero frame. Within half a day of BTJD 2138.199, I fitted a linear baseline and a fixed trapezoid (0.271 d total, 0.059 d flat, from the original report) to each pixel. A circular Gaussian of fixed width σ = 0.78 pixel plus a constant on the central 5 × 5 region gave these zero-based centers.

| Measurement | Column | Row |
|---|---:|---:|
| TIC 220598107, Gaia DR3 4835648428107203200 | 7.185 | 7.384 |
| TIC 220598108, Gaia DR3 4835645477466304256 | 6.264 | 7.730 |
| Baseline | 6.212 | 7.744 |
| Missing light | 7.035 | 7.382 |
| First half with both flanks | 7.012 | 7.373 |
| Second half with both flanks | 7.048 | 7.389 |

The other five Gaia positions are at least 1.38 pixels from the fitted loss. In 1,000 six-cadence residual block resamples the marginal 95% ranges were 6.986–7.084 and 7.336–7.427. The faint star lies outside the column interval. These ranges omit image model and astrometric errors. Shifting the observed blend to the faint position and refitting also gives a smaller column bias (−0.046 pixel with cubic interpolation). Fitting a shifted blend directly along the pair axis favors 0.905 of the separation from bright to faint, with 0.906 and 0.910 for linear and fifth-order interpolation. The remaining offset is unresolved.

## Controls and limits

Of 3,681 clean frames, 144 entered the event window. At integer-day offsets from −22 to +5 excluding zero, 22 windows had at least 16 inner and 40 outer samples per side. Gaussian peak amplitude at the fixed faint position was 4.53 electrons/s versus −0.29 to +0.25 in controls. Injecting a 1.2% loss of each window's median blend recovered the bright side in 22/22 cases. These are local controls, not a survey false-alarm probability.

The data favor the faint star over the bright neighbor. An unresolved blend remains possible. I did not independently measure the intrinsic depth, orbital period or companion type.

## Reproduction

Run in a clean directory with Python 3.11, NumPy 2.4.6, SciPy 1.17.1, Astropy 8.0.3 and Matplotlib 3.11.2. The script downloads TESSCut, uses embedded Gaia positions and proper motions, and writes controls.csv and pixels.png. The FITS SHA-256 for this run was e20aec44dbde4615e49c3046b51c6d482395e981257fe1d8fc53bff0e35951fc.
