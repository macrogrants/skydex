---
id: roman-1020-two-visit-object-52au
name: 'MOV-1020-G: a moving object seen on two dates, about 52 au away'
short_description: A faint point seen by Roman on two dates eight days apart; one orbit fits both, about 52 au from the Sun
claim: An uncatalogued point source of AB 25.6 to 26.1 moves at 0.99 and 0.64 arcsec per hour in Roman WFI program 1020 images of 2026-10-24 and 2026-11-01; the 36 positions fit a single bound orbit 52
  au from the Sun (48 to 56) with inclination 42 degrees (36 to 50) and semi-major axis above 46 au, while eccentricity is not constrained by the eight-day arc.
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidate
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: solar-orbit
images:
  cutouts:
  - src: findings/assets/roman-1020-two-visit-object-52au/v1_track.webp
    label: 2026-10-24 · stack along the track · 24 exposures, six filters
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1020-two-visit-object-52au/v1_same_sky_on_v2.webp
    label: the same sky positions on 2026-11-01 · 24 exposures, same stretch
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1020-two-visit-object-52au/v2_track.webp
    label: 2026-11-01 · stack along the track · 18 exposures, six filters
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1020-two-visit-object-52au/v2_same_sky_on_v1.webp
    label: the same sky positions on 2026-10-24 · 18 exposures, same stretch
    crosshair:
    - 0.5
    - 0.5
  cutout_label: Roman WFI · medians of calibrated-image cutouts resampled north up, east left · 9 arcsec across
  fov_arcsec: 9.0
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 140.70521
  dec_deg: 26.96975
  epoch_mjd: 61337.7876
identifiers:
- MOV-1020-G (own label)
- Roman program 1020, stare at RA 140.84 Dec +26.88, visits of 2026-10-24 and 2026-11-01
summary_rows:
- label: detections
  value: 21 on 2026-10-24, 15 on 2026-11-01
  dim: catalogue detections; arcs 2.3 and 2.4 h, 7.7 days apart
- label: motion
  value: 0.993 then 0.643 arcsec/h
  dim: as seen from Roman; 151 arcsec between the visits
- label: brightness
  value: AB 25.6 to 26.1
  dim: six filters, F062 to F184, on 2026-10-24; forced photometry
- label: distance from the Sun
  value: 52 au (48 to 56)
  dim: orbit fit, bound orbits, delta chi-squared 9
- label: inclination
  value: 42 deg (36 to 50)
  dim: same fit
- label: semi-major axis
  value: above 46 au
  dim: upper end and eccentricity not constrained
- label: fit
  value: chi-squared 28.2 for 72 values
  dim: rms 0.014 arcsec
viewer_data:
  export_pill: MOV-1020-G · Roman WFI · two visits, 7.7 days
  default_r_au: 52.0
  dots:
  - - 140.70521
    - 26.96975
    - 52.0
  - - 140.75215
    - 26.9698
    - 52.0
