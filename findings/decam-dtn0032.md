---
id: decam-dtn0032
name: DTN0032
short_description: "54-94 km cold classical Kuiper belt object candidate, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.4 AU · e = 0.065 · i = 2.3 deg · DECam 2019-2023"
claim: "Trans-Neptunian object candidate (DTN0032), by its orbit a cold classical Kuiper belt object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 5 nights from 2019 to 2023. One orbit fits all 15 reported positions: a = 45.4 AU, e = 0.065, i = 2.3 deg (barycentric), H_V ~ 9.0 (roughly 54-94 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-25"
viewer: solar-orbit
coords:
  ra_deg: 352.2209612
  dec_deg: -4.8515670
  epoch_mjd: 58724.22525
identifiers:
  - DTN0032
  - "MPC submission 2026-12-26T10:48:30.753_0000CSDZ"
  - "Zenodo doi:10.5281/zenodo.25654487"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0032/stack_20201016.webp
      label: "night of 2020-10-16 · VR · 96 exposures added along the motion · S/N 19 in the circle"
    - src: findings/assets/decam-dtn0032/empty_20201016_20190828.webp
      label: "same place on 2019-08-28 · VR · 101 exposures, treated the same way · S/N 2.4 in the middle, the object would have about 17"
    - src: findings/assets/decam-dtn0032/stack_20211006.webp
      label: "night of 2021-10-06 · VR · 97 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0032/empty_20211006_20201017.webp
      label: "same place on 2020-10-17 · VR · 95 exposures, treated the same way · S/N -0.4 in the middle, the object would have about 20"
    - src: findings/assets/decam-dtn0032/stack_20230916.webp
      label: "night of 2023-09-16 · g+i+r · 176 exposures added along the motion · S/N 17 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.4 AU · e 0.065 · i 2.3 deg"
    dim: "q 42.5 AU · Q 48.3 AU · P ~ 306 yr · cold classical Kuiper belt object"
  - label: data
    value: "5 nights, 2019, 2020, 2021, 2023"
    dim: "15 positions reported to the MPC · residuals rms 0.11\", max 0.33\""
  - label: brightness
    value: "H_V ~ 9.0"
    dim: "roughly 54-94 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-26 · 34 objects of Brian Jordan's list have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-26, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-26T10:48:30.753_0000CSDZ"
