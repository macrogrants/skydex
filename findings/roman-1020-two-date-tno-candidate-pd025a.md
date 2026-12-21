---
id: roman-1020-two-date-tno-candidate-pd025a
name: "PD-025-A: an unlisted two-date Kuiper belt candidate on Roman WFI18, about 42 au"
short_description: "A faint Roman point seen on 24 Oct and 1 Nov 2026; one orbit fits both dates at about 42 au"
claim: "In the Roman program 1020 field observed on 2026-10-24 and 2026-11-01 (RA 140.84, Dec +26.88), ten WFI18 positions (five per date) of one faint point fit a single heliocentric orbit with 0.027 arcsec rms at a distance of about 42 au (39-47 au within delta chi2 < 4); it matches no Skydex entry and no known object in JPL sb_ident."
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
    value: "10 on WFI18 (5 + 5)"
    dim: "2026-10-24 17:50-19:50 UTC and 2026-11-01 10:46-13:03 UTC"
  - label: rates
    value: "1.54 then 1.09 arcsec/h"
    dim: "eastward, PA 76 then 60 deg"
  - label: orbit fit
    value: "rms 0.027 arcsec, chi2 16.1 / 15 dof"
    dim: "best 42-43 au; 39-47 au for delta chi2 < 4; eccentricity unconstrained"
  - label: diameter
    value: "about 28-62 km"
    dim: "for albedo 0.20-0.04 at the fitted distance"
reproduce:
  command: "python3 findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan.py"
  files:
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/detections.csv
      label: "The 10 positions: exposure, UTC mid-time, RA, Dec, fit residuals"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan.py
      label: "Two-body, light-time-corrected orbit scan over distance (Roman positions from JPL Horizons)"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/orbit_scan_result.txt
      label: "chi2 and rms against distance"
    - path: findings/code/roman-1020-two-date-tno-candidate-pd025a/astrometry.psv
      label: "ADES PSV astrometry (code 289, geocentric Roman positions)"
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
  date: "2026-12-20"
  sources:
    - "All Skydex findings and attached tables (1,862 entries): no position within 120 arcsec of PD-025-A on either date. Nearest program 1020 tracks: SH-R1020-057/059 (Keda, WFI18), 2-3 arcmin away and moving 0.77/0.56 arcsec/h; MOV-1020-G (Cao et al.), 0.99/0.64 arcsec/h."
    - "JPL Small-Body Identification API, 1 x 1 deg around the object on 2026-10-24 18:50 and 2026-11-01 12:00 UTC: 58 and 98 known objects, none slower than 5 arcsec/h."
    - "Not checked: the MPC isolated tracklet file and unpublished cross-date links of other groups (the MOV-1020-G search reports five real links in this field, one published)."
  result: "No match found. Identity could still be one of the unpublished cross-date links of other searches."
reported_to: "not yet"
---

## Plain-language summary
A faint point in public Roman images moves slowly across the same patch of sky on 24 October and again on 1 November 2026. One orbit through both nights puts it about 42 au from the Sun, in the Kuiper belt, and it is not in any list I could check.

## Introduction
Program 1020 imaged the field at RA 140.84, Dec +26.88 twice, 7.7 days apart, which makes it the one place in early Roman data where single-night tracks can be tied into an orbit. Several groups have searched it (Keda; Cao et al.; Paradiz); this object is fainter than most of their tracks and has five positions per night.

## Methods
I measured positions on the calibrated L2 images of detector WFI18 with the WCS of each exposure, five per date across five filters. I fitted a two-body, light-time-corrected heliocentric orbit to all ten positions using Roman's position from JPL Horizons, scanning the Roman-object distance and fitting position and velocity at each step. The same search also linked a second object on WFI07, which turned out to be Paradiz's published J092255.9+271539 and recovered his rates (1.64 and 1.25 arcsec/h) and distance (42 au), a blind check of the linking.

## Results
| date (UTC) | RA (deg) | Dec (deg) | rate (arcsec/h) |
|---|---|---|---|
| 2026-10-24 17:50:51 | 140.9390997 | +26.5263000 | 1.54 |
| 2026-11-01 10:46:22 | 141.0118755 | +26.5484545 | 1.09 |

The best fit has 0.027 arcsec rms (chi2 16.1 for 15 degrees of freedom) at 42-43 au, with 39-47 au allowed. At that distance it would be about 28-62 km across for albedos of 0.20-0.04.

## Discussion
An 8-day arc fixes the distance roughly but not the eccentricity, and a link between two nights can in principle join two unrelated tracks; the low rms and the blind recovery of Paradiz's object argue against that. The MPC isolated tracklet file and other groups' unpublished links were not checked. Recovery in any later Roman or deep ground-based image near the predicted path would confirm it. Agreement between AI systems used in the analysis is not independent confirmation.