reproduce:
  command: sh findings/code/roman-1020-two-visit-object-52au/run_all.sh
  files:
  - path: findings/code/roman-1020-two-visit-object-52au/detections.csv
    label: 'The 36 detections: time, filter, detector, position, error, fit residual, flux, Roman heliocentric position (Horizons-consistent)'
  - path: findings/code/roman-1020-two-visit-object-52au/pixel_photometry.csv
    label: 'Forced photometry in every covering exposure: on the track and at the same sky positions on the other date'
  - path: findings/code/roman-1020-two-visit-object-52au/RULES_r141_vetting_2026-12-11.txt
    label: Pass and fail rules written before the checks, with dated amendments
  - path: findings/code/roman-1020-two-visit-object-52au/displaced_masked.txt
    label: Masked displaced-track control and reference photometry for both dates
  - path: findings/code/roman-1020-two-visit-object-52au/displaced_control.webp
    label: 'Figure: stacks on both dates and the displaced-track histograms'
  - path: findings/code/roman-1020-two-visit-object-52au/fit_r141_horizons.txt
    label: Joint orbit fit, Horizons observer positions (headline)
  - path: findings/code/roman-1020-two-visit-object-52au/fit_r141_horizons.json
    label: Same, machine-readable
  - path: findings/code/roman-1020-two-visit-object-52au/fit_r141_meta.txt
    label: Same fit with the exposure-metadata observer positions
  - path: findings/code/roman-1020-two-visit-object-52au/fit_r141_twobody.txt
    label: Same fit, two-body model
  - path: findings/code/roman-1020-two-visit-object-52au/fit_r141_rescaled.txt
    label: Same fit with the errors rescaled to the scatter within each visit
  - path: findings/code/roman-1020-two-visit-object-52au/frame_offset.txt
    label: Astrometric frame offset between the two visits from 91 common sources
  - path: findings/code/roman-1020-two-visit-object-52au/mislink_summary.txt
    label: 'Mis-link control: translated and mirrored second-date tracks'
  - path: findings/code/roman-1020-two-visit-object-52au/mislink_joint_fits.csv
    label: Joint fits of every link found, real and false
  - path: findings/code/roman-1020-two-visit-object-52au/known_checks.txt
    label: Known-object checks for both dates, with path controls
  - path: findings/code/roman-1020-two-visit-object-52au/run_all.sh
    label: Command sequence (step 11 is this object)
  - path: findings/code/roman-1020-two-visit-object-52au/make_assets.py
    label: Cutouts and tables for this page
  - path: findings/code/roman-1020-two-visit-object-52au/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-1020-two-visit-object-52au/19_r141_pixels.py
    label: Cut-outs and forced photometry from the calibrated images
  - path: findings/code/roman-1020-two-visit-object-52au/20_jointfit.py
    label: Joint orbit fit with ranging grid
  - path: findings/code/roman-1020-two-visit-object-52au/21_r141_frame.py
    label: Frame offset between visits
  - path: findings/code/roman-1020-two-visit-object-52au/22_r141_displaced.py
    label: Masked displaced-track control
  - path: findings/code/roman-1020-two-visit-object-52au/23_r141_mislink.py
    label: Mis-link control
  - path: findings/code/roman-1020-two-visit-object-52au/27_r141_mislink_fit.py
    label: Joint fits of the links
  - path: findings/code/roman-1020-two-visit-object-52au/24_r141_known.py
    label: Known-object checks
  - path: findings/code/roman-1020-two-visit-object-52au/mlib.py
    label: Search library
  - path: findings/code/roman-1020-two-visit-object-52au/l2lib.py
    label: Roman position and Roman-centred predictions
  - path: findings/code/roman-1020-two-visit-object-52au/orbfit.py
    label: N-body orbit fitting
  - path: findings/code/roman-1020-two-visit-object-52au/04_search.py
    label: Linking search that found the two tracks
  - path: findings/code/roman-1020-two-visit-object-52au/07_orbits.py
    label: Single-visit orbit ranges and the cross-visit link test
  repo: null
  data_inputs: 'Roman WFI program 1020 (CAR-168: Backgrounds), stare at RA 140.84 Dec +26.88, visits of 2026-10-24 and 2026-11-01 (28 exposures of 310 s each, seven filters): L4 per-exposure catalogues
    and L2 calibrated images and WCS files, public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. JPL Horizons vectors of the spacecraft (-211) and small-body identification;
    Minor Planet Center Distant.txt and isolated-tracklet file; IMCCE SkyBoT.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1020 ''CAR-168: Backgrounds'' (PI Thomas Barclay); data processed and served by the Roman Science Operations
    Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1020
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'JPL small-body identification with Roman as the observer (Horizons state of the spacecraft), box of 0.25 degrees, both dates (queried 22:38 and 22:39 UT): 25 and 18 known objects in the boxes, the
    slowest moving at 20 arcsec/h; none within 600 arcsec with a rate within 0.5 arcsec/h of this object'
  - 'Minor Planet Center orbit file of distant objects (Distant.txt, 9554 orbits, fetched 22:39 UT), propagated to both dates as seen from Roman: the nearest is 2020 BU175, 2895 arcsec away; none within
    0.5 degrees. Control: 131696, 523730 and 2001 ON108 are predicted 0.2 to 0.3 arcsec from where the same search detected them'
  - 'IMCCE SkyBoT cone search, geocentric, 600 arcsec, both dates (queried 22:40 UT): 7 and 6 objects, all main-belt or near-Earth with rates of 29 arcsec/h or more. Control: 131696 returned at its position'
  - 'Minor Planet Center isolated-tracklet file (fetched 20:17 UT): no observation within 3 degrees and 120 days of the visits. The allowed orbits were propagated to the 116 isolated observations of January
    to March 2026 within 3 degrees: the nearest lies 2885 arcsec from any allowed orbit'
  - 'Published Roman program 1020 search (roman-1020-kbo-candidates), which covered this stare on both dates: no published detection within 5 arcsec of the track on either date; the nearest published tracks
    are SH-R1020-054 at 208 arcsec (1.9 arcsec/h) on 2026-10-24 and SH-R1020-058 at 646 arcsec on 2026-11-01'
  - 'Skydex position index (commit f61701e, built 22:42 UT): no entry within 60 arcsec of either position'
  - 'Transient Name Server, checked through the Fink mirror (table current to 2026-12-10): no object within 30 arcsec of either position; control AT 2026amvp returned at 0.03 arcsec'
  - 'Skydex checker on the 2026-10-24 position: SIMBAD, Gaia DR3 and ALeRCE list nothing within 15 to 30 arcsec; NED lists galaxies at 6.6 arcsec and beyond, which are static; SkyBoT lists main-belt asteroids
    at 191 arcsec and beyond'
  - 'NOT CHECKED: the Minor Planet Center MPChecker; isolated tracklets from before 2026; Rubin alerts along the track'
  result: No known object and no earlier report matches either apparition in the lists checked.
