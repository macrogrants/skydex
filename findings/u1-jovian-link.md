---
id: u1-jovian-link
name: U1 · Jupiter satellite candidate
short_description: One orbit links two reported tracks near Jupiter across 19 years of archival data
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
- j005c5
- jw35003
coords:
  ra_deg: 133.2276506800332
  dec_deg: 19.102694347724153
  epoch_mjd: 52695.45501838981
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/u1-jovian-link/tracked.webp
    label: Following U1 · 16 CFHT exposures · 8 July 2010
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/fixed.webp
    label: Fixed sky · 16 CFHT exposures · 8 July 2010
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/u1-jovian-link/reverse.webp
    label: Reversed motion · 16 CFHT exposures · 8 July 2010
    crosshair:
    - 0.5
    - 0.5
  cutout_label: Same field and brightness scale. The crosshair marks the center of each stack.
  fov_arcsec: 10.15
  scale_label: 10.15″ across · north up, east left
viewer_data:
  plot:
    mode: scatter
    x_label: Predicted minus observed east (arcsec)
    y_label: Predicted minus observed north (arcsec)
    series:
    - label: Image fit
      points:
      - - -0.014123
        - 0.04944
      - - 0.156226
        - 0.010737
      - - -0.017531
        - -0.021422
      - - -0.05293
        - 0.003699
      - - -0.04577
        - 0.019419
      - - -0.064331
        - -0.026892
      - - -0.096389
        - 0.098636
      - - 0.018513
        - 0.044739
      - - -0.03549
        - -0.069253
      - - 0.042414
        - 0.10853
      - - 0.217001
        - -0.053814
      - - -0.179527
        - -0.032223
      - - 0.053001
        - -0.028449
      - - 0.106181
        - -0.06755
      - - 0.038227
        - -0.01022
      - - -0.088338
        - 0.18683
      - - 0.052878
        - -0.101289
      - - 0.013174
        - 0.025684
      - - 0.007169
        - -0.000958
      - - -0.04817
        - 0.078752
      - - -0.044886
        - -0.011647
      - - 0.016022
        - -0.104864
      - - 0.006265
        - 0.081093
      - - 0.066756
        - 0.195398
      - - -0.05747
        - -0.031233
      - - 0.010404
        - -0.103524
      - - 0.120326
        - -0.049112
      - - -0.037973
        - -0.004787
    - label: j005c5 · excluded
      points:
      - - -0.436805
        - -0.143401
      - - -0.713492
        - 0.029064
      - - -0.741598
        - -0.018273
      - - -0.248842
        - -0.462797
      - - -0.249115
        - -0.353168
    - label: jw35003 · excluded
      points:
      - - -0.468763
        - -0.114503
      - - -0.859129
        - -0.187321
      - - -0.030591
        - 0.033528
      - - 0.319059
        - 0.268285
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
    label: 47 archive products with source URLs and hashes
  data_inputs: Use Python 3.13 with numpy, scipy, astropy, jplephem and requests. The fit downloads the JPL DE440s kernel. Each check row carries an MPC observation
    ID. The first five are j005c5 and the next four jw35003.
credit:
  observed_by: Original CFHT MegaCam teams and Blanco DECam observers including Scott S. Sheppard and collaborators. Archive products are listed in images.csv.
  measured_by: Matthew Lee with Codex for the archival remeasurements. The original observers separately reported j005c5 and jw35003 to the MPC.
  found_by: Matthew Lee (@matthewlee626) with OpenAI Codex for the image search, orbit fitting and proposed linkage. The date refers to the linkage recorded in the
    project history, in UTC.
data:
  survey: CFHT MegaCam, Blanco DECam, MPC Isolated Tracklet File
  release: Public CFHT programs 03AC17, 03AH55, 10AD95 and 16BP06 and DECam programs 2021B-0332 and 2022A-246202.
  usage_rules: The displayed images are derived stacks from public CFHT exposures accessed through CADC. The astrometry also uses the NOIRLab Astro Data Archive and
    prior MPC reports.
known_check:
  date: '2026-12-26'
  sources:
  - MPC Isolated Tracklet File
  - Project comparison against 107 cataloged irregular satellites
  - thunkii/jovian-moon-hunt JMRD and additional candidate tables
  - Skydex findings and open PRs
  result: No matching orbit found in the comparisons performed. Nine earlier MPC positions match the proposed track. Of 43 candidate tracks checked, the nearest individual
    position was about 435 arcsec from this prediction.
reported_to: Earlier tracklets were reported to the MPC in 2011 and 2018. No separate MPC submission of this linkage is documented here.
---

## Plain-language summary

Could two short tracks reported seven years apart belong to the same moon of Jupiter? I found a faint moving source in archival images and fit an orbit that passes within one arcsecond of every position in both tracks. I use U1 as a working label.

## Introduction

I started with Canada–France–Hawaii Telescope images from February 2003. Over three nights a Sun-centered orbit fit the measurements about as well as a Jupiter-centered one. To tell the two apart, I followed the source through 2022 using images from [CADC](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/cfht/) and [NOIRLab](https://astroarchive.noirlab.edu/).

## Methods

I measured 28 positions on 11 nights using 47 exposures. The fit uses Jupiter's gravity, solar and Saturnian tides, topocentric observatory positions and light travel time. I searched the [MPC Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) with an earlier orbit and excluded all nine matching positions from the final fit.

For the images shown here, I omitted the July 8, 2010 positions and refit the other 25. I stacked the same 16 exposures following the prediction, holding the sky fixed and reversing the motion.

## Results

The fitted positions have a radial RMS residual of 0.111 arcsec. The largest miss among the five October 2011 positions of j005c5 and four May 2018 positions of jw35003 is 0.879 arcsec. The tracked image peaks at the center in each half of the sequence. The center's local contrast is 11.45 for the full tracked sequence, −0.33 for the fixed sky and −0.86 for reversed motion.

## Discussion

I propose a linkage of earlier observations. The tracklets informed subsequent work, and the cutouts were selected with prior knowledge of the track. These contrast scores measure variation against nearby sky and do not give a search-wide false-alarm probability. I found no match in the [JMRD and other candidate tables](https://github.com/thunkii/jovian-moon-hunt/tree/b4fade6e5bb8a3e226aeae74723f3823259581b3/data/astrometry) checked. A useful next test is a recovery at a new opposition with the predicted path saved before examining the images.
