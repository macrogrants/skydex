---
id: decam-dtn0008
name: DTN0008
short_description: "75-130 km cold classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.7 AU · e = 0.071 · i = 1.4 deg · DECam 2019-2022"
claim: "Candidate cold classical Kuiper belt object (DTN0008) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 5 nights from 2019 to 2022. One orbit fits all 15 reported positions: a = 44.7 AU, e = 0.071, i = 1.4 deg (barycentric), H_V ~ 8.3 (roughly 75-130 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 348.9836418
  dec_deg: -6.0342087
  epoch_mjd: 58727.10750
identifiers:
  - DTN0008
  - "MPC submission 2026-12-16T19:02:56.577_0000CQ8a"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0008/stack_20190901.webp
      label: "night of 2019-09-01 · g+i+r · 181 exposures added along the motion · S/N 36 in the circle"
    - src: findings/assets/decam-dtn0008/stack_20210909.webp
      label: "night of 2021-09-09 · VR · 65 exposures added along the motion · S/N 35 in the circle"
    - src: findings/assets/decam-dtn0008/empty_20210909_20201018.webp
      label: "same place on 2020-10-18 · VR · 91 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 69"
    - src: findings/assets/decam-dtn0008/stack_20220821.webp
      label: "night of 2022-08-21 · VR · 58 exposures added along the motion · S/N 27 in the circle"
    - src: findings/assets/decam-dtn0008/empty_20220821_20190928.webp
      label: "same place on 2019-09-28 · VR · 96 exposures, treated the same way · nothing above S/N 1 within 1.2 arcsec of the middle, the object would have 41"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.7 AU · e 0.071 · i 1.4 deg"
    dim: "q 41.5 AU · Q 47.9 AU · P ~ 299 yr · cold classical Kuiper belt object"
  - label: data
    value: "5 nights, 2019, 2021, 2022"
    dim: "15 positions reported to the MPC · residuals rms 0.05\", max 0.09\""
  - label: brightness
    value: "H_V ~ 8.3"
    dim: "roughly 75-130 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-16T19:02:56.577_0000CQ8a"
