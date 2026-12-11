---
id: rubin-alerce-cap25a
name: CAP25A
short_description: "Faint icy body between Uranus and Neptune, found by linking public Rubin alerts"
claim: "Candidate outer Solar System object CAP25A, linked from 8 public Vera C. Rubin (X05) difference-image alerts on 3 nights (17.0 d arc) served by ALeRCE; about 25 AU from the Sun, inclination about 7 deg, r-band 22.8; it matches no designated object, and its orbit is short-arc and unconfirmed."
claim_type: new discovery
status: candidate
kind: centaur-tno-candidate
moving: true
discoverer: "Aziz Can Yazici (@azizcanyazici), with Claude (Anthropic)"
discovered_date: "2026-12-10"
viewer: solar-orbit
images:
  crosshair: false
  cutouts:
    - src: findings/assets/rubin-alerce-cap25a/sci_2026-06-27_z.webp
      label: "Rubin z-band science stamp · 2026-06-27 06:26 UTC"
      crosshair: [0.50, 0.50]
    - src: findings/assets/rubin-alerce-cap25a/template_2026-06-27_z.webp
      label: "Rubin z-band template, same position and stretch (object absent)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/rubin-alerce-cap25a/sci_2026-07-07_i.webp
      label: "Rubin i-band science stamp · 2026-07-07 07:47 UTC"
      crosshair: [0.50, 0.50]
    - src: findings/assets/rubin-alerce-cap25a/sci_2026-07-14_r.webp
      label: "Rubin r-band science stamp · 2026-07-14 05:17 UTC"
      crosshair: [0.50, 0.50]
  cutout_label: "Vera C. Rubin (X05) alert stamps · 4\" FOV (N up, E left)"
  fov_arcsec: 4
  scale_label: '1" (~17,600 km at 24.2 AU)'
coords:
  ra_deg: 314.180512587
  dec_deg: -17.191569626
  epoch_mjd: 61218.268622
identifiers:
  - CAP25A
summary_rows:
  - label: distance & orbit
    value: "r ~ 25 AU (two codes: 25.1, 25.6) · i ~ 7 deg"
    dim: "a, e unconstrained (Find_Orb: a 29.9 +/- 8.9 AU, e 0.31 +/- 0.24)"
  - label: detections
    value: "8 in r, i, z on 3 nights · 16.98 d arc"
    dim: "detected in 8 of 8 visits that covered the position · RMS 0.030\""
  - label: brightness & size
    value: "r 22.82 · i 22.33 · z 22.21 · H_r ~ 8.9"
    dim: "roughly 60-100 km for albedo 0.04-0.10"
  - label: novelty checks
    value: "MPChecker · SkyBoT · JPL SB-ident · MPC Distant.txt · MPC ITF · Skydex"
    dim: "2026-12-10 · no designated match · each service returned a known control object"
viewer_data:
  export_pill: "CAP25A · r ~ 25 AU · i ~ 7 deg · Rubin alerts 2026 · candidate"
  el:
    a: 29.8768856
    e: 0.3119544
    i: 7.56397
    node: 130.95140
    peri: 259.51799
    M0: 313.33012987
    n: 0.00603533
    epoch: 2461235.5
  obs_jd:
    - 2461218.768622
    - 2461218.796887
    - 2461228.824749
    - 2461228.825675
    - 2461228.850597
    - 2461228.851566
    - 2461235.720608
    - 2461235.746501
