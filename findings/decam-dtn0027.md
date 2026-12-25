---
id: decam-dtn0027
name: DTN0027
short_description: "50-86 km cold classical Kuiper belt object candidate, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.9 AU · e = 0.053 · i = 2.2 deg · DECam 2019-2025"
claim: "Trans-Neptunian object candidate (DTN0027), by its orbit a cold classical Kuiper belt object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2019 to 2025. One orbit fits all 21 reported positions: a = 43.9 AU, e = 0.053, i = 2.2 deg (barycentric), H_V ~ 9.2 (roughly 50-86 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-24"
viewer: solar-orbit
coords:
  ra_deg: 354.0960897
  dec_deg: -4.7757300
  epoch_mjd: 58725.23725
identifiers:
  - DTN0027
  - "MPC submission 2026-12-24T11:59:36.399_0000CRpL"
  - "Zenodo doi:10.5281/zenodo.25629258"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0027/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 29 in the circle"
    - src: findings/assets/decam-dtn0027/empty_20190829_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · S/N 0.5 in the middle, the object would have about 20"
    - src: findings/assets/decam-dtn0027/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 20 in the circle"
    - src: findings/assets/decam-dtn0027/empty_20201017_20211006.webp
      label: "same place on 2021-10-06 · VR · 97 exposures, treated the same way · S/N 0.6 in the middle, the object would have about 18"
    - src: findings/assets/decam-dtn0027/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 20 in the circle"
    - src: findings/assets/decam-dtn0027/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 19 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.9 AU · e 0.053 · i 2.2 deg"
    dim: "q 41.5 AU · Q 46.2 AU · P ~ 290 yr · cold classical Kuiper belt object"
  - label: data
    value: "7 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "21 positions reported to the MPC · residuals rms 0.10\", max 0.25\""
  - label: brightness
    value: "H_V ~ 9.2"
    dim: "roughly 50-86 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24 · 34 objects of Brian Jordan's list have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-24, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-24T11:59:36.399_0000CRpL"
