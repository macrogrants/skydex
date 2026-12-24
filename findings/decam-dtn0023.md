---
id: decam-dtn0023
name: DTN0023
short_description: "38-65 km cold classical Kuiper belt object candidate, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 42.9 AU · e = 0.017 · i = 1.8 deg · DECam 2020-2025"
claim: "Trans-Neptunian object candidate (DTN0023), by its orbit a cold classical Kuiper belt object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 11 positions reported so far, from 4 nights in 2020 to 2022: a = 42.9 AU, e = 0.017, i = 1.8 deg (barycentric), H_V ~ 9.8 (roughly 38-65 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-24"
viewer: solar-orbit
coords:
  ra_deg: 354.2882054
  dec_deg: -4.4876801
  epoch_mjd: 59140.03821
identifiers:
  - DTN0023
  - "MPC submission 2026-12-24T05:16:46.629_0000CRmB"
  - "Zenodo doi:10.5281/zenodo.25589826"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0023/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 11 in the circle"
    - src: findings/assets/decam-dtn0023/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · S/N -0.9 in the middle, the object would have 9"
    - src: findings/assets/decam-dtn0023/stack_20210908.webp
      label: "night of 2021-09-08 · VR · 70 exposures added along the motion · S/N 8 in the circle"
    - src: findings/assets/decam-dtn0023/empty_20210908_20211005.webp
      label: "same place on 2021-10-05 · VR · 96 exposures, treated the same way · S/N -1.1 in the middle, the object would have 13"
    - src: findings/assets/decam-dtn0023/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 10 in the circle"
    - src: findings/assets/decam-dtn0023/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 13 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 42.9 AU · e 0.017 · i 1.8 deg"
    dim: "q 42.2 AU · Q 43.7 AU · P ~ 281 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "11 positions on 4 nights reported to the MPC · residuals rms 0.14\", max 0.24\""
  - label: brightness
    value: "H_V ~ 9.8"
    dim: "roughly 38-65 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24 · 34 objects of a list published that day have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-24, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-24T05:16:46.629_0000CRmB"
