---
parent: ngc-3621-hsc-44261340-fade
id: faint-counterpart-and-motion
title: "A faint Hubble peak remains at HSC 44261340, and Webb favors that position over the northern star"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-19"
summary: "Both long 2023 Hubble exposures show a faint peak near the old position. Motion alone poorly explains the 32-fold fade. Webb favors the target over its neighbor, and a 2002 infrared detection adds evidence for earlier variability."
evidence:
  - label: "Hubble F814W"
    value: "3.12% of the 2003 aperture flux remained in 2023. The median for 29 nearby red comparison sources was 95.4%."
  - label: "ESO NTT/SOFI Kₛ"
    value: "Relative to a common 2013 baseline, the 2002 excess was 2.63 times the 2004 excess. Odd and even exposure splits gave 2.51 and 2.74."
  - label: "Webb MIRI"
    value: "All four F770W and six F2100W exposures favored the old position over the neighbor 0.285″ away. The 21 μm flux is sensitive to blending."
  - label: "Artificial sources"
    value: "At 7.7 μm, fits favored the target in 1,293 of 1,307 target injections and 8 of 1,307 neighbor injections."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/faint-counterpart-and-motion/counterpart.webp
  figure_caption: "Gold ticks mark the original position. The 2023 views suppress broad background structure and use a brighter display scale. The pink cross marks the northern neighbor."
  figures:
    - src: findings/followups/ngc-3621-hsc-44261340-fade/assets/faint-counterpart-and-motion/motion.webp
      caption: "A nearby comparison star recovers 96% of its flux when the aperture follows its shifted peak. HSC 44261340 has no similarly bright displaced counterpart within 3″."
reproduce:
  command: "python3 findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/check.py"
  data_inputs: "Attached tables for quick checks. Full reduction uses 66 additional public FITS files and the 130-file multiband reduction. See README.md."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/methods.md
      label: "Measurements, controls and limitations"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/README.md
      label: "How to repeat the reduction"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/check.py
      label: "Offline check of reported numbers"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/reduce.py
      label: "Full archival reduction"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/extra.csv
      label: "66 archive products and checksums"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/local_field.csv
      label: "Hubble field photometry"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/motion_candidates.csv
      label: "Objects tested for motion"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/residual.csv
      label: "Faint Hubble peak and local controls"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/ks02.csv
      label: "2002 infrared exposure splits"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/nearflux.csv
      label: "2004 near-infrared photometry"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/dithers.csv
      label: "Individual Webb exposures"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/webb_fits.csv
      label: "Webb mosaic fits"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/injections.csv
      label: "Artificial-source trials and coverage"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/tailcheck.csv
      label: "Spitzer fading tests"
---

## Is anything still there?

I revisited [Craig Vander Galien’s finding](https://doi.org/10.5281/zenodo.25269907) using the two 515-second Hubble exposures from separate visits on December 28, 2023. Both show a faint F814W peak. Their combined peak is 0.02″ from the 2003 position. At the assumed 6.64 Mpc, even 0.04″ spans 1.3 parsecs. The light could come from the original star, a companion, scattered light or a different source.

Four of 114 nearby comparison sources showed the largest apparent declines at their old positions. [Recentering on peaks](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/ngc-3621-hsc-44261340-fade/assets/faint-counterpart-and-motion/motion.webp) displaced by 0.14–0.22″ recovered 95–103% of their original light. Around HSC 44261340, no tested position within 3″ reached half its 2003 brightness. The brightest reached 38% and was already visible in 2003.

## Which star does Webb favor?

I registered the 2024 MIRI images to the 2023 Hubble field and fitted both positions using profiles built from nearby sources. At 7.7 μm the freely fitted peak lies 0.062″ from the target. Fixing it at the target gives 8.60 μJy. The 21 μm profile fit gives 30.98 μJy, compared with 23.75 μJy from [the earlier aperture measurement](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-multiband-fade-and-dust-models).

I tested 1,444 nearby patches of sky with artificial sources at each position. I excluded patches with incomplete coverage at either center or more than 20% of the fitting area missing. When I placed the source at the neighbor, the fit incorrectly favored the target in 8 of 1,307 usable trials at 7.7 μm (0.6%) and 99 of 1,374 at 21 μm (7.2%). These tests share sky structure and address only that pair. A closer star or dust knot remains possible.

## When did it fade?

Eighteen usable Kₛ frames from March 2002 show a bright excess within about 0.1″ of the target. Separate pointings give 2002-to-2004 excess ratios of 2.11 and 5.35, with much poorer image matching in the second. Earlier variability looks likely. The 2008 optical images do not reliably narrow the June 2004 to January 2013 interval for a possible single transition.

Spitzer weakly favors continued fading after 2014. Depending on the measurement method, 5–16 of 204 nearby positions showed a larger two-band change. The [companion analysis](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-dust-survival-predictions) tests what this means for survival.

## Credits

The data come from NASA/ESA Hubble, ESO, NASA Spitzer and NASA/ESA/CSA Webb. OpenAI Codex performed the reanalysis and prepared the figures, code and text.
