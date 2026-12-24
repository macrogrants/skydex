---
id: decam-dtn0004
name: DTN0004
short_description: "75-130 km cold classical Kuiper belt object on a near-circular, 307-year orbit"
subtitle: "TNO candidate · a = 45.5 AU · e = 0.045 · i = 1.5 deg · DECam 2019-2023 + CFHT 2024"
claim: "Candidate cold classical Kuiper belt object (DTN0004) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and measured on 5 DECam nights from 2019 to 2023 and on 2 CFHT nights in 2024. One orbit fits the nine positions in the table and our later measurement of 2020-10-17: a = 45.5 AU, e = 0.045, i = 1.5 deg (barycentric), H_V ~ 8.3 (roughly 75-130 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with OpenAI Codex and Claude (Anthropic)"
discovered_date: "2026-12-15"
viewer: solar-orbit
coords:
  ra_deg: 353.5383428
  dec_deg: -4.4105386
  epoch_mjd: 58725.23649
identifiers:
  - DTN0004
  - "MPC submission 2026-12-15T16:38:17.220_0000CPv7"
  - "MPC submission 2026-12-16T05:16:08.139_0000CQ0o"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0004/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 37 in the circle"
    - src: findings/assets/decam-dtn0004/empty_20190829_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · nothing above S/N 3 within 1.2 arcsec of the middle, the object would have 34"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.5 AU · e 0.045 · i 1.5 deg"
    dim: "q 43.5 AU · Q 47.5 AU · P ~ 307 yr · cold classical Kuiper belt object"
  - label: data
    value: "5 DECam nights (2019, 2020, 2021, 2023) and 2 CFHT nights (2024)"
    dim: "12 positions on 4 nights reported to the MPC · residuals of the nine in the table and our own three of 2020-10-17: rms 0.09\", max 0.21\""
  - label: brightness
    value: "H_V ~ 8.3"
    dim: "roughly 75-130 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-15, held until the MPC verifies the submitter of archival data"
    dim: "submissions 2026-12-15T16:38:17.220_0000CPv7 (9 positions) and 2026-12-16T05:16:08.139_0000CQ0o (3 positions)"
viewer_data:
  export_pill: "a = 45.5 AU · e = 0.045 · i = 1.5 deg · H_V ~ 8.3"
  el:
    a: 45.4926
    e: 0.04473
    i: 1.5319
    node: 63.7653
    peri: 141.1900
    M0: 144.1640
    n: 0.003214280
    epoch: 2458725.79941
  obs_jd:
    - 2458725.736493
    - 2458725.799254
    - 2458725.859274
    - 2458754.54364
    - 2458754.596688
    - 2458754.650407
    - 2460204.603207
    - 2460204.706352
    - 2460204.813338
  nights:
    - [2458725.736493, 0, W84]
    - [2458725.799254, 0, W84]
    - [2458725.859274, 0, W84]
    - [2458754.54364, 0, W84]
    - [2458754.596688, 0, W84]
    - [2458754.650407, 0, W84]
    - [2460204.603207, 0, W84]
    - [2460204.706352, 0, W84]
    - [2460204.813338, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0004/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions; the second report holds 3 more)"
    - path: findings/code/decam-dtn0004/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: null
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2021) and 2022B-563562 (2023); CFHT MegaCam program 24AP34 (CLASSY; 2024) via CADC"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2021) and 2022B-563562 (PI Pena; 2023); CFHT MegaCam 24AP34 (CLASSY, PI W. Fraser; 2024)"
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QL136, another object, 155 arcsec away (2020-10-17); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-15, submission 2026-12-15T16:38:17.220_0000CPv7 (9 positions, together with DTN0005), and 2026-12-16, submission 2026-12-16T05:16:08.139_0000CQ0o (3 positions of 2020-10-17), held until the MPC verifies the submitter of archival data"
---

