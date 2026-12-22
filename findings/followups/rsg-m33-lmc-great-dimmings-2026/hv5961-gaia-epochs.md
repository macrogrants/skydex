---
parent: rsg-m33-lmc-great-dimmings-2026
id: hv5961-gaia-epochs
title: HV 5961 remained brighter at 29 later Gaia visits after its 2016 fade
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: Gaia sampled the 2016 minimum from 21 March to 26 August. All 42 later G observations beyond DR3 were at least 0.325 mag brighter than the brightest of the six DR4 event samples. Shorter fades could fall between visits.
images:
  figure: findings/followups/rsg-m33-lmc-great-dimmings-2026/assets/hv5961-gaia-epochs/epochs.webp
  figure_caption: Gaia DR4 G photometry for the six matched 2016 transits and the 42 beyond the DR3 cutoff. Shading shows their 2016 range. Panels use different time scales.
evidence:
- label: 2016 DR3 samples
  value: Seven observations spanning 157.25 days, faintest on 21 June
- label: DR4 G ranges
  value: 12.097–12.663 mag during the event and 11.447–11.771 later
- label: 5 July 2017 to 2 January 2020
  value: At least three visit starts in every internal 157-day window
reproduce:
  command: python3 -B findings/followups/rsg-m33-lmc-great-dimmings-2026/code/hv5961-gaia-epochs/replay.py
  files:
  - path: findings/followups/rsg-m33-lmc-great-dimmings-2026/code/hv5961-gaia-epochs/epochs.json
    label: Matched Gaia epochs and quality diagnostics
  - path: findings/followups/rsg-m33-lmc-great-dimmings-2026/code/hv5961-gaia-epochs/figure.py
    label: Regenerate the figure with Matplotlib and Pillow
  - path: findings/followups/rsg-m33-lmc-great-dimmings-2026/code/hv5961-gaia-epochs/replay.py
    label: Reproduce the measurements, with optional ESA archive retrieval
  data_inputs: ESA Gaia DR3 and DR4 epoch photometry and DR4 epoch CCD photometry, Gaia Collaboration and DPAC. Retrieval URLs in replay.py.
---

## Timing of the faint samples

Ricardo Pinho asked whether the deep minimum of HV 5961 in the Large Magellanic Cloud recurred. We checked Gaia source `4660280176112064512` separately from the M33 star in the same report.

The seven DR3 points spanning Gaia days 2271.9881–2429.2361 have [barycentric dates](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html) of 21 March–26 August 2016, with the faintest point on 21 June. This preserves the quoted 157.2-day span and revises its May–October label. The endpoints bound the observations only.

## Later coverage

We matched six of those seven transits by ID in DR4 and compared them with 42 G observations after the DR3 cutoff. Keeping both magnitude samples in DR4 avoids a cross-release offset. The brightest event sample was 12.0967 mag. Even the faintest later sample was brighter at 11.7714 mag.

All six event transits have some CCDs flagged in source averaging. All 42 later transits have a [high-sample warning](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html). Taking the median of at least four selected astrometric CCDs per transit retained six event and 40 later samples. The gap between their ranges remained 0.325 mag.

## What could have been missed?

We grouped transits within one day of the start of each visit. Both selections yield 29 visits. Every 157-day interval wholly inside the later coverage contains at least three visit starts. This tests a sustained fade at the observed sampling, assuming such a fade remains measurable. The largest raw gap is 65.39 days. Shorter events could escape detection, and seven original samples cannot establish continuous faintness or a physical cause.

Run the bundled Python 3.10+ script offline or append `--download` to repeat the archive extraction. The figure uses Matplotlib and Pillow.
