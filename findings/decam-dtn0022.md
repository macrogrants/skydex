---
id: decam-dtn0022
name: DTN0022
short_description: "52-90 km hot classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.4 AU · e = 0.091 · i = 10.2 deg · DECam 2020-2025"
claim: "Candidate hot classical Kuiper belt object (DTN0022) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 12 reported positions: a = 43.4 AU, e = 0.091, i = 10.2 deg (barycentric), H_V ~ 9.1 (roughly 52-90 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-22"
viewer: solar-orbit
coords:
  ra_deg: 353.7958939
  dec_deg: -2.4708379
  epoch_mjd: 59143.03968
identifiers:
  - DTN0022
  - "MPC submission 2026-12-22T13:06:06.467_0000CRWv"
  - "Zenodo doi:10.5281/zenodo.25527709"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0022/stack_20201020.webp
      label: "night of 2020-10-20 · VR · 85 exposures added along the motion · S/N 19 in the circle"
    - src: findings/assets/decam-dtn0022/stack_20211003.webp
      label: "night of 2021-10-03 · VR · 100 exposures added along the motion · S/N 25 in the circle"
    - src: findings/assets/decam-dtn0022/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 22 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.4 AU · e 0.091 · i 10.2 deg"
    dim: "q 39.4 AU · Q 47.3 AU · P ~ 285 yr · hot classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2025"
    dim: "12 positions reported to the MPC · residuals rms 0.14\", max 0.27\""
  - label: brightness
    value: "H_V ~ 9.1"
    dim: "roughly 52-90 km for albedo 0.15 to 0.05"
  - label: known check
    value: "one earlier sighting: slow mover S16 of the Cao team, listed on 2026-12-12"
    dim: "one night, no discovery claimed · no match in MPCORB, ITF or other lists · 2026-12-24"
  - label: reported
    value: "MPC, 2026-12-22, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-22T13:06:06.467_0000CRWv"
