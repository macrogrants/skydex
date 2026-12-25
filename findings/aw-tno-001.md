---
id: aw-tno-001
name: AW-TNO-001
short_description: Nine Subaru tracks may trace one distant object also visible in earlier images
claim: I propose linking nine isolated Subaru tracklets to one trans-Neptunian candidate. A fixed prediction for 2016 gave
  a stronger signal than all 984 translated paths in DECam images.
claim_type: link
kind: Trans-Neptunian object candidate
uat:
- Trans-Neptunian objects
moving: true
discoverer: "Andy Ward (@amrward-cpu)"
discovered_date: '2026-12-25'
viewer: solar-orbit
coords:
  ra_deg: 36.14329166666667
  dec_deg: -4.511722222222223
  epoch_mjd: 58816.33349
identifiers:
- H503841
- H503840
- H503834
- H473813
- H503836
- H503838
- H503843
- H503845
- H503846
summary_rows:
- label: 2019 Subaru arc
  value: 36 positions over 65.96 days
- label: Nominal distance from Sun
  value: 45 au in 2019
- label: 2016 test
  value: 82 usable exposures on 22 nights
images:
  cutouts:
  - src: findings/assets/aw-tno-001/s16.webp
    label: DECam 2016 Aug–Dec · path score map
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/aw-tno-001/s17.webp
    label: DECam 2017 Aug–Dec · path score map
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/aw-tno-001/j18.webp
    label: DECam 2018 Jan · path score map
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/aw-tno-001/s18.webp
    label: DECam 2018 Aug–Nov · path score map
    crosshair:
    - 0.5
    - 0.5
  fov_arcsec: 10.65
  scale_label: 10.65 arcsec across · N up, E left
viewer_data:
  el:
    a: 40.3023813663
    e: 0.1356718242
    i: 17.5270547559
    node: 120.0997639185
    peri: 109.0285089126
    M0: 158.8164300879
    n: 0.0038521928
    epoch: 2458791.8340250077
  obs_jd:
  - 2458755.94283
  - 2458755.9541
  - 2458756.00915
  - 2458756.02745
  - 2458756.04579
  - 2458780.01458
  - 2458780.03661
  - 2458780.05861
  - 2458780.07674
  - 2458783.7934
  - 2458783.80457
  - 2458783.81576
  - 2458783.93225
  - 2458783.95055
  - 2458783.96883
  - 2458787.99932
  - 2458788.02139
  - 2458788.04341
  - 2458788.06158
  - 2458788.86052
  - 2458788.87174
  - 2458788.9409
  - 2458788.95227
  - 2458789.03116
  - 2458814.825
  - 2458814.84361
  - 2458814.84715
  - 2458814.86927
  - 2458816.83349
  - 2458816.8462
  - 2458816.84868
  - 2458816.86038
  - 2458821.78879
  - 2458821.80738
  - 2458821.82949
  - 2458821.89987
credit:
  observed_by: Original Subaru observing teams (T09), HSC-SSP and the CTIO Blanco DECam observing teams (W84), including DES.
    See the exposure manifest for programme IDs.
  measured_by: Original MPC contributors for the 2019 positions. The earlier peaks and DECam photometry are part of this AI-assisted
    archival analysis.
  found_by: Andy Ward proposed the linkage and investigated archival counterparts with assistance from OpenAI Codex. AW-TNO-001
    is an informal label. Official discovery credit is unresolved.
data:
  survey: Subaru HSC and Blanco DECam
  release: MPC ITF, HSC-SSP PDR3 Wide, NOIRLab Astro Data Archive, Legacy Surveys DR10 South, JPL DE440s
  usage_rules: Public data. The images show derived aperture responses. Credit the original surveys and archives when reusing
    the measurements.
known_check:
  date: '2026-12-25'
  sources:
  - MPC ITF, MPCORB and archived unnumbered observations
  - JPL SBDB and Horizons
  - IMCCE SkyBoT
  - Giorgi Table S5
  - Skydex
  result: No compelling match in the screened samples. All 36 positions were in the ITF snapshot. The closest SkyBoT return
    in a T09 cone on 29 November 2019 was 350.8 arcsec from its centre. The 15 dated Skydex proximity flags differ by at least
    1.43 degrees at their own epochs. The remaining flag is a galaxy catalogue. Search limits are in the notes.
