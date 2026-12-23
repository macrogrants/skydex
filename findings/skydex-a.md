---
id: skydex-a
name: FDR0001
short_description: A faint candidate beyond Neptune tracked across seven years of archival images
claim: A candidate trans-Neptunian object links 13 DECam nights across four oppositions from 2014 to 2021. Its fitted
  heliocentric semimajor axis is 42.479 ± 0.002 au (formal uncertainty).
claim_type: new discovery
status: candidate
kind: trans-neptunian-object
uat:
- Trans-Neptunian objects
moving: true
discoverer: Foudress (@foudress)
discovered_date: '2026-12-22'
viewer: solar-orbit
images:
  cutout: findings/assets/skydex-a/full.png
  cutout_label: Blanco 4 m · DECam VR · 16 May 2021 UTC · 101 exposures aligned on motion
  fov_arcsec: 13.939
  crosshair:
  - 0.5
  - 0.5
  cutouts:
  - src: findings/assets/skydex-a/full.png
    label: DECam VR · 16 May 2021 UTC · 101 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/skydex-a/fdr0001-20210516-decam-vr-a.png
    label: DECam VR · 16 May 2021 UTC · reserved subset A
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/skydex-a/fdr0001-20210516-decam-vr-b.png
    label: DECam VR · 16 May 2021 UTC · reserved subset B
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/skydex-a/2014-04-23.png
    label: 24 Apr 2014 UTC · five exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/skydex-a/2014-04-23s.png
    label: Control · same sky on other 2014 nights
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/skydex-a/2016-03-04.png
    label: 5 Mar 2016 UTC · two exposures
    crosshair:
    - 0.5
    - 0.5
coords:
  ra_deg: 211.08020673985084
  dec_deg: -8.295648545154934
  epoch_mjd: 56771.17515523273
identifiers:
- SKYDEX-A
viewer_data:
  el:
    a: 42.479321868921886
    e: 0.1082666518120571
    i: 23.159342543528975
    node: 41.197418014821295
    peri: 262.8263848257935
    M0: 285.89441490567305
    n: 0.0035598992841237016
    epoch: 2458576.5844666227
  obs_jd:
  - 2456770.653597092
  - 2456771.6759328432
  - 2456772.6736985208
  - 2456773.575914607
  - 2456774.574526305
  - 2457452.8391282177
  - 2457509.7351971027
  - 2457511.770539282
  - 2457512.7067546146
  - 2458576.8039363194
  - 2458577.9086523647
  - 2458611.621455401
  - 2459350.683547547
reproduce:
  command: python findings/code/skydex-a/check.py
  files:
  - path: findings/code/skydex-a/astrometry.csv
    label: UTC positions and angular rates
  - path: findings/code/skydex-a/measurements.json
    label: Nightly measurements, exposure IDs and covariance matrices
  - path: findings/code/skydex-a/controls.json
    label: Split stacks, controls and raw checks
  - path: findings/code/skydex-a/check.py
    label: Statistics and optional DE440s propagation
  - path: findings/code/skydex-a/README.md
    label: Units, provenance and reproduction scope
  - path: findings/code/skydex-a/catalogs.json
    label: Catalog queries and limitations
  data_inputs: NOIRLab Astro Data Archive, DECam, W84. Select by EXPNUM in measurements.json. Gaia DR3 and JPL DE440s.
credit:
  observed_by: CTIO Blanco/DECam observing teams including 2013B-0536 (Allen), 2016A-0189 (Rest) and 2019A-0337
    (Trilling)
  measured_by: Foudress (@foudress), local Skydex pipeline
  found_by: Foudress (@foudress)
data:
  survey: DECam at CTIO Blanco 4 m (W84)
  release: Public NOIRLab Astro Data Archive exposures, 2014–2021
  usage_rules: Derived measurements and motion-aligned stacks from public exposures. No bulk FITS files.
known_check:
  date: '2026-12-23'
  sources:
  - JPL SBDB
  - JPL SB Identification
  - MPCORB
  - MPC Distant
  - MPC ITF
  - SkyBoT
  - Skydex
  - OpenAlex
  - Zenodo
  - DEEP VI
  result: No convincing counterpart in the archived orbital and contemporaneous tracklet screens. The original JPL
    screen was class-limited. Unrestricted JPL coverage was incomplete. SkyBoT at W84 returned one object
    within 60 arcsec across 13 epochs, (593515) 2015 PB275 at 19.704 arcsec on 4 April 2019. Its RA motion was -24.22
    versus -2.75 arcsec/h. The public Skydex index and open PR list showed no clear duplicate. SIMBAD retries failed. See catalogs.json for coverage and service failures. Priority remains open.
reported_to: not yet
---

## Plain-language summary

A faint point of light reappears in images taken seven years apart when we account for its motion across the sky. Its path suggests an object beyond Neptune, but whether anyone has catalogued it before remains an open question.

## Introduction

Earth’s changing viewpoint makes a distant body trace a different path against the stars each year. We tested whether a source found in May 2021 images from the [DECam Ecliptic Exploration Project](https://doi.org/10.3847/1538-3881/ad1529) could also explain earlier DECam observations, including a separate set of images from April 2014.

## Methods

We shifted exposures along trial paths and combined them, then tested the selected motion on two reserved subsets from 2021. Both recovered the source with stack scores of 18.1 and 19.2, while reversing the motion gave scores near zero. We used Gaia DR3 astrometry, subtracted a static sky template where available and fitted an N-body orbit to nine positions and four position-and-motion measurements.

## Results

The 2014 stack of 25 exposures scored 14.0 at the predicted position, compared with a maximum of 2.0 at six control positions. The fit to 225 exposures grouped into 13 nights yielded χ² = 22.34 for 28 degrees of freedom and a heliocentric inclination of 23.16°. Four selected raw exposures passed image consistency checks, supporting their provenance.

## Discussion

We excluded 2 April and 5 May 2019 because their astrometry was disputed, and retained 8 May after subtracting the static field. The nearby asteroid (593515) moved almost nine times faster in right ascension on 4 April 2019. Stack scores are local comparisons, and formal uncertainties omit possible shared calibration errors.

An independent recovery at the predicted position during a future opposition would test the orbit, while a matching archival designation would change the discovery claim.

## Corrections

- 2026-12-23: Renamed SKYDEX-A to FDR0001, an internal candidate identifier. The observations, orbital solution and discovery credit are unchanged. The original URL is retained.
- 2026-12-23: Removed an internal search identifier and clarified discovery image metadata. The images and measurements are unchanged.
