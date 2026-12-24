---
id: decam-dtn0006
name: DTN0006
short_description: "15-26 km Centaur candidate on a tilted orbit, 19.3 AU from the Sun in 2019, seen on 6 nights that year"
subtitle: "Centaur candidate · r ~ 19.3 AU · a ~ 24 AU · e ~ 0.31 · i ~ 26 deg · DECam 2019 (one season)"
claim: "Candidate Centaur (DTN0006), 19.3 AU from the Sun in 2019, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights in August-September 2019. One season gives a first orbit: a = 23.7 +/- 2.1 AU, e = 0.31 +/- 0.08, i = 26.1 +/- 1.2 deg. H_V ~ 11.8 (roughly 15-26 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: centaur
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 353.9166249
  dec_deg: -4.4216321
  epoch_mjd: 58723.20157
identifiers:
  - DTN0006
  - "MPC submission 2026-12-16T06:59:40.800_0000CQ1t"
  - "MPC submission 2026-12-16T19:02:57.619_0000CQ8b"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0006/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 57 in the circle"
    - src: findings/assets/decam-dtn0006/empty_20190829_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 57"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a ~ 24 AU · e ~ 0.31 · i ~ 26 deg"
    dim: "one season: a +/- 2 AU, e +/- 0.08, i +/- 1 deg · perihelion 15-17 AU (90%) · r 19.3 AU in 2019"
  - label: data
    value: "6 nights, 2019"
    dim: "13 positions reported to the MPC · residuals rms 0.18\", max 0.54\""
  - label: brightness
    value: "H_V ~ 11.8"
    dim: "roughly 15-26 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submissions 2026-12-16T06:59:40.800_0000CQ1t (9 positions) and 2026-12-16T19:02:57.619_0000CQ8b (4 positions)"
