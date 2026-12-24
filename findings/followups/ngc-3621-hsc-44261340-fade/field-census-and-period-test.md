---
parent: ngc-3621-hsc-44261340-fade
id: field-census-and-period-test
title: "Another NGC 3621 star fades almost as deeply as HSC 44261340, but it comes back"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-23'
summary: "One star fades by up to 3.8 mag, returns to nearly its 2003 brightness and fades again. The red-star census counts it as a fader because it averages three late visits. HSC 44261340 still stands out: no periodic light curve from 100 to 8,000 days fits its 15.9-year faint state."
evidence:
  - label: "Field census, ACS F814W, 2003 to December 2023"
    value: "The target faded by 3.90 mag in a 0.10″ aperture. Above 2 mag: 3 other faders and 2 brighteners. Above 3 mag: 0 and 1."
  - label: "Star A (169.566489, −32.776821)"
    value: "F814W 941 nJy in 2003, 68 in May 2023, 823 in December 2023 and 29 in January 2025. It is id 83182 in the red-star census. Webb in May 2025: 2.0, 3.6 and 4.2 μJy at 1.15, 2.0 and 4.4 μm."
  - label: "Period test"
    value: "7 bright epochs (1999–2004) and 30 faint epochs (2009–2025). None of 23,360 trial periods between 100 and 8,000 days separates them with one bright interval per cycle."
  - label: "Before the fade"
    value: "Kₛ fell by 0.8–1.3 mag from 2000 to 2004, so the star was already a large-amplitude variable."
  - label: "Base rate"
    value: "0.02–0.03 failed supernovae expected in this galaxy over the 20.9-year baseline. One of 68 red stars with more than one late date swings by more than 3 mag."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/field-census-and-period-test/figure.webp
  figure_caption: "a: F814W change of stars as bright as the target. b: target, and star A at five dates. c: bright (filled) and faint (open) target epochs."
reproduce:
  command: "python3 findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/check.py"
  data_inputs: "The attached tables and numpy. The full census uses the public Hubble and Webb mosaics from MAST listed in fetch.py (about 10 GB). Epochs in other bands come from other follow-ups."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/README.md
      label: "Method, columns and run order"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/check.py
      label: "Offline check of the reported numbers"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/pitfalls.csv
      label: "18 known pitfalls applied to this star"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/inspected.csv
      label: "All flagged changes with verdicts by eye"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/sources.csv
      label: "Fluxes of all comparison stars"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/epochs.csv
      label: "Dated bright and faint epochs with sources"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/extra_epochs.csv
      label: "Webb and 1994–2000 Hubble fluxes of the variables"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/census.py
      label: "Registration and photometry of all epochs"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/extra_epochs.py
      label: "Webb and older Hubble photometry"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/field-census-and-period-test/figure.py
      label: "Redraw the figure"
---

## Result

HSC 44261340 is still a candidate, but the Hubble fade alone is not what makes it one. Another star in the same Hubble programme fades almost as deeply and comes back. The better evidence is the long faint state and the loss of near-infrared light.

A [census of red stars](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-red-star-census) by Will DePue was published while I prepared this one. The two are independent and agree that no other star as bright and red faded as much. I add separate late dates, a search for brighteners and a period test.

