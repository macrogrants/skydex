---
id: roman-1020-two-date-tno-candidate-pd025a
name: "PD-025-A: an unlisted two-date Kuiper belt candidate on Roman WFI18, about 43 au"
short_description: "A faint Roman point seen on 24 Oct and 1 Nov 2026; one orbit fits both dates at about 43 au"
claim: "In the Roman program 1020 field observed on 2026-10-24 and 2026-11-01 (RA 140.84, Dec +26.88), 24 WFI18 positions (5 and 19) of one faint point fit a single bound heliocentric orbit with 0.023 arcsec rms per axis at about 43 au (40-46 au within delta chi2 < 4); candidate, with no match in Skydex or JPL sb_ident."
claim_type: new discovery (candidate)
kind: trans-neptunian-object-candidate
uat:
  - Trans-Neptunian objects
  - Kuiper belt
moving: true
discoverer: "Skafti Sveinsson (@skaftisveins)"
discovered_date: "2026-12-20"
viewer: figure
images:
  figure: findings/assets/roman-1020-two-date-tno-candidate-pd025a/figure.webp
  figure_caption: "PD-025-A on 2026-10-24 (top) and 2026-11-01 (bottom). Three single exposures per date (UTC mid-time and filter) and a shift-and-add of five exposures along the motion (right). Rings mark measured positions. North up, east right; 5.81 arcsec per panel; each panel has its own stretch."
  fov_arcsec: 5.81
coords:
  ra_deg: 140.9390997
  dec_deg: 26.5263000
  epoch_mjd: 61337.74365
identifiers:
  - PD-025-A
  - SKR20A
summary_rows:
  - label: positions
    value: "24 on WFI18 (5 + 19)"
    dim: "2026-10-24 17:50-19:50 UTC and 2026-11-01 10:40-13:03 UTC; F062 to F158"
  - label: rates
    value: "1.54 then 1.17 arcsec/h"
    dim: "eastward, PA 76 then 64 deg"
  - label: orbit fit
    value: "bound: about 43 au (40-46), rms 0.023 arcsec per axis"
    dim: "unrestricted best fit is unbound, 45 au (40-50); eccentricity unconstrained"
  - label: astrometric zero point
    value: "within 0.003 arcsec of Gaia DR3"
    dim: "median offset per axis and filter, 51 stars in 56 WFI18 exposures"
  - label: diameter
    value: "about 28-62 km"
    dim: "for albedo 0.20-0.04 at the fitted distance"
reproduce:
  command: "python3 findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan_24.py"
  files:
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/detections_24.csv
      label: "The 24 positions: exposure, UTC mid-time, filter, score, RA, Dec, Roman heliocentric position"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan_24.py
      label: "Orbit scan over distance for the 24 positions, all orbits and bound orbits only"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan_24_result.txt
      label: "Output of the 24-position scan and the rate on each night"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/all_35_exposures.csv
      label: "Score at the predicted place in all 35 on-chip exposures, including the misses in F184 and F213"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/gaia_check.py
      label: "WFI18 catalogue positions against Gaia DR3"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/gaia_check_result.txt
      label: "Median offset from Gaia DR3 in each filter"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/gaia_stars.csv
      label: "The 51 Gaia DR3 stars used"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/detections.csv
      label: "The first 10 positions (superseded, kept for the record)"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan.py
      label: "First orbit scan, 10 positions (superseded)"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan_result.txt
      label: "First scan output, 10 positions (superseded)"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/astrometry.psv
      label: "ADES PSV astrometry as sent to the MPC: 24 positions, code 289, geocentric Roman positions"
  repo: null
  data_inputs: "Public Roman WFI program 1020 L2 images (stpubdata.s3.amazonaws.com/roman/public/1020/), exposures r0102003003* (2026-10-24) and r0102004003* (2026-11-01), detector WFI18; JPL Horizons (Roman, -211)."
credit:
  observed_by: "Nancy Grace Roman Space Telescope, WFI (NASA); commissioning program 1020 (CAR-168 Backgrounds); public data via MAST/AWS"
  measured_by: "Skafti Sveinsson (analysis with AI assistants ChatGPT and Claude)"
  found_by: "Skafti Sveinsson. A second object linked in the same search (PD-027-B, WFI07) is H. Paradiz's J092255.9+271539 (roman-1020-leo-tracks-j1021136) and is not claimed here."
data:
  survey: "Nancy Grace Roman Space Telescope, Wide Field Instrument"
  release: "Roman commissioning program 1020, public L2 (2026)"
  usage_rules: "Public NASA data (MAST / AWS Open Data)"
