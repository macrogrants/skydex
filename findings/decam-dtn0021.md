---
id: decam-dtn0021
name: DTN0021
short_description: "39-68 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.8 AU · e = 0.068 · i = 2.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0021) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 8 nights from 2020 to 2025. One orbit fits all 15 reported positions: a = 43.8 AU, e = 0.068, i = 2.7 deg (barycentric), H_V ~ 9.7 (roughly 39-68 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-21"
viewer: solar-orbit
coords:
  ra_deg: 353.1564247
  dec_deg: -4.6589092
  epoch_mjd: 59138.08806
identifiers:
  - DTN0021
  - "MPC submission 2026-12-21T10:34:12.461_0000CRMb"
  - "Zenodo doi:10.5281/zenodo.25469957"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0021/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 95 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0021/empty_20201017_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · nothing above S/N 1 within 1.2 arcsec of the middle, the object would have 22"
    - src: findings/assets/decam-dtn0021/stack_20211006.webp
      label: "night of 2021-10-06 · VR · 96 exposures added along the motion · S/N 15 in the circle"
    - src: findings/assets/decam-dtn0021/stack_20230916.webp
      label: "night of 2023-09-16 · g+i+r · 175 exposures added along the motion · S/N 11 in the circle"
    - src: findings/assets/decam-dtn0021/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 16 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.8 AU · e 0.068 · i 2.7 deg"
    dim: "q 40.9 AU · Q 46.8 AU · P ~ 290 yr · cold classical Kuiper belt object"
  - label: data
    value: "8 nights, 2020, 2021, 2023, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.17\", max 0.28\""
  - label: brightness
    value: "H_V ~ 9.7"
    dim: "roughly 39-68 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-21, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-21T10:34:12.461_0000CRMb"
viewer_data:
  export_pill: "a = 43.8 AU · e = 0.068 · i = 2.7 deg · H_V ~ 9.7"
  el:
    a: 43.8409
    e: 0.06788
    i: 2.7375
    node: 138.6297
    peri: 221.2534
    M0: 353.6854
    n: 0.003397627
    epoch: 2459138.58886
  obs_jd:
    - 2459138.588060
    - 2459140.538397
    - 2459140.593673
    - 2459462.612025
    - 2459462.646435
    - 2459494.531920
    - 2459494.587737
    - 2459494.642779
    - 2460203.581566
    - 2460203.644671
    - 2460203.706027
    - 2460204.664704
    - 2460204.746533
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2459138.588060, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459462.612025, 0, W84]
    - [2459462.646435, 0, W84]
    - [2459494.531920, 0, W84]
    - [2459494.587737, 0, W84]
    - [2459494.642779, 0, W84]
    - [2460203.581566, 0, W84]
    - [2460203.644671, 0, W84]
    - [2460203.706027, 0, W84]
    - [2460204.664704, 0, W84]
    - [2460204.746533, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0021/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0021/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25469957"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2020-2021), 2022B-563562 (2023) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2020-2021), 2022B-563562 (PI Pena; 2023) and 2025B-213846 (2025)"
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
    - "X search for prior claims (Grok), 21 Dec 2026, orbit sizes only"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QS110, another object, 354 arcsec away (2020-10-15); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T10:34:12.461_0000CRMb, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020 and 2021), September 2023 DECam fields and 2025 DECam fields near Neptune.
