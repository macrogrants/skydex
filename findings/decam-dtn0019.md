---
id: decam-dtn0019
name: DTN0019
short_description: "Independent detection of GCT0076 (first listed by Gioele Cerati), a 24-41 km object near Neptune's 3:2 resonance"
subtitle: "Independent detection of GCT0076 · a = 39.3 AU · e = 0.181 · i = 9.2 deg · DECam 2021-2025 · first listed by Gioele Cerati"
claim: "Independent detection of GCT0076, an object near Neptune's 3:2 resonance first listed by Gioele Cerati (skydex.org/gct-archive-407-tnos; on a public web page by 20 November 2026). Our AI-run shift-and-stack search of public CTIO DECam (W84) images found the same object on 20 December without knowing of that entry, on 7 nights from 2021 to 2025, and we sent its positions to the MPC. One orbit fits all 13 positions: a = 39.3 AU, e = 0.181, i = 9.2 deg (barycentric), H_V ~ 10.8 (roughly 24-41 km for albedo 0.15 to 0.05)."
claim_type: "independent recovery"
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Gioele Cerati (@gioelecerati), GCT0076; independent detection by Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-11-20"
viewer: solar-orbit
coords:
  ra_deg: 353.9330673
  dec_deg: -5.1136119
  epoch_mjd: 59489.04921
identifiers:
  - DTN0019
  - GCT0076
  - "MPC submission 2026-12-20T20:14:50.870_0000CRGK"
  - "Zenodo doi:10.5281/zenodo.25462211"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0019/stack_20211001.webp
      label: "night of 2021-10-01 · VR · 81 exposures added along the motion · S/N 10 in the circle"
    - src: findings/assets/decam-dtn0019/empty_20211001_20190927.webp
      label: "same place on 2019-09-27 · VR · 97 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 8"
    - src: findings/assets/decam-dtn0019/stack_20230916.webp
      label: "night of 2023-09-16 · g+i+r · 176 exposures added along the motion · S/N 11 in the circle"
    - src: findings/assets/decam-dtn0019/empty_20230916_20220823.webp
      label: "same place on 2022-08-23 · VR · 115 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 15"
    - src: findings/assets/decam-dtn0019/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 12 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: first listed by
    value: "Gioele Cerati, on a public web page by 20 November 2026"
    dim: "GCT0076 in the OrbitSift catalogue · our detection is independent, 20 December 2026"
  - label: orbit
    value: "a 39.3 AU · e 0.181 · i 9.2 deg"
    dim: "q 32.2 AU · Q 46.5 AU · P ~ 247 yr · near Neptune's 3:2 resonance, orbit not stable"
  - label: data
    value: "7 nights, 2021, 2023, 2025"
    dim: "13 positions reported to the MPC · residuals rms 0.15\", max 0.28\""
  - label: brightness
    value: "H_V ~ 10.8"
    dim: "roughly 24-41 km for albedo 0.15 to 0.05"
  - label: known check
    value: "same object as GCT0076: orbit planes 0.002 deg apart"
    dim: "its nine positions, published on 2026-12-22, lie within 0.4 arcsec of our orbit · no match in MPCORB or ITF"
  - label: reported
    value: "MPC, 2026-12-20, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-20T20:14:50.870_0000CRGK"