viewer_data:
  export_pill: "a = 42.9 AU · e = 0.017 · i = 1.8 deg · H_V ~ 9.8"
  el:
    a: 42.9327
    e: 0.01673
    i: 1.8218
    node: 79.2130
    peri: 100.0404
    M0: 174.2341
    n: 0.003506004
    epoch: 2459140.53901
  obs_jd:
    - 2459140.538208
    - 2459140.592878
    - 2459140.649770
    - 2459466.636035
    - 2459466.669682
    - 2459493.538014
    - 2459493.593944
    - 2459493.644326
    - 2459815.742239
    - 2459815.792762
    - 2459815.867208
  nights:
    - [2459140.538208, 0, W84]
    - [2459140.592878, 0, W84]
    - [2459140.649770, 0, W84]
    - [2459466.636035, 0, W84]
    - [2459466.669682, 0, W84]
    - [2459493.538014, 0, W84]
    - [2459493.593944, 0, W84]
    - [2459493.644326, 0, W84]
    - [2459815.742239, 0, W84]
    - [2459815.792762, 0, W84]
    - [2459815.867208, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0023/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (11 DECam positions)"
    - path: findings/code/decam-dtn0023/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25589826"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2020-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2020-2022) and 2025B-213846 (PI Pandey; 2025)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-24"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every night on which it was seen, with the pull of the planets"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 23 Dec 2026, along the orbit within half a day of every night on which it was seen"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex and every position in the files of its pages about moving objects, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 24 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any night on which it was seen is 2019 SO235, another object, 111 arcsec away (2025-10-13); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. All reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 11 and 13 October 2025, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them. Our report reached the MPC at 05:16 UTC on that day, about twenty minutes before that page appeared."
reported_to: "IAU Minor Planet Center, 2026-12-24, submission 2026-12-24T05:16:46.629_0000CRmB, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2020-2022) and 2025B-213846 (2025). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on six nights in four seasons (2020, 2021, 2022, 2025). The positions of the two nights of October 2025 are not in the report to the MPC yet. The link between the years began with two nights in 2025. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2020, 2021 and 2022 as well: score 23.8 (natural logarithm of the odds against a chance link, limit 5). A second program, written separately, found the same link (score 11.9, limit 4.5). As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights, as here. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 11 reported positions: chi2 11.1 for 16 degrees of freedom with the errors in the table, rms 0.14", largest residual 0.24". With the two positions of 2025, which are not reported yet, one orbit fits all 13: chi2 14.0 for 20 degrees of freedom, rms 0.16", largest residual 0.30".
- Image test: the sightings were looked at again in the images. All exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six usable nights: S/N 11 (2020-10-17), 7.5 (2021-09-08), 10 (2021-10-05), 13 (2022-08-23), 8.7 (2025-10-11), 8.0 (2025-10-13). One more night, 2025-10-25, gave no answer (S/N 3.6, with too little depth or a brighter spot beside the place). On 2020-10-17, 2021-09-08 and 2022-08-23 the place was worked out without any sighting of that season, to 3 arcsec or better, and the object stands there. These predictions use the sightings of 2025 as well, whose positions are not in the report; from the reported positions alone the places are much less certain (see the table below). On 2025-10-11 and 2025-10-13 it stands at the place worked out from the other seasons. On 2021-10-05 the place was measured in the images of that night itself, so a pass there shows only that a source is there, not that it is the same object.
- It moves at 2.4-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2020-10-17, 2021-09-08, 2021-10-05 and 2022-08-23: all usable exposures of a night, added along the motion of the object, which sits in the red circle. For comparison two pictures show the same place on the sky on another night (2021-10-05 and 2021-10-06), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-17 | +/-288" | 87" | 3.1 for 6 numbers |
| 2021 | 2021-09-08 | +/-175" | 82" | 5.2 for 10 numbers |
| 2021 | 2021-10-05 | +/-161" | 65" | 5.2 for 10 numbers |
| 2022 | 2022-08-23 | about +/-470" | 227" | 3.9 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.3 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. But every one of these strips is more than a hundred arcseconds long, so an unrelated detection could also fit by chance: none of these tests proves much by itself. The table uses only the reported positions. With the sightings of 2025 in the fit, the places in 2020, 2021 and 2022 are known to better than 0.9 arcsec (95%); that is what the image test above uses, and what ties the years together.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0023/astrometry.psv`). Three positions on each of 2020-10-17, 2021-10-05 and 2022-08-23; two on 2021-09-08. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2020-10-18T00:55:01.132Z | 354.2882054 | -4.4876801 | 0.1430 | 0.1330 | 7.8 |
| 2020-10-18T02:13:44.639Z | 354.2872943 | -4.4879831 | 0.1100 | 0.1380 | 9.4 |
| 2020-10-18T03:35:40.089Z | 354.2864683 | -4.4883256 | 0.1510 | 0.1310 | 6.6 |
| 2021-09-09T03:15:53.428Z | 356.1267942 | -3.6989957 | 0.1620 | 0.1610 | 8.5 |
| 2021-09-09T04:04:20.557Z | 356.1262877 | -3.6991767 | 0.1530 | 0.1460 | 7.3 |
| 2021-10-06T00:54:44.385Z | 355.6505644 | -3.9020095 | 0.1480 | 0.1570 | 7.2 |
| 2021-10-06T02:15:16.755Z | 355.6495780 | -3.9024131 | 0.1700 | 0.1590 | 7.2 |
| 2021-10-06T03:27:49.800Z | 355.6486993 | -3.9027718 | 0.1440 | 0.1660 | 7.0 |
| 2022-08-24T05:48:49.485Z | 357.5645766 | -3.0690127 | 0.1070 | 0.1160 | 8.7 |
| 2022-08-24T07:01:34.659Z | 357.5637813 | -3.0694156 | 0.1060 | 0.1100 | 7.3 |
| 2022-08-24T08:48:46.763Z | 357.5626067 | -3.0699759 | 0.1010 | 0.1070 | 10.1 |

## Inferred
- Orbit (barycentric osculating): a = 42.93 +/- 0.01 AU, e = 0.0167 +/- 0.0003, i = 1.822 deg; perihelion 42.2 AU, aphelion 43.7 AU, period about 281 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.018 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object. The class follows from a, e and i alone. Followed for two million years with the giant planets, neither the best orbit nor seven others within its errors lock into a resonance, and all of them stay in the belt.
- Brightness: H_V ~ 9.8 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 38-65 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on six nights and in 2020, 2021, 2022 and 2025 it stands at the place worked out without that season. In 2020, 2021 and 2022 that place was known to better than 0.9 arcsec (95%). First to find it: about 50%, a judgment. It matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported, nor are the further nights of the image test. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.9 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0023/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of all three objects night by night: Zenodo doi:10.5281/zenodo.25589826.

## Corrections
- 2026-12-24: Added: the false claims of an earlier version of the first linking program in tests with pairs of nights, and the name of the leader of program 2025B-213846.
