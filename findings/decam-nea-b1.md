---
id: decam-nea-b1
name: NEA-B1
short_description: "5-10 m near-Earth asteroid candidate, one night in archival DECam images from September 2021"
subtitle: "one-night NEA candidate · VR 23.7 · 0.56 deg/day · 0.09-0.13 AU from Earth · DECam 2021"
claim: "Candidate near-Earth asteroid (NEA-B1, trkSub DNEA011) found by an AI-run deep shift-and-stack search of public CTIO DECam (W84) images from the DEEP survey. It is seen on UTC 2021-09-10 at 56 sigma (VR 23.7, 0.56 deg/day). Within-night parallax puts it 0.09-0.13 AU from Earth (H ~ 28, roughly 5-10 m), and 92% of the bound orbits allowed by that night are near-Earth orbits. A possible detection on the next, cloudy night failed a planted-fake test and is not claimed."
claim_type: new discovery (candidate)
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Asteroids
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-21"
viewer: figure
coords:
  ra_deg: 352.4396447
  dec_deg: -4.9142616
  epoch_mjd: 59467.08947
identifiers:
  - NEA-B1
  - DNEA011
  - "MPC submission 2026-12-21T18:08:46.700_0000CRP0"
  - "Zenodo doi:10.5281/zenodo.25515582"
images:
  figure: findings/assets/decam-nea-b1/stack_20210910.webp
  figure_caption: "NEA-B1 on UTC 2021-09-10: eight blocks of 7-9 DECam VR 120 s difference frames, each stacked along the object's motion (4x4 binned, 1.05\"/px). The object is the source at the centre of every stamp."
summary_rows:
  - label: detection
    value: "56 sigma · 65 frames · 8 blocks · 3.5 hours"
    dim: "UTC 2021-09-10 · VR 23.7 · 0.56 deg/day · PA 326 deg"
  - label: distance
    value: "0.09-0.13 AU (within-night parallax)"
    dim: "H ~ 28 · roughly 5-10 m · 92% of bound one-night orbits are NEAs · digest2 NEO 67"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-21 · ITF ±60 days: 0 of 79,801 tracklets match the one-night orbit family"
  - label: reported
    value: "MPC, 2026-12-21, as a one-night NEO candidate"
    dim: "submission 2026-12-21T18:08:46.700_0000CRP0 · 5 positions"
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-b1/astrometry.psv
      label: "ADES PSV as reported to the MPC: 5 block positions from UTC 2021-09-10"
  repo: "https://doi.org/10.5281/zenodo.25515582"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive, program 2019A-0337 (DEEP)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-21"
  sources:
    - "MPC orbit file (MPCORB, full), Dec 2026, propagated with n-body to the night"
    - "MPC Isolated Tracklet File (ITF), all stations, 2021"
  result: "No known object or ITF tracklet matches. A brighter known main-belt asteroid passes 0.6-2 arcmin from the path but moves at 0.23 deg/day, against 0.56; SkyBoT also lists the main-belt asteroid 2025 PE73 about 1 arcmin away, a middle-belt orbit that cannot move at 0.56 deg/day near opposition. No ITF tracklet lies within 10 arcsec on the night, and none within ±60 days matches the one-night orbit family (shifted-sky controls also 0)."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T18:08:46.700_0000CRP0 (one-night NEO candidate)"
---

## Evidence
- An AI-run search (Claude, Anthropic, working under my direction) stacked a whole DEEP night: all 60 chips, 4x4-binned difference images, rates up to 4 deg/day. The object was then refined along its own motion: 56 sigma over 65 exposures in 8 blocks, rms 0.16" about a smooth path.
- Control tests along the same night:
  - the true path: 63 sigma;
  - 30 time-shuffled paths: at most 4.3 sigma;
  - the reversed path: 1.7 sigma;
  - fixed sky points: at most 1.0 sigma;
  - detector-fixed points: at most 1.9 sigma.
- Split in halves, the night still shows it at 45 and 46 sigma with the same brightness.

## Measured
Five positions reported to the MPC (`findings/code/decam-nea-b1/astrometry.psv`), each the centroid of a block of 7-9 exposures stacked along the motion, notes K, rms 0.5". All times are mid-exposure UTC.

## Inferred
- Distance 0.087-0.133 AU from the within-night parallax. That gives H ~ 28, roughly 5-10 m for usual albedos.
- 92% of the bound orbits allowed by the night are near-Earth orbits. One night cannot fix the orbit.

## Confidence
Real: about 99%, a judgment from the controls and split halves. First to find it: about 90%, a judgment; it is not in MPCORB or the ITF, but other teams' private lists cannot be checked.

## Left out
- A blind cross-night search linked it to a 10-sigma source on the next, cloudy night (UTC 2021-09-11). That link is not claimed:
  - in a planted-fake test, only 6 of 20 copies of B1 were found on that night, and 8 of 20 also linked to a wrong source;
  - copies recovered at B1's brightness reached 27-32 sigma, while the linked source is 10 sigma, about 1 mag too faint.
- Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- **Later recovery.** No other DECam exposure within ±30 days covers its possible positions, and no ITF tracklet matches. If the unconfirmed second-night link were right, it would have passed about 0.012 AU from Earth on 21 Sep 2021 at V ~ 20.5 while moving 25-50 deg/day, too faint and fast for ZTF and ATLAS. Recovery is unlikely.

## Reproduce
The PSV file is the exact MPC report. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. The stamps, checks (controls, fake test, known-object checks) and code are in the Zenodo package (doi:10.5281/zenodo.25515582).

## Corrections
