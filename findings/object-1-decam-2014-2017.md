---
id: object-1-decam-2014-2017
name: "Object 1 (candidate scattered-disc object)"
short_description: "Candidate new scattered-disc object on a 124 AU, very eccentric orbit, seen in archival DECam images over three years"
claim: "A candidate new trans-Neptunian object, found blind in archival CTIO DECam images and seen at three oppositions (2014, 2016, 2017), follows one scattered-disc orbit (a about 124 AU, e 0.72, q 34 AU, i 22 degrees) fitting every position to 0.11 arcsec rms, and matches no object in the MPC's catalogues."
claim_type: new discovery
kind: trans-neptunian-object
moving: true
discoverer: "Sam Shapley (@samshapley)"
discovered_date: "2026-11-13"
viewer: solar-orbit

images:
  cutouts:
    - src: "findings/assets/object-1-decam-2014-2017/2014.webp"
      label: "2014-03-28 · DECam VR · 3 frames (1,040 s), median along the orbit"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/object-1-decam-2014-2017/2016.webp"
      label: "2016-03-28 to 04-01 · DECam VR · 24 × 40 s, median along the orbit"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/object-1-decam-2014-2017/2017.webp"
      label: "2017-03-20 · DECam i · 46 × 180 s, median along the orbit"
      crosshair: [0.5, 0.5]
  fov_arcsec: 37
  survey: auto
  blink_surveys: []
  scale_label: "37\" (about 900,000 km at 34 AU); N up, E left"
  figure: null
  figure_caption: null

identifiers: ["ITF S013737 (unlinked DECam tracklet of 2014-03-28, identified here as this object)"]

summary_rows:
  - label: orbit
    value: "a 123.5 AU, e 0.722, i 21.97°"
    dim: "q 34.4 AU; 95% range of a 123.2-123.8 AU"
  - label: arc
    value: "2014-03-28 to 2017-04-05"
    dim: "three oppositions, 10 nights"
  - label: fit
    value: "0.11\" rms"
    dim: "one orbit through all positions, ITF tracklet included"
  - label: distance
    value: "34-35 AU"
    dim: "close to perihelion"
  - label: brightness
    value: "VR about 24, i about 23.2"
    dim: "2017"

viewer_data:
  export_pill: "a = 124 AU · q = 34 AU · near perihelion"
  el:
    a: 123.5
    e: 0.722
    i: 22.0
    node: 234
    peri: 290
    M0: 2
    n: 0.000718
    epoch: 2457480.0
  obs_jd: [2456744.5, 2457475.6, 2457476.6, 2457477.6, 2457478.6, 2457479.7, 2457832.6, 2457833.6, 2457834.6, 2457848.7]

reproduce:
  command: null
  files:
    - path: findings/code/object-1-decam-2014-2017/checks.json
      label: Hold-out fits, known-object screens and later-epoch measurements (no positions)
  repo: null
  data_inputs: "NOIRLab Astro Data Archive: public DECam instcal exposures (VR 2014 and 2016, i 2017). Exposure list and astrometry withheld until the MPC accepts the report."

credit:
  observed_by: "DECam (CTIO Blanco 4 m); observers L. Allen, D. James, A. Walker, K. Vivas (from the image headers)"
  measured_by: "Sam Shapley, with Claude (Anthropic) running the search and measurement pipeline"
  found_by: "Sam Shapley, with Claude (Anthropic)"

data:
  survey: "DECam (NOIRLab Astro Data Archive)"
  release: "instcal (2014 and 2016 frames pipeline V3.9 with WCS re-tied to Gaia DR3; 2017 V4.1)"
  usage_rules: "Public archival data past its proprietary period; NOIRLab acknowledgement applies. Cutouts are derived stacks of public frames."

