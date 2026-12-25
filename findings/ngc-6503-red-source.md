---
id: ngc-6503-red-source
name: "A fading red point toward NGC 6503"
short_description: "Hubble saw one point lose four fifths of its red light over a decade."
claim: "For candidate variable HSC v4 80305817, fixed-position and matched-resolution F814W fits yield 21% and 18% of the 2003 flux in 2013. All three exposures from the final visit show residual compact light."
claim_type: measurement
kind: fading-star-candidate
uat:
  - Variable stars
  - Stellar photometry
moving: false
discoverer: "John McElhone (@john-mcelhone)"
discovered_date: "2026-12-20"
status: candidate
coords:
  ra_deg: 267.33306410
  dec_deg: 70.15238187
identifiers:
  - HSC v4 80305817
  - HSC v3 97691893
  - "J174919.935+700908.57"
viewer: data-plot
images:
  cutouts:
    - src: findings/assets/ngc-6503-red-source/2003.webp
      label: "2003-04-21 · HST ACS/WFC · F814W"
    - src: findings/assets/ngc-6503-red-source/2012.webp
      label: "2012-04-22 · HST ACS/WFC · F814W"
    - src: findings/assets/ngc-6503-red-source/2013.webp
      label: "2013-08-21 · HST WFC3/UVIS · F814W"
  fov_arcsec: 2.1
  cutout_label: "HST F814W · April 2003, April 2012 and August 2013"
  crosshair: true
  scale_label: "2.1″ wide · north up"
viewer_data:
  plot:
    mode: scatter
    x_label: "Observation year"
    y_label: "F814W light (% of 2003)"
    series:
      - label: "Fading point"
        points: [[2003.303712, 100.0], [2012.30857, 68.236171], [2013.637907, 21.073226]]
      - label: "Northern neighbor"
        points: [[2003.303712, 100.0], [2012.30857, 101.367335], [2013.637907, 98.472032]]
summary_rows:
  - label: "Red light left in 2013"
    value: "21% at fixed position"
  - label: "With matched blur"
    value: "18%"
  - label: "Bright neighbor"
    value: "0.36″ north"
  - label: "Detector check"
    value: "3 exposures, 1 visit"
reproduce:
  command: "python3 findings/code/ngc-6503-red-source/check.py"
  files:
    - path: findings/code/ngc-6503-red-source/methods.md
      label: "How we measured both points and tested the background"
    - path: findings/code/ngc-6503-red-source/check.py
      label: "Replay from calibrated pixel samples with NumPy and SciPy"
    - path: findings/code/ngc-6503-red-source/sources.csv
      label: "Hubble archive links and file hashes"
    - path: findings/code/ngc-6503-red-source/profile.csv
      label: "Fixed fits for the target, neighbor and comparison stars"
    - path: findings/code/ngc-6503-red-source/paired.csv
      label: "Matched image comparisons"
    - path: findings/code/ngc-6503-red-source/detectors.csv
      label: "Three detector readings from the last visit"
    - path: findings/code/ngc-6503-red-source/rings.csv
      label: "How changing the sky ring changes the answer"
    - path: findings/code/ngc-6503-red-source/variants.csv
      label: "Sensitivity to fit settings"
    - path: findings/code/ngc-6503-red-source/catalog.csv
      label: "The three Hubble Source Catalog v4 entries"
    - path: findings/code/ngc-6503-red-source/PRIOR.md
      label: "Prior work and catalog checks"
    - path: findings/code/ngc-6503-red-source/screen.csv
      label: "Original selection measurements for this position"
    - path: findings/code/ngc-6503-red-source/coverage.csv
      label: "Aggregate screening counts"
    - path: findings/code/ngc-6503-red-source/color.csv
      label: "2012 field color comparison"
    - path: findings/code/ngc-6503-red-source/calibration.json
      label: "Coordinates, transformations and detector parameters"
    - path: findings/code/ngc-6503-red-source/chip_fits.csv
      label: "Fits on individual detector frames and reference stars"
    - path: findings/code/ngc-6503-red-source/grid.csv
      label: "Control positions, fluxes and offsets for the detector test"
    - path: findings/code/ngc-6503-red-source/render.js
      label: "Render the registered Hubble cutouts on a canvas"
    - path: findings/code/ngc-6503-red-source/check_hsc.py
      label: "Verify the Hubble catalog extracts"
    - path: findings/code/ngc-6503-red-source/near.py
      label: "Replay the sky position checks"
    - path: findings/code/ngc-6503-red-source/visit03.json
      label: "Combined visit samples and field model, 2003"
    - path: findings/code/ngc-6503-red-source/visit12.json
      label: "Combined visit samples and field model, 2012"
    - path: findings/code/ngc-6503-red-source/visit13.json
      label: "Combined visit samples and field model, 2013"
    - path: findings/code/ngc-6503-red-source/pair03_12.json
      label: "Matched image samples for 2003 and 2012"
    - path: findings/code/ngc-6503-red-source/pair03_13.json
      label: "Matched image samples for 2003 and 2013"
    - path: findings/code/ngc-6503-red-source/pair12_13.json
      label: "Matched image samples for 2012 and 2013"
    - path: findings/code/ngc-6503-red-source/chip13a.json
      label: "2013 detector pixels and flags, exposure A"
    - path: findings/code/ngc-6503-red-source/chip13b.json
      label: "2013 detector pixels and flags, exposure B"
    - path: findings/code/ngc-6503-red-source/chip13c.json
      label: "2013 detector pixels and flags, exposure C"
    - path: findings/code/ngc-6503-red-source/hsc3.json
      label: "HSC v3 query receipt"
    - path: findings/code/ngc-6503-red-source/hsc3.csv
      label: "HSC v3 query results"
    - path: findings/code/ngc-6503-red-source/hsc4.json
      label: "HSC v4 query receipt"
    - path: findings/code/ngc-6503-red-source/hsc4.csv
      label: "HSC v4 query results"
    - path: findings/code/ngc-6503-red-source/hcv.json
      label: "Hubble Catalog of Variables query receipt"
    - path: findings/code/ngc-6503-red-source/hcv.tsv
      label: "Hubble Catalog of Variables query results"
    - path: findings/code/ngc-6503-red-source/gaia3.json
      label: "Gaia DR3 query receipt"
    - path: findings/code/ngc-6503-red-source/gaia3.tsv
      label: "Gaia DR3 query results"
    - path: findings/code/ngc-6503-red-source/gaia4.json
      label: "Gaia DR4 query receipt"
    - path: findings/code/ngc-6503-red-source/gaia4.csv
      label: "Gaia DR4 query results"
    - path: findings/code/ngc-6503-red-source/simbad.json
      label: "SIMBAD query receipt"
    - path: findings/code/ngc-6503-red-source/simbad.csv
      label: "SIMBAD query results"
    - path: findings/code/ngc-6503-red-source/gcvs.json
      label: "GCVS query receipt"
    - path: findings/code/ngc-6503-red-source/gcvs.tsv
      label: "GCVS query results"
    - path: findings/code/ngc-6503-red-source/vsx.json
      label: "AAVSO VSX query receipt"
    - path: findings/code/ngc-6503-red-source/vsx.tsv
      label: "AAVSO VSX query results"
    - path: findings/code/ngc-6503-red-source/spirits.json
      label: "SPIRITS query receipt"
    - path: findings/code/ngc-6503-red-source/spirits.tsv
      label: "SPIRITS query results"
  data_inputs: "NASA/ESA HST programs 9293 visit 11, 12546 visit 75 and 13364 visit 32. Excluded coverage check 8601 visit C2. Product URLs and hashes in sources.csv. Run the check from a checkout with all files in this entry's code directory."
