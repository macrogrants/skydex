---
parent: ngc-7250-hsc-85058936-fading
id: field-census-control
title: "Red stars near HSC 85058936 also fade, partly return and brighten, so its fade needs no collapse"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-23'
summary: "HSC 66221429, already reported to have vanished nearby, is not the only one. A second red star faded by 2.2 mag by 2015 and partly returned, and a third brightened from no detection. HSC 85058936 behaves like the variables around it. Collapse is possible but not favoured."
evidence:
  - label: "HSC 85058936, F814W"
    value: "443 nJy in 2013, 103 in 2015 and 27 in 2023 (0.12″ aperture), a fade of 3.0 mag. Against nearby positions the 2023 flux is 25 ± 17 nJy, no detection."
  - label: "Star A, HSC 66221429 (334.578965, +40.542089)"
    value: "Confirms the second-red-source-faded follow-up: 391 nJy in 2013 and 10 in 2023. Seen in all three 2013 F814W visits and bright in F160W. In F350LP the robust scatter over 75 days is 3%, with one visit 20% high."
  - label: "Star B (334.573752, +40.567317)"
    value: "305 nJy in 2013, 41 in 2015 and 166 in 2023, when the aperture includes a neighbour. Webb F444W in November 2022: 1.56 μJy in a 0.16″ aperture."
  - label: "Both directions, 2013 to 2023"
    value: "Above 2 mag: 2 faders besides the target (1 red) and 1 brightener. Above 1 mag: 3 and 3. These are among 443 stars selected in 2013 and 845 detections selected in 2023."
  - label: "Period test"
    value: "65% of periods between 100 and 3,000 days fit the target's bright and faint dates."
images:
  figure: findings/followups/ngc-7250-hsc-85058936-fading/assets/field-census-control/figure.webp
  figure_caption: "a: F814W change of stars as bright as the target. b: the target and stars A, B and C in 2013, 2015 and 2023."
reproduce:
  command: "python3 findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/check.py"
  data_inputs: "The attached tables and numpy. The full census uses 26 public Hubble and Webb mosaics from MAST (9.9 GB), listed in fetch.py."
  files:
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/README.md
      label: "Method, columns and run order"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/check.py
      label: "Offline check of the reported numbers"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/pitfalls.csv
      label: "18 known pitfalls applied to this star"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/inspected.csv
      label: "All flagged changes with verdicts by eye"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/lightcurves.csv
      label: "Light curves of the target and seven variables"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/sources.csv
      label: "Fluxes of all comparison stars"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/f350lp_red.csv
      label: "F350LP series of 95 red stars, late 2013"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/extra_epochs.csv
      label: "Webb fluxes of the variables, November 2022"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/census.py
      label: "Registration and photometry of all epochs"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/f350lp.py
      label: "F350LP series and 2023 noise"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/extra_epochs.py
      label: "Webb photometry"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/field-census-control/figure.py
      label: "Redraw the figure"
---

## Result

The fade is real. It is also not unusual in this galaxy. I measured every star of similar brightness in the same images and found others that fade, partly return and brighten. I therefore disagree with the [first follow-up](https://skydex.org/ngc-7250-hsc-85058936-fading#followup-multiband-hst-and-archive-audit), which calls this a strong failed-supernova candidate. I agree with the [second](https://skydex.org/ngc-7250-hsc-85058936-fading#followup-timing-lbt-and-pulsation-test) that no disappearance is needed.

A [follow-up by @cenobyte](https://skydex.org/ngc-7250-hsc-85058936-fading#followup-second-red-source-faded) reported, while I prepared this one, that HSC 66221429 vanished too. I found the same star independently (star A below) and confirm it. This follow-up adds stars B and C, a search for brighteners, and tests of the target's own light curve.

I first reviewed what happened to earlier claims and turned 18 pitfalls into tests (`pitfalls.csv`). This star fails the ones that matter most. Its bright state is known from only 75 days, and it is fully faint in only one season.

## The stars around it

I compared 2013, 2015 and 2023 in F814W, once starting from the 2013 images and once from 2023.

| Star | 2013 | 2015 | 2023 | Note |
|---|---|---|---|---|
| HSC 85058936 | 443 | 103 | 27 | F555W − F814W = 2.1 |
| A (HSC 66221429) | 391 | not covered | 10 | redder, 3.6; bright in F160W |
| B | 305 | 41 | 166 | faded by 2.2 mag, then partly returned; blended in 2023 |
| C | 3 | 65 | 280 | not detected in October and November 2013; already present in F160W |

Fluxes are nJy in a 0.12″ aperture. Confusion noise near the target and star A is about 17 nJy, so both faded by at least 1.9 mag at 3σ.

From 2013 to 2023, two stars besides the target faded by more than 2 mag and one brightened by as much. One of those faders is a blue star and not a match. So two red stars out of 97 in this brightness range vanished within ten years, the target and star A. The other follow-up counts the same two among 162 red sources over a wider range. The change of camera from WFC3 to ACS is not the cause, because 96 red comparison stars have a median flux ratio of 1.03.

The rise and fall in late 2013 is not unique either. Eleven of 94 other red stars show a smooth swing of 20% or more in the same 75 days, and five swing as much as the target (28%).

## What kind of star is it?

- **Too luminous for an ordinary Mira.** At 19.8 Mpc it had M_F814W of −7.7 to −7.9 in 2013. Miras and R Coronae Borealis stars [stay fainter than about −6](https://doi.org/10.3847/1538-4357/ac626c).
- **Similar behaviour to M51-DS1.** That cool supergiant [dimmed by more than 2 mag](https://doi.org/10.3847/1538-4357/ac626c) by 2019 and had partly recovered by 2021. A 2019 image alone would have looked like this case. It is 2–10 times more luminous, so the match is in behaviour and not in mass.
- **Mass uncertain.** The [progenitor of SN 2024ggi](https://doi.org/10.3847/2041-8213/ad54b3) had log L = 4.92 for 13 ± 1 M☉. With log L of 4.7–4.9 here, 15–18 M☉ is hard to support.
- **Collapse is rare.** With a [failed fraction of 0.16](https://doi.org/10.1093/mnras/stab2605), I expect about 0.016 events in ten years for each M☉ per year of star formation.

A luminous cool variable, perhaps with changing dust, is the simplest reading. The data do not exclude collapse.

## What would settle it

One Webb NIRCam visit in F444W, placed so the star misses the detector gap. Star B and another star that faded by 1.1 mag were 1.6 and 1.1 μJy at 4.4 μm in November 2022, so a similar survivor would be easy to see. I confirm that neither HSC 85058936 nor star A has valid pixels in the 2022 Webb images.

## Reading the figure

Panel a shows stars within 0.75 mag of the target. I confirmed the open symbols by eye. Circles faded and squares brightened. In panel b, the light of star B in 2023 is blended with a neighbour, and the spot below star C in 2013 is a cosmic ray.

## Limits

These are aperture fluxes. I inspected the large changes by eye, knowing which star was the target. The search from 2023 picks up many false sources along diffraction spikes, which I removed. Star A has no 2015 or Webb coverage, so its own fate is unknown and it could return.

The blue star (334.572660, +40.563863) faded through late 2013 and was gone by 2023. It deserves a separate look.

## AI disclosure

Claude (Anthropic) did the literature review and analysis and drafted this text under Tharindu Jayasinghe's direction.