known_check:
  date: "2026-12-11"
  sources: ["MPC distant-object orbit catalogue (downloaded 2026-12-11, 9,551 orbits)", "MPC Isolated Tracklet File (downloaded 2026-12-11, 8.9 million detections)", "IMCCE SkyBoT", "MPChecker (did not respond on 2026-12-11; last clean run 2026-11-14)"]
  result: "No catalogued object matches. Three catalogue objects with orbits near this plane (2004 KZ18, 2014 FC70, 2026 ES124) were each fitted jointly with these positions and none fits. The only unlinked tracklet on the path is S013737, which is this object."

reported_to: "MPC submission pending: astrometry will be attached after MPC acceptance"
---

## Evidence
- **Found blind.** A pixel-level shift-and-stack search of public DECam images of the Crater II field (March 2017, i band, 180 s) found it before any catalogue was consulted; the same search run with time reversed, where no real mover can stack, sets the noise level, and a known Kuiper belt object in the same images was recovered blind.
- **A rule fixed in advance, then the 2016 pixels.** The 2017 orbit predicted where it should be in 56 VR exposures of March 2016 (another programme's survey). The pass rule was written down before any 2016 pixel was read. It was found on all five nights: stacked significance 14.8 against 6.6-9.8 for 31 control trials, both halves of the nights detect it on their own, and every one of 24 single frames is positive.
- **The 2014 tracklet is this object.** One unlinked DECam tracklet in the MPC's Isolated Tracklet File, S013737 (2014-03-28, three positions over 3.3 hours), lies on the orbit; with it in the fit, its residuals are at most 0.2 arcsec. In the 2014 pixels themselves the source is at the predicted place (0.26 arcsec off), significance 18 against a 99th-percentile null of 11.6 from 1,000 random positions, present in each of the three frames separately, with no catalogued star or galaxy within 3 arcsec.
- **The orbit predicts data it was not fitted to.** Leaving out each year's data in turn, the orbit from the rest predicts it within 0.4, 1.8 and 0.6 of its own uncertainty.
- **Behaves like one object.** A point source on every night, moving as a distant object should in this field.

## Measured
Positions on ten nights in three oppositions: 2014 (the ITF tracklet), five nights in March-April 2016 (nightly stacks), and March-April 2017 (stacks of 8 frames and single-exposure catalogue detections). Position errors 0.03-0.2 arcsec, measured from synthetic sources in control stacks. Brightness VR 23.7-24.4 in single 2017 detections, i 23.2 once.

The individual positions, times and exposure list are withheld here until the Minor Planet Center has accepted the report (submission pending): published astrometry of an undesignated object could be submitted by anyone.

## Inferred
Heliocentric orbit from all positions: a = 123.5 AU (95% range 123.2-123.8), e = 0.722, i = 21.97 degrees, perihelion q = 34.4 AU; heliocentric distance about 35 AU in 2016-2017, close to perihelion. A scattered-disc orbit. The elements drawn in the viewer are rounded for display (angles to whole degrees). Size depends on an assumed reflectivity and is not given here.

## Confidence
High that it is real and that the 2014, 2016 and 2017 detections are one object (computed: the controls, the hold-out fits and the 2014 pixel test above). Moderate-to-high that it is new: the catalogue checks above were clean on 2026-12-11, but MPChecker did not respond that day; a check that could not run is not a "no match". "Candidate" until the MPC designates it.

## Left out
- One March 2017 stack (2017-03-21, start of night), 8 sigma off the orbit; most likely a blend. Not used.
- Later DECam frames (2019-2024): 16 groups along the orbit, too shallow to confirm or refute it (single exposures reaching i 22.9-23.7). One frame of 25 Feb 2019 shows a 4.7-sigma peak 0.26 arcsec from the predicted place, below the 5-sigma line set in advance, so not counted.
- The individual astrometry (see Measured).

## Open questions
- MPC acceptance and designation.
- A deep image now (r about 24, 2026 position from the orbit) would confirm it at a fourth opposition.

## Reproduce
Search, orbit fits and checks: `interstellar_architect.discovery` (private repository samshapley/interstellar-architect). The rules and results, written as the work went, are in its `docs/discovery/realsky_run.md`. Inputs are public DECam exposures; the exact list is withheld with the astrometry until the MPC accepts the report.

## Corrections
None yet.