credit:
  observed_by: "NASA/ESA Hubble Space Telescope, STScI. Programs 9293 (H. Ford), 12546 (R. B. Tully), 13364 (D. Calzetti) and 8601 (P. O. Seitzer, coverage only)."
  measured_by: "John McElhone with OpenAI Codex assistance. STScI produced the archival images and the Hubble Source Catalog."
  found_by: "John McElhone, archival analysis of a cataloged source"
data:
  survey: "HST ACS/WFC and WFC3/UVIS · F814W and F606W"
  release: "Hubble Advanced Products, individual calibrated FLC exposures, HSC v3 and v4"
  usage_rules: "Public observations from MAST and the ESA Hubble Science Archive. Credit NASA, ESA, STScI and the observing teams."
known_check:
  date: "2026-12-25"
  sources: ["MAST HSC v3 and v4", "Hubble Catalog of Variables", "Gaia DR3 and DR4", "SIMBAD", "VSX", "GCVS", "SPIRITS", "Skydex including the 219-site table", "NED", "TNS", "arXiv", "OpenAlex", "Zenodo", "ExoFOP TOI and CTOI"]
  result: "Cataloged at all three dates in HSC v4. Our contribution is a remeasurement and tests of the residual light. No claim of priority, permanent loss or collapse. Search limits in PRIOR.md."
reported_to: "not yet"
ai_disclosure: "OpenAI Codex helped select the target, write and run the analysis, check other explanations and prepare this report."
---

## Plain-language summary

Blink between Hubble’s 2003 and 2013 photographs of NGC 6503 and watch the two points near the center. The upper one barely changes, while the lower one loses about **four fifths of its red light** and leaves a faint spot behind.

## Introduction

We searched for massive stars that might have gone dark without a bright explosion, flagging positions with at most 20% of their original red light left. This one just qualified at 19.7%, but could we trust that measurement with a bright neighbor only 0.36 arcseconds away?

## Methods

We aligned three Hubble visits through the same deep red filter (F814W), fitted the light at both positions and used 161 field stars to set the brightness scale. We repeated the comparison after matching the sharpness of the images and checked the three individual exposures from the final visit. Moving a ring used to estimate the background across the bright neighbor drove the 2013 reading below zero, but removing a model of the neighbor restored a positive signal.

## Results

In 2013 we measured 21% of the original light at the lower position and 18% after matching image sharpness, with 15 alternative fits spanning 10% to 25%. In all three exposures the fitted center fell within 0.015 arcseconds of the expected position on different detector pixels. The [Hubble Source Catalog](https://outerspace.stsci.edu/spaces/HSC/pages/421462898/HSCv4%2BFAQ%2BHubble%2BSource%2BCatalog) already records this decline under 80305817, flags the final image as extended and gives two brightness measures implying 29% and 43% remaining.

| Hubble visit | Lower point, fixed position | Upper neighbor, fixed position |
| --- | ---: | ---: |
| 21 April 2003 | 100% | 100% |
| 22 April 2012 | 68% | 101% |
| 21 August 2013 | 21% | 98% |

## Discussion

The large drop survives changes in how we measure it, but our three late exposures cover only one visit and the position fell outside the detector in 2000. A variable star, dust or an unresolved companion could explain the remaining light, and we cannot establish that the source was a single massive star. A new Hubble image through the same filter could catch a return to the old brightness, while continued faintness alone would leave the star’s fate open.