reported_to: not yet
---

## Evidence
- **How it was found.** The search behind `roman-eight-distant-mover-candidates` looked for point sources moving in a straight line at 0.2 to 6 arcsec per hour in the per-exposure catalogues of Roman program 1020. One stare field, at RA 140.84, Dec +26.88, was observed twice: on 2026-10-24 and on 2026-11-01, 28 exposures of 310 s each time. The search found one track on each date that its link test paired as one object. That entry listed the pair as unfinished because a control failed on the second date. The control is redone here, and all pass and fail rules for this entry were written down before the checks were run (six dated amendments: two made after results had been seen, one while the mis-link control was running).
- **It is in the pixels on both dates.** Forced photometry on the calibrated images at the predicted position, F213 excluded: on 2026-10-24 the source is above 3 sigma in 23 of 24 exposures and above 5 sigma in 21; on 2026-11-01 in 16 of the 18 exposures that cover it, above 5 sigma in 14. The stacks along the track reach 33 and 26 sigma.
- **Nothing is there on the other date.** Each date serves as the reference image for the other. At the 2026-10-24 positions the 24 exposures of 2026-11-01 give -1.7 to 2.5 sigma, stack 1.0 sigma. At the 2026-11-01 positions the 18 covering exposures of 2026-10-24 give -2.3 to 0.9 sigma, stack -3.8 sigma (see Left out for the negative sign).
- **It moves within each visit.** With the aperture placed where the track is at the far end of the same visit (1.2 to 2.3 arcsec away on the first date, 0.9 to 1.5 on the second), the stacks give 0.4 and 1.6 sigma against 31 and 26 at the moving position. This test was added after the results above were seen.
- **Displaced-track control, redone with the static sky masked.** The stack along the track is compared with stacks along the same track displaced to 216 offsets of 0.9 to 5.3 arcsec. Offsets where the other date's images show a static source above 3 sigma are masked. On 2026-10-24: 205 clean offsets, on-track stack 30.8, highest displaced 3.8. On 2026-11-01, where bright galaxies lie about 2 arcsec from the track: 58 offsets masked, 158 clean, on-track stack 28.9, highest displaced 7.0. Without the mask 25 of the 216 offsets on 2026-11-01 exceed the on-track stack; all 25 are on the galaxies and are masked.
- **One orbit fits both dates.** A six-parameter orbit fitted to all 36 positions gives chi-squared 28.2 for 72 values and an rms of 0.014 arcsec; the mean residual of each visit is below 0.005 arcsec. The astrometric frames of the two dates agree to 0.4 milliarcsec (91 common sources).
- **Chance links.** The link test was repeated with the tracks of one date moved to 200 random sky offsets and mirrored. Tracks of 2026-10-24 against moved 2026-11-01 tracks of 8 or more detections: no chance link in 200 trials. The other way round: 4 chance links in 200 trials (0.02 per trial), all from two 7-detection tracks, none involving this object; the two that could be fitted jointly give chi-squared 256 and 304 for 24 degrees of freedom and are rejected. Unmoved, the test finds five pairs in this field, this object among them; all five fit a joint orbit with chi-squared per degree of freedom of 0.25 to 0.55.
- **Known-object paths were tested.** The same search recovered three catalogued Kuiper belt objects elsewhere in the program, and the catalogue used here predicts them 0.2 to 0.3 arcsec from where they were detected.