known_check:
  date: "2026-12-21"
  sources:
    - "All Skydex findings and attached tables (1,862 entries): no position within 120 arcsec of PD-025-A on either date. Nearest program 1020 tracks: SH-R1020-057/059 (Keda, WFI18), 2-3 arcmin away and moving 0.77/0.56 arcsec/h; MOV-1020-G (Cao et al.), 0.99/0.64 arcsec/h."
    - "JPL Small-Body Identification API, 1 x 1 deg around the object on 2026-10-24 18:50 and 2026-11-01 12:00 UTC: 58 and 98 known objects, none slower than 5 arcsec/h."
    - "JPL Small-Body Identification API from Roman's position, 2026-11-01 11:30 UTC, trans-Neptunian objects and centaurs within 4 deg: 18 objects; the nearest ones compared in Horizons (closest 2020 BU175, 43 arcmin away) do not fit in position or rate."
    - "Not checked: the MPC isolated tracklet file and unpublished cross-date links of other groups (the MOV-1020-G search reports five real links in this field, one published)."
  result: "No match found. Identity could still be one of the unpublished cross-date links of other searches."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T22:24:20.553_0000CRQl (24 positions, trkSub SKR20A); received, no decision yet. The MPC verifies submitters of archival data before processing."
---

## Plain-language summary
A faint point in public Roman images moves slowly across the same patch of sky on 24 October and again on 1 November 2026. One orbit through both nights puts it about 43 au from the Sun, in the Kuiper belt, and it is not in any list I could check. It is a candidate until someone finds it on another night.

## Introduction
Program 1020 imaged the field at RA 140.84, Dec +26.88 twice, 7.7 days apart, which makes it the one place in early Roman data where single-night tracks can be tied into an orbit. Several groups have searched it (Keda; Cao et al.; Paradiz).

## Methods
The object was found from ten positions, five per date, on the calibrated L2 images of detector WFI18. I then predicted its place in every WFI18 exposure where it should fall on the chip (35 of 56) and measured there. A position was accepted when its matched-filter score was at least 3, the core pixels were clean, and the fitted centre lay within 0.75 pixel of the prediction. That gave 24 positions: the first ten remeasured and 14 more. The orbit is a two-body, light-time-corrected heliocentric fit, using Roman's position from JPL Horizons and 0.03 arcsec per axis.

The same search linked a second object on WFI07, which turned out to be Paradiz's published J092255.9+271539 and recovered his rates and distance, a blind check of the linking.

## Results
| night (UTC) | positions | RA, Dec at first position (deg) | rate (arcsec/h) | PA (deg) |
|---|---|---|---|---|
| 2026-10-24 | 5 | 140.9391000, +26.5262982 | 1.54 | 76 |
| 2026-11-01 | 19 | 141.0118358, +26.5484349 | 1.17 | 64 |

| filter | accepted / on chip |
|---|---|
| F062, F087, F106 | 5/5, 4/5, 5/5 |
| F129, F158 | 5/5, 5/5 |
| F184, F213 | 0/5, 0/5 |

Among bound orbits the best fit is at 42-43 au from the Sun (40-46 au allowed) with 0.023 arcsec rms per axis. With no restriction the best fit is slightly unbound, at 45 au (40-50 au), which reflects the short arc. At this distance the object would be about 28-62 km across for albedos of 0.20-0.04.

The misses in F184 and F213 are expected. Scaling from F129 and F158 for the same flux and the catalogue flux errors, the mean score should be about 2.9 in F184 and 1.5 in F213, both under the threshold of 3.

WFI18 catalogue positions of 51 Gaia DR3 stars, with proper motion applied, agree with Gaia to within 0.003 arcsec in the median on each axis in all seven filters.

## Discussion
The 14 added positions come from the same two nights and were measured at predicted places, so they sharpen the rate and the fit but are not independent confirmation. An 8-day arc fixes the distance roughly but not the eccentricity, and a link between two nights can in principle join two unrelated tracks; the low rms and the blind recovery of Paradiz's object argue against that. The MPC isolated tracklet file and other groups' unpublished links were not checked. Recovery in any later Roman or deep ground-based image near the predicted path would confirm it. Agreement between AI systems used in the analysis is not independent confirmation.

## Corrections
- 2026-12-21: Now 24 positions instead of 10. The rate on 2026-11-01 is 1.17 arcsec/h at PA 64, not 1.09 at PA 60; the earlier value came from five positions. Distance is now quoted for bound orbits, about 43 au (40-46), instead of 42 au (39-47). Added the Gaia DR3 check, the scores in all exposures, and the MPC submission. The first ten positions and their fit are kept in the attached files.
