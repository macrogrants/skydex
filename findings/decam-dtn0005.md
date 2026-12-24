---
id: decam-dtn0005
name: DTN0005
short_description: "38-65 km hot classical Kuiper belt object on a 292-year orbit, tilted 8 degrees"
subtitle: "TNO candidate · a = 44.0 AU · e = 0.120 · i = 8.2 deg · DECam 2019-2025"
claim: "Candidate hot classical Kuiper belt object (DTN0005) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on five DECam nights in 2019, 2020, 2022 and 2025. One orbit fits all 9 reported positions: a = 44.0 AU, e = 0.120, i = 8.2 deg (barycentric), H_V ~ 9.8 (roughly 38-65 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with OpenAI Codex and Claude (Anthropic)"
discovered_date: "2026-12-15"
viewer: solar-orbit
coords:
  ra_deg: 353.8253575
  dec_deg: -4.4115181
  epoch_mjd: 58725.24539
identifiers:
  - DTN0005
  - "MPC submission 2026-12-15T16:38:17.220_0000CPv7"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0005/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 20 in the circle"
    - src: findings/assets/decam-dtn0005/empty_20190829_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 19"
    - src: findings/assets/decam-dtn0005/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 15 in the circle"
    - src: findings/assets/decam-dtn0005/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 13"
    - src: findings/assets/decam-dtn0005/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 15 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.0 AU · e 0.120 · i 8.2 deg"
    dim: "q 38.8 AU · Q 49.3 AU · P ~ 292 yr · hot classical Kuiper belt object"
  - label: data
    value: "5 DECam nights (2019, 2020, 2022, 2025)"
    dim: "9 positions on 3 nights reported to the MPC · residuals rms 0.13\", max 0.22\""
  - label: brightness
    value: "H_V ~ 9.8"
    dim: "roughly 38-65 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-15, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-15T16:38:17.220_0000CPv7"
viewer_data:
  export_pill: "a = 44.0 AU · e = 0.120 · i = 8.2 deg · H_V ~ 9.8"
  el:
    a: 44.0419
    e: 0.12008
    i: 8.2352
    node: 3.0660
    peri: 283.2144
    M0: 57.4125
    n: 0.003374402
    epoch: 2459815.81664
  obs_jd:
    - 2458725.745387
    - 2458725.796254
    - 2458725.853877
    - 2459140.537911
    - 2459140.594213
    - 2459140.649257
    - 2459815.750008
    - 2459815.813789
    - 2459815.879406
  nights:
    - [2458725.745387, 0, W84]
    - [2458725.796254, 0, W84]
    - [2458725.853877, 0, W84]
    - [2459140.537911, 0, W84]
    - [2459140.594213, 0, W84]
    - [2459140.649257, 0, W84]
    - [2459815.750008, 0, W84]
    - [2459815.813789, 0, W84]
    - [2459815.879406, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0005/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions)"
    - path: findings/code/decam-dtn0005/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: null
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2022) and 2025B-213846 (2025)"
  measured_by: "Danielius Stasiulis with OpenAI Codex (positions) and Claude, Anthropic (independent checks)"
  found_by: "Danielius Stasiulis with OpenAI Codex and Claude (Anthropic)"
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
    - "X search for prior claims (Grok), 15 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2021 TP191, another object, 285 arcsec away (2020-10-17); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-15, submission 2026-12-15T16:38:17.220_0000CPv7, together with DTN0004, held until the MPC verifies the submitter of archival data"
---

## Evidence
- AI coding agents (OpenAI Codex), working under my direction, found it with a shift-and-stack search of public CTIO DECam (W84) images. A second AI system (Claude, Anthropic) then measured it again in the images with separate code.
- It stands out on five nights: 2019-08-29, 2020-10-17 and 2022-08-23, which are in our report, and 2025-10-11 and 2025-10-13, which are not. The nine reported positions are three single nights in three years. They fit one orbit, but the proof that they belong to one object rests on the nights of 2025.
- The nine reported positions alone say where the object has to be on these two nights: to between 4 and 12 arcsec along its path and half an arcsecond or better across it (1 sigma). On each night exactly one listed sighting with the right speed and brightness stands there, about 2 arcsec from the middle. With the nights of 2025 every other year can be left out and predicted sharply: the place is then known to about 2 arcsec (95%), and the object stands 0.5 arcsec (2019), 0.1 arcsec (2020) and 1.0 arcsec (2022) from it. One orbit fits all 14 positions of the five nights: a = 44.04 AU, e = 0.121, i = 8.23 deg, rms 0.15 arcsec, chi2 18 for 22 degrees of freedom.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2019, 2020, 2021 and 2022 by itself: score 23.8 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 13.6 (limit 3). On false skies an earlier version of A made two false claims (scores 14.1 and 13.8) in 25,143 tries that started, like this object, from two nights close together. This object scores higher than both. All 107 links it claimed on catalogued objects were right. The sighting of 2021 is not in our report. B, written without sight of A's code, finds it in 2020 and 2022 (score 25.1, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights like the one of this object. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 9 reported positions: chi2 12.9 for 12 degrees of freedom with the errors in the table, rms 0.13", largest residual 0.22".
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five nights tested: S/N 19 (2019-08-29), 15 (2020-10-17), 14 (2022-08-23), 9 (2025-10-11), 12 (2025-10-13). On 2019-08-29, 2020-10-17 and 2022-08-23 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2025-10-11 and 2025-10-13 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2021-09-05, a night that is not in our report, a brighter spot lies just beside its place (S/N 6.8 is expected and 5.5 found), so that night does not count. It was then looked for on one more night that is not in our report. On 2019-09-27 S/N 6.9 is expected from its orbit and brightness and S/N 5.5 is found, not clearly above the empty places, so this night speaks neither for nor against it.
- It moves at 2.5-3.0"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2020 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-17 | +/-108" | 13" | 6.8 for 6 numbers |

