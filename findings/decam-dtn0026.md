---
id: decam-dtn0026
name: DTN0026
short_description: "36-62 km scattering disk object candidate, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 312.6 AU · e = 0.890 · i = 2.9 deg · DECam 2020-2025"
claim: "Trans-Neptunian object candidate (DTN0026), scattering disk object, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 17 reported positions: a = 312.6 AU, e = 0.890, i = 2.9 deg (barycentric), H_V ~ 9.9 (roughly 36-62 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-24"
viewer: solar-orbit
coords:
  ra_deg: 351.4486494
  dec_deg: -5.7319451
  epoch_mjd: 59141.03943
identifiers:
  - DTN0026
  - "MPC submission 2026-12-24T05:55:18.945_0000CRmW"
  - "Zenodo doi:10.5281/zenodo.25598942"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0026/stack_20201018.webp
      label: "night of 2020-10-18 · VR · 91 exposures added along the motion · S/N 19 in the circle"
    - src: findings/assets/decam-dtn0026/empty_20201018_20220821.webp
      label: "same place on 2022-08-21 · VR · 65 exposures, treated the same way · S/N 0.4 in the middle, the object would have 12"
    - src: findings/assets/decam-dtn0026/stack_20211006.webp
      label: "night of 2021-10-06 · VR · 97 exposures added along the motion · S/N 18 in the circle"
    - src: findings/assets/decam-dtn0026/empty_20211006_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · S/N -0.1 in the middle, the object would have 24"
    - src: findings/assets/decam-dtn0026/stack_20220821.webp
      label: "night of 2022-08-21 · VR · 62 exposures added along the motion · S/N 7 in the circle"
    - src: findings/assets/decam-dtn0026/stack_20251013.webp
      label: "night of 2025-10-13 · VR · 80 exposures added along the motion · S/N 12 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 312.6 AU · e 0.890 · i 2.9 deg"
    dim: "q 34.4 AU · Q 590.7 AU · P ~ 5523 yr · scattering disk object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "17 positions reported to the MPC · residuals rms 0.22\", max 0.42\""
  - label: brightness
    value: "H_V ~ 9.9"
    dim: "roughly 36-62 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24 · 34 objects of Brian Jordan's list have no public positions"
  - label: reported
    value: "sent to the MPC, 2026-12-24, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-24T05:55:18.945_0000CRmW"
