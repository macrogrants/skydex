---
id: decam-dtn0009
name: DTN0009
short_description: "50-86 km classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.7 AU · e = 0.066 · i = 4.4 deg · DECam 2019-2022"
claim: "Candidate classical Kuiper belt object (DTN0009) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 4 nights from 2019 to 2022. One orbit fits all 11 reported positions: a = 43.7 AU, e = 0.066, i = 4.4 deg (barycentric), H_V ~ 9.2 (roughly 50-86 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 349.7125989
  dec_deg: -6.0306590
  epoch_mjd: 58727.10750
identifiers:
  - DTN0009
  - "MPC submission 2026-12-16T19:02:56.577_0000CQ8a"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0009/stack_20190901.webp
      label: "night of 2019-09-01 · g+i+r · 181 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0009/stack_20210909.webp
      label: "night of 2021-09-09 · VR · 65 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0009/empty_20210909_20220821.webp
      label: "same place on 2022-08-21 · VR · 65 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 20"
    - src: findings/assets/decam-dtn0009/stack_20220827.webp
      label: "night of 2022-08-27 · VR · 60 exposures added along the motion · S/N 17 in the circle"
    - src: findings/assets/decam-dtn0009/empty_20220827_20190829.webp
      label: "same place on 2019-08-29 · VR · 99 exposures, treated the same way · nothing above S/N 2 within 1.2 arcsec of the middle, the object would have 28"
  cutout_label: "CTIO DECam (W84) archival images · everything that stands still taken away, then the exposures of one night added along the motion of the object · 24\" stamps (N up, E left), brightness scale in units of the noise · red circle marks the place on the orbit · dates are local dates in Chile"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.7 AU · e 0.066 · i 4.4 deg"
    dim: "q 40.8 AU · Q 46.6 AU · P ~ 289 yr · classical Kuiper belt object, near Neptune's 7:4 resonance"
  - label: data
    value: "4 nights, 2019, 2021, 2022"
    dim: "11 positions reported to the MPC · residuals rms 0.08\", max 0.14\""
  - label: brightness
    value: "H_V ~ 9.2"
    dim: "roughly 50-86 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-24"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-16T19:02:56.577_0000CQ8a"