viewer_data:
  export_pill: "a = 44.7 AU · e = 0.071 · i = 1.4 deg · H_V ~ 8.3"
  el:
    a: 44.6943
    e: 0.07136
    i: 1.4051
    node: 111.0685
    peri: 317.5322
    M0: 286.7269
    n: 0.003300786
    epoch: 2458727.60830
  obs_jd:
    - 2458727.607502
    - 2458727.715707
    - 2458727.827178
    - 2458728.616228
    - 2458728.724507
    - 2458728.830808
    - 2459467.600647
    - 2459467.638475
    - 2459467.675463
    - 2459468.569476
    - 2459468.612733
    - 2459468.653219
    - 2459813.730469
    - 2459813.768387
    - 2459813.805475
  nights:
    - [2458727.607502, 0, W84]
    - [2458727.715707, 0, W84]
    - [2458727.827178, 0, W84]
    - [2458728.616228, 0, W84]
    - [2458728.724507, 0, W84]
    - [2458728.830808, 0, W84]
    - [2459467.600647, 0, W84]
    - [2459467.638475, 0, W84]
    - [2459467.675463, 0, W84]
    - [2459468.569476, 0, W84]
    - [2459468.612733, 0, W84]
    - [2459468.653219, 0, W84]
    - [2459813.730469, 0, W84]
    - [2459813.768387, 0, W84]
    - [2459813.805475, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0008/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0008/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419876"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019B-1010 (2019) and 2019A-0337 (DEEP; 2021-2022)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: 2019B-1010 (PI Pena; 2019) and DEEP program 2019A-0337 (PI D. Trilling; 2021-2022)"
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 1999 RT214, another object, 709 arcsec away (2022-08-21); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submission 2026-12-16T19:02:56.577_0000CQ8a, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 5 nights in 3 seasons (2019, 2021, 2022). The years were linked in two steps: sightings of 2019 and 2021 were matched first (6 such pairs in the whole search, about 1.75 expected by chance), and the orbit from these two years then led to the sighting of 2022.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2019 and the lists of all detections of the other nights, and found the object in 2021 and 2022 by itself: score 11.4 (natural logarithm of the odds against a chance link; limit 5). Started from 2021 instead, it finds 2019 and 2022 (score 9.0). On false skies an earlier version of A made two false claims (scores 14.1 and 13.8) in 25,143 tries that started, like this object, from two nights close together. Both score higher than this object, so A alone does not prove the link. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds it in 2021 and 2022 (score 7.3, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights like the one of this object. With only one of these years its score is -0.3 at most. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; here only the exact positions and the one orbit through them can test that.
- One n-body orbit fits all 15 reported positions: chi2 8.8 for 24 degrees of freedom with the errors in the table, rms 0.05", largest residual 0.09".
- Image test: all exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five reported nights tested: S/N 27 (2019-08-31), 36 (2019-09-01), 35 (2021-09-09), 10 (2021-09-10), 27 (2022-08-21). On 2019-08-31, 2019-09-01, 2021-09-09 and 2021-09-10 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2022-08-21 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object.
- It moves at 2.7-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2021 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-31 | about +/-700" | 96" | 6.0 for 12 numbers |
| 2019 | 2019-09-01 | about +/-700" | 97" | 6.0 for 12 numbers |
| 2021 | 2021-09-09 | +/-85" | 5.7" | 3.7 for 12 numbers |
| 2021 | 2021-09-10 | +/-86" | 5.8" | 3.7 for 12 numbers |
| 2022 | 2022-08-21 | +/-12" | 9.9" | 5.2 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. Where the strip is more than a hundred arcseconds long (without 2019 and without 2021), an unrelated detection could also fit by chance, so each of these tests alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0008/astrometry.psv`). 2019, 2021, 2022: three positions per night, each from its own group of exposures stacked along the motion. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-01T02:34:48.183Z | 348.98364184 | -6.03420870 | 0.059 | 0.065 | UNK |
| 2019-09-01T05:10:37.055Z | 348.98169513 | -6.03500859 | 0.055 | 0.054 | UNK |
| 2019-09-01T07:51:08.213Z | 348.97969490 | -6.03586346 | 0.066 | 0.090 | UNK |
| 2019-09-02T02:47:22.082Z | 348.96591553 | -6.04178698 | 0.052 | 0.052 | UNK |
| 2019-09-02T05:23:17.366Z | 348.96397730 | -6.04261263 | 0.055 | 0.055 | UNK |
| 2019-09-02T07:56:21.835Z | 348.96207630 | -6.04340153 | 0.054 | 0.055 | UNK |
| 2021-09-10T02:24:55.899Z | 351.18992757 | -5.13626897 | 0.055 | 0.054 | UNK |
| 2021-09-10T03:19:24.246Z | 351.18923779 | -5.13655122 | 0.055 | 0.054 | UNK |
| 2021-09-10T04:12:39.991Z | 351.18856093 | -5.13683663 | 0.056 | 0.066 | UNK |
| 2021-09-11T01:40:02.692Z | 351.17265232 | -5.14368432 | 0.143 | 0.223 | UNK |
| 2021-09-11T02:42:20.133Z | 351.17185871 | -5.14401252 | 0.082 | 0.118 | UNK |
| 2021-09-11T03:40:38.159Z | 351.17112414 | -5.14431309 | 0.141 | 0.096 | UNK |
| 2022-08-22T05:31:52.497Z | 352.70857769 | -4.50207165 | 0.055 | 0.060 | UNK |
| 2022-08-22T06:26:28.660Z | 352.70793872 | -4.50231534 | 0.055 | 0.056 | UNK |
| 2022-08-22T07:19:53.033Z | 352.70734622 | -4.50259292 | 0.067 | 0.064 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.69 +/- 0.09 AU, e = 0.0714 +/- 0.0028, i = 1.405 deg; perihelion 41.5 AU, aphelion 47.9 AU, period about 299 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.25 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 44.0 AU from the Sun in 2019 and 43.8 AU in 2022; 43.0 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.3 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 75-130 km for albedo 0.15 to 0.05.

## Confidence
Real: about 99%, a judgment: three seasons fit one orbit, two linking programs written from scratch find the link and the object stands out in the images on five nights; but for no season is the place known from the other seasons alone to better than 3 arcsec (95%), so the image test by itself does not tie the years together. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 24.4 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0008/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0006 to DTN0009: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
- 2026-12-24: The pictures labelled "same sky, empty" on the first version of this page were wrong: they were made at the place of the object on the other night and showed the object itself. New pictures of the same place on the sky on other nights, without the object, stand here now.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so. That changes the size of the error of the orbit, and the orbit itself a little (before: a = 44.68 +/- 0.45 AU).
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 8.3 and 75-130 km, before H_V ~ 8.4 and 72-124 km.
- 2026-12-24: The page gave 1857 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.7-2.9"/h.
- 2026-12-24: "First to find it" changed from 70% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 99.9% to about 99%.
