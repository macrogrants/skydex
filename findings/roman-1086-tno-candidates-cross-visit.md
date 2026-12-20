---
id: roman-1086-tno-candidates-cross-visit
name: Three unlisted TNO candidates in the Roman program 1086 ecliptic tiling
short_description: "Cross-visit catalog linking in Roman program 1086 finds 6 slow westward movers; 3 match no known object"
subtitle: Roman WFI program 1086 · 1,728 F106 exposures (107 s), 2026-10-09 · 3.1 deg² seen twice or more · null box 0 vs 8
claim: Linking per-exposure Roman L4 catalogs across overlapping tiles of program 1086 gives six point sources moving west at 0.73-0.96 arcsec/h (Kuiper-belt rates) with straight-line residuals under 0.03 arcsec; two match known TNOs (2025 MW397, probably 2025 NX547), one may be 2025 MB395, and three (B, C, E) match no known object.
claim_type: new discovery (candidates)
kind: kuiper-belt-object-candidates
uat:
  - Trans-Neptunian objects
  - Kuiper belt
moving: true
discoverer: "Skafti Sveinsson (@skaftisveins)"
discovered_date: "2026-12-20"
viewer: figure
images:
  figure: findings/assets/roman-1086-tno-candidates-cross-visit/figure.webp
  figure_caption: "Six candidates (rows A-F). Each panel is a cutout of the calibrated L2 image at one epoch, centred on the candidate's position at its first epoch; the source moves away from the centre ticks in later epochs. Panels are in detector orientation, 0.11 arcsec/pixel."
  fov_arcsec: 8
coords:
  ra_deg: 312.213062
  dec_deg: -20.058237
  epoch_mjd: 61322.271227
identifiers:
  - SKR86B
  - SKR86C
  - SKR86D
  - SKR86E
summary_rows:
  - label: candidates
    value: "6 slow westward movers"
    dim: "0.73-0.96 arcsec/h, F106 22.8-23.9 AB"
  - label: null control
    value: "8 pairs in TNO box vs 0 in mirrored box"
    dim: "0.5-1.5 arcsec/h; PA 230-280 deg vs 50-100 deg; compact, |dm| < 0.6"
  - label: blind recovery
    value: "2025 MW397 (13 arcsec), 2025 NX547 (2 arcmin)"
    dim: "same rates as JPL predictions"
  - label: unlisted
    value: "B, C, E (D possibly 2025 MB395)"
    dim: "no known object with matching rate within 0.5 deg (JPL sb_ident, 2026-12-20)"
reproduce:
  command: "python3 findings/code/roman-1086-tno-candidates-cross-visit/analyze.py"
  files:
    - path: findings/code/roman-1086-tno-candidates-cross-visit/analyze.py
      label: Catalog download, transient selection, pair linking, null control and track search
    - path: findings/code/roman-1086-tno-candidates-cross-visit/detections.csv
      label: Per-exposure detections of all six candidates
    - path: findings/code/roman-1086-tno-candidates-cross-visit/astrometry.psv
      label: ADES PSV astrometry for B-E (code 289, geocentric Roman positions from JPL Horizons)
  repo: null
  data_inputs: "Public Roman WFI program 1086 L2 WCS and L4 per-exposure catalogs (anonymous S3: stpubdata.s3.amazonaws.com/roman/public/1086/); JPL Horizons (Roman, -211); JPL sb_ident."
credit:
  observed_by: "Nancy Grace Roman Space Telescope, WFI (NASA); commissioning program 1086 (CAR-920 HLWAS tiling checkout, C.-P. Lajoie); public data via MAST/AWS"
  measured_by: "Skafti Sveinsson (analysis with AI assistants Claude and ChatGPT)"
  found_by: "Skafti Sveinsson, by linking per-exposure L4 catalogs across overlapping tiles."
data:
  survey: "Nancy Grace Roman Space Telescope, Wide Field Instrument"
  release: "Roman commissioning program 1086, public L2/L4 (2026)"
  usage_rules: "Public NASA data (MAST / AWS Open Data)"
known_check:
  date: "2026-12-20"
  sources:
    - "JPL Small-Body Identification API (geocentric, 5 x 4 deg field at 2026-10-09 07:30 UTC): about 30 known objects at TNO-like rates; F = 2025 MW397, A = 2025 NX547 (probable), D possibly 2025 MB395"
    - "Skydex program 1086 entries: roman-1086-ecliptic-asteroids (W. Fung; main-belt asteroids) and five roman-1086-j2* candidates (H. Paradiz): none within 60 arcsec of A-F"
    - "Skydex roman-1083 TNO entries (Mathur, Barbaste, Jimenez Alba, Geonzon): different field, about 10 deg west"
  result: "B, C and E match no known object or Skydex entry; D may be 2025 MB395."
reported_to: "not yet (ADES file prepared; MPC submission on hold, as advised for unlinked single-night tracklets)"
---

## Plain-language summary
On 9 October 2026 the Roman Space Telescope photographed a strip of sky along the ecliptic, and parts of it twice or more, a few hours apart. In those overlaps, six faint points move slowly westward at the rate expected for icy bodies beyond Neptune; two are already-known objects, and three appear not to be in any catalogue.

## Introduction
Program 1086 tested the tiling pattern of Roman's wide-area survey: 32 visits of three 107 s F106 exposures over 5.4 h near RA 311-314 deg, Dec -18 to -21 deg. Single visits last only 6 minutes, too short to show trans-Neptunian motion, but neighbouring tiles overlap after 0.25-3.5 h.

## Methods
I used all 1,728 per-exposure L4 catalogs and L2 WCS footprints. About 3.1 deg² is covered at least twice, 15 minutes or more apart. Detections with no counterpart within 0.3 arcsec in any other covering epoch were linked into pairs. A null control mirrored the velocity box (8 compact, magnitude-consistent pairs in the TNO box against 0 in the mirrored box). Each pair was then extended through every overlapping exposure. Static stars in the same exposure pairs agree to better than 0.01 arcsec.

## Results
| ID | RA, Dec (deg) | MJD | rate (arcsec/h) | n / arc | F106 | match |
|---|---|---|---|---|---|---|
| A | 313.63527, -20.32606 | 61322.2644 | 0.97 | 2 / 0.8 h | 22.8 | 2025 NX547? |
| B | 313.75367, -20.39016 | 61322.2644 | 0.85 | 3 / 0.8 h | 23.5 | none |
| C | 313.78051, -20.44215 | 61322.2644 | 0.92 | 2 / 0.8 h | 23.5 | none |
| D | 312.21450, -19.81422 | 61322.2786 | 0.82 | 3 / 2.4 h | 23.9 | 2025 MB395? |
| E | 312.21306, -20.05824 | 61322.2712 | 0.95 | 3 / 3.3 h | 23.6 | none |
| F | 310.92366, -19.71823 | 61322.3835 | 0.74 | 3 / 1.8 h | 23.2 | 2025 MW397 |

Three-detection tracks fit a straight line to within 0.03 arcsec. At this geometry 0.8-0.95 arcsec/h westward corresponds to roughly 35-45 au.

## Discussion
These are single-night arcs, so no orbits exist and distances follow only from the rate. The area is well surveyed, and a recently designated object with a poor ephemeris could lie more than 0.5 deg from its prediction, so the MPC or follow-up must decide. Paradiz's TNO-like J204527.9-200433 is not recovered here, so this search is incomplete. Agreement between AI systems used in the analysis is not independent confirmation. Any later Roman or deep ground-based imaging near RA 312-314 deg, Dec -20 deg would decide whether B, C and E are new.