viewer_data:
  export_pill: "a = 43.4 AU · e = 0.091 · i = 10.2 deg · H_V ~ 9.1"
  el:
    a: 43.3571
    e: 0.09127
    i: 10.1650
    node: 175.1665
    peri: 103.2884
    M0: 65.6821
    n: 0.003454659
    epoch: 2459143.54048
  obs_jd:
    - 2459143.539681
    - 2459143.596397
    - 2459143.650124
    - 2459463.622978
    - 2459463.653142
    - 2459463.682449
    - 2459491.530920
    - 2459491.589268
    - 2459491.646806
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459143.539681, 0, W84]
    - [2459143.596397, 0, W84]
    - [2459143.650124, 0, W84]
    - [2459463.622978, 0, W84]
    - [2459463.653142, 0, W84]
    - [2459463.682449, 0, W84]
    - [2459491.530920, 0, W84]
    - [2459491.589268, 0, W84]
    - [2459491.646806, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0022/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (12 DECam positions)"
    - path: findings/code/decam-dtn0022/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25527709"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2020-2021) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2020-2021) and 2025B-213846 (2025)"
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
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex and every position in the files of its pages about moving objects, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 22 Dec 2026, orbit sizes only"
  result: "No catalogued object matches. One public list has this object: the page of the Cao team on the moons of Neptune (skydex.org/neptune-decam-moon-recovery, 12 December 2026) gives it as the slow mover on detector S16, seen on one night (2025-10-11), without claiming a discovery; its place there is 0.1 arcsec from our orbit. The two catalogued objects which that page could not rule out, 2019 QB135 and 2021 RD270, were about 1 and 3 degrees away from it in September 2021. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QT109, another object, 576 arcsec away (2021-09-05); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Our DTN0019 (GCT0076) was 141, 107 and 78 arcsec away on our three nights of October 2025; about 20 October the two passed within a few arcsec of each other, at different distances from us. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-22, submission 2026-12-22T13:06:06.467_0000CRWv, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020 and 2021) and 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons (2020, 2021, 2025). Its 2025 tracklet (2025-10-11, 10-13 and 10-25) was tied by a two-season search to a detection on 2021-10-03; a cloud of orbits from that fit, carried to every other searched night, landed on detections on 2021-09-05 and 2020-10-20, and the same cloud moved to 10 and 13 shifted places gave no link on either night.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2020 and 2021 by itself: score 17.9 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 14.4 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 15.4, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; here only the exact positions and the one orbit through them can test that.
- One n-body orbit fits all 12 reported positions: chi2 14.6 for 18 degrees of freedom with the errors in the table, rms 0.14", largest residual 0.27".
- The first public mention is not ours: on 12 December 2026 the Cao team (@pmcao, Anna Cao, Alex Cao) listed this source in the images of 2025-10-11, as one of two slow movers behind Neptune, from one night and without claiming a discovery (skydex.org/neptune-decam-moon-recovery, detector S16). It lies 0.1" from our orbit. We had not noticed that entry when we reported the object on 22 December.
- Brian Jordan found the same moving source with a separate program in the images of 2025-10-11 and 2025-10-13 (object 2025B-L06, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six reported nights tested: S/N 19 (2020-10-20), 12 (2021-09-05), 25 (2021-10-03), 21 (2025-10-11), 22 (2025-10-13), 8 (2025-10-25). On 2021-09-05, 2021-10-03, 2025-10-11, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2020-10-20 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object.
- It moves at 2.4-3.0"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2020, 2021 and 2025: all usable exposures (for 2025 every second one) added along the motion of the object, which sits in the red circle. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-20 | +/-3.0" | 2.5" | 8.1 for 6 numbers |
| 2021 | 2021-09-05 | +/-65" | 139" | 10.8 for 12 numbers |
| 2021 | 2021-10-03 | +/-51" | 108" | 10.8 for 12 numbers |
| 2025 | 2025-10-11 | +/-138" | 118" | 2.7 for 6 numbers |
| 2025 | 2025-10-13 | +/-138" | 117" | 2.7 for 6 numbers |
| 2025 | 2025-10-25 | +/-134" | 114" | 2.7 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.3 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. Where the strip is more than a hundred arcseconds long (without 2021 and without 2025), an unrelated detection could also fit by chance, so each of these tests alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0022/astrometry.psv`). 2020, 2021: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-21T00:57:08.456Z | 353.7958939 | -2.4708379 | 0.0730 | 0.0720 | UNK |
| 2020-10-21T02:18:48.741Z | 353.7950351 | -2.4712705 | 0.0690 | 0.0780 | UNK |
| 2020-10-21T03:36:10.687Z | 353.7942152 | -2.4716159 | 0.0650 | 0.0660 | UNK |
| 2021-09-06T02:57:05.294Z | 355.9085312 | -1.7893265 | 0.0900 | 0.1300 | UNK |
| 2021-09-06T03:40:31.449Z | 355.9079589 | -1.7896287 | 0.0980 | 0.1330 | UNK |
| 2021-09-06T04:22:43.563Z | 355.9073974 | -1.7898452 | 0.0880 | 0.1470 | UNK |
| 2021-10-04T00:44:31.518Z | 355.4054424 | -2.0265363 | 0.0710 | 0.0680 | UNK |
| 2021-10-04T02:08:32.766Z | 355.4043958 | -2.0270396 | 0.0590 | 0.0650 | UNK |
| 2021-10-04T03:31:24.010Z | 355.4033801 | -2.0275004 | 0.0590 | 0.0680 | UNK |
| 2025-10-12T02:52:35.764Z | 0.5415700 | -0.8458800 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.5075300 | -0.8616900 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.3173100 | -0.9499800 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.357 +/- 0.006 AU, e = 0.0913 +/- 0.0002, i = 10.165 deg; perihelion 39.4 AU, aphelion 47.3 AU, period about 285 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.016 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 42.0 AU from the Sun in 2020 and 42.5 AU in 2025; 41.2 AU from the Earth on the first night.
- Class: hot classical Kuiper belt object (tilted by more than about 4.5 deg).
- Brightness: H_V ~ 9.1 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 52-90 km for albedo 0.15 to 0.05.

## Confidence
Real: about 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link and the object stands out in the images on six nights; but for no season is the place known from the other seasons alone to better than 3 arcsec (95%), so the image test by itself does not tie the years together. First to find it: about 50%, a judgment. The source was listed once before, by the Cao team on 12 December 2026, from one night and without a claim; the number is for being the first to follow it over several years and to report it to the MPC. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.0 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0022/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for this object: Zenodo doi:10.5281/zenodo.25527709.

## Corrections
- 2026-12-24: The page did not say that the Cao team had listed this source on 12 December 2026, from one night of the same images. It does now.
- 2026-12-24: The page said that other public lists had not yet been checked. They were checked on 22 December and again on 23 and 24 December.
- 2026-12-24: The page said that no known object lies within 120 arcsec. DTN0019 (GCT0076) was 107 and 78 arcsec away on two of our nights in October 2025; it is a different object.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: Class changed from "classical" to "hot classical"; the usual limit is a tilt of 4.5 deg.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.1 and 52-90 km, before H_V ~ 9.3 and 47-82 km.
- 2026-12-24: The page gave 510 arcsec as the distance of the nearest catalogued distant object, without its name. We could not find that object again; the nearest one is 2019 QT109, 576 arcsec away.
- 2026-12-24: The speed was given as 3-4"/h; it was 2.4-3.0"/h.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: "First to find it" changed from 45% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: none now, one before.
- 2026-12-24: "Real" changed from 96% to about 99%.
