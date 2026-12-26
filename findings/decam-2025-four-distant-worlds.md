---
id: decam-2025-four-distant-worlds
name: "Four distant worlds in DECam images: TNO-CAND-21, TNO-CAND-22, 2015 FJ401 and 2019 CZ30"
batch_count: 4
short_description: "Two possibly new icy worlds beyond Neptune, and two known ones found again years after they were last seen"
claim: "Four trans-Neptunian objects measured on four nights (2025-02-01 to 2025-03-10) in public DECam images. TNO-CAND-21 (39.7 au, i 22.6 deg) and TNO-CAND-22 (50.4 au, i 11.8 deg) match no object or unlinked sighting we could find and are discovery candidates. The other two are recoveries: 2015 FJ401 (arc 11 days to 10.0 years, including the unlinked 2017 tracklet GqrQ1K4) and 2019 CZ30 (59 days to 6.1 years)."
claim_type: "discovery candidates and recoveries"
status: candidate
kind: trans-neptunian-object
uat:
- Trans-Neptunian objects
- Classical Kuiper belt objects
- Astrometry
- Orbit determination
moving: true
discoverer: "Tim Lehmann (@TiLe08), with Gemini (Google) and Claude (Anthropic). 2015 FJ401 and 2019 CZ30 were first seen by earlier observers on Mauna Kea, see credit"
discovered_date: '2026-12-26'
viewer: solar-orbit
images:
  cutouts:
  - src: findings/assets/decam-2025-four-distant-worlds/cand21.webp
    label: "TNO-CAND-21 · DECam i · 2025-02-20 · 42 images stacked"
  - src: findings/assets/decam-2025-four-distant-worlds/cand22.webp
    label: "TNO-CAND-22 · DECam i · 2025-02-20 · 37 images stacked"
  - src: findings/assets/decam-2025-four-distant-worlds/fj401.webp
    label: "2015 FJ401 · DECam i · 2025-02-20 · 34 images stacked"
  - src: findings/assets/decam-2025-four-distant-worlds/cz30.webp
    label: "2019 CZ30 · DECam i · 2025-02-20 · 31 images stacked"
  crosshair: false
  fov_arcsec: 20
coords:
  ra_deg: 192.194569
  dec_deg: -2.463642
  epoch_mjd: 60726.350790
identifiers:
- TNO-CAND-21 (our label)
- TNO-CAND-22 (our label)
- 2015 FJ401
- GqrQ1K4 (MPC isolated tracklet, now linked to 2015 FJ401)
- 2019 CZ30
summary_rows:
- label: TNO-CAND-21
  value: 39.68 au from the Sun, i 22.6 deg
  dim: "a 43-47 au, e 0.10-0.30 (68%); 4 nights, 37 days"
- label: TNO-CAND-22
  value: 50.39 au from the Sun, i 11.8 deg
  dim: "a 47-50 au, e 0.08-0.25 (68%); 4 nights, 37 days"
- label: 2015 FJ401
  value: a 42.68 au, e 0.035, i 1.561 deg
  dim: "12 nights, 2015-2025; the MPC orbit had an a of 81.1 au"
- label: 2019 CZ30
  value: a 42.26 au, e 0.109, i 14.60 deg
  dim: "7 nights, 2019-2025; the MPC orbit had an a of 52.5 au"
- label: brightness
  value: i 23.4 to 24.0
  dim: on 2025-02-20, image zero points
viewer_data:
  export_pill: Two candidates and two recoveries beyond Neptune
  orbits_file: findings/code/decam-2025-four-distant-worlds/orbits.csv
reproduce:
  command: python3 findings/code/decam-2025-four-distant-worlds/refit.py
  files:
  - path: findings/code/decam-2025-four-distant-worlds/refit.py
    label: Orbit fits, left-out nights, blind prediction and chance test
  - path: findings/code/decam-2025-four-distant-worlds/positions.csv
    label: Our 37 measured positions and the 24 published ones used
  - path: findings/code/decam-2025-four-distant-worlds/orbits.csv
    label: The four orbits with 68% ranges
  - path: findings/code/decam-2025-four-distant-worlds/results.json
    label: Output of the fits and tests
  repo: null
  data_inputs: NOIRLab Astro Data Archive, DECam programs 2024B-614257, 2017A-0367 and 2019A-0332; MPC observations of 2015 FJ401 and 2019 CZ30
