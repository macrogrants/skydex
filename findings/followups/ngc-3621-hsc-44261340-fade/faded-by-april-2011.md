---
parent: ngc-3621-hsc-44261340-fade
id: faded-by-april-2011
title: "HSC 44261340 had probably already faded by April 2011"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-19"
summary: "Archival near-infrared images from the CTIO 4 m telescope show no sign of the star on 14–16 April 2011. In Kₛ, a star at its January 2004 brightness is disfavored at 2.1–4.0σ. The fade probably happened between June 2004 and April 2011."
evidence:
  - label: "Data"
    value: "CTIO 4 m/NEWFIRM, 14–16 April 2011 UT. 23 exposures in Kₛ, 47 at 2.168 μm and 19 in J."
  - label: "Kₛ and 2.168 μm"
    value: "12–35% of the lost light was present, with uncertainties of 22–34%. Full 2004 brightness is 2.1–4.0σ away."
  - label: "Combined with J"
    value: "Full 2004 brightness is 2.5–4.8σ away. The range covers two published values of the star's 2004 J flux, 3.6 and 12.6 μJy."
  - label: "Comparison stars"
    value: "27 steady stars return 1.09 ± 0.05 of their expected light in Kₛ and 0.79 ± 0.12 in J."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/faded-by-april-2011/april-2011.webp
  figure_caption: "Kₛ images of a 12″ field, north up and east left. Gold marks point to the star's position. The third panel adds the star at its 2004 brightness to the April 2011 image to show what a detection would look like."
reproduce:
  command: "uv run --with numpy --with scipy python findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/measure.py"
  data_inputs: "The attached image tables are enough to repeat the measurement. The full rebuild uses 163 public files from the NOIRLab and ESO archives."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/README.md
      label: "Method, all results and how to repeat them"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/measure.py
      label: "Offline measurement and figure"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/build.py
      label: "Rebuild the images from the archives"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/results.csv
      label: "Measured light fractions"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/inputs.csv
      label: "Archive URLs and checksums"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/frames.csv
      label: "Frames used and alignment"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/ks2004.csv
      label: "VLT Kₛ image, January 2004"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/ks2011.csv
      label: "CTIO Kₛ and 2.168 μm image, April 2011"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/j2011.csv
      label: "CTIO J image, April 2011"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/ks2013.csv
      label: "VLT Kₛ image, January 2013"
---

## What this adds

[Earlier follow-ups](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-multiband-fade-and-dust-models) placed a single fade between June 2004, when Spitzer last saw the source bright, and January 2013, when it was faint in VLT Kₛ images. The CTIO 4 m telescope observed NGC 3621 in the near infrared on 14–16 April 2011. Those images cover the star and shorten the interval by about 1.7 years.

An [earlier check](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse) used 7 Kₛ frames from this run and could not reach the star's 2004 brightness. This analysis uses 23 Kₛ frames and 47 at 2.168 μm. It also subtracts a VLT image matched to the same blur, which removes most of the light from crowded neighbors.

## Was the star still there?

I compared the April 2011 images with VLT images from 2004 and 2013, matched to the same blur. In Kₛ and a narrow filter at 2.168 μm, 12–35% of the light that later went missing was present, with uncertainties of 22–34%. That is consistent with none. Full 2004 brightness lies 2.1–4.0σ away, depending on the VLT image and the flux method.

Short J exposures from 14 and 16 April also show no source. They are noisier and recover about 79% of the light of steady comparison stars. Their weight depends on the star's J flux in 2004, which earlier follow-ups give as [3.6 μJy](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse) and [12.6 μJy](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion). Combining J with Kₛ puts full brightness 2.5–4.8σ away across both values. The [full table](https://github.com/macrogrants/skydex/blob/main/findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/README.md) lists every combination.

## What it means

If there was one fade, it probably happened between 10 June 2004 and 14 April 2011. The star was also faint in January 2013 and December 2023. A single episode of obscuration would therefore have lasted at least 12.7 years.

The Swift X-ray observations in [James Guillochon's follow-up](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-plates-xray-host) began in August 2011. They probably constrain the source after it had faded.

## Limits

The evidence is strong but short of decisive. The star varied before it faded, so a temporary minimum in April 2011 is possible. A partial fade to about half the 2004 brightness is not excluded. These images do not show whether the star collapsed, merged or is hidden by dust.

## Credits

The data come from NOIRLab's CTIO 4 m telescope and NEWFIRM camera (program 2011A-0139) and the ESO VLT. Reference positions come from NASA/ESA Hubble and the VISTA Hemisphere Survey. Anthropic Claude performed the analysis and prepared the figure, code and text.