reproduce:
  command: "python3 findings/code/rubin-alerce-cap25a/verify.py"
  files:
    - path: findings/code/rubin-alerce-cap25a/CAP25A_X05_Rubin.ades.psv
      label: "ADES PSV: the 8 Rubin (X05) alert detections; passes the IAU ADES validator"
    - path: findings/code/rubin-alerce-cap25a/CAP25A_mpc80.txt
      label: "MPC 80-column version of the same astrometry (input to Find_Orb)"
    - path: findings/code/rubin-alerce-cap25a/CAP25A_findorb_elements.txt
      label: "Find_Orb (online service) elements and uncertainties"
    - path: findings/code/rubin-alerce-cap25a/orbits.json
      label: "Our fitted barycentric elements, epochs and median magnitudes"
    - path: findings/code/rubin-alerce-cap25a/stamp_checks.json
      label: "Aperture fluxes in the science, template and difference stamps of all 8 detections"
    - path: findings/code/rubin-alerce-cap25a/track_search.json
      label: "Search for other alert detections along the fitted track (nights imaged, matches, chance expectation)"
    - path: findings/code/rubin-alerce-cap25a/verify.py
      label: "Standalone check of the ADES file (counts, nights, sky motion); no dependencies"
    - path: findings/code/rubin-alerce-cap25a/tap.py
      label: "ALeRCE TAP async client"
    - path: findings/code/rubin-alerce-cap25a/tap_all.py
      label: "Harvest of all single-night Rubin DIA detections (13 ADQL queries)"
    - path: findings/code/rubin-alerce-cap25a/tap_data.py
      label: "Loader for the harvested detections"
    - path: findings/code/rubin-alerce-cap25a/tap_link_all.py
      label: "Intra-night tracklets, cross-night pairing over a distance grid, triple orbit fits; CONTROL=1 runs the reversed-motion control"
    - path: findings/code/rubin-alerce-cap25a/pairs.py
      label: "Tracklet pair finder (barycentric transform at trial distance)"
    - path: findings/code/rubin-alerce-cap25a/orbfit.py
      label: "Barycentric Kepler orbit fitter with topocentric observer and light-time"
    - path: findings/code/rubin-alerce-cap25a/common.py
      label: "Shared vector helpers"
    - path: findings/code/rubin-alerce-cap25a/known.py
      label: "Propagation and matching of MPC Distant.txt objects"
    - path: findings/code/rubin-alerce-cap25a/tapall_report.py
      label: "Grouping of linked triples and known-object match"
    - path: findings/code/rubin-alerce-cap25a/skydex_prep.py
      label: "Refit on all detections, full elements, JPL and ITF checks"
    - path: findings/code/rubin-alerce-cap25a/skydex_build.py
      label: "Writes the ADES file and orbits.json"
    - path: findings/code/rubin-alerce-cap25a/skydex_mpc80.py
      label: "ADES to MPC 80-column converter"
    - path: findings/code/rubin-alerce-cap25a/skydex_cutouts.py
      label: "Fetches Rubin alert stamps, writes the cutouts and stamp_checks.json"
    - path: findings/code/rubin-alerce-cap25a/skydex_track.py
      label: "Track search for other detections"
    - path: findings/code/rubin-alerce-cap25a/skydex_checks.py
      label: "MPChecker and SkyBoT lookups with a known-object control"
  repo: null
  data_inputs: "ALeRCE TAP service (https://tap.alerce.online/tap), tables alerce_tap.detection, alerce_tap.object and alerce_tap.lsst_detection, sid = 1 (Rubin DIA sources), objects with deltamjd < 1 d, MJD 60973-61384; Rubin alert stamps through the ALeRCE stamps API; MPC Distant.txt and itf.txt.gz"
credit:
  observed_by: "Vera C. Rubin Observatory LSST Operations Team (X05)"
  measured_by: "Vera C. Rubin Observatory Alert Production Pipeline; alerts served by the ALeRCE broker"
  found_by: "Aziz Can Yazici (@azizcanyazici), with Claude (Anthropic)"
data:
  survey: "Vera C. Rubin Observatory alert stream via ALeRCE"
  release: "ALeRCE TAP and stamps API, queried 2026-12-10"
  usage_rules: "Public Rubin alert data (astrometry, photometry and 30x30 pixel alert stamps)"
known_check:
  date: "2026-12-10"
  sources:
    - "MPC MPChecker, 15 arcmin radius, V limit 26, observer X05, at the first-detection epoch (about 1.6 million orbits checked)"
    - "IMCCE SkyBoT cone search, 15 arcmin radius, observer X05, at the first-detection epoch"
    - "JPL Small-Body Identification API, asteroids and comets, 1 deg box at the first-detection epoch, observer X05"
    - "MPC Distant.txt (downloaded 2026-12-10), propagated to the epoch"
    - "MPC Isolated Tracklet File (downloaded 2026-12-09)"
    - "All ADES files in the Skydex repository (2,158 observations) plus the Skydex checker's internal 2 deg dedup (checker at commit e6e46ca)"
  result: "No designated object matches. MPChecker lists 16 objects within 15 arcmin, all main-belt asteroids, the nearest 5.4 arcmin away and none with matching motion. SkyBoT's nearest is 329 arcsec away. In the JPL 1 deg box the only slow mover is 2025 MW351, 1694 arcsec away at 40.7 AU, which the same run recovered separately. None of the 8 detections is in the MPC ITF. Lookup control: the same MPChecker and SkyBoT queries at the position of the known object 2025 MW348 returned it at 0.2 arcmin and 8.9 arcsec. SkyBoT did not return 2026 NZ5, a 2026 designation, so SkyBoT alone would miss very recent objects."