credit:
  observed_by: "2025: DECam program 2024B-614257 (PI R. Monteiro-Oliveira, observer A. Zenteno). 2017 and 2019: DECam programs 2017A-0367 and 2019A-0332 (PI S. S. Sheppard; T. Abbott also observed on 2017-03-23). First sightings: 2015 FJ401 on Mauna Kea in March 2015 (MPC codes T09, Subaru, and 568); 2019 CZ30 with Subaru (T09) in February 2019. Tracklet GqrQ1K4 was reported to the MPC under the W84 program code of F. Valdes"
  measured_by: "Claude (Anthropic), after first measurements by Gemini (Google), working with T. Lehmann"
  found_by: "2025 images, and the 2017 and 2019 images of 2015 FJ401: Gemini (Google). Matches to 2015 FJ401 and 2019 CZ30, and orbits: Claude (Anthropic). Project: T. Lehmann"
data:
  survey: DECam (W84)
  release: NOIRLab Astro Data Archive
  usage_rules: Public archival data
known_check:
  date: '2026-12-26'
  sources:
  - MPC distant-object list (10,387 objects), with joint orbit fits to the poorly tracked ones near each path
  - MPC isolated tracklet file
  - Skydex main, its orbit tables, and the 80 newest pull requests
  result: "TNO-CAND-12 and TNO-CAND-5 from our search turned out to be 2019 CZ30 and 2015 FJ401. TNO-CAND-21 and 22 match nothing: the best joint fits to known objects have chi2 above 86,000. Objects found by others but not yet published can't be checked."
reported_to: "not yet"
---

## Plain-language summary
We added up dozens of public telescope images along the paths of slow-moving objects, and four faint icy worlds beyond Neptune appeared. Two of them seem to be new, and the other two had been seen for only 11 days in 2015 and two months in 2019, so their orbits were too uncertain to find them easily again.

## Introduction
Many distant objects are designated from weeks of data and then effectively lost. The same images that show new objects can also bring lost ones back.

## Methods
Gemini shifted and stacked images from DECam program 2024B-614257, and Claude measured every position again from the raw images, with each night split into two stacks that share no image. Stacks from other nights at the same places and motions show nothing (one position, 2019 CZ30 on 2025-03-10, had no such comparison). We then fitted each orbit together with the published positions of poorly tracked objects near its path.

## Results
All four objects appear in both halves of all four nights, and each orbit fits with a typical error of 0.05 to 0.13 arcsec.

| Object | Sun distance 2025 (au) | a (au) | e | i (deg) | chi2 / dof |
|---|---|---|---|---|---|
| TNO-CAND-21 | 39.68 ± 0.02 | 43-47 | 0.10-0.30 | 22.57 ± 0.10 | 10.5 / 10 |
| TNO-CAND-22 | 50.39 ± 0.04 | 47-50 | 0.08-0.25 | 11.83 ± 0.08 | 10.5 / 10 |
| 2015 FJ401 | 43.35 | 42.682 ± 0.004 | 0.0351 | 1.5612 | 25.6 / 48 |
| 2019 CZ30 | 39.05 | 42.260 ± 0.004 | 0.109 | 14.595 | 33.7 / 30 |

The 2017-2025 orbit of 2015 FJ401 predicts its 2015 positions to within 0.3 arcsec. For 2019 CZ30, none of 300 random shifts of the older positions came close to fitting (best chi2 3,326, against 33.7).

## Discussion
The two candidates have only 37 days of data. Their distances and tilts are solid, but a and e rest partly on a weak preference for round orbits, so we don't assign them to a class. The weakest detections are single halves of a night at signal-to-noise 4.6 to 5.8, all of 2019 CZ30. The 2017 and 2019 positions of 2015 FJ401 come from single exposures. We left out two more objects from the same images because their evidence is still incomplete. Older images of TNO-CAND-21 and 22, or new ones in spring 2027, would settle their orbits.