reported_to: MPC identification submitted 2026-12-25 for the nine 2019 ITF tracklets. Outcome pending. No new astrometry submitted.
reproduce:
  command: python3 findings/code/aw-tno-001/verify.py
  files:
  - path: findings/code/aw-tno-001/decam.csv
    label: 310 public exposure and reference URLs, predictions, masks and scores
  - path: findings/code/aw-tno-001/early-peaks.csv
    label: Six provisional early peaks for inspection only
  - path: findings/code/aw-tno-001/early-search.csv
    label: Retrospective HSC search diagnostics
  - path: findings/code/aw-tno-001/fit.py
    label: Refit the published arc and the tentative extension
  - path: findings/code/aw-tno-001/heldout.csv
    label: 2019 leave-one-night-out residuals
  - path: findings/code/aw-tno-001/j18-1.csv
    label: j18-1 · nightly target and translated paths
  - path: findings/code/aw-tno-001/nights.csv
    label: Nightly weights and target responses
  - path: findings/code/aw-tno-001/photometry.py
    label: Optional pixel reduction and aperture tests
  - path: findings/code/aw-tno-001/proximity.csv
    label: Angular separations at the dates of the Skydex proximity flags
  - path: findings/code/aw-tno-001/README.md
    label: Data sources, tests and limitations
  - path: findings/code/aw-tno-001/residuals.csv
    label: Two fit solutions and residuals
  - path: findings/code/aw-tno-001/s16-1.csv
    label: s16-1 · nightly target and translated paths
  - path: findings/code/aw-tno-001/s16-2.csv
    label: s16-2 · nightly target and translated paths
  - path: findings/code/aw-tno-001/s17-1.csv
    label: s17-1 · nightly target and translated paths
  - path: findings/code/aw-tno-001/s17-2.csv
    label: s17-2 · nightly target and translated paths
  - path: findings/code/aw-tno-001/s18-1.csv
    label: s18-1 · nightly target and translated paths
  - path: findings/code/aw-tno-001/scores.csv
    label: Track scores, raw tests and translated backgrounds
  - path: findings/code/aw-tno-001/second-orbit-test.csv
    label: Checks without earlier Subaru positions in the orbit fit
  - path: findings/code/aw-tno-001/subaru-2019.txt
    label: Original MPC 80-column observations, station T09
  - path: findings/code/aw-tno-001/verify.py
    label: Recalculate the four contrasts from the nightly measurements
  data_inputs: Original T09 records and derived trial positions included. For JPL DE440s, HSC PDR3 and DECam image access
    see the README and decam.csv.
---

## Plain-language summary

Nine short sequences of Subaru observations may show one object orbiting beyond Neptune. In images from a second telescope, a faint spot appears when the exposures are aligned along its predicted path.

## Introduction

I looked for slow objects among unlinked observations in the Minor Planet Center’s Isolated Tracklet File (ITF). This candidate spans eight nights from 29 September to 4 December 2019 at Subaru (T09), with two tracklets on 27 October.

## Methods

I fitted a heliocentric orbit to 36 published positions and examined earlier Hyper Suprime-Cam images for possible matches. I used six tentative Subaru peaks from 2014–15 to extend the trial orbit, then used 2017 DECam data to refine the path for a test on previously unmeasured 2016 images. Before measuring the 2016 signal, I fixed the path and required a score above four, higher than every valid comparison path, with consistent results in two disjoint halves.

## Results

The 2019 fit has a radial RMS residual of 0.199 arcsec. The displayed orbit uses those data alone and places the candidate about 45 au from the Sun in November 2019. In 2016, 19 of 22 nights showed positive flux after background subtraction, and the first and second halves scored 5.90 and 5.36.

| DECam period | Usable nights | Score | Strongest control |
|---|---:|---:|---:|
| Aug–Dec 2016 | 22 | 8.50 | 3.37 |
| Aug–Dec 2017 | 28 | 11.20 | 2.95 |
| Jan 2018 | 3 | 1.62 | 3.83 |
| Aug–Nov 2018 | 6 | 3.87 | 3.39 |

## Discussion

Scores use the scatter of paths displaced by 7–19 arcsec. The controls share pixels, so these scores cannot be interpreted as Gaussian detection significances. The 2016 score falls to 1.62 without the 2017 correction, and neither 2018 sample clears the threshold. In a separate reconstruction using 2017 and 2019, the early Subaru peak lies 1.31 arcsec from the forecast. Independent astrometry of the early images would test whether they truly extend the arc. The MPC submission covers only the proposed link among the nine 2019 tracklets.
