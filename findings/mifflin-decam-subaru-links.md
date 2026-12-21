---
id: mifflin-decam-subaru-links
name: 3 candidate links from DECam and Subaru
batch_count: 3
short_description: DECam images extend two candidate orbits back to 2013. Six Subaru tracks may belong to a third object.
claim: Two proposed associations include earlier DECam images, and a third joins six previously reported Subaru tracks across two years.
claim_type: precovery and linkage
kind: Outer Solar System candidates
status: candidate
uat:
- 1705
- 215
moving: true
discoverer: James Mifflin (@JM12344321)
discovered_date: '2026-12-20'
viewer: solar-orbit
coords:
  ra_deg: 229.224261503595
  dec_deg: -32.79423363913
  epoch_mjd: 56422.15301461407
identifiers:
- tb4821a
- P10hMAC
- P10qNUM
- TGAA57
- P10szW7
- H397143
- H494870
- H501461
- H501477
- H501325
- H501322
images:
  cutouts:
  - src: findings/assets/mifflin-decam-subaru-links/205233.webp
    label: 2013-05-10 03:40:20 UTC · DECam r · 205233
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/205242.webp
    label: 2013-05-10 05:35:30 UTC · DECam r · 205242
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/417948.webp
    label: 2015-03-04 07:17:40 UTC · DECam r · 417948
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/417949.webp
    label: 2015-03-04 07:20:39 UTC · DECam r · 417949
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/419139.webp
    label: 2015-03-07 08:18:12 UTC · DECam r · 419139
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/419140.webp
    label: 2015-03-07 08:23:41 UTC · DECam i · 419140
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/mifflin-decam-subaru-links/419141.webp
    label: 2015-03-07 08:29:09 UTC · DECam z · 419141
    crosshair:
    - 0.5
    - 0.5
  fov_arcsec: 10.5
  crosshair: true
viewer_data:
  el:
    a: 39.373602815502885
    e: 0.2975945836337199
    i: 13.6708579119734
    node: 328.26287745985104
    peri: 209.05175210439387
    M0: 32.50721467622213
    n: 0.003989296719906316
    epoch: 2456422.4574245987
  obs_jd:
  - 2456422.6530146142
  - 2456422.732989296
  - 2456776.855111
  - 2456776.861579
  - 2456776.864761
  - 2456776.867923
  - 2456779.889505
  - 2456779.892665
  - 2456779.895825
  - 2456779.899005
  - 2456779.90222
  - 2456782.671682
  - 2456782.674905
  - 2456782.678074
  - 2456782.681267
  - 2456782.684515
  - 2456783.868185
  - 2456783.871364
  - 2456783.874533
  - 2456783.87775
  - 2456783.880928
  - 2457085.8039439456
  - 2457085.8060142454
  - 2457088.8459747913
  - 2457088.849786721
  - 2457088.8535780213
  orbits:
  - label: OH-9682
    a: 18.854746654522316
    e: 0.6145167527337688
    i: 17.43698487437692
    node: 117.79476743488314
    peri: 323.35090734369356
    M0: 353.3823764186919
    n: 0.012038517875125415
    epoch: 2456325.523741679
  - label: H501461
    a: 64.72553057807042
    e: 0.4235542535117144
    i: 17.7379617398223
    node: 182.1721508554065
    peri: 163.52500540348035
    M0: 1.7244032748115912
    n: 0.0018927386262164285
    epoch: 2457218.87619154
summary_rows:
- label: 86a
  value: 26 positions
  dim: 7 nights · 666.2 days
- label: OH-9682
  value: 22 positions
  dim: 6 nights · 1103.3 days
- label: H501461
  value: 22 positions
  dim: 6 nights · 419.9 days
