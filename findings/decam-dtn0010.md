---
id: decam-dtn0010
name: DTN0010
short_description: "41-71 km cold classical Kuiper belt object, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.1 AU · e = 0.092 · i = 2.3 deg · DECam 2019-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0010) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2019 to 2025. One orbit fits all 15 reported positions: a = 45.1 AU, e = 0.092, i = 2.3 deg (barycentric), H_V ~ 9.6 (roughly 41-71 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 352.8487988
  dec_deg: -4.8738035
  epoch_mjd: 58754.03934
identifiers:
  - DTN0010
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0010/stack_20190927.webp
      label: "night of 2019-09-27 · VR · 97 exposures added along the motion · S/N 14 in the circle"
    - src: findings/assets/decam-dtn0010/empty_20190927_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 22"
    - src: findings/assets/decam-dtn0010/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0010/empty_20201017_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 20"
    - src: findings/assets/decam-dtn0010/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 14 in the circle"
    - src: findings/assets/decam-dtn0010/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 17 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.1 AU · e 0.092 · i 2.3 deg"
    dim: "q 41.0 AU · Q 49.3 AU · P ~ 303 yr · cold classical Kuiper belt object"
  - label: data
    value: "7 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.13\", max 0.24\""
  - label: brightness
    value: "H_V ~ 9.6"
    dim: "roughly 41-71 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.1 AU · e = 0.092 · i = 2.3 deg · H_V ~ 9.6"
  el:
    a: 45.1257
    e: 0.09182
    i: 2.2789
    node: 127.1789
    peri: 274.0316
    M0: 325.4458
    n: 0.003253568
    epoch: 2460960.62066
  obs_jd:
    - 2458754.539343
    - 2458754.595254
    - 2458754.650407
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2458754.539343, 0, W84]
    - [2458754.595254, 0, W84]
    - [2458754.650407, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0010/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0010/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419280"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2022) and 2025B-213846 (2025)"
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2021 RJ237, another object, 219 arcsec away (2022-08-23); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 80 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 7 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). The seasons were first linked by our original linking program, with limits on the orbit fit and on the speed. On shifted copies of the sky it made 4 false links in 1,095 tries (against 11 links in 58 tries on the real sky), so by itself it can't prove a link.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2019, 2020, 2021 and 2022 by itself: score 33.0 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 14.4 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 17.1, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 15 reported positions: chi2 13.2 for 24 degrees of freedom with the errors in the table, rms 0.13", largest residual 0.24".
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six reported nights tested: S/N 14 (2019-09-27), 17 (2020-10-17), 14 (2021-10-05), 17 (2022-08-23), 12 (2025-10-11), 14 (2025-10-13). On 2019-09-27, 2020-10-17, 2021-10-05 and 2022-08-23 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2025-10-11 and 2025-10-13 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment. On 2019-08-29, a night that is not in our report, a brighter spot lies just beside its place (S/N 12 is expected and 12 found), so that night does not count.
- It moves at 2.5-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2020, 2021 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-09-27 | +/-0.17" | 0.04" | 6.9 for 6 numbers |
| 2020 | 2020-10-17 | +/-0.05" | 0.02" | 1.5 for 6 numbers |
| 2021 | 2021-10-05 | +/-0.05" | 0.07" | 3.0 for 6 numbers |
| 2022 | 2022-08-23 | +/-0.19" | 0.15" | 1.3 for 6 numbers |
| 2025 | 2025-08-28 | +/-5.0" | 2.5" | 1.6 for 6 numbers |
| 2025 | 2025-10-11 | +/-5.2" | 2.3" | 1.6 for 6 numbers |
| 2025 | 2025-10-13 | +/-5.2" | 2.1" | 1.6 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while an unrelated detection would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0010/astrometry.psv`). 2019, 2020, 2021, 2022: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC, one day later than the local dates in Chile used elsewhere on this page.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-28T00:56:39.207Z | 352.8487988 | -4.8738035 | 0.1070 | 0.1470 | UNK |
| 2019-09-28T02:17:09.906Z | 352.8476942 | -4.8742428 | 0.1140 | 0.1510 | UNK |
| 2019-09-28T03:36:35.191Z | 352.8467062 | -4.8747062 | 0.0900 | 0.1010 | UNK |
| 2020-10-18T00:55:17.459Z | 353.7945645 | -4.5070027 | 0.0870 | 0.0850 | UNK |
| 2020-10-18T02:14:53.365Z | 353.7936884 | -4.5073223 | 0.0630 | 0.0710 | UNK |
| 2020-10-18T03:34:30.764Z | 353.7928540 | -4.5076632 | 0.0680 | 0.0800 | UNK |
| 2021-10-06T00:42:58.849Z | 355.2891713 | -3.9084609 | 0.0860 | 0.0860 | UNK |
| 2021-10-06T02:03:25.832Z | 355.2881870 | -3.9088036 | 0.0930 | 0.1320 | UNK |
| 2021-10-06T03:22:44.627Z | 355.2872068 | -3.9092698 | 0.0810 | 0.0810 | UNK |
| 2022-08-24T06:00:25.428Z | 357.3549587 | -3.0503957 | 0.0630 | 0.0660 | UNK |
| 2022-08-24T07:36:03.947Z | 357.3538820 | -3.0508882 | 0.0770 | 0.0970 | UNK |
| 2022-08-24T09:10:16.150Z | 357.3528062 | -3.0513547 | 0.0750 | 0.0740 | UNK |
| 2025-08-29T07:21:16.407Z | 1.1768400 | -1.5109400 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.3924200 | -1.8566200 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.3577100 | -1.8712600 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.126 +/- 0.003 AU, e = 0.0918 +/- 0.0001, i = 2.279 deg; perihelion 41.0 AU, aphelion 49.3 AU, period about 303 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.007 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 42.2 AU from the Sun in 2019 and 41.9 AU in 2025; 41.2 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.6 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 41-71 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: five seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on six nights and in 2019, 2020, 2021 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.5 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0010/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0010 to DTN0016: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
- 2026-12-24: An earlier version said that the original linking program gave no false links on 24 shifted copies of the sky. That held only for one small check: in its wider tests of 17 and 18 December it made 4 false links in 1,095 tries, and a larger test on 23 December showed that a full search with it gives several objects a false link to one earlier season. All links were therefore checked again with two new programs (A and B above).
- 2026-12-24: The fit numbers (chi2, degrees of freedom, residuals) belonged to an earlier fit, made before the reported positions were measured. They now belong to the positions in the table, and the orbit and orbit.json were fitted again to these positions.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.6 and 41-71 km, before H_V ~ 9.4 and 46-79 km.
- 2026-12-24: The page gave 913 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: All pictures were made again in one way for all pages (on the old one of 2019-09-27 nothing could be seen in the circle).
- 2026-12-24: "Real" changed from 99.99% to over 99%.