## Measured
Positions are at the mid-time of each visit; rates are as seen from Roman (at the Sun-Earth L2 point); errors are formal.

| | 2026-10-24 | 2026-11-01 |
|---|---|---|
| UTC mid-time of the detections | 18:54:09 | 11:45:27 |
| RA, Dec (deg, ICRS) | 140.70521, +26.96975 | 140.75215, +26.96980 |
| Rate (arcsec/h), position angle | 0.993 ± 0.007, 93.7° | 0.643 ± 0.006, 84.2° |
| Catalogue detections, arc | 21 in 2.29 h, one detector | 15 in 2.39 h, three detectors |
| Exposures above 3 sigma at pixel level | 23 of 24 | 16 of 18 |
| Mean flux, F062 to F184 (nJy) | 170 ± 5 | 156 ± 6 |
| AB F062 / F087 / F106 | 26.06 / 25.83 / 25.77 | 26.08 / 25.91 / 25.71 |
| AB F129 / F158 / F184 | 25.59 / 25.72 / 25.95 | 25.91 / 25.68 / 26.52 |

- Magnitude errors are 0.07 to 0.10 except in F184 (0.14 and 0.26). F213 gives 2.9 and 1.3 sigma and is not used.
- Between the two dates the object moved 150.6 arcsec east and 0.2 arcsec north in 7.70 days.
- Solar elongation as seen from Roman: 76 and 84 degrees. Ecliptic latitude +11.0 degrees.
- All 36 detections with times, positions, errors, residuals and Roman's position are in `detections.csv`; the pixel measurements for every exposure, including the reference positions, are in `pixel_photometry.csv`.

## Inferred
All of the following come from the joint orbit fit and assume a bound heliocentric orbit. Ranges are for a chi-squared increase of 9; the best value is the best bound orbit.

| Quantity | Best | Range |
|---|---|---|
| Distance from Roman, 2026-10-24 | 52.3 au | 48.6 to 56.4 |
| Distance from the Sun | 52.0 au | 48.4 to 56.2 |
| Inclination | 42.0 deg | 35.6 to 50.4 |
| Ascending node | 326.1 deg | 322.8 to 329.5 |
| Semi-major axis | not constrained | 46 au upward |
| Eccentricity | not constrained | 0.00 to 1 |
| Perihelion distance | not constrained | 22 to 56 au |

- **What the fit excludes.** No bound orbit nearer than 30 au from Roman fits: the best one there is worse by 870 in chi-squared. No main-belt, Hilda, Jupiter-Trojan, Centaur or retrograde orbit is among the allowed ones, even with the chi-squared increase taken up to 11.8.
- **What remains.** Two families fit equally well. Trans-Neptunian orbits of low to moderate eccentricity (below 0.6): semi-major axis 45 to 136 au, perihelion beyond 25 au, inclination 35 to 51 degrees. And very elongated orbits with eccentricity above 0.6 and semi-major axis above 69 au, up to the parabolic limit. Unbound orbits fit as well and were not explored.
- The best-fitting solution lies at the parabolic limit (eccentricity 0.998 bound, 1.003 if unbound orbits are allowed). This is not evidence for a comet-like orbit: an orbit of eccentricity 0.10 fits with a chi-squared increase of 0.4, and one of eccentricity 0.02 with an increase of 3.
- **Robustness.** The same ranges result with Roman's position taken from the exposure metadata instead of JPL Horizons (the two differ by 2.5 km), and with a two-body model instead of the N-body one. With the errors scaled down to the scatter within each visit the ranges narrow to 49.2 to 54.8 au and 37.6 to 48.7 degrees. The search's own link test, a separate two-body code, gives 52.5 au and 42.1 degrees.
- **Size.** At 52 au the brightness corresponds to an absolute magnitude near 8.5 to 9, or roughly 50 to 110 km across for an assumed albedo of 0.15 to 0.04. The albedo is not measured.

