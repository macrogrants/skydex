---
id: decam-dtn0017
name: DTN0017
short_description: "39-68 km Kuiper belt object in the 9:5 resonance with Neptune, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.5 AU · e = 0.082 · i = 2.1 deg · DECam 2019-2025"
claim: "Candidate Kuiper belt object (DTN0017) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 8 nights from 2019 to 2025. One orbit fits all 18 reported positions: a = 44.5 AU, e = 0.082, i = 2.1 deg (barycentric), H_V ~ 9.7 (roughly 39-68 km for albedo 0.15 to 0.05). It is locked in the 9:5 resonance with Neptune."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 353.1869896
  dec_deg: -5.1109966
  epoch_mjd: 58725.23960
identifiers:
  - DTN0017
  - "MPC submission 2026-12-20T05:53:33.791_0000CR8O"
  - "Zenodo doi:10.5281/zenodo.25440571"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0017/stack_20190829.webp
      label: "night of 2019-08-29 · VR · 99 exposures added along the motion · S/N 18 in the circle"
    - src: findings/assets/decam-dtn0017/stack_20201017.webp
      label: "night of 2020-10-17 · VR · 96 exposures added along the motion · S/N 14 in the circle"
    - src: findings/assets/decam-dtn0017/empty_20201017_20190829.webp
      label: "same place on 2019-08-29 · VR · 98 exposures, treated the same way · nothing above S/N 3 within 1.2 arcsec of the middle, the object would have 17"
    - src: findings/assets/decam-dtn0017/stack_20211005.webp
      label: "night of 2021-10-05 · VR · 97 exposures added along the motion · S/N 13 in the circle"
    - src: findings/assets/decam-dtn0017/stack_20220823.webp
      label: "night of 2022-08-23 · VR · 115 exposures added along the motion · S/N 16 in the circle"
    - src: findings/assets/decam-dtn0017/stack_20251025.webp
      label: "night of 2025-10-25 · g+i+r · 151 exposures added along the motion · S/N 8 in the circle"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.5 AU · e 0.082 · i 2.1 deg"
    dim: "q 40.8 AU · Q 48.1 AU · P ~ 296 yr · in the 9:5 resonance with Neptune"
  - label: data
    value: "8 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "18 positions reported to the MPC · residuals rms 0.15\", max 0.53\""
  - label: brightness
    value: "H_V ~ 9.7"
    dim: "roughly 39-68 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-20, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-20T05:53:33.791_0000CR8O"