viewer_data:
  export_pill: "a = 43.9 AU · e = 0.053 · i = 2.2 deg · H_V ~ 9.2"
  el:
    a: 43.8720
    e: 0.05315
    i: 2.2446
    node: 54.9630
    peri: 258.7001
    M0: 34.9441
    n: 0.003394019
    epoch: 2458725.73805
  obs_jd:
    - 2458725.737253
    - 2458725.786225
    - 2458725.843197
    - 2458754.564760
    - 2458754.617028
    - 2458754.658553
    - 2459140.538288
    - 2459140.592158
    - 2459140.649419
    - 2459493.536968
    - 2459493.591977
    - 2459493.643162
    - 2459815.742856
    - 2459815.793931
    - 2459815.867648
    - 2460960.557621
    - 2460960.624559
    - 2460960.710752
    - 2460962.548813
    - 2460962.616457
    - 2460962.714580
  nights:
    - [2458725.737253, 0, W84]
    - [2458725.786225, 0, W84]
    - [2458725.843197, 0, W84]
    - [2458754.564760, 0, W84]
    - [2458754.617028, 0, W84]
    - [2458754.658553, 0, W84]
    - [2459140.538288, 0, W84]
    - [2459140.592158, 0, W84]
    - [2459140.649419, 0, W84]
    - [2459493.536968, 0, W84]
    - [2459493.591977, 0, W84]
    - [2459493.643162, 0, W84]
    - [2459815.742856, 0, W84]
    - [2459815.793931, 0, W84]
    - [2459815.867648, 0, W84]
    - [2460960.557621, 0, W84]
    - [2460960.624559, 0, W84]
    - [2460960.710752, 0, W84]
    - [2460962.548813, 0, W84]
    - [2460962.616457, 0, W84]
    - [2460962.714580, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0027/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (21 DECam positions)"
    - path: findings/code/decam-dtn0027/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25629258"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2022) and 2025B-213846 (PI Pandey; 2025)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-24"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 24 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every reported night with the pull of the planets"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 24 Dec 2026, along the orbit within half a day of every reported night"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 25 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any night on which it was seen is 2021 RM237, another object, 249 arcsec away (2019-09-27); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Most of the reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 11 and 13 October 2025, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them. That page appeared at 05:36 UTC on that day, about six hours before our report reached the MPC."
reported_to: "IAU Minor Planet Center, 2026-12-24, submission 2026-12-24T11:59:36.399_0000CRpL, held until the MPC verifies the submitter of archival data"
---

![Poster of the distant object DTN0027. Its orbit is drawn to scale from above with the orbits of Jupiter, Saturn, Uranus and Neptune: about 43.9 times the distance between Earth and Sun, period about 290 years. A bar chart gives its signal on 7 nights, between 14.7 and 29.1 times the noise. Pictures below show the object as a dot in the middle.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/decam-dtn0027/poster.webp)

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on 7 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). The link between the years began with two nights in 2025. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2019, 2020, 2021 and 2022 as well: score 39.1 (in the program's own model the natural logarithm of the odds against a chance link; limit 5). A second program, written separately, found the same link (score 15.9, limit 4.5). As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights, as here. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 21 reported positions: chi2 20.8 for 36 degrees of freedom with the errors in the table, rms 0.10", largest residual 0.25".
- Image test: the sightings were looked at again in the images. All exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all seven nights tested: S/N 29 (2019-08-29), 16 (2019-09-27), 20 (2020-10-17), 20 (2021-10-05), 24 (2022-08-23), 15 (2025-10-11), 19 (2025-10-13). On all of these nights the place was worked out without any sighting of that season, to 3 arcsec or better, and the object stands there.
- It moves at 2.5-3.0"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2019-08-29, 2020-10-17, 2021-10-05 and 2025-10-13: all usable exposures of a night, added along the motion of the object, which sits in the red circle. For comparison two pictures show the same place on the sky on another night (2020-10-17 and 2021-10-06), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit. chi2 adds up the squares of the differences in RA and in Dec, each divided by its error: 42 numbers, minus the 6 of the orbit, leave 36 degrees of freedom. For a good fit chi2 is about as large as the degrees of freedom, or well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. H_V is the brightness the object would have at 1 AU from both the Sun and the Earth; a larger number means a fainter body. Albedo is the share of light that the surface reflects.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-29 | +/-0.19" | 0.36" | 11.8 for 12 numbers |
| 2019 | 2019-09-27 | +/-0.15" | 0.31" | 11.8 for 12 numbers |
| 2020 | 2020-10-17 | +/-0.05" | 0.12" | 5.0 for 6 numbers |
| 2021 | 2021-10-05 | +/-0.04" | 0.12" | 7.0 for 6 numbers |
| 2022 | 2022-08-23 | +/-0.10" | 0.18" | 5.3 for 6 numbers |
| 2025 | 2025-10-11 | +/-0.82" | 0.97" | 3.9 for 12 numbers |
| 2025 | 2025-10-13 | +/-0.82" | 0.95" | 3.9 for 12 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its half-length (1 sigma); across the path it measures at most 0.1 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0027/astrometry.psv`). Three positions on each of 2019-08-29, 2019-09-27, 2020-10-17, 2021-10-05, 2022-08-23, 2025-10-11 and 2025-10-13. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2019-08-30T05:41:38.654Z | 354.0960897 | -4.7757300 | 0.0480 | 0.0490 | 22.3 |
| 2019-08-30T06:52:09.869Z | 354.0952262 | -4.7761226 | 0.0530 | 0.0530 | 20.2 |
| 2019-08-30T08:14:12.245Z | 354.0942392 | -4.7765552 | 0.0450 | 0.0510 | 19.0 |
| 2019-09-28T01:33:15.221Z | 353.5683828 | -5.0007344 | 0.1600 | 0.1790 | 10.5 |
| 2019-09-28T02:48:31.240Z | 353.5674493 | -5.0010696 | 0.1700 | 0.1850 | 10.8 |
| 2019-09-28T03:48:18.986Z | 353.5666728 | -5.0013711 | 0.1960 | 0.1680 | 11.6 |
| 2020-10-18T00:55:08.071Z | 354.4805239 | -4.5725401 | 0.0600 | 0.0650 | 15.0 |
| 2020-10-18T02:12:42.441Z | 354.4796894 | -4.5728500 | 0.0620 | 0.0660 | 13.5 |
| 2020-10-18T03:35:09.771Z | 354.4787831 | -4.5731890 | 0.0650 | 0.0620 | 14.8 |
| 2021-10-06T00:53:13.995Z | 355.9434092 | -3.9195507 | 0.0700 | 0.0740 | 12.9 |
| 2021-10-06T02:12:26.854Z | 355.9424120 | -3.9199729 | 0.0650 | 0.0690 | 14.7 |
| 2021-10-06T03:26:09.226Z | 355.9415150 | -3.9203309 | 0.0660 | 0.0660 | 15.3 |
| 2022-08-24T05:49:42.738Z | 357.9712225 | -3.0142601 | 0.0760 | 0.0780 | 17.2 |
| 2022-08-24T07:03:15.665Z | 357.9703800 | -3.0146366 | 0.0750 | 0.0820 | 17.1 |
| 2022-08-24T08:49:24.801Z | 357.9691793 | -3.0152034 | 0.0720 | 0.0780 | 14.8 |
| 2025-10-12T01:22:58.446Z | 0.8478436 | -1.6683607 | 0.2420 | 0.2500 | 10.5 |
| 2025-10-12T02:59:21.866Z | 0.8467314 | -1.6688618 | 0.2370 | 0.2240 | 5.9 |
| 2025-10-12T05:03:29.015Z | 0.8451032 | -1.6694393 | 0.1970 | 0.2370 | 5.9 |
| 2025-10-14T01:10:17.453Z | 0.8134338 | -1.6824881 | 0.1450 | 0.1990 | 6.8 |
| 2025-10-14T02:47:41.870Z | 0.8122717 | -1.6829925 | 0.1390 | 0.1500 | 8.9 |
| 2025-10-14T05:08:59.671Z | 0.8105505 | -1.6836328 | 0.1470 | 0.1690 | 9.2 |

## Inferred
- Orbit (barycentric osculating): a = 43.872 +/- 0.002 AU, e = 0.0532 +/- 0.0001, i = 2.245 deg; perihelion 41.5 AU, aphelion 46.2 AU, period about 290 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.005 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object. The class follows from a, e and i alone. Followed for two million years with the giant planets, neither the best orbit nor seven others within its errors lock into a resonance, and all of them stay in the belt.
- Brightness: H_V ~ 9.2 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 50-86 km for albedo 0.15 to 0.05, or 43-99 km if the error of H_V is added.

## Confidence
Real: over 99%, a judgment: five seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on seven nights and in 2019, 2020, 2021, 2022 and 2025 it stands at the place worked out without that season. In the years added by the link (2019, 2020, 2021 and 2022) that place was known to better than 0.5 arcsec (95%). First to find it: at most about 50%, a judgment. It matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope: the object is at about magnitude 25.4 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0027/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of both objects night by night: Zenodo doi:10.5281/zenodo.25629258.
