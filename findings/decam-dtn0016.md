---
id: decam-dtn0016
name: DTN0016
short_description: "65-113 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.5 AU · e = 0.070 · i = 2.4 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0016) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 11 reported positions: a = 45.5 AU, e = 0.070, i = 2.4 deg (barycentric), H_V ~ 8.6 (roughly 65-113 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.1837938
  dec_deg: -3.8390345
  epoch_mjd: 59140.03840
identifiers:
  - DTN0016
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0016/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 31 in the circle"
    - src: findings/assets/decam-dtn0016/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 31"
    - src: findings/assets/decam-dtn0016/stack_20210905.webp
      label: "night of 2021-09-05 · VR · 52 exposures added along the motion · S/N 16 in the circle"
    - src: findings/assets/decam-dtn0016/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 30 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.5 AU · e 0.070 · i 2.4 deg"
    dim: "q 42.3 AU · Q 48.6 AU · P ~ 306 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "11 positions reported to the MPC · residuals rms 0.17\", max 0.37\""
  - label: brightness
    value: "H_V ~ 8.6"
    dim: "roughly 65-113 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.5 AU · e = 0.070 · i = 2.4 deg · H_V ~ 8.6"
  el:
    a: 45.4743
    e: 0.06958
    i: 2.3922
    node: 23.7009
    peri: 267.3413
    M0: 61.7032
    n: 0.003216222
    epoch: 2460960.62066
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459463.622978
    - 2459463.653142
    - 2459463.682449
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459463.622978, 0, W84]
    - [2459463.653142, 0, W84]
    - [2459463.682449, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0016/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (11 DECam positions)"
    - path: findings/code/decam-dtn0016/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419280"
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
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex and every position in the files of its pages about moving objects, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QJ110, another object, 115 arcsec away (2025-08-28), followed by 2019 QT110, 133 arcsec away (2022-08-23); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 4 seasons (2020, 2021, 2022, 2025). The seasons were first linked by our original linking program, with limits on the orbit fit and on the speed. On shifted copies of the sky it made 4 false links in 1,095 tries (against 11 links in 58 tries on the real sky), so by itself it can't prove a link.
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2019, 2020, 2021 and 2022 by itself: score 31.7 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 12.6 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. The sighting of 2019 is not in our report. B, written without sight of A's code, finds exactly the same sightings (score 20.2, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 11 reported positions: chi2 11.4 for 16 degrees of freedom with the errors in the table, rms 0.17", largest residual 0.37".
- Brian Jordan found the same moving source with a separate program in the images of 2025-10-11 and 2025-10-13 (object 2025B-L09, skydex.org/outer-solar-system-decam-euclid-survey, 24 December 2026) and left it out of that list because we had already reported it. That confirms the source on these two nights, not the link to other years.
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all five reported nights tested: S/N 31 (2020-10-17), 16 (2021-09-05), 30 (2022-08-23), 23 (2025-10-11), 23 (2025-10-13). On 2020-10-17, 2021-09-05 and 2022-08-23 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2025-10-11 and 2025-10-13 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. 2025-08-28 was not tested, because the images of that night are not on our disk at the moment.
- It moves at 2.4-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2020, 2021 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside one of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-17 | +/-0.18" | 0.20" | 1.9 for 4 numbers |
| 2021 | 2021-09-05 | +/-0.04" | 0.06" | 5.8 for 6 numbers |
| 2022 | 2022-08-23 | +/-0.08" | 0.14" | 5.2 for 6 numbers |
| 2025 | 2025-08-28 | +/-11" | 8.7" | 4.7 for 6 numbers |
| 2025 | 2025-10-11 | +/-3.0" | 2.9" | 4.7 for 6 numbers |
| 2025 | 2025-10-13 | +/-2.7" | 2.5" | 4.7 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0016/astrometry.psv`). 2020, 2021, 2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.1837938 | -3.8390345 | 0.0560 | 0.0570 | UNK |
| 2020-10-18T02:14:53.365Z | 354.1829764 | -3.8393723 | 0.0530 | 0.0570 | UNK |
| 2021-09-06T02:57:05.294Z | 356.0696933 | -2.9853301 | 0.0890 | 0.0630 | UNK |
| 2021-09-06T03:40:31.449Z | 356.0691087 | -2.9856033 | 0.0830 | 0.1200 | UNK |
| 2021-09-06T04:22:43.563Z | 356.0686094 | -2.9857732 | 0.0840 | 0.1390 | UNK |
| 2022-08-24T06:00:25.428Z | 357.4491005 | -2.3371561 | 0.0580 | 0.0630 | UNK |
| 2022-08-24T07:36:03.947Z | 357.4480557 | -2.3375845 | 0.0560 | 0.0620 | UNK |
| 2022-08-24T09:10:16.150Z | 357.4470233 | -2.3380568 | 0.0590 | 0.0620 | UNK |
| 2025-08-29T07:21:16.407Z | 0.8224300 | -0.7178800 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.0690800 | -1.0388000 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.0357900 | -1.0525700 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.47 +/- 0.02 AU, e = 0.0696 +/- 0.0005, i = 2.392 deg; perihelion 42.3 AU, aphelion 48.6 AU, period about 306 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.020 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 43.9 AU from the Sun in 2020 and 44.2 AU in 2025; 43.0 AU from the Earth on the first night.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.6 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 65-113 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on five nights and in 2020, 2021 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. A sighting on 2019-09-28, 0.7" from the place predicted then, was first set aside because chi2 of the joint fit (15.8) was above our limit of 15; it is not part of the numbers on this page. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 24.7 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0016/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0010 to DTN0016: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
- 2026-12-24: An earlier version said that the original linking program gave no false links on 24 shifted copies of the sky. That held only for one small check: in its wider tests of 17 and 18 December it made 4 false links in 1,095 tries, and a larger test on 23 December showed that a full search with it gives several objects a false link to one earlier season. All links were therefore checked again with two new programs (A and B above).
- 2026-12-24: The fit numbers (chi2, degrees of freedom, residuals) belonged to an earlier fit, made before the reported positions were measured. They now belong to the positions in the table, and the orbit and orbit.json were fitted again to these positions.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 8.6 and 65-113 km, before H_V ~ 8.5 and 69-120 km.
- 2026-12-24: The page said that no known object lies within 120 arcsec (nearest 690). That was wrong: 2019 QJ110, another object, was 115 arcsec away on 2025-08-28.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.4-2.9"/h.
- 2026-12-24: All pictures were made again in one way for all pages (on the old one of 2021-09-05 nothing could be seen in the circle).
- 2026-12-24: "Real" changed from 99.9% to over 99%.
