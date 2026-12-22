---
parent: mpc-itf-stripe82-ra-reflection
id: 2013-re124-sdss-precovery
title: Earlier sightings of 2013 RE124 in SDSS and CFHT images from 2005 to 2010
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-22'
summary: Seven 2010 MegaCam measurements and SDSS stacks from 43 other nights support two corrected Stripe 82 tracklets. If confirmed, the earliest positions would extend the observed arc from 8.03 to 15.95 years.
images:
  figure: findings/followups/mpc-itf-stripe82-ra-reflection/assets/2013-re124-sdss-precovery/stacks.webp
  figure_caption: Gaia-registered SDSS stacks exclude the two tracklet nights. Below them, the CFHT motion and the effect of adding those measurements to the orbit fit.
evidence:
  - label: CFHT motion
    value: 3.10″ in 74 minutes against 3.12″ predicted
  - label: SDSS stacks
    value: 86 images on 43 nights from 2005 to 2007
  - label: Checks
    value: 23 published positions, 731 complete CFHT comparison paths and 1,023 SDSS comparison paths
reproduce:
  command: python3 findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/updated.py
  data_inputs: MPCORB, MPC OBS80 and ITF records, SDSS Stripe 82, CFHT MegaCam, Gaia DR3, JPL Horizons and DE440s
  files:
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/README.md
      label: README.md
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/addfit.py
      label: addfit.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/analysis.py
      label: analysis.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/calibrated.csv
      label: calibrated.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/cfht.py
      label: cfht.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/coadd.py
      label: coadd.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/coherence.csv
      label: coherence.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/combined.csv
      label: combined.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/controls.csv
      label: controls.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/data.py
      label: data.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/earlier.py
      label: earlier.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/early.csv
      label: early.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/earlycontrols.csv
      label: earlycontrols.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/elements.csv
      label: elements.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/extra.csv
      label: extra.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/extrapolate.py
      label: extrapolate.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/fields.csv
      label: fields.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/figure.py
      label: figure.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/fit.py
      label: fit.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/isolated.txt
      label: isolated.txt
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/local.csv
      label: local.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/local.py
      label: local.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/measure.csv
      label: measure.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/megacam.csv
      label: megacam.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/megacontrols.csv
      label: megacontrols.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/motion.py
      label: motion.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/new_sources.csv
      label: new_sources.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/official.txt
      label: official.txt
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/orbit.py
      label: orbit.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/parse.cpp
      label: parse.cpp
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/parse_tracks.py
      label: parse_tracks.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/pixels.py
      label: pixels.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/plan.md
      label: plan.md
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/plate.py
      label: plate.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/postfit.csv
      label: postfit.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/register.py
      label: register.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/registration.csv
      label: registration.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/requirements.txt
      label: requirements.txt
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/screen.py
      label: screen.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/sites.txt
      label: sites.txt
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/sources.csv
      label: sources.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/stamps.csv
      label: stamps.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/stars.csv
      label: stars.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/summary.csv
      label: summary.csv
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/transforms.py
      label: transforms.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/updated.py
      label: updated.py
    - path: findings/followups/mpc-itf-stripe82-ra-reflection/code/2013-re124-sdss-precovery/verify.py
      label: verify.py
---

## Findings

David Jiménez Alba's correction of reflected right ascensions points to two earlier sightings of 2013 RE124. A search of 8,641 distant orbits against 146,612 slow tracklets identified `093619` on 1 October 2005 and `11ab57` on 23 October 2006. All four corrected positions fall within 0.48″ of a fit to 23 published MPC observations. Both the MPC record and [JPL solution 4](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2013%20RE124) begin in September 2013.

On **13 October 2010**, seven CFHT MegaCam images show a source moving 3.10″ in 74 minutes. Each center is within 0.20″ of the prediction made without these images. We compared 731 displaced paths with full coverage. The median score barely exceeded the best comparison, 17.04 versus 16.98. The weakest of the seven target measurements scored 13.09. No comparison path scored above 3.30 in every image.

I also tested **43 other SDSS nights** from 2005 to 2007, excluding both tracklet dates. The median two-filter signal at the predicted positions exceeded all 1,023 displaced paths in each season. These local comparisons do not measure a survey-wide false alarm rate.

## Why the earlier images fall west of prediction

Registration against 1,611 Gaia DR3 stars left nearly all of the offset. Adding the 2010 CFHT night to the orbit moved the prediction toward the SDSS measurements. The fits below exclude all SDSS positions.

| Season | Initial west offset | With CFHT | Formal east–west orbit uncertainty with CFHT |
| --- | ---: | ---: | ---: |
| 2005 | 0.66″ | 0.30″ | 0.33″ |
| 2006 | 0.50″ | 0.20″ | 0.27″ |
| 2007 | 0.36″ | 0.12″ | 0.22″ |

The offsets are compatible with the uncertainty of extrapolating the orbit, which is shared across seasons. Their cause remains uncertain. The 2005 tracklet is weak in isolation, particularly in the i band. I found no previous link in the sources checked. These positions are provisional and have not been sent to the MPC.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
