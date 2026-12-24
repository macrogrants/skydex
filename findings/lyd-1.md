---
id: lyd-1
name: "LYD 1 (TIC 341593794)"
short_description: "Faint red star that is probably two stars, 0.14 arcseconds apart"
claim: "TIC 341593794 (Gaia DR4 1117235789575854336, G = 18.05) is a candidate close pair: Gaia DR4 epoch images and Euclid VIS both fit a companion at 0.142 arcsec, position angle about 170 deg, flux ratio about 0.25, sharing the primary's proper motion."
claim_type: new discovery
kind: visual-binary-candidate
uat:
  - Visual binary stars
  - M dwarf stars
  - Space astrometry
moving: false
discoverer: "Lorenzo Graziano (@dolentstar)"
discovered_date: "2026-12-18"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
coords:
  ra_deg: 134.26710604
  dec_deg: 67.95449109
  epoch_mjd: null
identifiers:
  - "TIC 341593794"
  - "Gaia DR4 1117235789575854336"
  - "2MASS J08570420+6757177"
summary_rows:
  - label: separation
    value: "0.142 arcsec"
    dim: "Gaia 2014.7-2020.0; Euclid 2024.8: 0.140-0.145"
  - label: position angle
    value: "170.6 deg (Gaia), 167.5 deg (Euclid)"
  - label: flux ratio
    value: "0.245 (G), 0.25-0.26 (VIS)"
  - label: status
    value: "candidate, not resolved in an image"
viewer_data:
  plot:
    mode: scatter
    title: "LYD 1: Gaia image sharpness against scan direction"
    x_label: "Angle between the Gaia scan and the pair (deg)"
    y_label: "Image sharpness (1 = single star)"
    x_min: 0
    x_max: 90
    y_min: 0.55
    y_max: 1.1
    y_ref: 1.0
    series:
      - label: "Two stars 0.142 arcsec apart (fit)"
        style: line
        points:
          - [0, 0.654]
          - [5, 0.655]
          - [10, 0.659]
          - [15, 0.666]
          - [20, 0.677]
          - [25, 0.691]
          - [30, 0.709]
          - [35, 0.731]
          - [40, 0.757]
          - [45, 0.786]
          - [50, 0.818]
          - [55, 0.851]
          - [60, 0.884]
          - [65, 0.915]
          - [70, 0.943]
          - [75, 0.967]
          - [80, 0.985]
          - [85, 0.996]
          - [90, 1.0]
      - label: "Gaia DR4, 55 epochs"
        style: points
        points:
          - [74.911, 0.686]
          - [82.29, 0.996]
          - [31.097, 0.709]
          - [29.182, 0.667]
          - [78.486, 0.967]
          - [49.766, 0.809]
          - [22.901, 0.63]
          - [89.229, 0.962]
          - [23.407, 0.644]
          - [59.159, 0.9]
          - [70.08, 0.987]
          - [9.874, 0.675]
          - [74.017, 1.008]
          - [14.015, 0.67]
          - [84.599, 1.018]
          - [59.391, 0.909]
          - [79.812, 0.916]
          - [30.097, 0.697]
          - [16.749, 0.64]
          - [74.174, 0.937]
          - [3.101, 0.65]
          - [64.836, 0.921]
          - [46.469, 0.788]
          - [2.613, 0.654]
          - [67.004, 0.909]
          - [67.168, 0.946]
          - [1.148, 0.67]
          - [68.66, 0.922]
          - [36.604, 0.751]
          - [41.511, 0.761]
          - [78.52, 0.999]
          - [83.235, 1.036]
          - [13.879, 0.692]
          - [54.47, 0.884]
          - [54.369, 0.857]
          - [20.069, 0.691]
          - [7.842, 0.666]
          - [54.917, 0.867]
          - [43.725, 0.764]
          - [54.808, 0.842]
          - [49.021, 0.801]
          - [89.89, 1.012]
          - [42.62, 0.765]
          - [64.992, 0.926]
          - [36.869, 0.749]
          - [35.952, 0.737]
          - [82.365, 1.024]
          - [15.941, 0.681]
          - [37.156, 0.768]
          - [50.717, 0.822]
          - [34.841, 0.717]
          - [83.033, 1.005]
          - [16.433, 0.648]
          - [36.081, 0.73]
          - [51.175, 0.824]