viewer_data:
  export_pill: "a = 44.5 AU · e = 0.082 · i = 2.1 deg · H_V ~ 9.7"
  el:
    a: 44.4821
    e: 0.08240
    i: 2.1103
    node: 104.2328
    peri: 300.6362
    M0: 313.8284
    n: 0.003324426
    epoch: 2458725.74040
  obs_jd:
    - 2458725.739604
    - 2458725.796480
    - 2458725.854618
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459466.592884
    - 2459466.633344
    - 2459466.673073
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2458725.739604, 0, W84]
    - [2458725.796480, 0, W84]
    - [2458725.854618, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459466.592884, 0, W84]
    - [2459466.633344, 0, W84]
    - [2459466.673073, 0, W84]
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0017/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (18 DECam positions)"
    - path: findings/code/decam-dtn0017/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25440571"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP; 2019-2022) and 2025B-213846 (2025)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling; 2019-2022) and 2025B-213846 (2025)"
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
    - "X search for prior claims (Grok), 20 Dec 2026"
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2020 UQ100, another object, 251 arcsec away (2020-10-17); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 80 arcsec of its place. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T05:53:33.791_0000CR8O, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 8 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). The 2019, 2020 and 2021 nights were found by carrying a cloud of 200 orbits, fitted to the 2022 and 2025 positions, to every searched DEEP night and looking wherever any of them landed; each new night was then measured on three separate groups of exposures (S/N 4.5-11.8 per group).
- The link between the years was checked with two new programs, A and B, each written from scratch. A got only the sightings of 2025 and the lists of all detections of the other nights, and found the object in 2019, 2020, 2021 and 2022 by itself: score 40.7 (natural logarithm of the odds against a chance link; limit 5). Without any one of these seasons the score drops by at least 13.7 (limit 3). With all other seasons shifted on the sky (56 objects, 40 shifts, 2,240 tries) A made no claim. All 107 links it claimed on catalogued objects were right. B, written without sight of A's code, finds exactly the same sightings (score 19.5, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights. Both read the same lists of detections, so their agreement rules out a mistake in one program, not a chance detection that happens to fit; that is what the image test and the exact positions are for.
- One n-body orbit fits all 18 reported positions: chi2 12.6 for 30 degrees of freedom with the errors in the table, rms 0.15", largest residual 0.53".
- Image test: all exposures of a night (for 2025 every second one) are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all eight reported nights tested: S/N 18 (2019-08-29), 14 (2020-10-17), 8 (2021-09-08), 13 (2021-10-05), 16 (2022-08-23), 8 (2025-10-11), 8 (2025-10-13), 8 (2025-10-25). On 2019-08-29, 2020-10-17, 2021-09-08, 2021-10-05 and 2022-08-23 the place was worked out from the other seasons alone, to better than 3 arcsec (95%), and the object stands there. This is the test that ties the years together. On 2025-10-11, 2025-10-13 and 2025-10-25 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years.
- It moves at 2.5-3.0"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2020, 2021, 2022 and 2025: all usable exposures (for 2025 every second one) added along the motion of the object, which sits in the red circle; beside one of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-29 | +/-0.25" | 0.12" | 2.8 for 6 numbers |
| 2020 | 2020-10-17 | +/-0.07" | 0.06" | 1.4 for 6 numbers |
| 2021 | 2021-09-08 | +/-0.05" | 0.24" | 8.2 for 12 numbers |
| 2021 | 2021-10-05 | +/-0.05" | 0.06" | 8.2 for 12 numbers |
| 2022 | 2022-08-23 | +/-0.12" | 0.10" | 1.1 for 6 numbers |
| 2025 | 2025-10-11 | +/-1.2" | 1.0" | 1.6 for 6 numbers |
| 2025 | 2025-10-13 | +/-1.2" | 1.0" | 1.6 for 6 numbers |
| 2025 | 2025-10-25 | +/-1.2" | 0.86" | 1.6 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.2 arcsec (1 sigma). The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while an unrelated detection would raise it by far more.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0017/astrometry.psv`). 2019, 2020, 2021, 2022: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included; for 2025 a flat 0.3" is taken for every position. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC, one day later than the local dates in Chile used elsewhere on this page.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:45:01.756Z | 353.1869896 | -5.1109966 | 0.0690 | 0.0830 | UNK |
| 2019-08-30T07:06:55.851Z | 353.1859374 | -5.1114236 | 0.0730 | 0.0760 | UNK |
| 2019-08-30T08:30:39.003Z | 353.1849023 | -5.1119049 | 0.0720 | 0.1010 | UNK |
| 2020-10-18T00:55:17.459Z | 353.5987183 | -4.9511257 | 0.0690 | 0.0760 | UNK |
| 2020-10-18T02:14:53.365Z | 353.5978707 | -4.9514780 | 0.0850 | 0.1010 | UNK |
| 2020-10-18T03:34:30.764Z | 353.5970348 | -4.9518079 | 0.0780 | 0.1200 | UNK |
| 2021-09-09T02:13:45.183Z | 355.5760838 | -4.1264838 | 0.1860 | 0.4080 | UNK |
| 2021-09-09T03:12:00.889Z | 355.5753178 | -4.1267843 | 0.2780 | 0.1860 | UNK |
| 2021-09-09T04:09:13.533Z | 355.5745116 | -4.1270093 | 0.2070 | 0.2240 | UNK |
| 2021-10-06T00:42:58.849Z | 355.0855923 | -4.3365018 | 0.0910 | 0.1010 | UNK |
| 2021-10-06T02:03:25.832Z | 355.0845916 | -4.3369372 | 0.1070 | 0.1790 | UNK |
| 2021-10-06T03:22:44.627Z | 355.0836461 | -4.3373263 | 0.1030 | 0.0920 | UNK |
| 2022-08-24T06:00:25.428Z | 357.1467304 | -3.4616753 | 0.0840 | 0.0790 | UNK |
| 2022-08-24T07:36:03.947Z | 357.1456195 | -3.4621838 | 0.1030 | 0.1090 | UNK |
| 2022-08-24T09:10:16.150Z | 357.1445560 | -3.4626567 | 0.0980 | 0.1160 | UNK |
| 2025-10-12T02:52:35.764Z | 0.1514500 | -2.2124300 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.1167500 | -2.2269200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.9230100 | -2.3058400 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.482 +/- 0.003 AU, e = 0.0824 +/- 0.0001, i = 2.110 deg; perihelion 40.8 AU, aphelion 48.1 AU, period about 296 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.005 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 42.1 AU from the Sun in 2019 and 41.8 AU in 2025; 41.1 AU from the Earth on the first night.
- Class: resonant Kuiper belt object. It is locked in the 9:5 resonance with Neptune: Neptune goes round the Sun nine times while the object goes round five times. In all 34 test orbits followed for 10 million years the resonance angle swings around 180 deg. By size and tilt the orbit lies among the cold classical objects.
- Brightness: H_V ~ 9.7 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 39-68 km for albedo 0.15 to 0.05.

## Confidence
Real: over 99%, a judgment: five seasons fit one orbit, two linking programs written from scratch find the link, the object stands out in the images on eight nights and in 2019, 2020, 2021 and 2022 at the place worked out without that season. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.6 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0017/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0017 and DTN0018: Zenodo doi:10.5281/zenodo.25440571.

## Corrections
- 2026-12-24: Class changed from "cold classical" to resonant: long integrations show that the object is locked in the 9:5 resonance with Neptune.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so.
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.7 and 39-68 km, before H_V ~ 9.5 and 43-74 km.
- 2026-12-24: The page gave 2833 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: Added: the MPC holds the report until it has verified who may submit archival data.
- 2026-12-24: "First to find it" changed from 60% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages. A picture of the same place on another night is shown only where the object would clearly stand out there: one now, four before.
- 2026-12-24: "Real" changed from 99.9% to over 99%.
