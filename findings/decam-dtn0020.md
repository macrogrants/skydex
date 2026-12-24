---
id: decam-dtn0020
name: DTN0020
short_description: "52-90 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.8 AU · e = 0.072 · i = 1.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0020) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 10 reported positions: a = 43.8 AU, e = 0.072, i = 1.7 deg (barycentric), H_V ~ 9.1 (roughly 52-90 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 354.6115963
  dec_deg: -3.8121154
  epoch_mjd: 59140.03840
identifiers:
  - DTN0020
  - "MPC submission 2026-12-21T10:34:11.253_0000CRMa"
  - "Zenodo doi:10.5281/zenodo.25465616"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0020/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 15 in the circle"
    - src: findings/assets/decam-dtn0020/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 14"
    - src: findings/assets/decam-dtn0020/stack_20211003.webp
      label: "night of 2021-10-03 · VR · 100 exposures added along the motion · S/N 15 in the circle"
    - src: findings/assets/decam-dtn0020/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 114 exposures added along the motion · S/N 16 in the circle"
    - src: findings/assets/decam-dtn0020/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 14 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.8 AU · e 0.072 · i 1.7 deg"
    dim: "q 40.6 AU · Q 46.9 AU · P ~ 289 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "10 positions reported to the MPC · residuals rms 0.15\", max 0.28\""
  - label: brightness
    value: "H_V ~ 9.1"
    dim: "roughly 52-90 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-21, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-21T10:34:11.253_0000CRMa"
viewer_data:
  export_pill: "a = 43.8 AU · e = 0.072 · i = 1.7 deg · H_V ~ 9.1"
  el:
    a: 43.7632
    e: 0.07175
    i: 1.6651
    node: 47.4717
    peri: 113.6639
    M0: 194.9946
    n: 0.003406682
    epoch: 2459140.53920
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459491.530920
    - 2459491.589268
    - 2459815.750294
    - 2459815.882131
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459491.530920, 0, W84]
    - [2459491.589268, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0020/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (10 DECam positions)"
    - path: findings/code/decam-dtn0020/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25465616"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2020-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2020-2022) and 2025B-213846 (2025)"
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
    - "X search for prior claims (Grok), 20 Dec 2026, orbit sizes only"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2021 RP270, another object, 165 arcsec away (2021-10-03); it was seen by the DEEP survey on some of the same nights and is brighter; no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 80 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T10:34:11.253_0000CRMa, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020, 2021 and 2022) and 2025 DECam fields near Neptune.
- It is seen on 6 nights in 4 seasons (2020, 2021, 2022, 2025). One detection of 2020-10-17 and the 2025 positions fit one orbit; a cloud of 200 orbits from that fit, carried to every searched night, landed on detections on 2021-10-03 and 2022-08-23. The cloud was then moved to 300 random places: of 119 that fell on a detector on 2021-10-03 none gave a chance link, of 175 on 2022-08-23 one did, and no shifted cloud linked on both nights.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2020, 2021 and 2022 by itself: score 19.9 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 14.2 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 15.8, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 10 reported positions: chi2 7.8 for 14 degrees of freedom with the errors in the table, rms 0.15", largest residual 0.28".
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six reported nights tested: S/N 15 (2020-10-17), 15 (2021-10-03), 16 (2022-08-23), 12 (2025-10-11), 14 (2025-10-13), 9 (2025-10-25). On 2020-10-17, 2021-10-03 and 2022-08-23 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2025-10-11, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years.
- It moves at 2.3-2.7"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2020, 2021, 2022 and 2025: all usable exposures (for 2025 every second one) added along the motion of the object, which sits in the red circle; beside one of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-17 | +/-1.2" | 0.16" | 0.4 for 6 numbers |
| 2021 | 2021-10-03 | +/-0.53" | 0.13" | 3.7 for 4 numbers |
| 2022 | 2022-08-23 | +/-0.94" | 0.31" | 4.8 for 4 numbers |
| 2025 | 2025-10-11 | +/-185" | 7.1" | 2.8 for 6 numbers |
| 2025 | 2025-10-13 | +/-186" | 7.4" | 2.8 for 6 numbers |
| 2025 | 2025-10-25 | +/-189" | 7.4" | 2.8 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while an unrelated detection would raise it by far more. Where the strip is more than a hundred arcseconds long (without 2025), an unrelated detection could also fit by chance, so that season alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0020/astrometry.psv`). 2020, 2021, 2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC, one day later than the local dates in Chile used elsewhere on this page.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.6115963 | -3.8121154 | 0.1060 | 0.1040 | UNK |
| 2020-10-18T02:14:53.365Z | 354.6108055 | -3.8124496 | 0.0720 | 0.0860 | UNK |
| 2020-10-18T03:34:30.764Z | 354.6099990 | -3.8127820 | 0.1530 | 0.5420 | UNK |
| 2021-10-04T00:44:31.518Z | 355.8421279 | -3.2648332 | 0.0790 | 0.1000 | UNK |
| 2021-10-04T02:08:32.766Z | 355.8412025 | -3.2652333 | 0.0730 | 0.0770 | UNK |
| 2022-08-24T06:00:25.428Z | 357.5283744 | -2.5151596 | 0.0620 | 0.0720 | UNK |
| 2022-08-24T09:10:16.150Z | 357.5264058 | -2.5160044 | 0.0910 | 0.1190 | UNK |
| 2025-10-12T02:52:35.764Z | 359.7661400 | -1.4752100 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 359.7346000 | -1.4884200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.5579600 | -1.5611800 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.763 +/- 0.006 AU, e = 0.0718 +/- 0.0002, i = 1.665 deg; perihelion 40.6 AU, aphelion 46.9 AU, period about 289 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.012 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 46.8 AU from the Sun in 2020 and 46.7 AU in 2025; 46.0 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.1 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 52-90 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on six nights and in 2020, 2021 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- On 2021-09-05 (a poorer night, seeing 1.4") forced photometry at the predicted place gives S/N 1.4; injected objects of the same brightness give S/N 4.8 on median that night, and 4% fall below 1.5.
- Recovery would need a large telescope: the object is at about magnitude 25.5 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0020/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for this object: Zenodo doi:10.5281/zenodo.25465616.

## Corrections
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: The page said that no known object lies within 930 arcsec. That number belonged to two candidate lists only; 2021 RP270, another object, was 165 arcsec away on 2021-10-03.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.1 and 52-90 km, before H_V ~ 8.9 and 57-99 km.
- 2026-12-24: The speed was given as 3-4"/h; it was 2.3-2.7"/h.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: one now, two before.
- 2026-12-24: "Real" changed from 92% to over 99%.