viewer_data:
  export_pill: "a = 43.7 AU · e = 0.066 · i = 4.4 deg · H_V ~ 9.2"
  el:
    a: 43.7284
    e: 0.06629
    i: 4.3804
    node: 148.7843
    peri: 140.7538
    M0: 52.1596
    n: 0.003410752
    epoch: 2458727.60830
  obs_jd:
    - 2458727.607502
    - 2458727.715707
    - 2458728.616228
    - 2458728.724507
    - 2458728.830808
    - 2459467.600647
    - 2459467.638475
    - 2459467.675463
    - 2459819.715550
    - 2459819.749998
    - 2459819.784479
  nights:
    - [2458727.607502, 0, W84]
    - [2458727.715707, 0, W84]
    - [2458728.616228, 0, W84]
    - [2458728.724507, 0, W84]
    - [2458728.830808, 0, W84]
    - [2459467.600647, 0, W84]
    - [2459467.638475, 0, W84]
    - [2459467.675463, 0, W84]
    - [2459819.715550, 0, W84]
    - [2459819.749998, 0, W84]
    - [2459819.784479, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0009/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (11 DECam positions)"
    - path: findings/code/decam-dtn0009/orbit.json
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
  result: "No catalogued or listed object matches. The nearest catalogued distant object (perihelion beyond 5 AU; asteroids nearer to the Sun, which move far faster, are not counted) on any reported night is 2015 HW393, another object that moves more than six times as fast, 132 arcsec away (2019-09-01); no unlinked sighting in the MPC's file (ITF) with a similar speed (within 0.6 arcsec per hour) lies within 100 arcsec of its place. Rubin's 2025 NF563, in a similar plane and at a similar speed, is another object: it was 411 to 583 arcsec away in 2021 and 2022, and one orbit through its own 14 published positions and ours of 2021 and 2022 misses them by 4 arcsec on average. Some of the images belong to the DEEP survey, which has more objects than it has published, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submission 2026-12-16T19:02:56.577_0000CQ8a, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 4 nights in 3 seasons (2019, 2021, 2022). The years were linked in two steps: sightings of 2019 and 2021 were matched first (6 such pairs in the whole search, about 1.75 expected by chance), and the orbit from these two years then led to the sighting of 2022.
- The link between the years was checked with two new programs, A and B, each written from scratch. A does not claim it (score 1.9, limit 5). B, written without sight of A's code, finds it in 2021 and 2022 (score 7.1, limit 4.5); in 8,770 tries on altered skies (in about half of them one true season was left in place) it made three false claims, all from starts of two nights like the one of this object. With only one of these years its score is -1.1 at most.
- One n-body orbit fits all 11 reported positions: chi2 10.5 for 16 degrees of freedom with the errors in the table, rms 0.08", largest residual 0.14".
- Image test: all exposures of a night are added along the motion of the object, and the brightest spot within 1.2 arcsec of its place (up to 3 arcsec where a predicted place is less certain) is compared with the same measurement at 200 empty places on the same detector. The object is brighter than all 200 on all four reported nights tested: S/N 12 (2019-08-31), 16 (2019-09-01), 17 (2021-09-09), 17 (2022-08-27). On 2019-08-31 and 2019-09-01 the other seasons alone leave the place more than 3 arcsec open, so it was taken mainly from the neighbouring nights: a pass there shows a real, moving object, but does not test the link between the years. On 2021-09-09 and 2022-08-27 the place itself was read from these images, so a pass there proves only that a real source is there, not that it is the same object. On 2021-09-10, a night that is not in our report, a brighter spot lies just beside its place (S/N 4.8 is expected and 6.6 found), so that night does not count.
- It moves at 2.9-3.0"/h on these nights, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The pictures show one night each from 2019, 2021 and 2022: all usable exposures added along the motion of the object, which sits in the red circle; beside two of them the same place on the sky is shown on another night, treated in the same way, and that circle is empty. The S/N under a picture is measured on the picture itself and can differ a little from the one in the image test.
- Terms: S/N is the signal divided by the noise. A residual is the distance between a measured position and the orbit; each one is divided by its error and squared, and chi2 is the sum: about as large as the degrees of freedom for a good fit, well below them if the errors in the table are generous. rms is the usual size of a residual; q and Q are perihelion and aphelion, P the period. The score of a linking program is the natural logarithm of the odds that a link is real and not chance, as the program itself works them out; it claims a link only above its limit. False or altered skies are the real lists of detections with the other years shifted or exchanged, so every link found there is a mistake.

Each season left out in turn and predicted from the others:

| Season left out | Night | Predicted from the others, 1 sigma along the path | Distance of the sighting from the middle of the prediction | Rise of chi2 when the season is put back |
|---|---|---|---|---|
| 2019 | 2019-08-31 | about +/-1,000" | about 600" | 9.2 for 10 numbers |
| 2019 | 2019-09-01 | about +/-1,000" | about 600" | 9.2 for 10 numbers |
| 2021 | 2021-09-09 | +/-96" | 88" | 2.8 for 6 numbers |
| 2022 | 2022-08-27 | +/-183" | 55" | 4.1 for 6 numbers |

The places that the other seasons allow form a strip along the path of the object. The table gives its length; across the path it measures at most 0.1 arcsec, but 2.7 arcsec without 2019 (1 sigma). Without 2019 more than one orbit fits the rest; the table gives the best one. The test is the rise of chi2: for the right sightings it stays near the number of measured values or below it, while most unrelated detections would raise it by far more. But every one of these strips is more than a hundred arcseconds long, so an unrelated detection could also fit by chance: none of these tests proves much by itself.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0009/astrometry.psv`). 2019, 2021, 2022: two or three positions per night, each from its own group of exposures stacked along the motion. Errors are 1 sigma in arcsec and hold the random part only; an error shared by a whole night is not included. astCat UNK: the image headers do not name the star catalogue release behind the positions. The dates in the table are UTC; elsewhere on this page a night carries the date on which it began in Chile, one day earlier.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-01T02:34:48.183Z | 349.71259893 | -6.03065901 | 0.081 | 0.087 | UNK |
| 2019-09-01T05:10:37.055Z | 349.71061093 | -6.03158376 | 0.069 | 0.076 | UNK |
| 2019-09-02T02:47:22.082Z | 349.69432011 | -6.03883514 | 0.063 | 0.060 | UNK |
| 2019-09-02T05:23:17.366Z | 349.69231157 | -6.03973225 | 0.069 | 0.069 | UNK |
| 2019-09-02T07:56:21.835Z | 349.69032083 | -6.04055124 | 0.093 | 0.093 | UNK |
| 2021-09-10T02:24:55.899Z | 352.14995982 | -5.21073510 | 0.070 | 0.062 | UNK |
| 2021-09-10T03:19:24.246Z | 352.14925577 | -5.21104225 | 0.063 | 0.064 | UNK |
| 2021-09-10T04:12:39.991Z | 352.14854553 | -5.21134830 | 0.079 | 0.071 | UNK |
| 2022-08-28T05:10:23.520Z | 353.68282889 | -4.65347338 | 0.078 | 0.103 | UNK |
| 2022-08-28T05:59:59.830Z | 353.68219108 | -4.65373000 | 0.066 | 0.084 | UNK |
| 2022-08-28T06:49:39.005Z | 353.68158367 | -4.65402977 | 0.067 | 0.079 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.73 +/- 0.08 AU, e = 0.0663 +/- 0.0010, i = 4.380 deg; perihelion 40.8 AU, aphelion 46.6 AU, period about 289 years. The errors are 1 sigma, from the errors in the table, taken as independent; if all positions of a night shared an error of 0.1", the error of a would be +/- 0.19 AU. Fitted with our own n-body code; the MPC will refit it.
- Distance: 42.1 AU from the Sun in 2019 and 42.2 AU in 2022; 41.1 AU from the Earth on the first night.
- Class: classical Kuiper belt object, probably a cold one. Neptune's 7:4 resonance lies at the same distance; about 10 to 30% of the orbits within the errors stay locked in it.
- Brightness: H_V ~ 9.2 +/- 0.3, worked out again for all pages in one way: from the images themselves, all exposures of a night added along the orbit, with zero points measured on Gaia stars in the same images, assumed colours of a red distant object and V - VR = 0.25, without a phase correction. Size roughly 50-86 km for albedo 0.15 to 0.05.

## Confidence
Real: about 97%, a judgment: three seasons fit one orbit, only one of two linking programs finds the link and the object stands out in the images on four nights; but for no season is the place known from the other seasons alone to better than 3 arcsec (95%), so the image test by itself does not tie the years together. First to find it: about 50%, a judgment. It is in no public list. But the DEEP team has reported 11 new objects from four nights of its fields without giving their positions (Pandey et al. 2026, arXiv:2605.06913) and showed 325 linked orbits at a meeting in September 2025 (EPSC-DPS2025-1013), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public. On 24 December 2026 its status service showed all positions of this object as received and waiting in the queue; they had not been compared with other reports yet.
- Recovery would need a large telescope: the object is at about magnitude 25.1 in the wide VR filter.

## Reproduce
`findings/code/decam-dtn0009/astrometry.psv` holds the exact lines of this object in our report to the MPC; `orbit.json` holds the state vector and covariance of the fit described above. The images are public in the NOIRLab Astro Data Archive under the programs listed above. This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. Search products and code for DTN0006 to DTN0009: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
- 2026-12-24: The pictures labelled "same sky, empty" on the first version of this page were wrong: they were made at the place of the object on the other night and showed the object itself. New pictures of the same place on the sky on other nights, without the object, stand here now.
- 2026-12-24: The fit is now given with the errors in the table; before, every position had been given an error of 0.3" without saying so. That changes the size of the error of the orbit, and the orbit itself a little (before: a = 43.71 +/- 0.34 AU).
- 2026-12-24: The page said that Rubin's 2025 NF563 was "about 90%" sure to be another object and could not be ruled out. Its published positions now show that it is another object (see the known check).
- 2026-12-24: Class changed from "cold classical" to "classical, near Neptune's 7:4 resonance".
- 2026-12-24: Brightness and size worked out again in one way for all pages: H_V ~ 9.2 and 50-86 km, before H_V ~ 9.4 and 45-78 km.
- 2026-12-24: The page gave 1268 arcsec as the distance of the nearest known object. That check had covered fewer lists and nights; the nearest catalogued distant object is now named.
- 2026-12-24: The speed was given as 2.5-3"/h; it was 2.9-3.0"/h.
- 2026-12-24: "First to find it" changed from 70% to 50%: the DEEP team's unpublished lists could hold any of our objects, so the same number now stands on all pages except DTN0019.
- 2026-12-24: All pictures were made again in one way for all pages.
- 2026-12-24: "Real" changed from 99.9% to about 97%.
