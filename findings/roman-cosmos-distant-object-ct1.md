---
id: roman-cosmos-distant-object-ct1
name: Roman COSMOS distant moving object candidate (CT1)
short_description: "Faint moving object about 36 au from the Sun, caught by Roman on two nights 26 days apart"
claim: "Candidate: an uncatalogued Solar System object 31 to 44 au from the Sun, detected 12 times in public Roman WFI images of the COSMOS field on 2026-11-12 and 2026-12-08 at about AB 24.5 (F062); it matches no known object as seen from Roman, and its orbit class is not established."
claim_type: new discovery
status: candidate
kind: distant-solar-system-object-candidate
moving: true
discoverer: "@pmcao"
discovered_date: "2026-12-11"
viewer: solar-orbit
images:
  cutouts:
    - src: findings/assets/roman-cosmos-distant-object-ct1/nov12_f062.webp
      label: "2026-11-12 01:05 UT · F062 (mean of 2 exposures, N up, E left)"
      crosshair: [0.508, 0.491]
    - src: findings/assets/roman-cosmos-distant-object-ct1/nov12_f158.webp
      label: "2026-11-12 01:20 UT · F158 (same sky position; the object has moved)"
      crosshair: [0.469, 0.538]
    - src: findings/assets/roman-cosmos-distant-object-ct1/nov12pos_dec08_f158.webp
      label: "Same sky position on 2026-12-08 · F158 (median of 4): empty"
      crosshair: [0.5, 0.5]
    - src: findings/assets/roman-cosmos-distant-object-ct1/e2_f158.webp
      label: "2026-12-08 position as seen on 2026-11-12 · F158 (median of 4): empty"
      crosshair: [0.5, 0.5]
    - src: findings/assets/roman-cosmos-distant-object-ct1/e3_f062.webp
      label: "2026-12-08 02:57 UT · F062 (median of 4 exposures)"
      crosshair: [0.493, 0.494]
    - src: findings/assets/roman-cosmos-distant-object-ct1/e3_f158.webp
      label: "2026-12-08 03:04 UT · F158 (median of 4 exposures)"
      crosshair: [0.505, 0.508]
  fov_arcsec: 6.7
  scale_label: '1" (9 Roman pixels)'
coords:
  ra_deg: 150.221353
  dec_deg: 2.372778
  epoch_mjd: 61382.1254
identifiers:
  - "Roman program 1049 COSMOS moving object CT1"
  - "ICRS 150.221353 +2.372778 at MJD UTC 61382.1254 (as seen from Roman)"
  - "ICRS 150.192453 +2.556255 at MJD UTC 61356.0505 (as seen from Roman)"
summary_rows:
  - label: detections
    value: "12 Roman positions on 2 nights"
    dim: "4 on 2026-11-12, 8 on 2026-12-08; F062 and F158; 26.1 d arc"
  - label: motion
    value: "1.72 arcsec/h (11-12) · 1.03 arcsec/h (12-08)"
    dim: "(+1.08, -1.33) then (-0.70, -0.75) arcsec/h east, north"
  - label: distance from the Sun
    value: "36.4 au (31.3 to 43.7)"
    dim: "Roman only, bound orbits, delta chi2 <= 9"
  - label: inclination
    value: "25 deg (16 to 33)"
    dim: "semi-major axis and eccentricity not constrained"
  - label: brightness
    value: "F062 AB 24.4-24.6 · F158 AB 23.9-24.0"
    dim: "forced photometry, both nights"
  - label: known-object check
    value: "no match from Roman's position"
    dim: "JPL SB-ident with Roman as observer; 52 short-arc distant objects tested"
viewer_data:
  export_pill: "36 au candidate · 12 Roman detections over 26 days"
  default_r_au: 36.4
  dots:
    - [150.192453, 2.556255, 36.4]
    - [150.221353, 2.372778, 36.4]