I first reviewed what happened to earlier claims. The Large Binocular Telescope search found [as many brighteners as faders](https://doi.org/10.1093/mnras/stv776), and one rejected candidate returned after almost 3 years. [M51-DS1](https://doi.org/10.3847/1538-4357/ac626c) dimmed by more than 2 mag and then partly recovered. I turned 18 such pitfalls into tests, listed in `pitfalls.csv`.

## Do other stars do this?

I measured every star within 0.75 mag of the target's 2003 brightness, in two 2003 fields and eight later visits. I searched both ways, for faders and brighteners. Of 66 other flagged entries, 50 were foreground stars that had moved (32 different stars), 1 was a cosmic ray and 15 were real.

| Change, 2003 to December 2023 | Faders besides the target | Brighteners |
|---|---|---|
| ≥ 1 mag | 8 | 6 |
| ≥ 2 mag | 3 | 2 |
| ≥ 3 mag | 0 | 1 |

There is no excess of faders. No other star faded as much as the target between these two dates. The census also recovers the [progenitor of SN 2024ggi](https://doi.org/10.3847/2041-8213/ad54b3) within 0.01″. That red supergiant was 1.05 mag fainter in December 2023 than in 2003, about 15 weeks before it exploded.

**Two dates miss deep variables.** Star A looks steady in the table, because it had nearly the same brightness in 2003 and December 2023. It was 2.9 mag fainter in May 2023 and 3.8 mag fainter in January 2025. Webb images from 2 May 2025 show a bright source at its position.

The red-star census lists star A as one of six fainter red stars that faded by more than 1.5 mag. It gives one weighted mean of three late visits, 0.21 μJy, which hides the return. Only 68 red stars in my census have more than one late date, and star A is one of them. Had Hubble looked only in January 2025, star A would pass as a vanished star.

## What still sets the target apart

- **It has not been seen to return.** Every epoch from April 2009 to March 2025 is faint. No light curve with one bright interval per cycle fits for periods of 100–8,000 days. This needs all the bands together: the optical epochs alone still allow 19% of periods. Leaving out the optical, near-infrared or mid-infrared epochs allows at most 2.5%. A [newer Kₛ stack](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-red-star-census) from December 2024 to February 2026 also shows no recovery.
- **That does not exclude every variable.** The red-star census calls ordinary variability a poor fit, because a normal pulsating star should have returned. My test agrees for strictly periodic stars. It says nothing about irregular or dust-forming ones.
- **It lost its infrared light.** Kₛ was at 11–21% of its 2004 level in January 2013, about 1–2.6 μJy, and that aperture may include a neighbour 0.285″ away. Star A had 3.6 μJy at 2 μm less than four months after its deepest F814W measurement.

An [earlier follow-up](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse) used the flat 2016–2019 Spitzer fluxes to exclude pulsation. The star was already faint then, so those data say nothing about its earlier behaviour. The dates above make the case instead.

## What weakens the collapse reading

- **The star was already changing.** Kₛ dropped by 0.82 ± 0.13 mag from 2000 to 2004 in one reduction and 1.3 mag in another. No image shows its state before 1999.
- **The luminosity drop is uncertain.** Published values for the early luminosity run from at least 2.7 × 10⁴ up to 9.2 × 10⁴ L☉. The late value of 9,850 L☉ is then 11–36% of it. An edge-on dusty disk can hide [about a factor of 2](https://doi.org/10.1093/mnras/stae589) more.
- **The mass may be lower than quoted.** The SN 2024ggi progenitor had log L = 4.92 for 13 ± 1 M☉. This star had log L = 4.71 in the same fit that gave 12–16 M☉, so the upper part of that range rests on the ages of nearby stars.
- **Collapse is rare.** I used a [failed fraction of 0.16](https://doi.org/10.1093/mnras/stab2605) and the supernova rate that an [earlier follow-up](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-plates-xray-host) derived from the star formation rate. That gives 0.02–0.03 events here in 20.9 years, or up to 0.08 at the 90% limit.

A dust-hidden or irregular cool star is my leading explanation. Collapse remains possible.

## What would settle it

Webb F200W and F444W images. A survivor like star A would show several μJy in both. Star A deserves its own follow-up.

## Reading the figure

Panel a shows stars within 0.75 mag of the target. I confirmed the open symbols by eye. Circles faded, squares brightened, and the blue line joins the three late dates of star A. In panel c, the diamond is an image from February 2008 that I left out of the test. It is shallow, and the red-star census finds only a suggestive drop in it.

## Limits

These are aperture fluxes in crowded fields, and the target's late flux of 51 ± 11 nJy includes background structure. I inspected the large changes by eye, knowing which star was the target. Star A was 0.7 mag fainter than the target in 2003. I took the ground-based, Spitzer and Kₛ epochs from other follow-ups and did not reduce them again. Without the April 2009 epoch the faint state spans 15.2 years.

## AI disclosure

Claude (Anthropic) did the literature review and analysis and drafted this text under Tharindu Jayasinghe's direction.
