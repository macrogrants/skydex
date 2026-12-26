---
id: u1-jovian-link
name: JML001 · Candidate irregular satellite of Jupiter
short_description: JML001 — A candidate moon of Jupiter tracked in archival images from 2003 to 2022
claim: A retrograde orbit about Jupiter fits 28 archival positions from 2003 to 2022 and predicts all nine positions of j005c5 and jw35003 within 0.88 arcsec.
claim_type: link
status: candidate
kind: jovian-satellite-linkage
uat:
- Jovian satellites
- Irregular satellites
- Orbit determination
- Astrometry
moving: true
discoverer: Matthew Lee (@matthewlee626)
discovered_date: '2026-12-15'
identifiers:
- JML001
- U1
- j005c5
- jw35003
coords:
  ra_deg: 133.2276506800332
  dec_deg: 19.102694347724153
  epoch_mjd: 52695.45501838981
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/u1-jovian-link/2003-02-25.webp
    label: 25 Feb 2003 · CFHT · 3 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2003-02-27.webp
    label: 27 Feb 2003 · CFHT · 3 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2003-02-28.webp
    label: 28 Feb 2003 · CFHT · 3 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2003-03-27.webp
    label: 27 Mar 2003 · CFHT · 2 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2010-07-08.webp
    label: 8 Jul 2010 · CFHT · 16 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2010-07-10.webp
    label: 10 Jul 2010 · CFHT · 3 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2010-07-12.webp
    label: 12 Jul 2010 · CFHT · 9 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2021-08-31.webp
    label: 31 Aug 2021 · DECam · 2 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2022-08-30.webp
    label: 30 Aug 2022 · DECam · 2 exposures
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/2022-09-02.webp
    label: 2 Sep 2022 · DECam · 2 exposures
    crosshair:
    - 0.5
    - 0.5
  cutout_label: JML001 across 10 nights. Each crosshair marks the position predicted without that night.
  fov_arcsec: 12.1
  scale_label: Prediction at center · 12.1″ wide · N up, E left
viewer_data:
  plot:
    mode: scatter
    x_label: Observation year
    y_label: Prediction error (arcsec) · 0 = exact
    y_ref: 0
    series:
    - label: Night left out (28)
      points:
      - - 2003.1519316
        - 0.05472
      - - 2003.1519657
        - 0.17495
      - - 2003.1519973
        - 0.01629
      - - 2003.1570668
        - 0.07233
      - - 2003.1571077
        - 0.06774
      - - 2003.1571527
        - 0.0881
      - - 2003.1600542
        - 0.15629
      - - 2003.1600953
        - 0.05398
      - - 2003.1601365
        - 0.07957
      - - 2003.2338332
        - 0.12794
      - - 2003.2339185
        - 0.24333
      - - 2010.5165178
        - 0.18049
      - - 2010.5166004
        - 0.07968
      - - 2010.516675
        - 0.1456
      - - 2010.5220091
        - 0.03622
      - - 2010.5220237
        - 0.21827
      - - 2010.5220383
        - 0.10288
      - - 2010.5274949
        - 0.03494
      - - 2010.5275452
        - 0.00836
      - - 2010.5276443
        - 0.09952
      - - 2017.1496649
        - 0.05457
      - - 2017.1496946
        - 0.13285
      - - 2021.6631293
        - 0.14066
      - - 2021.6634699
        - 0.26993
      - - 2022.6607718
        - 0.09476
      - - 2022.6607996
        - 0.11508
      - - 2022.6689934
        - 0.16628
      - - 2022.6690251
        - 0.00415
    - label: MPC reports (9)
      points:
      - - 2011.8004469
        - 0.459742
      - - 2011.8004676
        - 0.714083
      - - 2011.8004873
        - 0.741823
      - - 2011.8059333
        - 0.525456
      - - 2011.8059998
        - 0.432187
      - - 2018.3592973
        - 0.482545
      - - 2018.3593575
        - 0.879313
      - - 2018.3789495
        - 0.045386
      - - 2018.3790112
        - 0.416864