reproduce:
  command: "sh findings/code/roman-cosmos-distant-object-ct1/run_ct1.sh"
  files:
    - path: findings/code/roman-cosmos-distant-object-ct1/astrometry.csv
      label: The 12 Roman positions with times, errors, fluxes and Roman's barycentric position
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_orbit.txt
      label: Roman-only orbit fit, allowed ranges, predictions and the short-arc linkage census
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_independent_fit.txt
      label: Independent ranging fit (second implementation)
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_withX05_orbit.txt
      label: The same fit with the one possible Rubin alert added (kept separate)
    - path: findings/code/roman-cosmos-distant-object-ct1/l2_known_objects_CT1.txt
      label: Known-object check from Roman's position, with positive controls
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_linkage_named.csv
      label: Linkage test against five short-arc Rubin objects and the control
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_linkage_longarc.csv
      label: Linkage census of 52 short-arc distant objects within 6 degrees
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_itf.txt
      label: Minor Planet Center isolated-tracklet file check
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_skydex_neighbours.txt
      label: Allowed orbits propagated to the dates of nearby Skydex moving objects and a ZTF alert
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_recovery_tolerances.txt
      label: Second-epoch search rules written before the search, with dated amendments
    - path: findings/code/roman-cosmos-distant-object-ct1/search_CT1_E2_summary.csv
      label: Second-epoch search, real versus five control regions
    - path: findings/code/roman-cosmos-distant-object-ct1/search_CT1_E2_rotcontrols_summary.csv
      label: Match cost in 17 further rotated control runs (defined after the result)
    - path: findings/code/roman-cosmos-distant-object-ct1/CT1_E2_forced_summary.csv
      label: Forced photometry at the 2026-11-12 position on all three dates
    - path: findings/code/roman-cosmos-distant-object-ct1/family_CT1_by_distance.csv
      label: Predicted search region and coverage versus assumed distance
    - path: findings/code/roman-cosmos-distant-object-ct1/motion_CT1.txt
      label: Rate fit on 2026-12-08, all filters and per filter
    - path: findings/code/roman-cosmos-distant-object-ct1/ct1_lsst_match.json
      label: Rubin alert cross-match along the parallax track
    - path: findings/code/roman-cosmos-distant-object-ct1/run_ct1.sh
      label: Command sequence
    - path: findings/code/roman-cosmos-distant-object-ct1/l2lib.py
      label: Roman spacecraft state from file metadata; JPL queries with Roman as observer
    - path: findings/code/roman-cosmos-distant-object-ct1/orbfit.py
      label: N-body orbit propagation and fitting
    - path: findings/code/roman-cosmos-distant-object-ct1/24_l2_known_objects.py
      label: Known-object check from Roman's position
    - path: findings/code/roman-cosmos-distant-object-ct1/28_ct1_family.py
      label: Orbit family from the 2026-12-08 arc and predicted regions
    - path: findings/code/roman-cosmos-distant-object-ct1/29_ct1_search.py
      label: Tracklet search at the other epochs, with controls and injections
    - path: findings/code/roman-cosmos-distant-object-ct1/30_ct1_family_control.py
      label: Propagation and orbit-match controls on known objects
    - path: findings/code/roman-cosmos-distant-object-ct1/31_known_in_epochs.py
      label: Known objects per epoch as seen from Roman
    - path: findings/code/roman-cosmos-distant-object-ct1/31b_fetch_mpc.py
      label: Fetch published astrometry from the Minor Planet Center
    - path: findings/code/roman-cosmos-distant-object-ct1/32_linkage.py
      label: Linkage test against a known short-arc object
    - path: findings/code/roman-cosmos-distant-object-ct1/34_ct1_orbit.py
      label: Orbit fit and ranging
    - path: findings/code/roman-cosmos-distant-object-ct1/35_ct1_itf.py
      label: Isolated-tracklet file scan
    - path: findings/code/roman-cosmos-distant-object-ct1/36_ct1_summary.py
      label: Summary tables
    - path: findings/code/roman-cosmos-distant-object-ct1/37_ct1_ephemeris.py
      label: Predicted ground-based positions
    - path: findings/code/roman-cosmos-distant-object-ct1/38_ct1_skydex_neighbours.py
      label: Check against nearby Skydex moving objects
    - path: findings/code/roman-cosmos-distant-object-ct1/39_ct1_independent_fit.py
      label: Independent ranging fit, sharing no code with orbfit.py
    - path: findings/code/roman-cosmos-distant-object-ct1/20_moving_object.py
      label: Linear rate fit
    - path: findings/code/roman-cosmos-distant-object-ct1/40_skydex_ct1_assets.py
      label: Cutouts and astrometry table for this page
  repo: null
  data_inputs: "Roman WFI program 1049 (RAPID CAR-198 Implementation), L2 calibrated images and L4 per-exposure catalogues for 2026-10-24, 2026-11-12 and 2026-12-08, public bucket s3://stpubdata/roman/public/1049/ (anonymous HTTPS), as listed on 2026-12-11. Published astrometry of known objects from the Minor Planet Center; ephemerides from JPL Horizons and SB-ident."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson); data processed and served by the Roman Science Operations Center at STScI (MAST)"
  measured_by: "@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products"
  found_by: "@pmcao, with Claude (AI agents)"