viewer_data:
  export_pill: "a = 39.3 AU · e = 0.181 · i = 9.2 deg · H_V ~ 10.8"
  el:
    a: 39.3488
    e: 0.18100
    i: 9.1721
    node: 6.7957
    peri: 32.3696
    M0: 327.2453
    n: 0.003995746
    epoch: 2459489.55001
  obs_jd:
    - 2459489.549212
    - 2459489.595801
    - 2459489.643029
    - 2460203.581566
    - 2460203.644671
    - 2460203.706027
    - 2460204.583844
    - 2460204.664704
    - 2460204.746533
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459489.549212, 0, W84]
    - [2459489.595801, 0, W84]
    - [2459489.643029, 0, W84]
    - [2460203.581566, 0, W84]
    - [2460203.644671, 0, W84]
    - [2460203.706027, 0, W84]
    - [2460204.583844, 0, W84]
    - [2460204.664704, 0, W84]
    - [2460204.746533, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0019/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (13 DECam positions)"
    - path: findings/code/decam-dtn0019/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25462211"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2021), 2022B-563562 (2023) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2021), 2022B-563562 (PI Pena; 2023) and 2025B-213846 (2025)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Gioele Cerati (GCT0076), first; independent detection by Danielius Stasiulis with Claude (Anthropic)"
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
    - "X search for prior claims (Grok), 20 Dec 2026"
  result: "Same object as GCT0076: the orbit planes are 0.002 deg apart, a is 39.35 AU and e 0.181 in both, and the longitudes of perihelion agree within 0.5 deg. Cerati's paper (arXiv:2611.14330, version 6 of 22 Dec 2026) says that it was on a public web page by 20 Nov 2026, and names our report of 20 December in its table of objects that others have found as well. The nine positions published with it, measured from 2021 to 2025, lie within 0.4 arcsec of our orbit, also the two on nights that we did not use. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2025 TW77, another object, 505 arcsec away (2023-09-15); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 80 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T20:14:50.870_0000CRGK, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2021), a 2023 DECam program near Neptune and 2025 DECam fields near Neptune.
- It is seen on 7 nights in 3 seasons (2021, 2023, 2025). One detection of 2021-10-01 and the 2025 positions fit one orbit; a cloud of 200 orbits from that fit, carried to every searched night, landed on detections on both 2023-09-15 and 2023-09-16 (Neptune-field images, i band). The cloud was then moved to 300 random places on the two 2023 nights: 93 of them fell on a detector, and none gave a chance link.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2021 and 2023 by itself: score 26.2 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 20.0 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 20.2, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both also use a sighting of 2021-09-12 that is not in our report. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; here only the exact positions and the one orbit through them can test that.
- One n-body orbit fits all 13 reported positions: chi2 9.1 for 20 degrees of freedom with the errors in the table, rms 0.15", largest residual 0.28".
- A test with nothing of ours in it: an orbit fitted only to the nine positions of GCT0076, which Gioele Cerati measured and published, gives the places of all 13 of our positions on seven nights from 2021 to 2025 to 0.1-0.3 arcsec, no more than the errors of the positions themselves.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on five of the six reported nights tested: S/N 10 (2021-10-01), 8 (2023-09-15), 12 (2023-09-16), 12 (2025-10-13), 5 (2025-10-25). On 2023-09-15, 2023-09-16, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2021-10-01 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object. On 2025-10-11 (S/N 12) a star stands beside it and one of the 200 empty places is brighter, so that night does not count. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment.
- It moves at 3.0-3.7"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2021, 2023 and 2025: all usable exposures (for 2025 every second one) added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2021 | 2021-10-01 | +/-45" | 47" | 7.0 for 6 numbers |
| 2023 | 2023-09-15 | +/-17" | 8.8" | 3.4 for 12 numbers |
| 2023 | 2023-09-16 | +/-17" | 8.8" | 3.4 for 12 numbers |
| 2025 | 2025-08-28 | about +/-600" | about 500" | 3.6 for 8 numbers |
| 2025 | 2025-10-11 | about +/-600" | about 500" | 3.6 for 8 numbers |
| 2025 | 2025-10-13 | about +/-600" | about 500" | 3.6 for 8 numbers |
| 2025 | 2025-10-25 | about +/-600" | about 400" | 3.6 for 8 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec, but 1.5 arcsec without 2025 (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while an unrelated detection would raise it by far more. Where the strip is more than a hundred arcseconds long (without 2025), an unrelated detection could also fit by chance, so that season alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0019/astrometry.psv`). 2021, 2023: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC, one day later than the local dates in Chile used elsewhere on this page.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2021-10-02T01:10:51.884Z | 353.9330673 | -5.1136119 | 0.0930 | 0.0940 | UNK |
| 2021-10-02T02:17:57.191Z | 353.9320399 | -5.1139897 | 0.0840 | 0.1860 | UNK |
| 2021-10-02T03:25:57.674Z | 353.9309762 | -5.1144428 | 0.1020 | 0.0820 | UNK |
| 2023-09-16T01:57:27.328Z | 357.7270400 | -2.8119323 | 0.8310 | 0.7540 | UNK |
| 2023-09-16T03:28:19.582Z | 357.7254986 | -2.8124697 | 0.3990 | 0.2820 | UNK |
| 2023-09-16T04:56:40.702Z | 357.7241545 | -2.8130444 | 0.1220 | 0.2110 | UNK |
| 2023-09-17T02:00:44.122Z | 357.7040433 | -2.8209584 | 0.1440 | 0.0990 | UNK |
| 2023-09-17T03:57:10.400Z | 357.7021915 | -2.8216765 | 0.0970 | 0.0880 | UNK |
| 2023-09-17T05:55:00.465Z | 357.7002762 | -2.8224298 | 0.2640 | 0.1660 | UNK |
| 2025-08-29T07:21:16.407Z | 1.5597800 | -0.4615000 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.5806700 | -0.8445000 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.5372600 | -0.8608700 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.2956400 | -0.9508000 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 39.35 +/- 0.01 AU, e = 0.1810 +/- 0.0001, i = 9.172 deg; perihelion 32.2 AU, aphelion 46.5 AU, period about 247 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.011 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 33.9 AU from the Sun in 2021 and 33.3 AU in 2025; 32.9 AU from the Earth on the first night.
- Class: scattering object near Neptune's 3:2 resonance, not a stable plutino. The orbit lets it come close to Neptune (4.0 AU in 2021, about 3.2 AU around 2030), and in long integrations more than half of the orbits within the errors leave the resonance within 2 million years. Cerati's catalogue also lists it as a scattering object.
- Brightness: H_V ~ 10.8 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 24-41 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link, and Gioele Cerati found it independently; the nine positions of GCT0076 lie within 0.4 arcsec of our orbit, also the two on nights that we did not use (0.17 arcsec on 2021-09-12 and 0.32 arcsec on 2022-08-21), and an orbit from them alone gives the places of all 13 of our positions to 0.3 arcsec. First to find it: 0%. Gioele Cerati had it as GCT0076 on a public web page by 20 November 2026, a month before our detection. The first positions sent to the MPC are ours (20 December 2026), as Cerati's paper says too.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.8 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0019/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for this object: Zenodo doi:10.5281/zenodo.25462211.

## Corrections
- 2026-12-24: Class changed from "probable plutino" to scattering: long integrations show that most orbits within the errors leave Neptune's 3:2 resonance within 2 million years.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: The page said that Gioele Cerati's entry was public by 10 December 2026. The paper that describes it (arXiv:2611.14330, version 6 of 22 December) says that it was on the web by 20 November 2026, a month before our detection.
- 2026-12-24: The page said that the longitudes of perihelion agree within 0.3 deg; with the new fit it is 0.4 deg.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 10.8 and 24-41 km, before H_V ~ 10.4 and 29-50 km.
- 2026-12-24: The page gave 1371 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 3-4"/h; it was 3.0-3.7"/h.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: two now, three before.
- 2026-12-24: "Real" changed from 99.9% to over 99%.
- 2026-12-23: credit corrected. This entry first said "First to find it: about 55%" and "no match in public DECam candidate lists". Gioele Cerati had the same object, GCT0076, in a public catalogue by 10 December 2026. That list gives orbits without positions, and our check of 20 December compared positions only, so it missed the match. We now compare orbits as well.