## Evidence
- AI coding agents (OpenAI Codex), working under my direction, found it with a shift-and-stack search of public CTIO DECam (W84) images. A second AI system (Claude, Anthropic) then measured it again in the images with separate code.
- It is measured on five DECam nights: 2019-08-29, 2019-09-27, 2020-10-17, 2021-10-06 and 2023-09-16. The DECam orbit predicted the two CFHT MegaCam positions of July 2024 to within 0.22".
- On 2019-09-27 each of the three groups of exposures (30, 30 and 32 frames) was also stacked at 852 to 933 other places of the same detector: at most 2 of them reach the peak of the object, and stacks along the reversed motion show nothing.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2019 and the lists of all detections of the other nights, and found the object in 2020, 2021 and 2023 by itself: score 29.8 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 15.9 (limit 3). On false skies A made no claim in 25,200 tries that started, like this object, from two nights several weeks apart. All 107 links it claimed on catalogued objects were right. The sighting of 2021 is not in our report. B, written without sight of A's code, finds exactly the same sightings (score 21.1, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights like the one of this object. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits the nine positions in the table and our later measurement of 2020-10-17 (three positions, 0.13" each): chi2 6.6 for 18 degrees of freedom with the errors in the table, rms 0.09", largest residual 0.21".
- Brian Jordan found the same moving source with a separate program in the images of 2023-09-15 and 2023-09-16 (object 2023B-L19, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five nights tested: S/N 36 (2019-08-29), 22 (2019-09-27), 28 (2020-10-17), 24 (2021-10-06), 20 (2023-09-16). On 2020-10-17 and 2021-10-06 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2019-08-29, 2019-09-27 and 2023-09-16 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years.
- It moves at 2.3-2.8"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The first picture shows the night of 2019-08-29, all usable exposures added along the motion of the object, which sits in the red circle; the second shows the same place on the sky on another night, treated in the same way, and its circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-29 and 2019-09-27 | +/-173" | 43" | 5.4 for 12 numbers |
| 2020 | 2020-10-17 | +/-31" | 34" | 1.5 for 6 numbers |
| 2023 | 2023-09-16 | about +/-1,100" | about 700" | 2.4 for 6 numbers |

The table uses only the 12 fitted positions. The image test also used our sighting of 2021-10-06, which is not in the report; that makes its predictions much sharper. The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.4 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. Where the strip is more than a hundred arcseconds long (without 2019 and without 2023), an unrelated detection could also fit by chance, so each of these tests alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0004/astrometry.psv`). The table holds the nine positions of the first report. The three positions of 2020-10-17 went to the MPC in a second report; our records kept only their times, so they are not printed here; the orbit uses our later measurement of the same night (three positions, 0.13" each). Each position is the mean of one group of exposures, measured in a stack along the orbit. Errors are 1 sigma in arcsec and hold the random part only; a common part of about 0.12-0.13" for each night is not included. astCat UNK: the 2019 and 2023 image headers do not name the Gaia release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:40:33.011Z | 353.5383428 | -4.4105386 | 0.1112 | 0.1178 | UNK |
| 2019-08-30T07:10:55.567Z | 353.5373563 | -4.4109958 | 0.0995 | 0.1076 | UNK |
| 2019-08-30T08:37:21.314Z | 353.5363258 | -4.4113594 | 0.1246 | 0.1438 | UNK |
| 2019-09-28T01:02:50.480Z | 353.0621187 | -4.6142398 | 0.1361 | 0.1725 | UNK |
| 2019-09-28T02:19:13.869Z | 353.0612546 | -4.6146116 | 0.0934 | 0.1077 | UNK |
| 2019-09-28T03:36:35.190Z | 353.0603357 | -4.6149721 | 0.0720 | 0.0810 | UNK |
| 2023-09-17T02:28:37.121Z | 357.3319870 | -2.7304176 | 0.0611 | 0.1820 | UNK |
| 2023-09-17T04:57:08.783Z | 357.3302150 | -2.7311287 | 0.0657 | 0.0884 | UNK |
| 2023-09-17T07:31:12.403Z | 357.3284059 | -2.7319292 | 0.0819 | 0.1288 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.493 +/- 0.005 AU, e = 0.0447 +/- 0.0003, i = 1.532 deg; perihelion 43.5 AU, aphelion 47.5 AU, period about 307 years. The errors are 1 sigma, from the errors in the table; with the common part of each night they are two to three times larger. Fitted with our own n-body code; the MPC will refit it.
- Distance: 47.2 AU from the Sun in 2019 and 47.3 AU in 2023; 46.2 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.3 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 75-130 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on five nights and in 2020 and 2021 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
The night of 2021-10-06 and the two CFHT nights are measured but not reported to the MPC. The magnitudes are diagnostic and are not reported to the MPC.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 24.7 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0004/astrometry.psv` holds the nine lines of the first report to the MPC (the orbit cannot be fitted again from this file alone, because it also uses our later measurement of 2020-10-17); `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab.

## Corrections
- 2026-12-24: The three positions of 2020-10-17, sent to the MPC on 16 December, had been left out of this page. The orbit now comes from the nine positions in the table and that night; before, it came from all measured nights.
- 2026-12-24: The page said that each season fell where the earlier seasons predicted. From these positions alone the predictions are uncertain by up to +/-1,100 arcsec along the path (1 sigma, see the table), so that says little.
- 2026-12-24: The page said 12 nights but named only seven of them; it now counts these seven.
- 2026-12-24: The page gave S/N 29.2 for 2020-10-17 and 25.9 for 2021-10-06 (2020-10-18 and 2021-10-07 in UTC). These nights are now measured in the same way as all others.
- 2026-12-24: Perihelion, aphelion and period had been taken from Sun-centred elements and stood next to barycentric a and e. They are now all barycentric.
- 2026-12-24: The credits listed program 2025B-213846, which has no image of this object.
- 2026-12-24: The MPC has not accepted the report for processing; it is held until the submitter of archival data is verified.
- 2026-12-24: The size is now given for albedo 0.15 to 0.05, as on our other pages.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 8.3 and 75-130 km, before H_V ~ 8.8 and 50-75 km.
- 2026-12-24: "First to find it" changed from 65% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 99% to over 99%.