viewer_data:
  export_pill: "a = 312.6 AU · e = 0.890 · i = 2.9 deg · H_V ~ 9.9"
  el:
    a: 312.5735
    e: 0.88990
    i: 2.8934
    node: 30.2060
    peri: 291.2837
    M0: 0.8116
    n: 0.000178471
    epoch: 2459141.54024
  obs_jd:
    - 2459141.539435
    - 2459141.587568
    - 2459141.641024
    - 2459494.544493
    - 2459494.594289
    - 2459494.642461
    - 2459813.834209
    - 2459813.864891
    - 2459813.900067
    - 2460960.564119
    - 2460960.630905
    - 2460960.719376
    - 2460962.552551
    - 2460962.626338
    - 2460962.719981
    - 2460974.607346
    - 2460974.695497
  nights:
    - [2459141.539435, 0, W84]
    - [2459141.587568, 0, W84]
    - [2459141.641024, 0, W84]
    - [2459494.544493, 0, W84]
    - [2459494.594289, 0, W84]
    - [2459494.642461, 0, W84]
    - [2459813.834209, 0, W84]
    - [2459813.864891, 0, W84]
    - [2459813.900067, 0, W84]
    - [2460960.564119, 0, W84]
    - [2460960.630905, 0, W84]
    - [2460960.719376, 0, W84]
    - [2460962.552551, 0, W84]
    - [2460962.626338, 0, W84]
    - [2460962.719981, 0, W84]
    - [2460974.607346, 0, W84]
    - [2460974.695497, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0026/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (17 DECam positions)"
    - path: findings/code/decam-dtn0026/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25598942"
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
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 24 Dec 2026: every orbit with a perihelion beyond 5 AU carried to every reported night with the pull of the planets"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 24 Dec 2026, along the orbit within half a day of every reported night"
    - "Public candidate lists, compared by orbit and, where they give positions, by position: Cerati (arXiv:2611.14330, version 6 of 22 Dec 2026: orbits of 509 objects, and all 11,018 published positions; those of about 110 objects are held back), OpenRSI/Huang decam-tno-candidates, Giorgi 2026 (Zenodo 25157200), Barbaste astronomy-candidates, all distant-object findings on Skydex, 23-24 Dec 2026"
    - "Lists in papers, compared by orbit: DEEP VI (Smotherman et al. 2024, 110 objects), Ruch et al. 2026 (PSJ 7, 228), Jongma 2026 (arXiv:2611.16046); LiDO 2026 (arXiv:2610.19865) by field and tilt, 23 Dec 2026"
    - "X search for prior claims (Grok), 24 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2019 QV109, another object, 111 arcsec away (2022-08-21); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Most of the reported positions come from images of the DEEP survey, which has more objects than it has published, so its team may already have this one. Brian Jordan published a list of 40 distant objects from archival DECam images on 24 December 2026 (skydex.org/outer-solar-system-decam-euclid-survey), among them the images of 11 and 13 October 2025, on which this object is seen. None of the six with public positions is this object; the positions of the others are not public, so it may be among them."
reported_to: "IAU Minor Planet Center, 2026-12-24, submission 2026-12-24T05:55:18.945_0000CRmW, held until the MPC verifies the submitter of archival data"
---

![Poster of the distant object DTN0026. Its orbit, seen from above and drawn to scale, is a very long ellipse: at one end it comes close to the small circle of Neptune, at the other it reaches 591 times the distance between the Earth and the Sun. The object is now just outside the orbit of Neptune. A bar chart shows its signal on seven nights from 2020 to 2025, between 6 and 18 times the noise, each above the brightest of 200 empty places. Four pictures, one for each year, show a small bright spot in the middle of a red ring.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/decam-dtn0026/poster.webp)

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images of the archive programs 2019A-0337 (DEEP; 2020-2022) and 2025B-213846 (2025). The exposures of a night are added along many possible motions, and every spot that then stands out is written into a list of sightings.
- It is seen on 6 nights in 4 seasons (2020, 2021, 2022, 2025). The link between the years began with the three nights of 11, 13 and 25 October 2025. A linking program then searched the lists of all other nights for sightings on the same orbit and found the object in 2020 and 2021 as well: score 8.8 (in the program's own model the natural logarithm of the odds against a chance link; limit 5). A second program, written separately, found the same link (score 8.9, limit 4.5). The positions of 2022 were added afterwards: the orbit from the other seasons says where to look. As a check, both programs were run on altered lists, in which sightings of the other seasons had been moved, so that every new link had to be false. With all other seasons shifted by a few tenths of a degree the first made no claims in 2,240 tries. Tried on pairs of nights, an earlier version of it made two false claims (scores 13.8 and 14.1) in 25,143 tries from nights close together and none in 25,200 tries from nights several weeks apart, so a high score alone does not prove a link. The second (all other seasons shifted, or one true season left in place) made three false claims in 8,770 tries, all from starts of two nights. Also, all 107 links that the first claimed on catalogued objects were right.
- One n-body orbit fits all 17 reported positions: chi2 24.3 for 28 degrees of freedom with the errors in the table, rms 0.22", largest residual 0.42".
- Image test: the sightings were looked at again in the images. All exposures of a night that have its place on the same detector are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where the place is less well known) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all seven nights tested: S/N 18 (2020-10-18), 18 (2021-10-06), 7.5 (2022-08-21), 9.9 (2025-08-28), 14 (2025-10-11), 12 (2025-10-13), 6.3 (2025-10-25). On 2020-10-18, 2021-10-06 and 2022-08-21 the place was worked out without any sighting of that season, to 3 arcsec or better, and the object stands there. On 2025-08-28, 2025-10-11, 2025-10-13 and 2025-10-25 the place was not worked out independently of that season, so a pass there shows only that a source is there, not that it is the same object. No position is reported for 2025-08-28.
- The night of 2022-08-21 is a test made in advance: no program of ours had searched it. An orbit from 2020, 2021 and 2025 gave the place to 0.6 arcsec (95%), and the images of that night show a source 0.3 arcsec from it (S/N 7.5). That orbit also used a position of 2025-08-28 that is not in the table (see Left out). With the positions of the table alone the place is known to 1.5 arcsec along the path (95%), and the source lies 0.5 arcsec from the middle. Of 1,472 empty places measured in the same way on all detectors of that night three are brighter, so the chance of such a source by accident is about 0.3%. The same check for 2020 and 2021 is weaker: their places are this well known only with the position of 2022, which was found from them.
- It moves at 2.5-2.9"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show the nights of 2020-10-18, 2021-10-06, 2022-08-21 and 2025-10-13: all usable exposures of a night that have its place on the same detector, added along the motion of the object, which sits in the red circle. For comparison two pictures show the same place on the sky on another night (2019-08-29 and 2022-08-21), treated in the same way: the circle is empty.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit. chi2 adds up the squares of the differences in RA and in Dec, each divided by its error: 34 numbers, minus the 6 of the orbit, leave 28 degrees of freedom. For a good fit chi2 is about as large as the degrees of freedom, or well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. H_V is the brightness the object would have at 1 AU from both the Sun and the Earth; a larger number means a fainter body. Albedo is the share of light that the surface reflects.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2020 | 2020-10-18 | +/-1.0" | 0.24" | 3.7 for 6 numbers |
| 2021 | 2021-10-06 | +/-0.44" | 0.15" | 4.8 for 6 numbers |
| 2022 | 2022-08-21 | +/-0.74" | 0.48" | 10.7 for 6 numbers |
| 2025 | 2025-10-11 | +/-61" | 131" | 12.1 for 16 numbers |
| 2025 | 2025-10-13 | +/-62" | 131" | 12.1 for 16 numbers |
| 2025 | 2025-10-25 | +/-63" | 134" | 12.1 for 16 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its half-length (1 sigma); across the path it measures at most 0.3 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. Where the strip is hundreds of arcseconds long (without 2025), an unrelated detection could also fit by chance, so that season alone proves little.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0026/astrometry.psv`). Three positions on each of 2020-10-18, 2021-10-06, 2022-08-21, 2025-10-11 and 2025-10-13; two on 2025-10-25. Each position comes from its own group of exposures, added along the motion of the object. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | S/N |
|---|---|---|---|---|---|
| 2020-10-19T00:56:47.153Z | 351.4486494 | -5.7319451 | 0.0540 | 0.0600 | 14.3 |
| 2020-10-19T02:06:05.868Z | 351.4479002 | -5.7322290 | 0.0540 | 0.0600 | 12.6 |
| 2020-10-19T03:23:04.515Z | 351.4470546 | -5.7325048 | 0.0530 | 0.0580 | 13.8 |
| 2021-10-07T01:04:04.213Z | 353.6567237 | -4.7025203 | 0.0800 | 0.0870 | 9.9 |
| 2021-10-07T02:15:46.563Z | 353.6557980 | -4.7028386 | 0.0820 | 0.0910 | 12.9 |
| 2021-10-07T03:25:08.617Z | 353.6549104 | -4.7031911 | 0.0790 | 0.0830 | 15.8 |
| 2022-08-22T08:01:15.661Z | 356.4823397 | -3.4000032 | 0.1960 | 0.2150 | 7.3 |
| 2022-08-22T08:45:26.565Z | 356.4819866 | -3.4001878 | 0.1910 | 0.1980 | 5.0 |
| 2022-08-22T09:36:05.773Z | 356.4812285 | -3.4004286 | 0.1950 | 0.1870 | 5.0 |
| 2025-10-12T01:32:19.876Z | 1.1463387 | -1.0780648 | 0.1980 | 0.2030 | 16.1 |
| 2025-10-12T03:08:30.234Z | 1.1451636 | -1.0785454 | 0.1940 | 0.2360 | 6.4 |
| 2025-10-12T05:15:54.113Z | 1.1435662 | -1.0792308 | 0.1770 | 0.1770 | 5.3 |
| 2025-10-14T01:15:40.443Z | 1.1109430 | -1.0923831 | 0.1460 | 0.1870 | 10.9 |
| 2025-10-14T03:01:55.568Z | 1.1097219 | -1.0929072 | 0.1300 | 0.1380 | 7.7 |
| 2025-10-14T05:16:46.331Z | 1.1080099 | -1.0935724 | 0.1220 | 0.1290 | 6.1 |
| 2025-10-26T02:34:34.677Z | 0.9106821 | -1.1721677 | 0.3020 | 0.3140 | 5.0 |
| 2025-10-26T04:41:30.978Z | 0.9094135 | -1.1727286 | 0.3270 | 0.3830 | 6.0 |

## Inferred
- Orbit (barycentric osculating): a = 312.57 +/- 0.67 AU, e = 0.8899 +/- 0.0002, i = 2.893 deg; perihelion 34.4 AU, aphelion 590.7 AU, period about 5523 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 1.24 AU. Fitted with our own n-body code; the MPC will refit it.
- Class: scattering disk object, by its orbit. The orbit reaches far beyond the Kuiper belt, and its perihelion (34.4 AU) lies near enough to Neptune's orbit (30.1 AU) for the planet to change it at every return. Followed for ten million years with the giant planets, the best orbit and 23 others drawn from its errors (doubled) all change their semimajor axis by more than 1.5 AU, the usual mark of a scattering object (Gladman et al. 2008), and 17 of the 24 by more than a tenth. The perihelion stays between 34.3 and 34.6 AU, and none of them leaves the Solar System in that time.
- Rare orbit: on 24 December 2026 JPL's Small-Body Database listed 55 objects with a semimajor axis above 250 AU and a perihelion beyond 30 AU; four of them are tilted by less than 5 deg. The faintest of the 55 has H = 9.2 (2015 FA400, observed for seven days); of those observed for more than a year the faintest has H = 8.8 (2013 RF98). With H_V ~ 9.9 this object would be the faintest in that list, and so probably the smallest. The list holds only objects with published orbits, not the candidates of other recent searches.
- It was nearest to the Sun, at 34.4 AU, in 2008 and is moving away: it was at 38.6 AU in October 2025. In its orbit of about 5,500 years it is nearer than 40 AU for only about 41 years, so for every such object near enough to be seen now there should be roughly a hundred that are too far away.
- Neptune changes this orbit strongly and often, so its direction in space says little about a distant unseen planet.
- Brought to the same distance, it was a little brighter in every later season: by 0.45 +/- 0.09 magnitudes from October 2020 to October 2025, measured against Gaia stars in the same images. A body that is not round changes its brightness while it rotates, but that gives scatter, not a steady rise. So this may be chance or a sign of a wrong link; we have not found out.
- On 2025-10-11 a bright neighbour was taken out of the images close to its place, and the first third of that night gives a much stronger signal than the other two (S/N 16, 6 and 5), so part of the light of that night may be left over from the neighbour. The orbit does not hang on it: without the three positions of that night it stays the same (a = 312.6 +/- 0.7 AU).
- Not the same as another candidate whose semimajor axis is also near 310 AU: PBFP08 of Paul Barbaste (also Breal2 and GCT0124). That orbit is tilted by 20.1 deg instead of 2.9 deg.
- Brightness: H_V ~ 9.9 +/- 0.3, worked out in the same way as on our other pages: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 36-62 km for albedo 0.15 to 0.05, or 31-71 km if the error of H_V is added.

## Confidence
Real: about 97%, a judgment: four seasons fit one orbit; two linking programs, written separately, find the link; the object stands out in the images on seven nights and in 2020, 2021 and 2022 it stands at the place worked out without that season. It rests mainly on the night of 2022-08-21, where a source stands at the place worked out in advance: by accident that would happen in about 0.3% of cases, and before that night a referee had given the link an even chance. The agreement in 2020 and 2021 is weaker evidence, because those sightings were chosen for fitting the orbit. The second program reads the same lists as the first, so it guards against a mistake in the code, not against a chance link. The figure is not higher because the orbit is unusual, the score of the link (8.8) is the lowest among the objects we reported on the same day, the object is seen on only one night in each of 2020, 2021 and 2022, and its rise in brightness is not explained. First to find it: at most about 50%, a judgment. It matches nothing in the public lists that give orbits or positions. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), a list published on 24 December 2026 by Brian Jordan holds 34 objects without public positions, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported, nor are the further nights of the image test. Magnitudes are diagnostic and are not in the MPC report. The position of 2025-08-28 had not been through the image test when the report was sent. It has passed it since and fits the orbit (chi2 27.5 for 30 degrees of freedom with it); it goes to the MPC separately. On no night whose images we have is the object missing where it should have been seen, and in the public archive of the camera we found no further night that is deep enough to show it.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Why the object was a little brighter in every later season.
- Recovery would need a large telescope: the object is at about magnitude 25.3 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0026/astrometry.psv` holds the exact lines of the MPC report for this object; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. The positions, the orbits and the image test of this object night by night: Zenodo doi:10.5281/zenodo.25598942.

## Corrections
- 2026-12-24: The rise in brightness from October 2020 to October 2025 is 0.45 magnitudes, not 0.54: wrong dates had been used for the distances of 2025.
