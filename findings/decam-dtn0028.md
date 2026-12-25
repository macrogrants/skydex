---
id: decam-dtn0028
name: DTN0028
short_description: "41-71 km cold classical Kuiper belt object candidate, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.3 AU · e = 0.082 · i = 3.1 deg · DECam 2019-2025"
claim: "Trans-Neptunian object candidate (DTN0028), by its orbit a cold classical Kuiper belt object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2019 to 2025. One orbit fits all 15 reported positions: a = 44.3 AU, e = 0.082, i = 3.1 deg (barycentric), H_V ~ 9.6 (roughly 41-71 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-24"
viewer: solar-orbit
coords:
  ra_deg: 353.4860649
  dec_deg: -3.7681526
  epoch_mjd: 58755.05948
identifiers:
  - DTN0028
  - "MPC submission 2026-12-24T11:59:36.399_0000CRpL"
  - "Zenodo doi:10.5281/zenodo.25629258"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0028/stack_20190928.webp
      label: "night of 2019-09-28 · VR · 96 exposures added along the motion · S/N 10 in the circle"
    - src: findings/assets/decam-dtn0028/empty_20190928_20201017.webp
      label: "same place on 2020-10-17 · VR · 96 exposures, treated the same way · S/N -2.2 in the middle, the object would have about 9"
    - src: findings/assets/decam-dtn0028/stack_20211003.webp
      label: "night of 2021-10-03 · VR · 100 exposures added along the motion · S/N 12 in the circle"
    - src: findings/assets/decam-dtn0028/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 13 in the circle"
    - src: findings/assets/decam-dtn0028/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 159 exposures added along the motion · S/N 9 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.3 AU · e 0.082 · i 3.1 deg"
    dim: "q 40.6 AU · Q 47.9 AU · P ~ 294 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.14\", max 0.25\""
  - label: brightness
    value: "H_V ~ 9.6"
    dim: "roughly 41-71 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24 · 34 objects of Brian Jordan's list have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-24, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-24T11:59:36.399_0000CRpL"
