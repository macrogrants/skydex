---
parent: decam-dtn0013
id: dtn0013-vst-second-telescope
title: "A second telescope: ESO's VST shows DTN0013 where its orbit puts it"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "ESO's VST telescope, which played no part in finding DTN0013, shows it on 4 October 2024 where its public orbit puts it: S/N 5.9 and 5.0 in two separate programs, and no empty place is as bright. Eight fainter DTN objects show only when added together."
images:
  figure: findings/followups/decam-dtn0013/assets/vst-second-telescope/figure.webp
  figure_caption: "a: eight 600 s images of 4 October 2024 added along the predicted motion of DTN0013. b: the same for eight fainter objects, all added together. c: the sum of b at 200,000 sets of random places. a to c are from the first program. d: expected and measured S/N of all 14 image sets, bars 1 sigma. North up, east left; the red ring marks the predicted place."
evidence:
  - label: "Images"
    value: "26 public g images of 600 s, ESO VST with OmegaCAM, program 114.27TW.001 (VST time of INAF), nights of 4 and 5 October and 28 and 29 November 2024 (UTC)"
  - label: "DTN0013, first program"
    value: "4 October 2024: S/N 5.9, none of 400 empty places as bright; 0.15 +/- 0.14 arcsec east and 0.12 +/- 0.13 arcsec south of the predicted place; g about 25.2. On 5 October a star covers the place."
  - label: "DTN0013, second program"
    value: "S/N 5.0 at the predicted place and 5.3 at the peak 0.2 arcsec away; none of 500 empty places as bright; S/N 4.1 without the best of the eight images; g 25.3 +/- 0.2"
  - label: "Blind check"
    value: "A separate AI reviewer got the raw images and eight places without names. It gave DTN0013 97 %, three artificial bodies planted into the images 97 to 99 %, and four empty places at most 2 %."
  - label: "Eight fainter objects together"
    value: "DTN0010, 0011, 0017, 0019, 0020, 0023, 0024, 0028: S/N 4.3 for the sum, reached by 2 of 200,000 sets of random places; 3.6 in the second program, reached by 0.8 % of random sets"
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/measured.csv
      label: "Expected and measured S/N for each object, both programs"
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/blind_review.csv
      label: "What the reviewer said about each of the eight places"
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/images.csv
      label: "ESO archive names of the images and flats"
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/vst.py
      label: "First program: plate solution on Gaia DR3, template from the other nights, sum along the motion"
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/vst2.py
      label: "Second program: other plate solution, measured star pattern, crossed convolution"
    - path: findings/followups/decam-dtn0013/code/vst-second-telescope/eph2.py
      label: "Second program: places from the public orbits"
  data_inputs: "Raw OmegaCAM images from the ESO Science Archive, program 114.27TW.001; Gaia DR3; orbits from the public DTN pages"
---

## Findings

**ESO's VST shows DTN0013 on 4 October 2024 at the place that its public orbit gives. Two separate programs find it with S/N 5.9 and 5.0, and neither finds an empty place as bright (0 of 400 and 0 of 500).** The orbit comes from Dark Energy Camera images only. No image of 2024 and no image of the VST was used for it. This is a second telescope and a new year.

Ten more public DTN objects lie in the same VST images. Most are fainter than g = 26, too faint to be seen singly there. Eight of them, added together at their predicted places, reach S/N 4.3 in the first program and 3.6 in the second. The same sum at random places reaches that in 2 of 200,000 tries and in 0.8 % of the tries.

### All eleven objects

| Object | Images of 2024 | Expected g | Expected S/N | S/N, first program | S/N, second program |
|---|---|---|---|---|---|
| DTN0004 | November | 25.5 | 2.8 | 2.1 | 1.3 |
| DTN0010 | October | 26.2 | 2.8 | 0.7 | 0.9 |
| DTN0011 | October | 26.4 | 2.4 | 1.1 | 0.7 |
| DTN0013 | October | 25.7 | 3.9 | 5.9 | 5.0 |
| DTN0017 | October | 26.3 | 2.4 | 2.1 | 1.9 |
| DTN0017 | November | 26.3 | 1.6 | 0.7 | -0.2 |
| DTN0019 | October | 26.4 | 2.2 | 2.7 | 2.1 |
| DTN0019 | November | 26.5 | 1.4 | 0.8 | 1.2 |
| DTN0020 | October | 26.2 | 2.4 | 1.6 | 1.1 |
| DTN0020 | November | 26.2 | 1.6 | 1.0 | 0.9 |
| DTN0021 | November | 26.2 | 1.6 | 3.6 | 3.3 |
| DTN0023 | October | 26.6 | 1.8 | 0.8 | 0.9 |
| DTN0024 | October | 26.8 | 1.4 | 1.4 | 1.2 |
| DTN0028 | October | 26.6 | 2.0 | 1.6 | 1.4 |

The expected brightness comes from the absolute magnitude on each page and the usual colour of red distant objects. All eleven together show 0.89 +/- 0.12 of the expected light in the first program and 0.79 +/- 0.13 in the second.

### How it was measured

- The images were taken for another purpose, a search for faint moons around Neptune. They are raw files of the ESO archive, public since the autumn of 2025.
- Each detector was calibrated with twilight flats and placed on the sky with Gaia DR3 stars (0.01 to 0.03 arcsec).
- The images of the other nights give a template of stars and galaxies, which was taken away. Places with bright stars were left out.
- The images were then added along the motion that the public orbit gives. Nothing was fitted: the value counts at the predicted place itself. For DTN0013 the peak within 0.45 arcsec was read too, and the empty places were searched in the same way.
- The second program was written later and shares no code with the first. It solves the plates in the other direction, measures the star pattern instead of assuming its shape, removes the fixed sky by crossed convolution (Zackay, Ofek and Gal-Yam 2016) and works out the places with another orbit program. The two orbit programs agree within 0.02 arcsec.
- For the blind check, three artificial bodies (g 25.2, 25.2 and 25.7) were planted into the raw images. The reviewer was told that any number of the eight places could be real, and wrote its own program.

### What this does not settle

- Only DTN0013 is seen by itself. DTN0021 in November (3.6 and 3.3) is a hint. The sum says that fainter objects are where their orbits put them, not which ones or how many of the eight.
- DTN0013 is about 0.4 mag brighter here than its page suggests, about 2 sigma. This may be chance or a real change of its light.
- S/N 5 to 6 is enough at a place known beforehand. It would not be enough to discover an object.
- All eight places of the blind check shared the motion of DTN0013. The reviewer noticed this and said that the images alone cannot tell a planted light from a natural one.
- DTN0021 could not be tested in October 2024: its place falls between the detectors of the camera on both nights.
- No positions from these images were sent to the Minor Planet Center. The objects stay candidates until it has processed the reports.