reproduce:
  command: sh findings/code/mifflin-decam-subaru-links/replay.sh "$PWD/de440s.bsp"
  files:
  - path: findings/code/mifflin-decam-subaru-links/README.txt
    label: Data provenance and replication guide
  - path: findings/code/mifflin-decam-subaru-links/catalog.csv
    label: Orbit elements and observation counts
  - path: findings/code/mifflin-decam-subaru-links/gravity.c
    label: Gravitational integration
  - path: findings/code/mifflin-decam-subaru-links/replay.sh
    label: Run all fits
  - path: findings/code/mifflin-decam-subaru-links/verify_orbit.py
    label: Fit and test the orbit solutions
  - path: findings/code/mifflin-decam-subaru-links/86a/archive.psv
    label: 86a · DECam measurements
  - path: findings/code/mifflin-decam-subaru-links/86a/catalog-snapshots.json
    label: 86a · SkyBoT neighbors
  - path: findings/code/mifflin-decam-subaru-links/86a/comparison-only.csv
    label: 86a · Additional positions excluded from fits
  - path: findings/code/mifflin-decam-subaru-links/86a/controls.csv
    label: 86a · Comparison images
  - path: findings/code/mifflin-decam-subaru-links/86a/exposures.csv
    label: 86a · DECam image provenance and fits
  - path: findings/code/mifflin-decam-subaru-links/86a/field-stars.csv
    label: 86a · Gaia reference stars
  - path: findings/code/mifflin-decam-subaru-links/86a/jpl-screen.csv
    label: 86a · JPL candidate comparisons
  - path: findings/code/mifflin-decam-subaru-links/86a/motions.csv
    label: 86a · Observed and fitted motion
  - path: findings/code/mifflin-decam-subaru-links/86a/omissions.csv
    label: 86a · Tests with one night excluded
  - path: findings/code/mifflin-decam-subaru-links/86a/orbit.json
    label: 86a · Reference state and station coordinates
  - path: findings/code/mifflin-decam-subaru-links/86a/positions.csv
    label: 86a · All fitted positions
  - path: findings/code/mifflin-decam-subaru-links/86a/reported.mpc
    label: 86a · Reported observations
  - path: findings/code/mifflin-decam-subaru-links/H501461/alternatives.csv
    label: H501461 · Alternative 2015 pairings
  - path: findings/code/mifflin-decam-subaru-links/H501461/catalog-snapshots.json
    label: H501461 · SkyBoT neighbors
  - path: findings/code/mifflin-decam-subaru-links/H501461/jpl-screen.csv
    label: H501461 · JPL candidate comparisons
  - path: findings/code/mifflin-decam-subaru-links/H501461/omissions.csv
    label: H501461 · Tests with one night excluded
  - path: findings/code/mifflin-decam-subaru-links/H501461/orbit.json
    label: H501461 · Reference state and station coordinates
  - path: findings/code/mifflin-decam-subaru-links/H501461/positions.csv
    label: H501461 · All fitted positions
  - path: findings/code/mifflin-decam-subaru-links/H501461/reported.mpc
    label: H501461 · Reported observations
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/archive.psv
    label: OH-9682 · DECam measurements
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/catalog-snapshots.json
    label: OH-9682 · SkyBoT neighbors
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/comparison-only.csv
    label: OH-9682 · Additional positions excluded from fits
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/controls.csv
    label: OH-9682 · Comparison images
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/exposures.csv
    label: OH-9682 · DECam image provenance and fits
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/field-stars.csv
    label: OH-9682 · Gaia reference stars
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/jpl-screen.csv
    label: OH-9682 · JPL candidate comparisons
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/motions.csv
    label: OH-9682 · Observed and fitted motion
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/omissions.csv
    label: OH-9682 · Tests with one night excluded
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/orbit.json
    label: OH-9682 · Reference state and station coordinates
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/positions.csv
    label: OH-9682 · All fitted positions
  - path: findings/code/mifflin-decam-subaru-links/OH-9682/reported.mpc
    label: OH-9682 · Reported observations
  data_inputs: The catalog lists all three fits. See README.txt for JPL DE440s and software. Each exposures.csv identifies the public NOIRLab products
    and CCDs.