data:
  survey: "Roman Space Telescope WFI commissioning data, program 1049 (COSMOS field)"
  release: "First public commissioning release (file metadata dated 2026-12-05, calibration software version 1.2.0); bucket listing of 2026-12-11"
  usage_rules: "Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images."
known_check:
  date: "2026-12-11"
  sources:
    - "JPL SB-ident with Roman as the observer (heliocentric observer vector from the file metadata), 2026-12-08: 347 known objects in a 2 degree box, none within 60 arcsec; nearest with a similar rate is 535021 (2014 WL509), 1839 arcsec away"
    - "JPL SB-ident with Roman as the observer, 0.15 degree radius at both epochs: no slow-moving known object; nearest on 2026-11-12 is 410636 (2008 RY51), 23 arcsec away and moving 24 arcsec/h"
    - "Linkage test with Minor Planet Center astrometry: 2026 BB15, 2026 BD15, 2026 DP64, 2026 EW138 and 2026 DS78 excluded (their 3 sigma regions are 2601 to 4049 arcsec from the candidate)"
    - "All 52 short-arc distant objects in the JPL database within 6 degrees (q > 4.5 au, arc < 500 d): 50 excluded outright; 1999 DG8 and 2019 EB5 excluded only by a local fit"
    - "Minor Planet Center isolated-tracklet file, observations since 2025-01 near the field (49,508): none in the predicted region; nearest 609 arcsec from it"
    - "Skydex position index (commit 0a06bb5, 359 findings): no entry within 60 arcsec of either position; nothing else within 2 degrees except the entries listed next and two unrelated fixed sources"
    - "Other moving objects on Skydex in this field: decam-cosmos-kbo1 (2013), jwst-cosmos-web-47-moving-object (2023) and jwst-cosmos-web-75-moving-object (2024) lie 15 to 24 arcmin away on the sky, but every allowed orbit puts this object 16.8, 5.9 and 5.1 degrees or more from them at their dates"
    - "IMCCE SkyBoT (geocentric, run by the Skydex checker): 2018 NT22, 881212 (2015 DS295), 876088 (2007 RJ2) and 2019 SE91 at 196 to 379 arcsec; all main-belt asteroids moving 15 to 42 arcsec/h, and three of them are detected in the same Roman exposures at their own predicted positions"
    - "ALeRCE/ZTF (run by the Skydex checker): ZTF19aacxqmk, one detection on 2019-01-10, 1.3 arcsec from the 2026-12-08 position; every allowed orbit puts this object 10.8 degrees or more away on that date, and the Roman images show no fixed source there"
    - "NOT CHECKED: isolated-tracklet data before 2025; unpublished survey data"
    - "Limits of this check: Roman is 0.0079 au from Earth, so geocentric lookups are wrong by about 44 arcsec at this distance and by hundreds of arcsec for main-belt asteroids; all lookups above used Roman's position"
  result: "No known object matches. The check was validated on asteroid 2008 XX28 (predicted from Roman to under 0.2 arcsec; the geocentric prediction is 263 arcsec off) and on 29 known asteroids in the same exposures (median offset 0.08 arcsec)."
reported_to: "not yet"
---

