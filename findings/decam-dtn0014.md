---
id: decam-dtn0014
name: DTN0014
short_description: "54-94 km hot classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.7 AU · e = 0.020 · i = 5.5 deg · DECam 2021-2025"
claim: "Candidate hot classical Kuiper belt object (DTN0014) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2021 to 2025. One orbit fits all 9 reported positions: a = 45.7 AU, e = 0.020, i = 5.5 deg (barycentric), H_V ~ 9.0 (roughly 54-94 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 356.3735283
  dec_deg: -3.7451658
  epoch_mjd: 59493.02985
identifiers:
  - DTN0014
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0014/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 14 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.7 AU · e 0.020 · i 5.5 deg"
    dim: "q 44.8 AU · Q 46.6 AU · P ~ 309 yr · hot classical Kuiper belt object"
  - label: data
    value: "6 nights, 2021, 2022, 2025"
    dim: "9 positions reported to the MPC · residuals rms 0.16\", max 0.23\""
  - label: brightness
    value: "H_V ~ 9.0"
    dim: "roughly 54-94 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.7 AU · e = 0.020 · i = 5.5 deg · H_V ~ 9.0"
  el:
    a: 45.7198
    e: 0.01953
    i: 5.5399
    node: 16.1638
    peri: 188.0074
    M0: 154.8926
    n: 0.003190355
    epoch: 2460960.62066
  obs_jd:
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0014/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions)"
    - path: findings/code/decam-dtn0014/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419280"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2021-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2021-2022) and 2025B-213846 (2025)"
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QD135, another object, 309 arcsec away (2025-08-28); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons (2021, 2022, 2025). The seasons were first linked by our original linking program, with limits on the orbit fit and on the speed. On shifted copies of the sky it made 4 false links in 1,095 tries (against 11 links in 58 tries on the real sky), so by itself it can't prove a link.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2021 and 2022 by itself: score 10.5 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 9.3 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 10.7, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; here only the exact positions and the one orbit through them can test that.
- One n-body orbit fits all 9 reported positions: chi2 7.4 for 12 degrees of freedom with the errors in the table, rms 0.16", largest residual 0.23".
- Brian Jordan found the same moving source with a separate program in the images of 2025-10-11 and 2025-10-13 (object 2025B-L25, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five reported nights tested: S/N 14 (2021-10-05), 18 (2022-08-23), 13 (2025-10-11), 14 (2025-10-13), 6 (2025-10-25). On 2025-10-11, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2021-10-05 and 2022-08-23 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment. It was then looked for on one more night that is not in our report. On 2021-09-08 S/N 6.5 is expected from its orbit and brightness and S/N 3.2 is found, not clearly above the empty places, so this night speaks neither for nor against it.
- It moves at 2.3-2.6"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The picture shows the night of 2021-10-05, all usable exposures added along the motion of the object, which sits in the red circle. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2021 | 2021-10-05 | +/-48" | 28" | 3.8 for 6 numbers |
| 2022 | 2022-08-23 | +/-29" | 26" | 3.3 for 4 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.1 arcsec (1 sigma). Without 2025 the few nights left do not fix a bound orbit; the place is then open by many arcminutes, so no row is given. The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0014/astrometry.psv`). 2021, 2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2021-10-06T00:42:58.849Z | 356.3735283 | -3.7451658 | 0.0950 | 0.0700 | UNK |
| 2021-10-06T02:03:25.832Z | 356.3726215 | -3.7455889 | 0.1020 | 0.1590 | UNK |
| 2021-10-06T03:22:44.627Z | 356.3717387 | -3.7458737 | 0.0730 | 0.0830 | UNK |
| 2022-08-24T06:00:25.428Z | 358.0970582 | -2.8975416 | 0.0770 | 0.0730 | UNK |
| 2022-08-24T07:36:03.947Z | 358.0960263 | -2.8979339 | 0.0790 | 0.0730 | UNK |
| 2025-08-29T07:21:16.407Z | 1.0466200 | -1.2734400 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.3230700 | -1.5740600 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.2909800 | -1.5868000 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.1122700 | -1.6569100 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.72 +/- 0.01 AU, e = 0.0195 +/- 0.0002, i = 5.540 deg; perihelion 44.8 AU, aphelion 46.6 AU, period about 309 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.014 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 46.5 AU from the Sun in 2021 and in 2025; 45.5 AU from the Earth on the first night.
- Class: hot classical Kuiper belt object (tilted by more than about 4.5 deg).
- Brightness: H_V ~ 9.0 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 54-94 km for albedo 0.15 to 0.05.

## Confidence
Real: about 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link and the object stands out in the images on five nights; but for no season is the place known from the other seasons alone to better than 3 arcsec (95%), so the image test by itself does not tie the years together. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap or below the detection limit are not reported. On 2022-08-23 it moved along the edge of the detector: only two of three groups of exposures could be measured for the report. In the image test, with 106 of the 115 exposures of that night, it stands exactly at its place. On 2021-09-08 it should have been weakly visible (S/N 6) and only S/N 3 was found. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.5 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0014/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0010 to DTN0016: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
- 2026-12-24: An earlier version said that the original linking program gave no false links on 24 shifted copies of the sky. That held only for one small check: in its wider tests of 17 and 18 December it made 4 false links in 1,095 tries, and a larger test on 23 December showed that a full search with it gives several objects a false link to one earlier season. All links were therefore checked again with two new programs (A and B above).
- 2026-12-24: The fit numbers (chi2, degrees of freedom, residuals) belonged to an earlier fit, made before the reported positions were measured. They now belong to the positions in the table, and the orbit and orbit.json were fitted again to these positions.
- 2026-12-24: Class changed from "classical" to "hot classical"; the usual limit is a tilt of 4.5 deg.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.0 and 54-94 km, before H_V ~ 8.8 and 59-101 km.
- 2026-12-24: The page gave 228 arcsec as the distance of the nearest known object. That was an entry of a public list of candidates, another object; the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.3-2.6"/h.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: none now, one before.
- 2026-12-24: "Real" changed from 99.99% to about 99%.