The table uses only the nine reported positions. The image test also used our sightings of 2025-10-11 and 2025-10-13, which are not in the report; that makes its predictions much sharper. The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures 8.4 arcsec without 2020 (1 sigma). Without 2020 more than one orbit fits the rest; the table gives the best one. Without 2019 or 2022 the two nights left do not fix a bound orbit; the place is then open by many arcminutes, so no row is given. The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. But this strip is more than a hundred arcseconds long, so an unrelated detection could also fit by chance: the test proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0005/astrometry.psv`). Each is the mean of one group of 28 to 39 exposures, measured in a stack along the orbit. Errors are 1 sigma in arcsec and hold the random part only; a common part of about 0.12-0.13" for each night is not included. astCat UNK: the 2019 image headers do not name the Gaia release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:53:21.438Z | 353.8253575 | -4.4115181 | 0.1199 | 0.1742 | UNK |
| 2019-08-30T07:06:36.386Z | 353.8244743 | -4.4118800 | 0.0559 | 0.0611 | UNK |
| 2019-08-30T08:29:34.989Z | 353.8234352 | -4.4123041 | 0.1331 | 0.1643 | UNK |
| 2020-10-18T00:54:35.503Z | 354.1390206 | -4.0252910 | 0.0618 | 0.0843 | Gaia2 |
| 2020-10-18T02:15:39.979Z | 354.1381094 | -4.0256828 | 0.0940 | 0.0922 | Gaia2 |
| 2020-10-18T03:34:55.843Z | 354.1372091 | -4.0259897 | 0.1096 | 0.1409 | Gaia2 |
| 2022-08-24T06:00:00.703Z | 357.5370966 | -2.1603469 | 0.0887 | 0.1177 | Gaia2 |
| 2022-08-24T07:31:51.402Z | 357.5360477 | -2.1608514 | 0.0738 | 0.0928 | Gaia2 |
| 2022-08-24T09:06:20.705Z | 357.5349694 | -2.1612971 | 0.0987 | 0.1029 | Gaia2 |

## Inferred
- Orbit (barycentric osculating): a = 44.042 +/- 0.003 AU, e = 0.1201 +/- 0.0016, i = 8.235 deg; perihelion 38.8 AU, aphelion 49.3 AU, period about 292 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.007 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 41.4 AU from the Sun in 2019 and 41.7 AU in 2022; 40.4 AU from the Earth on the first night.
- Class: hot classical Kuiper belt object (tilted by more than about 4.5 deg).
- Brightness: H_V ~ 9.8 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 38-65 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on five nights and in 2019, 2020 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
The nights of 2025-10-11 and 2025-10-13 are measured but not reported to the MPC. The weak sightings of 2019-09-27 and 2021-09-05 are neither measured nor reported. The magnitudes are diagnostic and are not reported to the MPC.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.6 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0005/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab.

## Corrections
- 2026-12-24: The orbit now comes from the nine reported positions alone; before, it came from seven nights.
- 2026-12-24: The page said that the orbit without 2020 predicts that season to within 0.12". From the reported positions alone the prediction is uncertain by +/-108 arcsec along the path (1 sigma), and the sighting lies 13 arcsec from its middle.
- 2026-12-24: The page gave S/N 8.1 for 2019-09-27 (2019-09-28 in UTC) and said that it beats all control places. Measured again it is S/N 5, not clearly above the empty places.
- 2026-12-24: Perihelion, aphelion and period had been taken from Sun-centred elements and stood next to barycentric a and e. They are now all barycentric.
- 2026-12-24: The credits listed program 2022B-563562 and the CFHT, which have no image of this object.
- 2026-12-24: The MPC has not accepted the report for processing; it is held until the submitter of archival data is verified.
- 2026-12-24: The size is now given for albedo 0.15 to 0.05, as on our other pages.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.8 and 38-65 km, before H_V ~ 10.2 and 35-55 km.
- 2026-12-24: "First to find it" changed from 65% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 99% to over 99%.