## Confidence
- A real moving source on each date: high. Detected in nearly every exposure on both dates, absent at the same sky positions on the other date, absent at the positions it has left within the same visit, and far above the masked displaced stacks. Judgment call.
- The two tracks are one object: high. One orbit fits all 36 positions with residuals at the measurement level, and the mis-link control produced no chance pairing of this quality. Judgment call.
- Beyond Neptune now: established by the fit if the orbit is bound; nothing nearer than 30 au fits.
- Orbit class: open. An eight-day arc at 52 au does not fix eccentricity or semi-major axis.
- New: no known object matches in the lists checked. The published search of the same field does not list it on either date.

## Left out
- **The negative reference stack.** At the 2026-11-01 positions the 2026-10-24 images give a stack of -3.8 sigma (median -21 nJy). The positions lie about 2 arcsec from bright galaxies, and the local sky annulus is the likely cause; this was not verified. If so, the 2026-11-01 fluxes in the table are low by about the same amount, which is the size of the difference between the two dates.
- **Exposures that miss.** On 2026-10-24 one of 24 exposures is below 3 sigma (2.5). On 2026-11-01 two of 18 are (1.1 and 2.8), and 6 of the 24 non-F213 exposures do not cover the position (one of the four dither positions of each filter misses it).
- **Unmasked control on 2026-11-01.** Without the static-sky mask the control fails on that date (25 of 216 displaced stacks higher), as reported before. The pass above rests on masking with the other date's images.
- **Mis-link control limits.** The 200-trial control uses only second-date tracks of 8 or more detections, for computing time. Against all shorter tracklets (3 or more detections) only this object's own tracks were tested, with 10 offsets and the mirror: its 2026-10-24 track met 2 chance links in 10 trials, with tracklets of 4 and 5 detections, position mismatch 0.45 and 0.53 arcsec and link chi-squared 26 and 30, against 0.010 arcsec and 0.03 for the real pair; its 2026-11-01 track met none. The joint fits of the control links are quick ones (two-body, coarser grid).
- **Other pairs in the same field.** The link test pairs four more objects across the two dates. All four involve tracks of the published list (SH-R1020-048 with SH-R1020-049, SH-R1020-057 with SH-R1020-059, and two unpublished 2026-10-24 tracks with SH-R1020-060 and SH-R1020-051). They are not claimed here and were fitted only quickly.
- **Unbound orbits** fit as well as bound ones and were not explored; the ranges quoted assume a bound orbit.
- **Errors.** The position errors were set before the fit and turn out too large (chi-squared 28 for 66 degrees of freedom), so the quoted ranges are wider than the scatter alone would give.
- **Roman's position.** The headline fit uses JPL Horizons vectors of the spacecraft at mid-exposure. The exposure metadata gives the same heliocentric position to 2.5 km once it is propagated from its time tag (the whole minute in which the exposure starts) to mid-exposure.
- Colours are not interpreted: the filters were observed at different times and the source is near the detection limit in each.
- No earlier or later observation was looked for outside this release. The Minor Planet Center's MPChecker and isolated tracklets from before 2026 were not checked.

## Open questions
- A third epoch. Weeks to months of arc would fix the eccentricity and decide between a classical-type orbit and a very elongated one. The stare field has no further visit in this release.
- Whether a ground-based survey reaches AB 25.7 at this position; at this brightness few can.

## Reproduce
Scripts, rules and tables are under `findings/code/roman-1020-two-visit-object-52au/`. Step 11 of `run_all.sh` lists the commands for this object; they need the products of the earlier steps (the search of program 1020), read the public Roman bucket anonymously and query JPL, the Minor Planet Center and IMCCE. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, roman_datamodels, astropy and pillow.

## Corrections
None yet.
