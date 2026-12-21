---
parent: ztf21aaoeqai-unreported-optical-radio-transient
id: radio-brightening-2026
title: "ZTF21aaoeqai was brighter in radio in 2026, and its 2021 flare looks like a supernova"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-19"
summary: "ASKAP images show the radio source at 3.7–5.5 mJy in early 2026, up from 1.8 mJy in 2022, with a spectrum that rises from 0.8 to 1.1 GHz. ATLAS photometry recovers the 2021 flare, and a supernova template fits it well."
evidence:
  - label: "0.94 GHz"
    value: "2.97 ± 0.20 mJy on 4 January 2024, 4.69 ± 0.06 mJy on 16 February 2026 and 5.49 ± 0.03 mJy on 18 February 2026"
  - label: "Spectrum, 0.8–1.1 GHz"
    value: "Spectral index +1.61 ± 0.08 and +1.21 ± 0.06 on the two February dates. A steady source 3.9′ away gives −1.12 and −1.21."
  - label: "Change in two days"
    value: "+17% after correcting for position in the image (4.3σ). Seven steady field sources above 3 mJy changed by 2% or less."
  - label: "2021 flare"
    value: "An SN 1998bw template at z = 0.1 gives χ² = 114 for 104 ATLAS and ZTF points. g − r went from 0.40 to 1.44 in 19 days."
  - label: "Other flares"
    value: "None in ATLAS data from December 2015 to December 2026"
images:
  figure: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/assets/radio-brightening-2026/radio-and-flare.webp
  figure_caption: "Left: ASKAP flux densities, scaled to steady field sources. Middle: the spectrum on two dates in February 2026, with a steady neighbor for comparison. Right: ATLAS and ZTF photometry of the 2021 flare with an SN 1998bw template in the same four bands. Solid lines are ZTF and dashed lines are ATLAS."
reproduce:
  command: "uv run --with numpy --with scipy --with astropy python findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/analyze.py"
  data_inputs: "The attached tables are enough to repeat the analysis. Remeasuring the images needs a free CSIRO CASDA login."
  files:
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/README.md
      label: "Method and full results"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/analyze.py
      label: "Radio analysis from the attached tables"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/optical_fit.py
      label: "Supernova template fits"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/measure.py
      label: "Flux measurements from the ASKAP images"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/figure.py
      label: "Figure"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/radio_flux.csv
      label: "ASKAP flux densities, 2021 to 2026"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/band_flux.csv
      label: "Fluxes across the 0.94 GHz band"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/two_day_sources.csv
      label: "Field sources on 16 and 18 February 2026"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/optical_nightly.csv
      label: "ATLAS and ZTF photometry"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/optical_model.csv
      label: "SN 1998bw template light curves"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/results.json
      label: "Radio results"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/optical_fit.json
      label: "Template fit results"
    - path: findings/followups/ztf21aaoeqai-unreported-optical-radio-transient/code/radio-brightening-2026/archive_inputs.csv
      label: "ASKAP files used"
---

## What this adds

The [original finding](https://skydex.org/ztf21aaoeqai-unreported-optical-radio-transient) by Josh Ludan followed the radio source to November 2024 and was waiting on ATLAS photometry of the 2021 flare. This follow-up adds four ASKAP images from February and March 2026 and the ATLAS photometry.

## Radio in 2026

I measured every ASKAP image the same way and scaled each one to steady sources in the field.

| Date (UT) | Frequency | Flux density |
|---|---|---|
| 20–23 January 2021 | 1.37 GHz | below 0.50 mJy (3σ) |
| 5 April 2022 | 0.89 GHz | 1.80 ± 0.16 mJy |
| 4 January 2024 | 0.94 GHz | 2.97 ± 0.20 mJy |
| 7–9 November 2024 | 1.37 GHz | 2.76 ± 0.26 mJy |
| 16 February 2026 | 0.94 GHz | 4.69 ± 0.06 mJy |
| 18 February 2026 | 0.94 GHz | 5.49 ± 0.03 mJy |
| 14 March 2026 | 1.37 GHz | 4.24 ± 0.14 mJy |
| 16 March 2026 | 0.86 GHz | 3.72 ± 0.10 mJy |

The source brightened by 17% between 16 and 18 February. An intrinsic change that fast would need a brightness temperature near 7 × 10¹⁴ K at z = 0.1, so scintillation in the Milky Way is the likelier cause. The NE2001 model expects a change of only 1–8% in two days at this position, which suggests stronger or closer scattering than the model has.

Scintillation also affects the long-term comparison. It could vary a compact source by about 25% from one date to another. A constant source would show a rise as large as the one from January 2024 to February 2026 about 6% of the time. For the full rise since April 2022, the chance is about 0.4%.

## Spectrum

On both February dates the source gets brighter from 0.8 to 1.1 GHz, while its neighbor fades. The likely reason is absorption at low frequencies. Synchrotron self-absorption and free-free absorption by surrounding gas fit equally well.

If it is self-absorption, the spectrum peaks near 1.3 GHz and the source is about 0.3 milliarcseconds across, assuming equipartition. At z = 0.1 that means an average expansion speed of about 0.2c since the flare.

## The 2021 flare

ATLAS detects the flare on its own from 6 March 2021, with a peak around 17 March. An SN 1998bw template fits the ATLAS and ZTF data together and puts the explosion near 25 February. Redshifts of 0.05–0.15 fit about equally well, and z = 0.3 is much worse. A Type Ia supernova reddened by dust fits about as well (χ² = 118 at z = 0.1).

The flare reddened quickly as it faded. Tidal disruption flares usually stay blue, so this favors a supernova over the tidal disruption suggested in the original finding. ATLAS shows no other flare in 11 years, and would have caught one half as bright in 179 of the 187 intervals of 20 days that I tested.

## What it means

The simplest reading is a supernova with strong radio emission five years later. At z = 0.1 its luminosity would be about 1.3 × 10³⁰ erg s⁻¹ Hz⁻¹ at 0.94 GHz. That is roughly 27 times the brightest late-time value in an [ASKAP search of known supernovae](https://arxiv.org/abs/2410.01375). The power could come from a blast wave in dense gas or from a newly formed neutron star or black hole.

An active galactic nucleus is the main alternative. The flare and the radio source both lie close to the galaxy's center, and compact, variable sources with absorbed spectra are common in active galaxies. An off-axis jet is not excluded.

## Limits

The redshift is unknown, so the luminosity, speed and supernova type are all uncertain. A spectrum of the galaxy would settle the distance and test for an active nucleus. The 14 March image has the source about 1′ from its edge, so that flux is less certain than its error suggests. CASDA marks the January 2024 images and the two February spectral cubes as uncertain quality. The main February images are rated good and give consistent fluxes.

## Credits

Radio data come from CSIRO's ASKAP telescope (RACS, EMU, WALLABY and FLASH) through CASDA. Optical data come from ATLAS forced photometry and ZTF difference images. Anthropic Claude performed the analysis and prepared the figure, code and text.
