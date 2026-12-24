---
id: decam-dtn0012
name: DTN0012
short_description: "41-71 km cold classical Kuiper belt object, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.8 AU · e = 0.130 · i = 1.6 deg · DECam 2019-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0012) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 8 nights from 2019 to 2025. One orbit fits all 18 reported positions: a = 45.8 AU, e = 0.130, i = 1.6 deg (barycentric), H_V ~ 9.6 (roughly 41-71 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 353.8093479
  dec_deg: -4.4475427
  epoch_mjd: 58725.23960
identifiers:
  - DTN0012
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0012/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 22 in the circle"
    - src: findings/assets/decam-dtn0012/empty_20190829_20201017.webp
      label: "same place on 2020-10-17 · VR · 95 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 21"
    - src: findings/assets/decam-dtn0012/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 20 in the circle"
    - src: findings/assets/decam-dtn0012/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 96 exposures, treated the same way · nothing above S/N 1 within 1.2 arcsec of the middle, the object would have 18"
    - src: findings/assets/decam-dtn0012/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 16 in the circle"
    - src: findings/assets/decam-dtn0012/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 22 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.8 AU · e 0.130 · i 1.6 deg"
    dim: "q 39.8 AU · Q 51.7 AU · P ~ 309 yr · cold classical Kuiper belt object"
  - label: data
    value: "8 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "18 positions reported to the MPC · residuals rms 0.14\", max 0.27\""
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
  export_pill: "a = 45.8 AU · e = 0.130 · i = 1.6 deg · H_V ~ 9.6"
  el:
    a: 45.7546
    e: 0.12961
    i: 1.6116
    node: 72.1646
    peri: 260.2167
    M0: 22.3027
    n: 0.003186715
    epoch: 2460960.62066
  obs_jd:
    - 2458725.739604
    - 2458725.796480
    - 2458725.854618
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459466.592884
    - 2459466.633344
    - 2459466.673073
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
    - [2458725.739604, 0, W84]
    - [2458725.796480, 0, W84]
    - [2458725.854618, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459466.592884, 0, W84]
    - [2459466.633344, 0, W84]
    - [2459466.673073, 0, W84]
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
    - path: findings/code/decam-dtn0012/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (18 DECam positions)"
    - path: findings/code/decam-dtn0012/orbit.json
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
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex and every position in the files of its pages about moving objects, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QD136, another object, 368 arcsec away (2020-10-17); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 8 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). The seasons were first linked by our original linking program, with limits on the orbit fit and on the speed. On shifted copies of the sky it made 4 false links in 1,095 tries (against 11 links in 58 tries on the real sky), and for this object the speed limit was widened from 0.3 to 0.6"/h after the sighting of 2021-10-05 had missed it by 0.03"/h. So by itself it can't prove a link.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2019, 2020, 2021 and 2022 by itself: score 47.3 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 15.3 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 22.3, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 18 reported positions: chi2 20.8 for 30 degrees of freedom with the errors in the table, rms 0.14", largest residual 0.27".
- Brian Jordan found the same moving source with a separate program in the images of 2025-10-11 and 2025-10-13 (object 2025B-L14, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all seven reported nights tested: S/N 22 (2019-08-29), 20 (2020-10-17), 10 (2021-09-08), 16 (2021-10-05), 22 (2022-08-23), 16 (2025-10-11), 13 (2025-10-13). On all these nights the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment.
- It moves at 2.6-3.1"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2020, 2021 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-29 | +/-0.21" | 0.08" | 0.4 for 6 numbers |
| 2020 | 2020-10-17 | +/-0.06" | 0.02" | 2.6 for 6 numbers |
| 2021 | 2021-09-08 | +/-0.04" | 0.09" | 9.6 for 12 numbers |
| 2021 | 2021-10-05 | +/-0.04" | 0.04" | 9.6 for 12 numbers |
| 2022 | 2022-08-23 | +/-0.08" | 0.11" | 8.8 for 6 numbers |
| 2025 | 2025-08-28 | +/-0.79" | 1.1" | 3.2 for 6 numbers |
| 2025 | 2025-10-11 | +/-0.78" | 0.89" | 3.2 for 6 numbers |
| 2025 | 2025-10-13 | +/-0.78" | 1.2" | 3.2 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.1 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0012/astrometry.psv`). 2019, 2020, 2021, 2022: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:45:01.756Z | 353.8093479 | -4.4475427 | 0.3850 | 0.5190 | UNK |
| 2019-08-30T07:06:55.851Z | 353.8082787 | -4.4479870 | 0.0610 | 0.0590 | UNK |
| 2019-08-30T08:30:39.003Z | 353.8071948 | -4.4484414 | 0.0710 | 0.0760 | UNK |
| 2020-10-18T00:55:17.459Z | 354.3156348 | -4.2144049 | 0.0630 | 0.0700 | UNK |
| 2020-10-18T02:14:53.365Z | 354.3147654 | -4.2147684 | 0.0650 | 0.0610 | UNK |
| 2020-10-18T03:34:30.764Z | 354.3138472 | -4.2151416 | 0.0820 | 0.0750 | UNK |
| 2021-09-09T02:13:45.183Z | 356.4438076 | -3.2944807 | 0.3430 | 0.3810 | UNK |
| 2021-09-09T03:12:00.889Z | 356.4430836 | -3.2947358 | 0.0830 | 0.1170 | UNK |
| 2021-09-09T04:09:13.533Z | 356.4422913 | -3.2950602 | 0.1200 | 0.1290 | UNK |
| 2021-10-06T00:42:58.849Z | 355.9350325 | -3.5114739 | 0.0990 | 0.0910 | UNK |
| 2021-10-06T02:03:25.832Z | 355.9340377 | -3.5118626 | 0.0720 | 0.1060 | UNK |
| 2021-10-06T03:22:44.627Z | 355.9330134 | -3.5122364 | 0.0820 | 0.0910 | UNK |
| 2022-08-24T06:00:25.428Z | 358.1368870 | -2.5474644 | 0.0700 | 0.0640 | UNK |
| 2022-08-24T07:36:03.947Z | 358.1357392 | -2.5478979 | 0.0700 | 0.0730 | UNK |
| 2022-08-24T09:10:16.150Z | 358.1346673 | -2.5484186 | 0.0750 | 0.0730 | UNK |
| 2025-08-29T07:21:16.407Z | 2.2281100 | -0.7339500 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 1.4199700 | -1.0839500 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 1.3840300 | -1.0990000 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.755 +/- 0.002 AU, e = 0.1296 +/- 0.0001, i = 1.612 deg; perihelion 39.8 AU, aphelion 51.7 AU, period about 309 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.006 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 40.1 AU from the Sun in 2019 and 40.4 AU in 2025; 39.1 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.6 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 41-71 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: five seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on seven nights and in 2019, 2020, 2021 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.3 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0012/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0010 to DTN0016: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
- 2026-12-24: An earlier version said that the original linking program gave no false links on 24 shifted copies of the sky. That held only for one small check: in its wider tests of 17 and 18 December it made 4 false links in 1,095 tries, and a larger test on 23 December showed that a full search with it gives several objects a false link to one earlier season. All links were therefore checked again with two new programs (A and B above).
- 2026-12-24: The fit numbers (chi2, degrees of freedom, residuals) belonged to an earlier fit, made before the reported positions were measured. They now belong to the positions in the table, and the orbit and orbit.json were fitted again to these positions.
- 2026-12-24: An earlier version said that every season was linked with a fixed rule. For this object the speed limit was widened afterwards (see Evidence).
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.6 and 41-71 km, before H_V ~ 9.3 and 47-81 km.
- 2026-12-24: The page gave 142 arcsec as the distance of the nearest known object. We can no longer tell which list that entry came from; the check was repeated with all lists and all reported nights, and the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.6-3.1"/h.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 99.99% to over 99%.