viewer_data:
  export_pill: "a ~ 24 AU · e ~ 0.31 · i ~ 26 deg · Centaur candidate · H_V ~ 11.8"
  el:
    a: 23.7268
    e: 0.31442
    i: 26.0749
    node: 354.9428
    peri: 286.1602
    M0: 39.3389
    n: 0.008533693
    epoch: 2458723.70237
  obs_jd:
    - 2458723.701569
    - 2458723.891381
    - 2458724.708015
    - 2458725.740466
    - 2458725.799067
    - 2458725.857301
    - 2458753.508146
    - 2458754.535902
    - 2458754.595253
    - 2458754.654356
    - 2458755.537385
    - 2458755.596920
    - 2458755.655849
  nights:
    - [2458723.701569, 0, W84]
    - [2458723.891381, 0, W84]
    - [2458724.708015, 0, W84]
    - [2458725.740466, 0, W84]
    - [2458725.799067, 0, W84]
    - [2458725.857301, 0, W84]
    - [2458753.508146, 0, W84]
    - [2458754.535902, 0, W84]
    - [2458754.595253, 0, W84]
    - [2458754.654356, 0, W84]
    - [2458755.537385, 0, W84]
    - [2458755.596920, 0, W84]
    - [2458755.655849, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0006/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (13 DECam positions)"
    - path: findings/code/decam-dtn0006/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419876"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-24"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every reported night with the pull of the planets"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 23 Dec 2026, along the orbit within half a day of every reported night"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No listed object fits. One season leaves its place in other years very uncertain, so listed objects can fall inside the region where it may be: 12 did in the check of 19 December, and a joint orbit with each of them fails (chi-squared 100,000 times worse or more). The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QN134, another object, 409 arcsec away (2019-08-29); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submissions 2026-12-16T06:59:40.800_0000CQ1t (9 positions) and 2026-12-16T19:02:57.619_0000CQ8b (4 positions), held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 6 nights in 2019 (local dates in Chile: 27, 28 and 29 August, 26, 27 and 28 September). Three nights give three positions each from separate groups of exposures, every group stacked along one path; four shorter visits give one position each.
- One orbit fits all 13 positions: chi2 20.6 for 20 degrees of freedom with the errors in the table, rms 0.18". The largest residual, 0.54", belongs to the position of 2019-08-28 09:23 UTC and is more than three times its error; without that position chi2 is 5.7 for 18 and the orbit stays the same within its errors.
- Image test: all exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all three reported nights tested: S/N 57 (2019-08-29), 39 (2019-09-27), 47 (2019-09-28). On 2019-08-29, 2019-09-27 and 2019-09-28 the place came mainly from the neighbouring nights: a pass there shows a real, moving object. 2019-08-27, 2019-08-28 and 2019-09-26 were not tested, because the images of those nights are not on our disk at the moment.
- Its motion over a month fixes its distance at 19.3 +/- 0.2 AU, much farther than any main-belt asteroid and closer than the Kuiper belt.
- The first picture shows the night of 2019-08-29, all usable exposures added along the motion of the object, which sits in the red circle; the second shows the same place on the sky on another night, treated in the same way, and its circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0006/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the motion. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC, one day later than the local dates in Chile used elsewhere on this page.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-28T04:50:15.588Z | 353.91662491 | -4.4216321 | 0.1080 | 0.1080 | UNK |
| 2019-08-28T09:23:35.324Z | 353.90935035 | -4.4238517 | 0.1500 | 0.1500 | UNK |
| 2019-08-29T04:59:32.532Z | 353.87812892 | -4.4325148 | 0.0950 | 0.0950 | UNK |
| 2019-08-30T05:46:16.298Z | 353.83827840 | -4.44377396 | 0.1614 | 0.1610 | UNK |
| 2019-08-30T07:10:39.425Z | 353.83600211 | -4.44436815 | 0.1389 | 0.1371 | UNK |
| 2019-08-30T08:34:30.847Z | 353.83370535 | -4.44498140 | 0.1297 | 0.1264 | UNK |
| 2019-09-27T00:11:43.811Z | 352.72087274 | -4.7535463 | 0.2210 | 0.2210 | UNK |
| 2019-09-28T00:51:41.965Z | 352.67999884 | -4.76434359 | 0.1368 | 0.1353 | UNK |
| 2019-09-28T02:17:09.891Z | 352.67762822 | -4.76497430 | 0.1252 | 0.1275 | UNK |
| 2019-09-28T03:42:16.348Z | 352.67523155 | -4.76559416 | 0.1226 | 0.1248 | UNK |
| 2019-09-29T00:53:50.085Z | 352.64049097 | -4.77477779 | 0.1230 | 0.1262 | UNK |
| 2019-09-29T02:19:33.901Z | 352.63810932 | -4.77538728 | 0.1252 | 0.1252 | UNK |
| 2019-09-29T03:44:25.393Z | 352.63573752 | -4.77603769 | 0.1281 | 0.1783 | UNK |

## Inferred
- Distance: 19.3 +/- 0.2 AU from the Sun in 2019, about as far out as Uranus (19.8 AU in 2019), set by the motion over one month.
- Orbit: a first orbit from one season: a = 23.7 +/- 2.1 AU, e = 0.31 +/- 0.08, i = 26.1 +/- 1.2 deg (barycentric, 1 sigma, from the errors in the table); 90% range of perihelion 15-17 AU. The viewer shows the best-fit orbit.
- Class: Centaur candidate (perihelion and semimajor axis inside Neptune's orbit, high inclination); the class can change once more seasons are found.
- Brightness: H_V ~ 11.8 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 15-26 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: six nights over one month fit one orbit, and on the three nights tested it is brighter than 200 empty places. It has only one season, so the orbit is a first one and will change. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
The four shorter 2019 visits were sent to the MPC separately (submission 2026-12-16T19:02:57.619_0000CQ8b); their lines in astrometry.psv are rebuilt from the measurement file used for that send, with matching times, and may differ from the sent lines in rounding. A visit at 2019-08-29 09:29 UTC and one at 2019-09-27 04:14 UTC were too weak to report. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The orbit: archival images from other years could pin it down; a search of other DECam seasons is planned.
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope and stacking.

## Reproduce
`findings/code/decam-dtn0006/astrometry.psv` holds the MPC report lines for this object: the 9 lines of submission CQ1t exactly, and the 4 CQ8b lines rebuilt as described under Left out; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0006 to DTN0009: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
- 2026-12-24: The orbit is now the fit with the errors in the table; before, all positions had the same weight (a = 22.4 +/- 4.1 AU, e = 0.27 +/- 0.13, i = 26.9 +/- 2.4 deg). The two orbits agree within their errors. The distance changes from 19.5 to 19.3 AU.
- 2026-12-24: The page said that the object was between the orbits of Uranus and Neptune in 2019. It was about as far out as Uranus.
- 2026-12-24: The pictures labelled "same sky, empty" on the first version of this page were wrong: they were made at the place of the object on the other night and showed the object itself. A new picture of the same place on the sky on another night, without the object, stands here now.
- 2026-12-24: The summary and the MPC line now name both submissions; they gave only the first.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 11.8 and 15-26 km, before H_V ~ 12.3 and 12-21 km.
- 2026-12-24: "First to find it" changed from 70% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: one now, two before.
- 2026-12-24: "Real" changed from 95% to over 99%.
