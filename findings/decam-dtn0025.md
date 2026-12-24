---
id: decam-dtn0025
name: DTN0025
short_description: "36-62 km cold classical Kuiper belt object candidate, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 42.8 AU · e = 0.043 · i = 1.7 deg · DECam 2019-2023"
claim: "Trans-Neptunian object candidate (DTN0025), by its orbit a cold classical Kuiper belt object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2019 to 2023. One orbit fits all 10 positions reported so far, from 4 nights in 2019 to 2021: a = 42.8 AU, e = 0.043, i = 1.7 deg (barycentric), H_V ~ 9.9 (roughly 36-62 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-24"
viewer: solar-orbit
coords:
  ra_deg: 352.8859924
  dec_deg: -4.7191328
  epoch_mjd: 58725.23941
identifiers:
  - DTN0025
  - "MPC submission 2026-12-24T05:16:46.629_0000CRmB"
  - "Zenodo doi:10.5281/zenodo.25589826"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0025/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 98 exposures added along the motion · S/N 13 in the circle"
    - src: findings/assets/decam-dtn0025/stack_20190927.webp
      label: "night of 2019-09-27 · VR · 97 exposures added along the motion · S/N 7 in the circle"
    - src: findings/assets/decam-dtn0025/empty_20190927_20220821.webp
      label: "same place on 2022-08-21 · VR · 65 exposures, treated the same way · S/N -0.7 in the middle, the object would have 7"
    - src: findings/assets/decam-dtn0025/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 8 in the circle"
    - src: findings/assets/decam-dtn0025/empty_20201017_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · S/N 0.2 in the middle, the object would have 9"
    - src: findings/assets/decam-dtn0025/stack_20211006.webp
      label: "night of 2021-10-06 · VR · 97 exposures added along the motion · S/N 8 in the circle"
    - src: findings/assets/decam-dtn0025/empty_20211006_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · S/N -0.5 in the middle, the object would have 10"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 42.8 AU · e 0.043 · i 1.7 deg"
    dim: "q 41.0 AU · Q 44.6 AU · P ~ 280 yr · cold classical Kuiper belt object"
  - label: data
    value: "7 nights, 2019, 2020, 2021, 2023"
    dim: "10 positions on 4 nights reported to the MPC · residuals rms 0.15\", max 0.23\""
  - label: brightness
    value: "H_V ~ 9.9"
    dim: "roughly 36-62 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24 · 34 objects of a list published that day have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-24, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-24T05:16:46.629_0000CRmB"