## Evidence
- **Found by a blind search.** A two-filter appear/disappear search of the three program-1049 visits to COSMOS, with cuts written down beforehand and later amendments dated, left one object after the bright-star and large-object vetoes: a point source present in all eight exposures on 2026-12-08 and absent on 2026-10-24 and 2026-11-12. It survives in both real comparisons (12-08 against each earlier visit). The same final selection left 0 survivors in 12 scrambled-epoch and 6 same-epoch control runs (2 and 1 before the amendments).
- **It moves.** Over 12.9 minutes on 2026-12-08 the position shifts by 0.22 arcsec: (-0.698 ± 0.055, -0.752 ± 0.055) arcsec/h east and north, chi-square 2.5 and 2.4 for 6 degrees of freedom each. Each filter alone gives the same rate (F062 1.09 ± 0.18, F158 1.11 ± 0.17 arcsec/h), so this is not a colour-dependent centroid offset. The eight positions come from two detectors.
- **Second epoch.** Bound orbits consistent with the 2026-12-08 position and rate were propagated to 2026-11-12, and the per-exposure catalogues were searched along the predicted region for moving sources whose position and rate both fit one orbit. One tracklet fits: 4 detections in the 4 exposures that cover the position (2 F062, 2 F158, one detector, two pixel locations, no flags), moving (+1.08, -1.33) arcsec/h. Forced photometry there gives F062 648 ± 40 nJy and F158 984 ± 53 nJy, within 7 percent of the 2026-12-08 fluxes. Nothing is at that sky position on 2026-10-24 or 2026-12-08 (3 sigma limits AB 25.8 to 26.8).
- **Controls for the second epoch.** Counting matches alone shows no excess: 1 real match against 2, 2, 1, 3 and 5 in five control regions that the orbits do not predict. The real match differs in quality. Its match cost is 0.35 against 1.6 or more for all 55 matches in 17 further control runs (this statistic was defined after seeing the result). It is detected in every covering exposure with both fluxes matching; no match in those 17 runs has 4 or more detections with both fluxes within 25 percent, though 2 matches in the original five controls do.
- **One orbit fits both nights.** A six-parameter orbit fitted to all 12 positions (24 values) has chi-square 4.2 and rms residual 0.007 arcsec. The motion reverses between the two nights (eastward, then westward), as expected near the stationary point of a distant object.
- **Second implementation.** A separately written ranging fit that shares no code with the first (Sun and four giant planets, light-time, Roman as observer) gives the same answer: minimum chi-square 4.23 at 36 au, allowed distance from Roman 31 to 43 au and inclination 16.9 to 32.6 degrees on a 1 au grid.
- **Astrometric frame.** Catalogue-minus-Gaia offsets in the same exposures are below 0.004 arcsec.
- **Method checks.** The orbit code reproduces JPL Horizons to 0 to 2 km over 10 months at 14 to 40 au. A linkage control on 535021 (2014 WL509) using its 46 Rubin positions accepts its true Roman-epoch position and rejects 16 of 16 positions displaced by 3 to 5 arcmin.

## Measured
All positions are as seen from Roman (Sun-Earth L2, 0.0079 au from Earth), ICRS, from pipeline PSF fits. Times are mid-exposure UTC.

| UTC mid | Filter | RA (deg) | Dec (deg) | AB (PSF fit) |
|---|---|---|---|---|
| 2026-11-12 01:02:53 | F062 | 150.192405 | +2.556318 | 24.58 |
| 2026-11-12 01:08:21 | F062 | 150.192430 | +2.556279 | 24.31 |
| 2026-11-12 01:17:07 | F158 | 150.192476 | +2.556231 | 23.86 |
| 2026-11-12 01:22:35 | F158 | 150.192502 | +2.556193 | 23.98 |
| 2026-12-08 02:54:02 | F062 | 150.221377 | +2.372799 | 24.51 |
| 2026-12-08 02:55:44 | F062 | 150.221367 | +2.372798 | 24.43 |
| 2026-12-08 02:57:28 | F062 | 150.221361 | +2.372789 | 24.56 |
| 2026-12-08 02:59:13 | F062 | 150.221359 | +2.372781 | 24.50 |
| 2026-12-08 03:01:47 | F158 | 150.221351 | +2.372776 | 23.84 |
| 2026-12-08 03:03:29 | F158 | 150.221343 | +2.372767 | 24.00 |
| 2026-12-08 03:05:14 | F158 | 150.221339 | +2.372761 | 23.87 |
| 2026-12-08 03:06:59 | F158 | 150.221331 | +2.372757 | 23.94 |

- Position errors are 0.005 to 0.010 arcsec per coordinate from the catalogue; the fit adds 0.015 arcsec in quadrature.
- Forced photometry in a 0.2 arcsec radius aperture, corrected to total: 2026-11-12 F062 AB 24.37 ± 0.07, F158 23.92 ± 0.06; 2026-12-08 F062 24.55 ± 0.07, F158 23.96 ± 0.06.
- Solar elongation from Roman on 2026-12-08: 104.0 degrees; ecliptic latitude -9.2 degrees.
- 2026-10-24: the position the orbit predicts (RA 149.990, Dec +2.746) lies outside all 16 exposures of that visit, so there is no third epoch.

## Inferred
From the 12 Roman positions alone, for bound heliocentric orbits (an assumption), best fit and the range with delta chi-square of 9 or less:

| Quantity | Best | Range |
|---|---|---|
| Distance from Roman, 2026-12-08 | 36.1 au | 31.0 to 43.4 |
| Distance from the Sun | 36.4 au | 31.3 to 43.7 |
| Inclination | 25.2 deg | 16.4 to 32.9 |
| Ascending node | 310.0 deg | 296.8 to 315.8 |
| Semi-major axis | not constrained | 23 au upward |
| Eccentricity | not constrained | 0.02 to 1 |

- The object is now beyond Neptune's distance, but only 89 percent of the allowed orbits have a semi-major axis larger than Neptune's and 59 percent have perihelion inside Neptune's orbit. Roman alone does not show whether this is a trans-Neptunian object, a Centaur or a long-period comet nucleus.
- Absolute magnitude H(F062, AB) of about 8.5 to 8.7, assuming a phase slope of 0.15 mag/deg. Treating that as a visual H, the diameter would be roughly 60 to 130 km for albedos 0.2 to 0.04.
- F062 - F158 = 0.45 to 0.59 AB, a few tenths of a magnitude redder than sunlight.

**A possible Rubin detection, not used above.** The public Rubin alert stream (via ALeRCE) has one alert 4.2 hours after the Roman epoch: object 171312769488912588, MJD 61382.29731, i band 1116 ± 199 nJy (AB 23.78, S/N 5.6), RA 150.210310, Dec +2.378197, classed "bogus" by the broker's image classifier. It lies 44 arcsec from the Roman position, along the direction and at the size of the Earth-to-L2 parallax for an object 36.7 au away, and 0.87 arcsec from where the Roman-only orbit predicts the object to be as seen from Rubin. If it is the same object, the distance from Roman is 36.77 au (36.42 to 37.12), every allowed bound orbit has a semi-major axis of 39.6 au or more, and the inclination is 24.6 to 26.5 degrees. This rests on a single faint alert that is 0.7 mag brighter than the Roman F062 flux. Estimates of the chance of an unrelated alert landing there range from about 0.001 (within the orbit prediction) to 0.06 (within a looser parallax-track tolerance).

## Confidence
- A real moving object on 2026-12-08: high. Eight detections at S/N above 10 on two detectors, consistent motion in each filter, absent 26 and 45 days earlier. Judgment call.
- The 2026-11-12 tracklet is the same object: probable, not certain. The control regions produce orbit matches at a similar rate by count; the case rests on match quality, flux agreement and the two-epoch fit. Judgment call.
- Not a known object: no match in any catalogue or tracklet list that was checked, from Roman's position. Unpublished survey detections cannot be ruled out; Rubin observes this field.
- Trans-Neptunian orbit: not established.

## Left out
- The appear/disappear search that found the object recovered only 1 of 5 transients others have reported in a different Roman field, because a pipeline image flag carried by about 13 percent of catalogue rows is rejected by its quality cuts. The search is incomplete; this does not affect the detections reported here.
- The second-epoch search used per-exposure catalogues with S/N of 5 or more, not shift-and-stack on the images. Known asteroids are recovered 82 of 85 at V 23.5 or brighter, 7 of 10 at 23.5 to 24, 4 of 11 at 24 to 24.5 and 0 of 12 fainter.
- A first version of the orbit-match solver drifted to unbound orbits and rejected a known object's true position; it was fixed and the 2026-11-12 search was rerun. A long-arc control on 535021 failed for an unrelated reason and is not used.
- The displaced-position guard was not run for 2026 DS78 (742 positions).

## Open questions
- A third epoch would settle the link and the orbit. Predicted ground-based positions are in the attached files; at about r 24.5 this needs a large telescope or Rubin's own COSMOS deep-field visits.
- Is the Rubin alert the same object? Rubin forced photometry at the predicted positions on neighbouring nights would test it.
- Was it detected by Rubin in January to March 2026? The orbit puts it near RA 147.7, Dec +3.7 then, about 2.8 degrees from the COSMOS deep-field centre.
- Later Roman visits to COSMOS, if any are released, should contain it.

## Reproduce
Scripts, tables and logs are under `findings/code/roman-cosmos-distant-object-ct1/`. `run_ct1.sh` lists the commands in order; they read the public Roman bucket anonymously and query JPL and the Minor Planet Center. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, roman_datamodels, astropy and pillow.

## Corrections
None yet.
