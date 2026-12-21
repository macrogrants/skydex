---
parent: ngc-3621-hsc-44261340-fade
id: multiband-fade-and-dust-models
title: "HSC 44261340 faded across four bands. Its total luminosity remains uncertain"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-19"
summary: "A second reduction recovers a 3.77 mag Hubble fade, a much fainter Kₛ source on two nights in 2013, and fading in both Spitzer bands. Warm dust fits the Webb measurements. The inferred 4–8× decline in total luminosity depends on the model."
evidence:
  - label: "Hubble ACS F814W"
    value: "2003 to 2023, eight exposures. The target faded by 3.77 mag (32×). The neighbor 0.285″ north changed by 0.10 mag."
  - label: "VLT ISAAC Kₛ"
    value: "The aperture signal fell to 11% and 21% of its 2004 value on January 1 and 2, 2013. Local scatter was 13% and 9% of the 2004 signal, respectively."
  - label: "Spitzer IRAC"
    value: "42 mosaics over 21 dates. Both 2004 visits show positive residuals at 3.6 and 4.5 μm relative to the 2014–2019 median."
  - label: "Webb MIRI"
    value: "F770W and F2100W give 8.18 and 23.75 μJy with a mean sky background, or 8.69 and 23.97 μJy with a median background."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/multiband-fade-and-dust-models/archive.webp
  figure_caption: "Gold marks bracket the target. Each Hubble and VLT pair shares a display scale. The Spitzer panels show the 2004 mean minus the 2014–2019 median."
  figures:
    - src: findings/followups/ngc-3621-hsc-44261340-fade/assets/multiband-fade-and-dust-models/dust-models.png
      caption: "Two illustrative spectra pass through the same MIRI measurements. Their predicted 70 μm fluxes differ by a factor of about 62."
reproduce:
  command: "python3 findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/run.py --fetch"
  data_inputs: "Python 3.12, requirements.txt and gzip. The manifest lists 130 public FITS products from MAST, ESO and IRSA (2.57 GB uncompressed)."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/README.md
      label: "Methods, quick checks and full reproduction"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/quick_check.py
      label: "Verify the tables without downloading images"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/run.py
      label: "Download and remeasure the archive images"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/inputs.csv
      label: "Archive URLs, file sizes and SHA-256 checksums"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/acs.csv
      label: "Hubble target and neighbor photometry"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/ks.csv
      label: "Kₛ stacks and field calibration"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/injections.csv
      label: "Artificial-star recovery"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/irac1.csv
      label: "Spitzer 3.6 μm differences"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/irac2.csv
      label: "Spitzer 4.5 μm differences"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/miri.csv
      label: "Webb apertures and control fields"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/multiband-fade-and-dust-models/sed.py
      label: "Dust temperatures and integrated luminosities"
---

## What changed

Craig Vander Galien’s [original finding](https://doi.org/10.5281/zenodo.25269907) holds up. I remeasured the archival images at the reported position. I’m revising the interpretation in [my first follow-up](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse). The source faded substantially. Whether the star survived remains open.

## How much light remained?

Hubble apertures with radii of 1.6–3.1 pixels give fades of 3.61–4.06 mag. The 2.1-pixel result agrees closely with the original two-source fit.

I made two Kₛ stacks from the longer exposures in 2013, using 23 frames on January 1 and 15 frames on January 2. I scaled 0.30″ apertures using 20 field stars. I added artificial stars as bright as the 2004 source at 320 positions in each final stack, allowing for scatter in that scaling. All 320 measured brighter than the target on each night. This tests whether the bright source would still be visible. The weak residual could include the neighbor.

The archive contains a second usable 2004 Spitzer mosaic at 4.5 μm, bringing the count to 21 per band. On May 27 and June 10 the 1.5″ aperture differences were +4.77 and +7.80 μJy at 3.6 μm, and +6.53 and +5.01 μJy at 4.5 μm, before aperture correction. A steady source would subtract away. Low variability in the later images alone cannot exclude earlier pulsations.

The combined evidence suggests a change between June 2004 and January 2013 if both instruments trace the same event.

## What Webb can tell us

The 7.7 μm peak lies about 0.07″ from the Hubble position after local registration. The broader 21 μm image could include the neighbor. At 6.64 Mpc, the earlier MIRI values of 8.2 and 24.2 μJy give **297 K and 9,855 solar luminosities** for a single blackbody. A 39,000-solar-luminosity shell at that temperature would be about four times too bright. The two fluxes determine the temperature and normalization, leaving no independent point to test the assumed spectrum.

Dust blocking our view could intercept just a quarter of the light from a star still emitting 39,000 solar luminosities. Alternatively, the second figure shows how a 60 K component could carry additional power beyond 21 μm. This example would require a blackbody radius near 7,500 AU. Its physical feasibility needs testing. Neither example establishes that the star survived.

The most useful next observations are Hubble-registered Webb NIRCam imaging in F200W and F444W to separate the neighbor, plus repeat MIRI measurements in more bands.

## Data and analysis

NASA/ESA HST, ESO VLT, NASA Spitzer and NASA/ESA/CSA JWST supplied the archival data. OpenAI Codex performed the reanalysis and prepared the figures, code and text.