reproduce:
  command: python3 findings/code/u1-jovian-link/fit.py
  files:
  - path: findings/code/u1-jovian-link/positions.csv
    label: ICRS positions in degrees, UTC MJD, MPC station, uncertainty in arcsec and exposure or observation IDs
  - path: findings/code/u1-jovian-link/fit.py
    label: Fit the image positions and check both tracklets
  - path: findings/code/u1-jovian-link/seed.json
    label: Initial estimate from 2003 and 2010
  - path: findings/code/u1-jovian-link/orbit.json
    label: Jupiter-relative fitted state and formal covariance
  - path: findings/code/u1-jovian-link/images.csv
    label: Archive URLs and hashes for 47 exposures, including separate detector files
  - path: findings/code/u1-jovian-link/prediction_errors.py
    label: Refit without each night and reproduce the chart as CSV
  - path: findings/code/u1-jovian-link/prediction_errors.csv
    label: All 37 chart points with UTC dates, angular errors and source IDs
  data_inputs: Use Python 3.13 with numpy, scipy, astropy, jplephem and requests. The fit downloads the JPL DE440s kernel. Run python3 findings/code/u1-jovian-link/prediction_errors.py
    to reproduce the plot. The first five MPC rows are j005c5 and the last four are jw35003.
credit:
  observed_by: Original CFHT MegaCam teams and Blanco DECam observers including Scott S. Sheppard and collaborators. Archive products are listed in images.csv.
  measured_by: Matthew Lee with Codex for the archival remeasurements. The original observers separately reported j005c5 and jw35003 to the MPC.
  found_by: Matthew Lee (@matthewlee626) with OpenAI Codex for the image search, orbit fitting and proposed linkage. The date refers to the linkage recorded
    in the project history, in UTC.
data:
  survey: CFHT MegaCam, Blanco DECam, MPC Isolated Tracklet File
  release: Public CFHT programs 03AC17, 03AH55, 10AD95 and 16BP06 and DECam programs 2021B-0332 and 2022A-246202.
  usage_rules: The stacks use public CFHT MegaCam exposures from CADC and Blanco DECam exposures from the NOIRLab Astro Data Archive. The comparison positions
    come from prior MPC reports.
known_check:
  date: '2026-12-26'
  sources:
  - MPC Isolated Tracklet File
  - Project comparison against 107 cataloged irregular satellites
  - thunkii/jovian-moon-hunt JMRD and additional candidate tables
  - Skydex findings and open PRs
  result: No matching orbit found in the comparisons performed. Nine earlier MPC positions match the proposed track. Of 43 candidate tracks checked, the
    nearest individual position was about 435 arcsec from this prediction.
reported_to: Earlier tracklets were reported to the MPC in 2011 and 2018. No separate MPC submission of this linkage is documented here.
---

## Plain-language summary

Could two short tracks recorded seven years apart belong to the same moon of Jupiter? I traced a faint source through 19 years of archival images. One orbit passes within one arcsecond of all nine reported positions. I use **JML001** as a working label. I originally called it U1.

## Introduction

I started with Canada–France–Hawaii Telescope images from February 2003. Over three nights a Sun-centered orbit fit the measurements about as well as a Jupiter-centered one. To tell the two apart, I followed the source through 2022 using images from [CADC](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/cfht/) and [NOIRLab](https://astroarchive.noirlab.edu/).

## Methods

I measured 28 positions on 11 nights using 47 exposures. The model includes Jupiter’s gravity, solar and Saturnian tides, observatory locations and light travel time.

**The crosshair marks a prediction.** I left out one night at a time, refit the orbit and shifted that night’s filtered exposures to follow the predicted motion. Each frame shows a different patch of sky on the same contrast scale. The ten stacks use 45 exposures. I kept the two 2017 measurements in the plot but omitted the images because the source was near the detector edge.

**Each dot shows how far the prediction missed.** Zero means an exact match. For the 28 image measurements, I used the orbit fitted without that night. For the nine positions from the [MPC Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz), I used the fit to all 28 image measurements. The nine reports were excluded from every fit shown here.

## Results

The root mean square error was **0.127″** when each night was left out and **0.111″** when fitting all 28 positions together. The largest miss among the five October 2011 positions of j005c5 and four May 2018 positions of jw35003 was **0.879″**.

## Discussion

I found the two tracks with an earlier orbit. They guided later work, and I knew where to select the cutouts. These are retrospective tests. I found no match in the [JMRD and other candidate tables](https://github.com/thunkii/jovian-moon-hunt/tree/b4fade6e5bb8a3e226aeae74723f3823259581b3/data/astrometry) checked. A useful next test would be a recovery in a new observing season with the prediction saved before inspecting the images.

## Corrections

2026-12-26 — I changed the working label from U1 to JML001 and replaced the [single-night comparison](https://github.com/macrogrants/skydex/tree/36e41e4d1a8c60d0115b024e379dba03b6872385/findings/assets/u1-jovian-link) and east–north plot with dated stacks and prediction errors by year. The underlying measurements and full orbit fit are unchanged.