viewer_data:
  export_pill: "a = 44.3 AU · e = 0.082 · i = 3.1 deg · H_V ~ 9.6"
  el:
    a: 44.2684
    e: 0.08184
    i: 3.1407
    node: 157.0097
    peri: 315.6504
    M0: 248.5646
    n: 0.003348535
    epoch: 2458755.56028
  obs_jd:
    - 2458755.559481
    - 2458755.612017
    - 2458755.657028
    - 2459140.540214
    - 2459140.650622
    - 2459491.538297
    - 2459491.598054
    - 2459491.650670
    - 2459815.744656
    - 2459815.801125
    - 2459815.870427
    - 2460960.557447
    - 2460960.711094
    - 2460962.620518
    - 2460962.716244
  nights:
    - [2458755.559481, 0, W84]
    - [2458755.612017, 0, W84]
    - [2458755.657028, 0, W84]
    - [2459140.540214, 0, W84]
    - [2459140.650622, 0, W84]
    - [2459491.538297, 0, W84]
    - [2459491.598054, 0, W84]
    - [2459491.650670, 0, W84]
    - [2459815.744656, 0, W84]
    - [2459815.801125, 0, W84]
    - [2459815.870427, 0, W84]
    - [2460960.557447, 0, W84]
    - [2460960.711094, 0, W84]
    - [2460962.620518, 0, W84]
    - [2460962.716244, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0028/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0028/orbit.json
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any night on which it was seen is 2019 QT110, another object, 210 arcsec away (2022-08-23); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Most of the reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 11 and 13 October 2025, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them. That page appeared at 05:36 UTC on that day, about six hours before our report reached the MPC."
reported_to: "IAU Minor Planet Center, 2026-12-24, submission 2026-12-24T11:59:36.399_0000CRpL, held until the MPC verifies the submitter of archival data"
---

![Poster of the distant object DTN0028. Its orbit is drawn to scale from above with the orbits of Jupiter, Saturn, Uranus and Neptune: about 44.3 times the distance between Earth and Sun, period about 294 years. A bar chart gives its signal on 6 nights, between 8.3 and 12.8 times the noise. Pictures below show the object as a dot in the middle.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/decam-dtn0028/poster.webp)

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on 6 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). The link between the years began with two nights in 2025. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2019, 2020, 2021 and 2022 as well: score 21.9 (in the program's own model the natural logarithm of the odds against a chance link; limit 5). A second program, written separately, found the same link (score 10.2, limit 4.5). As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights, as here. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 15 reported positions: chi2 6.7 for 24 degrees of freedom with the errors in the table, rms 0.14", largest residual 0.25".
- Image test: the sightings were looked at again in the images. All exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six usable nights: S/N 9.6 (2019-09-28), 8.9 (2020-10-17), 12 (2021-10-03), 13 (2022-08-23), 8.3 (2025-10-11), 8.7 (2025-10-13). On 2019-09-28, 2020-10-17, 2021-10-03 and 2022-08-23 the place was worked out without any sighting of that season, to 3 arcsec or better, and the object stands there. On 2025-10-11 and 2025-10-13 the place was not worked out independently of that season, so a pass there shows only that a source is there, not that it is the same object. The test says nothing on 2021-09-05 (S/N 3.1 from 51 exposures, a night too short for an object this faint) and 2025-10-25 (S/N 4.0, but 3 of the 200 empty places are as bright). No position is reported for 2021-09-05 and 2025-10-25.
- It moves at 2.3-2.8"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2019-09-28, 2021-10-03, 2022-08-23 and 2025-10-13: all usable exposures of a night, added along the motion of the object, which sits in the red circle. For comparison one picture shows the same place on the sky on another night (2020-10-17), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit. chi2 adds up the squares of the differences in RA and in Dec, each divided by its error: 30 numbers, minus the 6 of the orbit, leave 24 degrees of freedom. For a good fit chi2 is about as large as the degrees of freedom, or well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. H_V is the brightness the object would have at 1 AU from both the Sun and the Earth; a larger number means a fainter body. Albedo is the share of light that the surface reflects.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-09-28 | +/-0.35" | 0.15" | 1.9 for 6 numbers |
| 2020 | 2020-10-17 | +/-0.08" | 0.07" | 0.5 for 4 numbers |
| 2021 | 2021-10-03 | +/-0.11" | 0.01" | 0.6 for 6 numbers |
| 2022 | 2022-08-23 | +/-0.35" | 0.04" | 1.7 for 6 numbers |
| 2025 | 2025-10-11 | +/-6.2" | 1.3" | 2.9 for 8 numbers |
| 2025 | 2025-10-13 | +/-6.2" | 1.1" | 2.9 for 8 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its half-length (1 sigma); across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0028/astrometry.psv`). Three positions on each of 2019-09-28, 2021-10-03 and 2022-08-23; two on each of 2020-10-17, 2025-10-11 and 2025-10-13. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2019-09-29T01:25:39.189Z | 353.4860649 | -3.7681526 | 0.1870 | 0.2030 | 6.7 |
| 2019-09-29T02:41:18.300Z | 353.4851647 | -3.7685501 | 0.1940 | 0.1870 | 6.3 |
| 2019-09-29T03:46:07.227Z | 353.4843781 | -3.7689212 | 0.1850 | 0.1750 | 5.7 |
| 2020-10-18T00:57:54.519Z | 354.2718015 | -3.4978844 | 0.1610 | 0.1450 | 7.2 |
| 2020-10-18T03:36:53.723Z | 354.2701853 | -3.4985755 | 0.1360 | 0.1440 | 8.2 |
| 2021-10-04T00:55:08.844Z | 355.5881871 | -2.9970079 | 0.1190 | 0.1200 | 7.8 |
| 2021-10-04T02:21:11.876Z | 355.5871733 | -2.9974641 | 0.1060 | 0.1210 | 6.4 |
| 2021-10-04T03:36:57.903Z | 355.5863028 | -2.9978240 | 0.1120 | 0.1170 | 9.9 |
| 2022-08-24T05:52:18.303Z | 357.3716844 | -2.2837425 | 0.1200 | 0.1290 | 8.7 |
| 2022-08-24T07:13:37.237Z | 357.3708152 | -2.2841661 | 0.1110 | 0.1110 | 8.8 |
| 2022-08-24T08:53:24.908Z | 357.3697893 | -2.2846445 | 0.1080 | 0.1110 | 9.5 |
| 2025-10-12T01:22:43.440Z | 359.8744611 | -1.4060237 | 0.3430 | 0.2940 | 6.2 |
| 2025-10-12T05:03:58.524Z | 359.8719558 | -1.4071212 | 0.3080 | 0.3520 | 5.2 |
| 2025-10-14T02:53:32.737Z | 359.8413567 | -1.4203403 | 0.2780 | 0.3080 | 5.7 |
| 2025-10-14T05:11:23.464Z | 359.8398328 | -1.4211270 | 0.2750 | 0.2550 | 5.0 |

## Inferred
- Orbit (barycentric osculating): a = 44.268 +/- 0.004 AU, e = 0.0818 +/- 0.0002, i = 3.141 deg; perihelion 40.6 AU, aphelion 47.9 AU, period about 294 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.007 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object. The class follows from a, e and i alone. Followed for two million years with the giant planets, neither the best orbit nor seven others within its errors lock into a resonance, and all of them stay in the belt.
- Brightness: H_V ~ 9.6 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 41-71 km for albedo 0.15 to 0.05, or 36-82 km if the error of H_V is added.

## Confidence
Real: over 99%, a judgment: five seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on six nights and in 2019, 2020, 2021 and 2022 it stands at the place worked out without that season. In the years added by the link (2019, 2020, 2021 and 2022) that place was known to better than 0.9 arcsec (95%). First to find it: at most about 50%, a judgment. It matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported, nor are the further nights of the image test. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope: the object is at about magnitude 26.2 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0028/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of both objects night by night: Zenodo doi:10.5281/zenodo.25629258.
