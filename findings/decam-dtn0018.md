---
id: decam-dtn0018
name: DTN0018
short_description: "54-94 km cold classical Kuiper belt object, seen with two telescopes from 2008 to 2025"
subtitle: "TNO candidate · a = 44.8 AU · e = 0.103 · i = 1.7 deg · DECam 2020-2025 + CFHT 2008"
claim: "Candidate cold classical Kuiper belt object (DTN0018) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 10 reported positions: a = 44.8 AU, e = 0.103, i = 1.7 deg (barycentric), H_V ~ 9.0 (roughly 54-94 km for albedo 0.15 to 0.05). Another observer found the same object in CFHT images of September 2008."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.6274138
  dec_deg: -3.7669170
  epoch_mjd: 59140.03840
identifiers:
  - DTN0018
  - "MPC submission 2026-12-20T05:53:33.791_0000CR8O"
  - "Zenodo doi:10.5281/zenodo.25440571"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0018/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 23 in the circle"
    - src: findings/assets/decam-dtn0018/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 23"
    - src: findings/assets/decam-dtn0018/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 112 exposures added along the motion · S/N 28 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.8 AU · e 0.103 · i 1.7 deg"
    dim: "q 40.1 AU · Q 49.4 AU · P ~ 299 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2022, 2025"
    dim: "10 positions reported to the MPC · residuals rms 0.17\", max 0.34\""
  - label: brightness
    value: "H_V ~ 9.0"
    dim: "roughly 54-94 km for albedo 0.15 to 0.05"
  - label: known check
    value: "seen again independently: SCL08B (CFHT 2008), listed on 2026-12-23"
    dim: "no match in MPCORB, ITF or lists public before 2026-12-20"
  - label: reported
    value: "MPC, 2026-12-20, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-20T05:53:33.791_0000CR8O"
viewer_data:
  export_pill: "a = 44.8 AU · e = 0.103 · i = 1.7 deg · H_V ~ 9.0"
  el:
    a: 44.7686
    e: 0.10332
    i: 1.6599
    node: 122.8570
    peri: 297.2085
    M0: 304.6753
    n: 0.003292574
    epoch: 2459140.53920
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0018/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (10 DECam positions)"
    - path: findings/code/decam-dtn0018/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25440571"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2020-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2020-2022) and 2025B-213846 (2025); CFHT MegaCam program 08BO01 (PI M. Schirmer; 2008)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic); independently by Nikhil Vinay Sharma (SCL08B, CFHT 2008)"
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
    - "X search for prior claims (Grok), 20 Dec 2026"
  result: "No object that was catalogued or listed before our report matches. The nearest object of the MPC's list of distant objects on any reported night is 2019 QA135, another object, 812 arcsec away (2025-10-25). Only a Jupiter Trojan, (214506) 2005 YW236, came nearer: 467 arcsec on 2025-10-13. No unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 80 arcsec of its place. One listed object is the same as ours: SCL08B, found by Nikhil Vinay Sharma in CFHT images of September 2008 and published on Skydex on 23 December 2026, three days after our report. Its page gives a provisional orbit, but its four positions lie on ours (see Evidence). Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T05:53:33.791_0000CR8O, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons (2020, 2022, 2025). The 2020 night was found with a cloud of 200 orbits; the orbit from 2022 and 2025 alone had predicted it 71 arcsec away (1 sigma 187 arcsec, see the table). Of 300 random places tried on the same night 119 fell on a detector, and 3 of them gave a chance link with this first method.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2020 and 2022 by itself: score 10.6 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 7.9 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 8.6, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; here only the exact positions and the one orbit through them can test that.