reproduce:
  command: python3 findings/code/lyd-1/analyze.py
  files:
    - path: findings/code/lyd-1/analyze.py
      label: Gaia fit, held-out test, bootstrap and shuffled-angle control
    - path: findings/code/lyd-1/gaia_epoch_profiles.csv
      label: Gaia DR4 image profile harmonics, 122 transits
    - path: findings/code/lyd-1/results.json
      label: Output of the script
    - path: findings/code/lyd-1/plot_points.json
      label: Points of the graph
    - path: findings/code/lyd-1/euclid_vis_fits.csv
      label: Euclid VIS fits for the target and control stars (derived numbers, no pixels)
  repo: null
  data_inputs: "Gaia DR4 epoch images of source 1117235789575854336 (Gaia archive); Euclid DR1 VIS calibrated frames, visit 4142"
credit:
  observed_by: "ESA Gaia (DPAC); ESA Euclid (Euclid Consortium)"
  measured_by: "Lorenzo Graziano"
  found_by: "Lorenzo Graziano"
data:
  survey: "Gaia; Euclid"
  release: "Gaia DR4; Euclid DR1"
  usage_rules: "No Euclid pixels attached. Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026, CC BY-NC 3.0 IGO, DOI 10.57780/esa-d079c51. Gaia data: ESA/Gaia/DPAC."
known_check:
  date: "2026-12-24"
  sources:
    - "SIMBAD (CfA mirror, 30 arcsec)"
    - "WDS and VSX (VizieR CfA mirror)"
    - "NED"
    - "ExoFOP-TESS"
    - "arXiv, OpenAlex and Zenodo (TIC and Gaia identifiers)"
    - "Gaia DR4 non-single-star and resolved-pair tables (2026-12-18)"
    - "Skydex"
  result: "Not found as a double star in these sources. NED and ExoFOP list it as a single source. Not checked: Gemini archive (login needed) and the main SIMBAD site (offline)."
reported_to: "not yet"
---

## Plain-language summary
LYD 1 looks like one faint red star, but two space telescopes, Gaia and Euclid, both see its light stretched in the way a close pair would stretch it. The two stars are probably red dwarfs travelling together, too close for either telescope to show them as separate points.

## Introduction
Pairs closer than a few tenths of an arcsecond usually appear in Gaia as single sources with poor fits. The epoch images in Gaia DR4 allow such pairs to be measured; Marquart (arXiv:2612.32202) did this for stars brighter than G = 13, and this target is about five magnitudes fainter.

## Methods
I fitted one-star, elongated and two-star models to 122 Gaia transits in 55 epochs, predicting each quarter of the data from the other three, and repeated the test 100 times with shuffled scan angles. I then fitted two short Euclid VIS exposures from 13 October 2024 with a point-source shape built from neighbouring stars, using those neighbours as controls; three longer exposures were left out because the star is saturated. The analysis was done with the help of AI tools.

## Results
In Gaia the two-star model beats the elongated one in 51 of 55 held-out epochs, and its gain over a round star (0.085) is far above the best shuffled trial (0.013).

| | Gaia DR4, 2014.7-2020.0 | Euclid VIS, 2024.8 |
|---|---|---|
| Separation | 141.7 ± 1.1 mas | 140-145 mas |
| Position angle | 170.6 ± 0.7 deg | 167.2-167.8 deg |
| Flux ratio | 0.245 ± 0.008 | 0.25-0.26 |

Errors are statistical only. In Euclid, one star leaves 26-34% of the signal unexplained and two leave 4-5%; no control star leaves more than about 9%. The system moves 96 mas/yr, so an unrelated background star would have shifted by about 0.7 arcsec between the two datasets.

## Discussion
This is a candidate: neither telescope separates the stars, the two Euclid exposures share one visit, and nobody independent has checked the analysis. The target is the clearest of four finalists drawn from 85 measured candidates, and was chosen partly because Gaia and Euclid gave the same angle, so only the separation, flux ratio and shared motion are independent tests. The Gaia DR4 parallax (3.43 ± 0.25 mas) comes from a single-star solution and may be biased, which leaves the distance, masses and orbit uncertain; the 3 deg change in angle is not claimed here as orbital motion. Speckle or adaptive-optics imaging on a northern telescope of at least 4 m would settle it.