viewer_data:
  export_pill: "a = 42.8 AU · e = 0.043 · i = 1.7 deg · H_V ~ 9.9"
  el:
    a: 42.8122
    e: 0.04272
    i: 1.7359
    node: 112.8454
    peri: 41.1672
    M0: 198.7696
    n: 0.003520820
    epoch: 2458725.74021
  obs_jd:
    - 2458725.739410
    - 2458725.787370
    - 2458725.844119
    - 2458754.565802
    - 2459140.538902
    - 2459140.592439
    - 2459140.649384
    - 2459494.541910
    - 2459494.592440
    - 2459494.642281
  nights:
    - [2458725.739410, 0, W84]
    - [2458725.787370, 0, W84]
    - [2458725.844119, 0, W84]
    - [2458754.565802, 0, W84]
    - [2459140.538902, 0, W84]
    - [2459140.592439, 0, W84]
    - [2459140.649384, 0, W84]
    - [2459494.541910, 0, W84]
    - [2459494.592440, 0, W84]
    - [2459494.642281, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0025/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (10 DECam positions)"
    - path: findings/code/decam-dtn0025/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25589826"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2021) and 2022B-563562 (2023)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2021) and 2022B-563562 (PI Pena; 2023)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-24"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every night on which it was seen, with the pull of the planets (2021-09-04 was not checked)"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 23 Dec 2026, along the orbit within half a day of every night on which it was seen (2021-09-04 was not checked)"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex and every position in the files of its pages about moving objects, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 24 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any night on which it was seen is 2019 QR110, another object, 131 arcsec away (2019-09-27); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. All reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 15 and 16 September 2023, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them. Our report reached the MPC at 05:16 UTC on that day, about twenty minutes before that page appeared."
reported_to: "IAU Minor Planet Center, 2026-12-24, submission 2026-12-24T05:16:46.629_0000CRmB, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2019-2021) and 2022B-563562 (2023). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on seven nights in four seasons (2019, 2020, 2021, 2023). The positions of the two nights of September 2023 and of 2021-09-04 are not in the report to the MPC yet. The link between the years began with two nights in 2023. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2019, 2020 and 2021 as well: score 21.8 (natural logarithm of the odds against a chance link, limit 5). A second program, written separately, found the same link (score 12.4, limit 4.5). As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights, as here. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 10 reported positions: chi2 8.3 for 14 degrees of freedom with the errors in the table, rms 0.15", largest residual 0.23". With the two positions of 2023, which are not reported yet, one orbit fits all 12: chi2 10.0 for 18 degrees of freedom, rms 0.17", largest residual 0.24".
- Image test: the sightings were looked at again in the images. All exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all seven usable nights: S/N 13 (2019-08-29), 7.1 (2019-09-27), 7.5 (2020-10-17), 5.4 (2021-09-04), 8.4 (2021-10-06), 3.9 (2023-09-15), 6.6 (2023-09-16). One more night, 2020-10-15, gave no answer (S/N 2.3, with too little depth or a brighter spot beside the place). On 2020-10-17 and 2021-10-06 the place was worked out without any sighting of that season, to 3 arcsec or better, and the object stands there. These predictions use the sightings of 2023 as well, whose positions are not in the report; from the reported positions alone the places are much less certain (see the table below). On 2019-08-29, 2019-09-27, 2021-09-04, 2023-09-15 and 2023-09-16 the place was not worked out independently of that season, so a pass there shows only that a source is there, not that it is the same object.
- Second test for 2019: without its two nights, the other years (with 2023) leave on each of them only a strip several arcminutes long and about one arcsecond wide. Among all listed sightings of the night exactly one lies in the strip with the right speed and brightness, on both nights ours; 0.0014 and 0.0008 unrelated ones were to be expected. In 200 tries with the lists of 2019 shifted no pair of sightings fitted the orbit.
- It moves at 2.4-2.8"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2019-08-29, 2019-09-27, 2020-10-17 and 2021-10-06: all usable exposures of a night, added along the motion of the object, which sits in the red circle. For comparison three pictures show the same place on the sky on another night (2019-08-29, 2020-10-17 and 2022-08-21), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-29 | about +/-400" | 175" | 3.6 for 8 numbers |
| 2019 | 2019-09-27 | about +/-600" | 166" | 3.6 for 8 numbers |
| 2020 | 2020-10-17 | +/-90" | 67" | 3.9 for 6 numbers |
| 2021 | 2021-10-06 | about +/-350" | 78" | 3.3 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.3 arcsec, but 2.4 arcsec without 2019 (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. But every one of these strips is more than a hundred arcseconds long, so an unrelated detection could also fit by chance: none of these tests proves much by itself. The table uses only the reported positions. With the sightings of 2023 in the fit, the places in 2020 and 2021 are known to better than 1.0 arcsec (95%); that is what the image test above uses, and what ties the years together.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0025/astrometry.psv`). Three positions on each of 2019-08-29, 2020-10-17 and 2021-10-06; one on 2019-09-27. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2019-08-30T05:44:45.062Z | 352.8859924 | -4.7191328 | 0.1180 | 0.1140 | 7.8 |
| 2019-08-30T06:53:48.757Z | 352.8851601 | -4.7194196 | 0.1230 | 0.1330 | 10.0 |
| 2019-08-30T08:15:31.867Z | 352.8841966 | -4.7198684 | 0.1170 | 0.1240 | 7.6 |
| 2019-09-28T01:34:45.331Z | 352.3835054 | -4.9358135 | 0.3660 | 0.3230 | 6.4 |
| 2020-10-18T00:56:01.124Z | 353.1791603 | -4.6116675 | 0.1780 | 0.1710 | 6.0 |
| 2020-10-18T02:13:06.748Z | 353.1784410 | -4.6119685 | 0.1750 | 0.1890 | 6.1 |
| 2020-10-18T03:35:06.760Z | 353.1775350 | -4.6122313 | 0.1760 | 0.1830 | 4.9 |
| 2021-10-07T01:00:21.017Z | 354.4794203 | -4.0762004 | 0.1850 | 0.1780 | 5.5 |
| 2021-10-07T02:13:06.853Z | 354.4786285 | -4.0764583 | 0.1820 | 0.1950 | 7.3 |
| 2021-10-07T03:24:53.043Z | 354.4777822 | -4.0767954 | 0.1620 | 0.1700 | 5.7 |

## Inferred
- Orbit (barycentric osculating): a = 42.81 +/- 0.02 AU, e = 0.0427 +/- 0.0009, i = 1.736 deg; perihelion 41.0 AU, aphelion 44.6 AU, period about 280 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.021 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object. The class follows from a, e and i alone. Followed for two million years with the giant planets, neither the best orbit nor seven others within its errors lock into a resonance, and all of them stay in the belt.
- Brightness: H_V ~ 9.9 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 36-62 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: four seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on seven nights and in 2020 and 2021 it stands at the place worked out without that season. In 2020 and 2021 that place was known to better than 1.0 arcsec (95%). First to find it: about 50%, a judgment. It matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported, nor are the further nights of the image test. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 26.1 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0025/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of all three objects night by night: Zenodo doi:10.5281/zenodo.25589826.

## Corrections
- 2026-12-24: Added: the false claims of an earlier version of the first linking program in tests with pairs of nights.