- One n-body orbit fits all 10 reported positions: chi2 10.1 for 14 degrees of freedom with the errors in the table, rms 0.17", largest residual 0.34".
- Another telescope, twelve years earlier: Nikhil Vinay Sharma found an object named SCL08B in CFHT MegaCam images of 3, 4 and 22 September 2008 (skydex.org/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core, 23 December 2026), without knowing of this one. Our orbit from the ten DECam positions alone, carried back to 2008, ends 6.8" from the four positions of SCL08B along its uncertainty (1 sigma 7.5") and 0.5" across it (1 sigma 0.3"), with the same motion. One orbit through all 14 positions from 2008 to 2025 leaves 0.20" on average: a = 44.776 +/- 0.003 AU, e = 0.1031, i = 1.660 deg. We could not measure it ourselves in the same public CFHT images: each group holds only four to six exposures, too few to lift it out of the noise with our program. So the four positions of 2008 are Nikhil Vinay Sharma's alone.
- With these four positions added, each of our own seasons can be worked out without itself. The object then stands 0.4-0.5 arcsec from the predicted place in 2020, 0.3 in 2022 and 0.4-0.9 in 2025 (95% radii 0.7, 0.4 and 1.1-1.5 arcsec). That ties the years together.
- Brian Jordan found the same moving source with a separate program in the images of 2025-10-11 and 2025-10-13 (object 2025B-L11, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five reported nights tested: S/N 23 (2020-10-17), 28 (2022-08-23), 20 (2025-10-11), 19 (2025-10-13), 11 (2025-10-25). On 2025-10-11, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2020-10-17 and 2022-08-23 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment.
- It moves at 2.5-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2020 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside one of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-17 | +/-187" | 71" | 5.0 for 6 numbers |
| 2022 | 2022-08-23 | +/-115" | 124" | 4.5 for 6 numbers |
| 2025 | 2025-08-28 | about +/-1,100" | about 800" | 3.5 for 8 numbers |
| 2025 | 2025-10-11 | about +/-900" | about 700" | 3.5 for 8 numbers |
| 2025 | 2025-10-13 | about +/-900" | about 700" | 3.5 for 8 numbers |
| 2025 | 2025-10-25 | about +/-900" | about 700" | 3.5 for 8 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec, but 1.5 arcsec without 2025 (1 sigma). Without 2022 or 2025 more than one orbit fits the rest; the table gives the best one. The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. But every one of these strips is more than a hundred arcseconds long, so an unrelated detection could also fit by chance: none of these tests proves much by itself.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0018/astrometry.psv`). 2020, 2022: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.6274138 | -3.7669170 | 0.0690 | 0.0690 | UNK |
| 2020-10-18T02:14:53.365Z | 354.6265796 | -3.7672600 | 0.0680 | 0.0670 | UNK |
| 2020-10-18T03:34:30.764Z | 354.6256971 | -3.7676549 | 0.0670 | 0.0770 | UNK |
| 2022-08-24T06:00:25.428Z | 358.1201795 | -2.3083905 | 0.0670 | 0.0870 | UNK |
| 2022-08-24T07:36:03.947Z | 358.1191382 | -2.3088990 | 0.0620 | 0.0640 | UNK |
| 2022-08-24T09:10:16.150Z | 358.1180627 | -2.3093637 | 0.0650 | 0.0650 | UNK |
| 2025-08-29T07:21:16.407Z | 1.8616700 | -0.7606900 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 1.0799500 | -1.1035500 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 1.0453400 | -1.1183200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.8507900 | -1.1997900 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.77 +/- 0.01 AU, e = 0.1033 +/- 0.0002, i = 1.660 deg; perihelion 40.1 AU, aphelion 49.4 AU, period about 299 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.011 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 42.5 AU from the Sun in 2020 and 42.1 AU in 2025; 41.6 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.0 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 54-94 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link, and another observer, who did not know of this object, found it in images of 2008 from another telescope, on the path that our orbit gives for that year. With those positions, each of our own seasons stands within 1 arcsec of the place that the other years give. First to find it: about 50%, a judgment. It was in no public list when we reported it (SCL08B followed three days later). But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 24.9 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0018/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0017 and DTN0018: Zenodo doi:10.5281/zenodo.25440571.

## Corrections
- 2026-12-24: Added: SCL08B, found by Nikhil Vinay Sharma in CFHT images of 2008 and published on 23 December 2026, is the same object (title, Evidence, known check, credit).
- 2026-12-24: The page said that the orbit from 2022 and 2025 had predicted the 2020 place about 200 arcsec away; with the reported positions it is 71 arcsec.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.0 and 54-94 km, before H_V ~ 8.8 and 59-102 km.
- 2026-12-24: The page gave 1093 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.5-2.9"/h.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: "First to find it" changed from 55% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 98% to over 99%.