credit:
  observed_by: CTIO Blanco/DECam (W84), Pan-STARRS1 (F51), Tenagra II (926) and Subaru/Hyper Suprime-Cam (T09). DECam programs 2013A-0737 (Sheppard),
    2015A-0371 (Rest), 2015A-0632 (Briceño), 2012B-0003 (Frieman) and 2014B-0404 (Schlegel).
  measured_by: Original survey and ITF contributors, including COIAS for Subaru. James Mifflin with OpenAI Codex assistance for the 15 new DECam measurements.
  found_by: James Mifflin, with OpenAI Codex assistance for linking, image analysis, orbit fitting, comparisons and writing.
data:
  survey: DECam, Pan-STARRS1, Tenagra II and Subaru HSC
  release: Public MPC Isolated Tracklet File, NOIRLab Astro Data Archive and Source Catalog DR2, ESA Gaia DR3 (DPAC), JPL DE440s.
  usage_rules: Public data. Original observers and measurers retain credit. See exposures.csv for program and product identifiers.
known_check:
  date: '2026-12-20'
  sources:
  - SkyDex entries and associated observation files
  - MPC Isolated Tracklet File, WAMO and MPCORB
  - JPL Small-Body Database
  - IMCCE SkyBoT
  result: No clear prior match for these three associations in the reviewed material. The MPC status lookup returned I with no designation for all
    55 original observations. Earlier survey measurements are credited here. Catalog gaps, uncertain orbits and private submissions remain possible.
reported_to: not yet
---

## Plain-language summary

Two objects appear in telescope images taken in 2013, before the short tracks that led us to them. The earlier images extend the time we can follow each object to nearly two years and just over three years. For a third object, six separate Subaru tracks fit a single orbit. All three associations are candidates.

## Introduction

Each track records a moving point of light over a short interval. Joining tracks across years can narrow the range of possible orbits. We looked for earlier observations in public Dark Energy Camera (DECam) images and tested combinations of Subaru tracks in the Minor Planet Center’s Isolated Tracklet File. The names below identify the proposed links.

## Methods

We fitted the moving sources against nearby Gaia reference stars and compared the same sky positions on other dates. We combined 15 DECam measurements with 55 previously reported positions. For each candidate we fitted a separate orbit including planetary gravity, light travel time and the observing site. We repeated each fit with one night omitted. The images show 86a, centered separately in each exposure.

## Results

| Candidate | Proposed association | Positions | Nights | Span | Radial RMS |
| --- | --- | --- | --- | --- | --- |
| 86a | tb4821a plus seven DECam measurements | 26 | 7 | 666.2 days | 0.076″ |
| OH-9682 | P10hMAC, P10qNUM, TGAA57 and P10szW7 plus eight DECam measurements | 22 | 6 | 1,103.3 days | 0.173″ |
| H501461 | H397143, H494870, H501461, H501477, H501325 and H501322 | 22 | 6 | 419.9 days | 0.162″ |

**86a** moved 7.63″ in 115 minutes on 10 May 2013. The orbit predicts 7.60″. The March 2015 images extend the track beyond the 2014 observations. Motion on 4 March alone is unresolved.

**OH-9682** moved 1.01″ in six minutes on 2 February 2013 and 8.82″ in 39 minutes on 12 January 2016. The fit predicts 1.05″ and 8.84″. We excluded a blended source on 30 January 2013.

**H501461** gave the best fit among 24 tested pairings of July 2015 tracks with the 2016 observations. The next best fit had a 12.19″ radial RMS. Each omitted night was predicted to within 0.31″ RMS.

## Discussion

The table gives the typical angular separation between measurements and fitted positions. Predicting the 2013 nights from later data alone gives much larger errors of 19.0″ for 86a and 7.7″ for OH-9682. The measured motion supports both associations, but the early positions were selected retrospectively. Independent observations would test them further. The claim concerns these links and earlier detections. Discovery priority and formal designations remain open.

## Corrections

20 December 2026. The original title described the full sample, but the site added “+ 2” to it. The revised title and candidate label clarify the total of three proposed links. All positions, fits and conclusions are unchanged.