reported_to: "not yet"
---

## Evidence

CAP25A comes out of a blind run over the whole public Rubin alert stream available through ALeRCE (153 nights, 5.03 million single-night difference-image detections).

- **Method.** Detections on the same night within 14 arcsec, more than 11.5 minutes apart and moving at most 5.5 arcsec/h form tracklets (37,915). Tracklets on different nights are paired after a barycentric transform at each of 230 trial distances from 22 to 2,090 AU. Triangles of mutually consistent pairs on three distinct nights are fitted with a full Kepler orbit and kept if the RMS is below 0.2 arcsec.
- **Blind known-object recovery.** The run linked 55 objects. 46 match designated objects in MPC Distant.txt. For 43 of the 46 the fitted distance agrees with the catalogued one to within 2 AU; the other three (2026 DN64, 2026 DH65, 2025 LY2) have 3- or 4-night arcs and differ by roughly 2 to 5 AU (comparing our barycentric distance with the catalogue's observer distance, allowing about 1 AU for the offset). Six of the 46 lie more than 30 arcsec (up to 133 arcsec) from the catalogue prediction; these are 2025 designations with short catalogue arcs, matched on position only. Three more of the 55 are objects already published on Skydex from the same Rubin detections: ELS25A, XMM38A and VRG52A. We did not know about those entries when the run was made.
- **Control.** The same linker was rerun with every tracklet's intra-night motion reversed (end positions swapped, times kept), which no real object can survive. Real data: 3,412 pairs, 26,865 triangles, 26,550 accepted triples, 55 objects. Control: 355 pairs, 3 triangles, 0 accepted triples. The control was added after the candidate was selected, not before.
- **Timing and completeness.** Well-observed known objects land 0.03 to 0.2 arcsec from their catalogue ephemerides, so the TAI-to-UTC conversion and time stamps are right at that level. No harvest query reached the 1,000,000-row limit (largest 583,332 rows), and the row total (5,030,670) equals the sum of per-object detection counts from a separate aggregate query.
- **Detections.** 8 detections on 3 nights (2026-06-27, 07-07, 07-14 UTC) in r, i and z. Signal-to-noise 13.5 to 20, Rubin reliability score 0.99 to 1.00. Each night has its own tracklet moving in the same direction at 3.8 to 4.2 arcsec/h (retrograde). Brightness is consistent between nights (i-band 22.28 to 22.41 on all three).
- **One orbit fits all eight positions** with RMS 0.030 arcsec in our code and a mean residual of 0.09 arcsec in Find_Orb.
- **Pixels.** In all 8 alert stamps there is a point source at the stamp centre in the science and difference images (11 to 17 sigma in a 1.2 arcsec box) and nothing in the template at the same place (-1.8 to +1.0 sigma). No star or galaxy sits under any of the eight positions.
- **Present every time it could have been seen.** Across 45 days either side of the arc, Rubin produced difference-image sources within about 1 arcmin of the predicted position on exactly three nights, in 8 visits. The object is detected in all 8. No other alert detection lies within 1 arcsec of the track, and the local source density predicts 0.001 chance matches.

## Measured

Full astrometry and photometry are in the ADES file. Times are UTC (Rubin TAI minus 37 s). Positions are the alert values, unrounded to 9 decimals, with the alert's own position errors. Magnitudes are AB PSF magnitudes from the difference-image flux. The ADES file passes the IAU ADES validator (`iau-ades` 0.1.3: PSV converted to XML, then `valsubmit` and `valgeneral`).

| | UTC | RA (deg) | Dec (deg) |
|---|---|---|---|
| First detection | 2026-06-27 06:26:49 | 314.18051 | -17.19157 |
| Last detection | 2026-07-14 05:54:57 | 313.73421 | -17.33242 |

Median magnitudes: r 22.82 (1 detection), i 22.33 (4), z 22.21 (3).

## Inferred

The orbit was fitted with two independent codes: our barycentric Kepler fitter and Find_Orb (Project Pluto online service, run on the attached 80-column file). Elements are ecliptic J2000. The viewer shows the Find_Orb nominal orbit.

| Code | Observer distance (AU) | a (AU) | e | i (deg) | q (AU) |
|---|---|---|---|---|---|
| ours | 24.2 | 101 | 0.84 | 6.9 | 16.5 |
| Find_Orb | 24.7 | 29.9 +/- 8.9 | 0.31 +/- 0.24 | 7.6 +/- 0.7 | 20.6 +/- 3.6 |

- The two codes agree on distance (about 25 AU from the Sun) and inclination (about 7 deg). They do not agree on a, e or q, which a 17-day arc does not constrain. Our own a = 101 AU, e = 0.84 is an extreme of the allowed range and should not be quoted. Our formal distance error (1.2 AU) should not be relied on either; the two codes differ by 0.4 AU.
- The two codes' ephemerides agree to 0.11 arcsec inside the arc.
- H_r = 8.9 from H = m - 5 log10(r * delta) with our distances and no phase correction; Find_Orb gives H = 8.5. Diameter roughly 60 to 100 km for albedo 0.04 to 0.10, assuming H_V = H_r + 0.2.

## Confidence

Judgment calls, not computed probabilities. Expected false links: the reversed-motion control gave 0 against 55 real links, which bounds the false-link rate only at the few-percent level, not at 1 in 1,000.

- That it is a real moving object: high. Three nights each show a tracklet with the same motion and brightness, one orbit fits them in two codes, the pixels show a source that is absent from the template, and it was detected every time the position was imaged.
- That it is undesignated: high for the catalogues checked.
- That it is at about 25 AU with low inclination: moderate. Both codes agree, but on 3 nights only.
- That the orbit is right beyond the observed arc: low. It has not been confirmed in data from another telescope or another opposition.

## Left out

- **A second object from the same run, VIR17A, is not claimed.** It has 212 Rubin detections on 6 nights (2026-02-20 to 02-27) fitted by one orbit at about 17.5 AU, and part of it is in the MPC ITF as Rubin tracklet RL00URK. But on 2026-02-19, one day before its arc, its predicted position fell on a detector in 78 visits and it was detected in none, which we could not explain. We are holding it back until that is understood.
- Four other three- or four-night links from the same run (near RA 150.8-151.1, Dec +3.3 and RA 187.6, Dec +7.6 to +8.0) have median reliability scores of 0.16 to 0.26 and arcs of 4 to 5 days. They are not claimed.
- Three two-night movers near RA 308-318, Dec -18 to -21 did not gain a third night and are not claimed.
- A separate search for slow movers at 150 to 2,500 AU over the same data produced 47 four-night orbit fits. None reappeared on any other night covering its field, so all were treated as chance alignments.

## Open questions

- **The hold-out test is weak.** Fitting only the first two nights and predicting the third (6.9 d later) misses by 5.0 arcsec. Two nights alone give a distance of 24 +/- 10 AU, so the miss is within that fit's own uncertainty, but it means the third night is doing real work in the orbit and there is no independent night left to test it.
- Precovery or recovery in DECam, HSC or later Rubin visits would fix a and e and test the orbit in independent data. Find_Orb's 1-sigma ephemeris uncertainty is about 0.4 arcsec inside the arc and will grow quickly outside it.
- Rubin did not image this position on any other night within 45 days, so there is no non-detection to test the orbit against either.

## Reproduce

Code is in `findings/code/rubin-alerce-cap25a/`.

1. `python3 tap_all.py` pulls the detections through the ALeRCE TAP service (about 80 minutes).
2. `python3 tap_link_all.py` then `python3 tapall_report.py` builds tracklets, links them and matches known objects. `CONTROL=1 python3 tap_link_all.py` runs the reversed-motion control.
3. `python3 skydex_prep.py` refits the object on all detections and runs the JPL and ITF checks; `python3 skydex_build.py` writes the ADES file and `orbits.json`.
4. `python3 skydex_mpc80.py` writes the 80-column file that was pasted into the Find_Orb online service.
5. `python3 skydex_cutouts.py` fetches the alert stamps and writes the cutouts and `stamp_checks.json`; `python3 skydex_track.py` runs the track search.
6. `python3 skydex_checks.py` runs the MPChecker and SkyBoT lookups and the known-object control.

The scripts expect to be run from a working directory with `code/` and `data/` folders and need numpy, scipy, pandas, pyerfa, astropy, requests, Pillow and the `alerce` client. `verify.py` runs on its own against the attached ADES file.

## Corrections

None yet.