viewer_data:
  export_pill: "a = 45.4 AU · e = 0.065 · i = 2.3 deg · H_V ~ 9.0"
  el:
    a: 45.4047
    e: 0.06478
    i: 2.2949
    node: 134.8185
    peri: 291.5909
    M0: 291.3217
    n: 0.003223619
    epoch: 2458724.72605
  obs_jd:
    - 2458724.725254
    - 2458724.778743
    - 2458724.855689
    - 2459139.537769
    - 2459139.593108
    - 2459139.650058
    - 2459494.542237
    - 2459494.592022
    - 2459494.641898
    - 2460203.603475
    - 2460203.664180
    - 2460203.711552
    - 2460204.605146
    - 2460204.697110
    - 2460204.788873
  nights:
    - [2458724.725254, 0, W84]
    - [2458724.778743, 0, W84]
    - [2458724.855689, 0, W84]
    - [2459139.537769, 0, W84]
    - [2459139.593108, 0, W84]
    - [2459139.650058, 0, W84]
    - [2459494.542237, 0, W84]
    - [2459494.592022, 0, W84]
    - [2459494.641898, 0, W84]
    - [2460203.603475, 0, W84]
    - [2460203.664180, 0, W84]
    - [2460203.711552, 0, W84]
    - [2460204.605146, 0, W84]
    - [2460204.697110, 0, W84]
    - [2460204.788873, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0032/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0032/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25654487"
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
  date: "2026-12-26"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 25 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every reported night with the pull of the planets"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 25 Dec 2026, along the orbit within half a day of every reported night"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, the 509 orbits of the catalogue on the author's web page, 23 Dec 2026, and all 11,018 positions published with version 6 of 22 Dec 2026; the positions of 110 of its 557 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "Every text file of 38 public GitHub projects that look for moving objects and of Skydex, and the lists named above, read by program on 25 Dec 2026 (394,460 dated positions): no position of another observer within 60 arcsec of this object at the same time"
    - "Zenodo, 25 Dec 2026: the titles of all 217 works since 1 September 2026 on trans-Neptunian objects, the Kuiper belt and other bodies of the distant solar system, and the data files of 90 of them (4.4 million dated positions): nothing within 400 arcsec of this object at the same time"
    - "Zesen Huang and the OpenRSI Astronomy team, DECam distant-body candidates (Hugging Face, huangzs/decam-tno-candidates, release of 3 Dec 2026: 510 candidates and 346 bodies from Rubin Data Preview 2), 25 Dec 2026, by place: none of them is this object"
    - "Last look on 26 Dec 2026: every page changed on Skydex since the comparison above, all Zenodo works of 25 and 26 Dec 2026 on moving bodies, the GitHub projects that had changed, and the newest circulars of the Minor Planet Center: none of them shows this object"
    - "X search for prior claims (Grok), 26 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any night on which it was seen is 2021 RC237, another object, 95 arcsec away (2019-08-28); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Most of the reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 15 and 16 September 2023, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them. That page appeared at 05:36 UTC on that day, before our report reached the MPC."
reported_to: "IAU Minor Planet Center, 2026-12-26, submission 2026-12-26T10:48:30.753_0000CSDZ, held until the MPC verifies the submitter of archival data"
---

![Poster of the distant object DTN0032. Its orbit is drawn to scale from above with the orbits of Jupiter, Saturn, Uranus and Neptune: about 45.4 times the distance between Earth and Sun, period about 306 years. A bar chart gives its signal on 6 nights, between 10.4 and 18.5 times the noise. Pictures below show the object as a dot in the middle.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/decam-dtn0032/poster.webp)

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2019-2021) and 2022B-563562 (2023). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on 5 nights in 4 seasons (2019, 2020, 2021, 2023) that are in the report, and on one more night that is not (2021-09-04). The link between the years began with two nights in 2023. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2019, 2020 and 2021 as well: score 30.9 (in the program's own model the natural logarithm of the odds against a chance link; limit 5). A second program, written separately, found the same link (score 14.4, limit 4.5). As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights, as here. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 15 reported positions: chi2 16.8 for 24 degrees of freedom with the errors in the table, rms 0.11", largest residual 0.33".
- Image test: the sightings were looked at again in the images. All exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 4.7 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all six usable nights: S/N 16 (2019-08-28), 18 (2020-10-16), 12 (2021-09-04), 17 (2021-10-06), 10 (2023-09-15), 18 (2023-09-16). On 2020-10-16 one of the 200 places lies on a catalogued object that is brighter; it is not counted. On 2020-10-16, 2021-09-04 and 2021-10-06 the place was worked out without any sighting of that season, to 3.4 arcsec or better (95%), and the object stands there. On 2019-08-28, 2023-09-15 and 2023-09-16 the place was not worked out independently of that season, so a pass there shows only that a source is there, not that it is the same object. The test says nothing on 2022-08-21 (S/N 7.0, where 6.3 was expected, but 4 of the 200 empty places are as bright). No position is reported for 2021-09-04 and 2022-08-21.
- Blind review: separate AI sessions of ours (Claude, Anthropic) judged this object among other claims, with programs of their own, without being told whose claims these were or that false ones could be among them. The first called all eight of its claims real, this one with 97% (its own estimate), and also measured it on five nights that the claim did not list: S/N 13.9 in all at the places given by the orbit, where 14.3 was expected. Another had ten claims before it, five of them false for certain (real orbits moved to places where nothing is known, with positions taken from the noise there). It called this object real (99%) and all five false ones false. It also measured this object on five nights that the claim did not list (S/N 2.1 to 7.3 each, 10.0 in all) and found no light at the false places (26 nights, none above S/N 2.8). That test was not a hard one: the positions of the false claims fit an orbit about ten times worse than those of a real object.
- Test on exposures this search had never used: six nights, opened only after the rule for them had been written down. By that rule it gives no verdict, neither for nor against, because short sets of exposures and light left over from stars disturbed it. The values: added up at the predicted places S/N 7.4, where 8.2 was expected; none of 200 empty places treated in the same way is as bright (the brightest: 6.3); but on two nights the brightest spot lay farther from the predicted place than the rule allows, on both of them the picture of the fixed sky had to be made from the same few exposures, which takes away most of the light of a slow object.
- It moves at 2.4-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2020-10-16, 2021-10-06 and 2023-09-16: all usable exposures of a night, added along the motion of the object, which sits in the red circle. For comparison two pictures show the same place on the sky on another night (2019-08-28 and 2020-10-17), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit. chi2 adds up the squares of the differences in RA and in Dec, each divided by its error: 30 numbers, minus the 6 of the orbit, leave 24 degrees of freedom. For a good fit chi2 is about as large as the degrees of freedom, or well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. H_V is the brightness the object would have at 1 AU from both the Sun and the Earth; a larger number means a fainter body. Albedo is the share of light that the surface reflects.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-28 | +/-5.8" | 2.3" | 3.4 for 6 numbers |
| 2020 | 2020-10-16 | +/-1.4" | 1.0" | 7.7 for 6 numbers |
| 2021 | 2021-10-06 | +/-1.2" | 0.75" | 1.7 for 6 numbers |
| 2023 | 2023-09-15 | +/-11" | 3.8" | 5.8 for 12 numbers |
| 2023 | 2023-09-16 | +/-11" | 3.8" | 5.8 for 12 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its half-length (1 sigma); across the path it measures at most 0.1 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0032/astrometry.psv`). Three positions on each of 2019-08-28, 2020-10-16, 2021-10-06, 2023-09-15 and 2023-09-16. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier. The time of a position is the middle (UTC) of one exposure of its group.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2019-08-29T05:24:21.912Z | 352.2209612 | -4.8515670 | 0.0670 | 0.0850 | 12.8 |
| 2019-08-29T06:41:23.433Z | 352.2200169 | -4.8519448 | 0.0610 | 0.0690 | 11.4 |
| 2019-08-29T08:32:11.521Z | 352.2187025 | -4.8525252 | 0.0690 | 0.0670 | 10.9 |
| 2020-10-17T00:54:23.220Z | 352.5614088 | -4.7512220 | 0.0670 | 0.0680 | 14.9 |
| 2020-10-17T02:14:04.488Z | 352.5605713 | -4.7515284 | 0.0610 | 0.0680 | 12.2 |
| 2020-10-17T03:36:05.017Z | 352.5597747 | -4.7518330 | 0.0640 | 0.0660 | 12.6 |
| 2021-10-07T01:00:49.265Z | 353.8914406 | -4.2262145 | 0.0780 | 0.0820 | 11.0 |
| 2021-10-07T02:12:30.731Z | 353.8906242 | -4.2265608 | 0.0810 | 0.0890 | 12.0 |
| 2021-10-07T03:24:20.023Z | 353.8897678 | -4.2269095 | 0.0740 | 0.0840 | 14.3 |
| 2023-09-16T02:29:00.265Z | 356.6170394 | -3.1365214 | 0.1610 | 0.1680 | 7.3 |
| 2023-09-16T03:56:25.163Z | 356.6160338 | -3.1369082 | 0.1870 | 0.1860 | 6.4 |
| 2023-09-16T05:04:38.088Z | 356.6150967 | -3.1373599 | 0.1810 | 0.1980 | 8.9 |
| 2023-09-17T02:31:24.634Z | 356.5994341 | -3.1442171 | 0.0840 | 0.0870 | 12.4 |
| 2023-09-17T04:43:50.292Z | 356.5977854 | -3.1449469 | 0.0770 | 0.0790 | 10.4 |
| 2023-09-17T06:55:58.656Z | 356.5961497 | -3.1456763 | 0.0740 | 0.0790 | 10.9 |

## Inferred
- Orbit (barycentric osculating): a = 45.405 +/- 0.006 AU, e = 0.0648 +/- 0.0003, i = 2.295 deg; perihelion 42.5 AU, aphelion 48.3 AU, period about 306 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.015 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object. The class follows from a, e and i. Followed for ten million years with the giant planets, the best orbit, the two at the ends of the error in a (3 sigma) and seven others within the errors do not lock into a resonance with Neptune (tested up to the tenth order); one of the seven touches the weak 13:7 resonance for about a tenth of the time. All of them stay in the belt.
- Brightness: H_V ~ 9.0 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 54-94 km for albedo 0.15 to 0.05, or 47-108 km if the error of H_V is added.

## Confidence
Real: about 98% (the mean of the two blind reviewers), a judgment: four seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on six nights and in 2020 and 2021 it stands at the place worked out without that season. With the positions of two more nights of the link that are not in the report, one in 2020 and one in 2021, each of the four years was left out in turn. The other years then give its place to 0.5 arcsec (2019), 0.2 (2020), 2.9 (2021) and 4.4 (2023; all 95%), and the object stood 0.3, 0.2, 0.6 and 3.2 arcsec from it, each time brighter than 200 empty places searched in the same way (one of them, in 2020, lies on a catalogued object and is not counted). We found no earlier report of it: it matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, two smaller projects on the same archive give no places for theirs (Yoran Scholiers, 23 unconfirmed objects; Yevhenii Tarnopolskyi, 36 candidates; read on GitHub on 26 December 2026), and other teams' private lists cannot be checked. That nobody found it before us: at most about 50%, a judgment.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported, nor are the further nights of the image test. The report gives a VR magnitude for the positions of 2020 and 2021, with a zero point from Gaia stars in images of the same night; it gives none for 2019, whose zero point was not measured, and none for 2023, taken in other filters.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope: the object is at about magnitude 25.3 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0032/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of both objects night by night: Zenodo doi:10.5281/zenodo.25654487.