- It is seen on 8 nights in 4 seasons (2020, 2021, 2023, 2025). A two-season pair linker (tested blind on DTN0019) joined its 2025-10-11/13 tracklet with a 2023-09-15/16 tracklet; this pair alone could be chance (26 of 150 shifted skies gave one too). A cloud of 200 orbits from that fit, carried to every searched night of other years, landed on detections on 2020-10-15, 2020-10-17, 2021-09-04 and 2021-10-06. The cloud was then moved to 300 random places: 114 to 146 of them fell on a detector, 1 to 5 of these gave a chance link per night, and no shifted cloud linked on two or more nights.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2020, 2021 and 2023 by itself: score 39.4 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 22.5 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 17.4, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 15 reported positions: chi2 14.7 for 24 degrees of freedom with the errors in the table, rms 0.17", largest residual 0.28".
- Brian Jordan found the same moving source with a separate program in the images of 2023-09-15 and 2023-09-16 (object 2023B-L24, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all eight reported nights tested: S/N 11 (2020-10-15), 16 (2020-10-17), 8 (2021-09-04), 15 (2021-10-06), 10 (2023-09-15), 11 (2023-09-16), 13 (2025-10-11), 16 (2025-10-13). On 2020-10-15, 2020-10-17, 2021-10-06, 2023-09-15, 2023-09-16, 2025-10-11 and 2025-10-13 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2021-09-04 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years.
- It moves at 2.5-3.1"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2020, 2021, 2023 and 2025: all usable exposures (for 2025 every second one) added along the motion of the object, which sits in the red circle; beside one of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-15 | +/-0.17" | 0.05" | 3.1 for 6 numbers |
| 2020 | 2020-10-17 | +/-0.17" | 0.12" | 3.1 for 6 numbers |
| 2021 | 2021-09-04 | +/-1.4" | 2.4" | 6.5 for 10 numbers |
| 2021 | 2021-10-06 | +/-0.81" | 1.3" | 6.5 for 10 numbers |
| 2023 | 2023-09-15 | +/-0.11" | 0.17" | 9.6 for 10 numbers |
| 2023 | 2023-09-16 | +/-0.11" | 0.20" | 9.6 for 10 numbers |
| 2025 | 2025-10-11 | +/-0.30" | 0.40" | 1.7 for 4 numbers |
| 2025 | 2025-10-13 | +/-0.30" | 0.30" | 1.7 for 4 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0021/astrometry.psv`). 2020-10-17, 2021-09-04, 2021-10-06 and 2023-09-15/16: two or three positions per night, each from its own group of exposures stacked along the motion (groups on a chip edge, with rms > 0.4" in both axes, or blended with a star are left out); 2020-10-15 and 2025: one shift-and-stack position per night from the search pipeline. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 and for 2020-10-15 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-16T02:06:48.384Z | 353.1564247 | -4.6589092 | 0.3000 | 0.3000 | UNK |
| 2020-10-18T00:55:17.459Z | 353.1262103 | -4.6713861 | 0.0780 | 0.0900 | UNK |
| 2020-10-18T02:14:53.365Z | 353.1253225 | -4.6717781 | 0.0820 | 0.0760 | UNK |
| 2021-09-05T02:41:18.943Z | 355.2696969 | -3.8114116 | 0.3680 | 0.4410 | UNK |
| 2021-09-05T03:30:51.975Z | 355.2690032 | -3.8117471 | 0.1000 | 0.1100 | UNK |
| 2021-10-07T00:45:57.846Z | 354.6778237 | -4.0695385 | 0.2130 | 0.3180 | UNK |
| 2021-10-07T02:06:20.488Z | 354.6768942 | -4.0700065 | 0.0810 | 0.0700 | UNK |
| 2021-10-07T03:25:36.122Z | 354.6758871 | -4.0704253 | 0.0920 | 0.0930 | UNK |
| 2023-09-16T01:57:27.328Z | 357.8098851 | -2.8383227 | 0.2080 | 0.2990 | UNK |
| 2023-09-16T03:28:19.582Z | 357.8086940 | -2.8388284 | 0.1570 | 0.1270 | UNK |
| 2023-09-16T04:56:40.702Z | 357.8075042 | -2.8392698 | 0.1050 | 0.1070 | UNK |
| 2023-09-17T03:57:10.400Z | 357.7894266 | -2.8473149 | 0.1100 | 0.1270 | UNK |
| 2023-09-17T05:55:00.465Z | 357.7878364 | -2.8479952 | 0.1450 | 0.1880 | UNK |
| 2025-10-12T02:52:35.764Z | 0.0441600 | -1.9886900 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.0088600 | -2.0036300 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.841 +/- 0.008 AU, e = 0.0679 +/- 0.0001, i = 2.738 deg; perihelion 40.9 AU, aphelion 46.8 AU, period about 290 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.013 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 40.9 AU from the Sun in 2020 and in 2025; 40.0 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.7 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 39-68 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on eight nights and in 2020, 2021 and 2023 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- On 2022-08-23 the predicted place falls in a CCD gap, so that season has no position.
- Recovery would need a large telescope: the object is at about magnitude 25.5 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0021/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for this object: Zenodo doi:10.5281/zenodo.25469957.

## Corrections
- 2026-12-24: Program 2022B-563562 (the 2023 nights) was missing from the credits.
- 2026-12-24: The S/N of 2020-10-17 was given as 32.7. We could not reproduce that number; measured in one way for all pages it is 16. The date of discovery is 21 December, not 20 December.
- 2026-12-24: A source line about similar orbits had been copied from the page of DTN0020 and did not belong here.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.7 and 39-68 km, before H_V ~ 8.9 and 57-99 km.
- 2026-12-24: The page gave 222 arcsec as the distance of the nearest known object. It came from a comparison with other objects' own observations, made at other hours; every orbit has now been carried to the times of our positions, and the nearest object is named.
- 2026-12-24: The speed was given as 3-4"/h; it was 2.5-3.1"/h.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: "First to find it" changed from 45% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: one now, four before.
- 2026-12-24: "Real" changed from 93% to over 99%.
