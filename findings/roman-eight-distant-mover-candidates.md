---
id: roman-eight-distant-mover-candidates
name: Eight distant moving-object candidates in Roman fields not searched before
batch_count: 8
short_description: Eight faint slow-moving points in Roman images of COSMOS and of seven unsearched ecliptic stares, each on one short arc
claim: Eight uncatalogued point sources of AB 24.2 to 25.5 (F158) move at 1.3 to 3.0 arcsec per hour in Roman WFI programs 1049 (COSMOS) and 1020 (seven stares not covered by the published search), each
  detected at pixel level in every one of its 6 to 24 covering exposures and absent at other times; single-visit orbit fits exclude main-belt orbits and favour 32 to 51 au for seven and 7 to 18 au for one,
  but no arc exceeds 7.7 hours and no distance is measured.
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidates
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: solar-orbit
images:
  cutouts:
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-e_track.webp
    label: MOV-1020-E · stack along the track · 2026-09-15, 24 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-e_ref.webp
    label: MOV-1020-E · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-f_track.webp
    label: MOV-1020-F · stack along the track · 2026-09-15, 24 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-f_ref.webp
    label: MOV-1020-F · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-a_track.webp
    label: MOV-1020-A · stack along the track · 2026-11-29, 12 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-a_ref.webp
    label: MOV-1020-A · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-b_track.webp
    label: MOV-1020-B · stack along the track · 2026-11-29, 6 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-b_ref.webp
    label: MOV-1020-B · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-c_track.webp
    label: MOV-1020-C · stack along the track · 2026-11-29, 6 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-c_ref.webp
    label: MOV-1020-C · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-d_track.webp
    label: MOV-1020-D · stack along the track · 2026-11-29, 6 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1020-d_ref.webp
    label: MOV-1020-D · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1049-a_track.webp
    label: MOV-1049-A · stack along the track · COSMOS 2026-12-08, 6 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1049-a_ref.webp
    label: MOV-1049-A · same sky positions at other times, same stretch
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1049-b_track.webp
    label: MOV-1049-B · stack along the track · COSMOS 2026-11-12, 8 exposures
  - src: findings/assets/roman-eight-distant-mover-candidates/mov-1049-b_ref.webp
    label: MOV-1049-B · same sky positions at other times, same stretch
  cutout_label: Roman WFI · medians of calibrated-image cutouts, detector frame (not north-up) · 6.7 arcsec across
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 239.730533
  dec_deg: 6.007811
  epoch_mjd: 61298.5024
identifiers:
- MOV-1020-E (lead, own label)
- MOV-1020-A … MOV-1020-F and MOV-1049-A, MOV-1049-B (own labels, see candidates.csv)
summary_rows:
- label: candidates
  value: 8, AB 24.2 to 25.5 in F158
  dim: 2 in COSMOS (program 1049), 6 in program 1020
- label: motion
  value: 1.3 to 3.0 arcsec/h
  dim: as seen from Roman; arcs 24 min to 7.65 h, one visit each
- label: pixel detections
  value: every covering exposure
  dim: 6 to 24 exposures each; nothing at other times above 2.4 sigma
- label: favoured distance
  value: 32 to 51 au for seven; 7 to 18 au for one
  dim: inferred from orbit fits; main-belt orbits excluded
- label: not excluded
  value: retrograde or very eccentric nearer orbits
  dim: single short arcs
- label: positive controls
  value: 56 of 57 published tracks; 4 known objects; CT1
  dim: recovered blind
viewer_data:
  export_pill: 8 distant mover candidates · Roman WFI · single-visit arcs
  default_r_au: 41
  dots:
  - - 239.73053
    - 6.00781
    - 39.6
  - - 239.74008
    - 6.14174
    - 34.6
  - - 324.6153
    - -34.04604
    - 42.5
  - - 326.07405
    - -38.51651
    - 46
  - - 326.14437
    - -38.61635
    - 41
  - - 327.04714
    - -43.16937
    - 48
  - - 150.09676
    - 2.31431
    - 12
  - - 150.27722
    - 1.85673
    - 44
reproduce:
  command: sh findings/code/roman-eight-distant-mover-candidates/run_all.sh
  files:
  - path: findings/code/roman-eight-distant-mover-candidates/candidates.csv
    label: 'The eight candidates: position, motion, brightness, pixel checks, orbit ranges, known-object checks'
  - path: findings/code/roman-eight-distant-mover-candidates/detections.csv
    label: 'Every detection: time, filter, detector, position, flux, flags, Roman position'
  - path: findings/code/roman-eight-distant-mover-candidates/RULES_preregistered_2026-12-11.txt
    label: Search rules written before survivors were examined, with dated amendments
  - path: findings/code/roman-eight-distant-mover-candidates/counts_by_stare_S5.csv
    label: Real against shuffled, displaced and mirrored controls for every stare
  - path: findings/code/roman-eight-distant-mover-candidates/external_1020_recovery.csv
    label: Blind recovery of the 57 published program 1020 tracks
  - path: findings/code/roman-eight-distant-mover-candidates/known_slow_recovery.csv
    label: Known objects from JPL (Roman-centred) and whether they were recovered
  - path: findings/code/roman-eight-distant-mover-candidates/fullfit_summary.csv
    label: Orbit-class ranges from full-astrometry fits for every vetted mover
  - path: findings/code/roman-eight-distant-mover-candidates/itf_check.csv
    label: Minor Planet Center isolated-tracklet file check
  - path: findings/code/roman-eight-distant-mover-candidates/stares.csv
    label: 'The stares: position, dates, exposures, filters'
  - path: findings/code/roman-eight-distant-mover-candidates/trojan_geometry.csv
    label: Where the planets' Trojan regions were as seen from Roman
  - path: findings/code/roman-eight-distant-mover-candidates/observer_offset_test.txt
    label: The 116 km offset between metadata and JPL spacecraft positions
  - path: findings/code/roman-eight-distant-mover-candidates/euclid_cosmos_link_check.txt
    label: Test of links between the COSMOS candidates and the 18 Euclid objects of 2024 on Skydex
  - path: findings/code/roman-eight-distant-mover-candidates/run_all.sh
    label: Command sequence
  - path: findings/code/roman-eight-distant-mover-candidates/make_assets.py
    label: Cutouts and tables for this page
  - path: findings/code/roman-eight-distant-mover-candidates/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-eight-distant-mover-candidates/mlib.py
    label: Search library
  - path: findings/code/roman-eight-distant-mover-candidates/l2lib.py
    label: Roman position and Roman-centred predictions
  - path: findings/code/roman-eight-distant-mover-candidates/orbfit.py
    label: N-body orbit fitting
  - path: findings/code/roman-eight-distant-mover-candidates/01_rank_fields.py
    label: Rank programs for a mover search
  - path: findings/code/roman-eight-distant-mover-candidates/02_fetch.py
    label: Download catalogues
  - path: findings/code/roman-eight-distant-mover-candidates/03_define_stares.py
    label: Define stares
  - path: findings/code/roman-eight-distant-mover-candidates/04_search.py
    label: Linking search and controls
  - path: findings/code/roman-eight-distant-mover-candidates/05_known.py
    label: Known objects
  - path: findings/code/roman-eight-distant-mover-candidates/06_vet_pixels.py
    label: Forced photometry and cutouts
  - path: findings/code/roman-eight-distant-mover-candidates/07_orbits.py
    label: Orbit ranges
  - path: findings/code/roman-eight-distant-mover-candidates/08_external.py
    label: Published-track recovery
  - path: findings/code/roman-eight-distant-mover-candidates/09_candidate_tables.py
    label: Candidate tables
  - path: findings/code/roman-eight-distant-mover-candidates/10_block_tests.py
    label: Time-block tests
  - path: findings/code/roman-eight-distant-mover-candidates/11_summary.py
    label: Counts
  - path: findings/code/roman-eight-distant-mover-candidates/12_trojans.py
    label: Trojan geometry and classification
  - path: findings/code/roman-eight-distant-mover-candidates/13_itf.py
    label: Isolated-tracklet check
  - path: findings/code/roman-eight-distant-mover-candidates/14_displaced.py
    label: Displaced-track stacks
  - path: findings/code/roman-eight-distant-mover-candidates/15_fullfit.py
    label: Full-astrometry fits
  - path: findings/code/roman-eight-distant-mover-candidates/16_final_tables.py
    label: Final tables
  - path: findings/code/roman-eight-distant-mover-candidates/17_observer_offset.py
    label: Observer-position test
  - path: findings/code/roman-eight-distant-mover-candidates/18_candidate_summary.py
    label: Candidate summary
  repo: null
  data_inputs: 'Roman WFI program 1049 (RAPID CAR-198 Implementation; COSMOS; 2026-10-24, 11-12, 12-08) and program 1020 (CAR-168: Backgrounds; 20 stares, 2026-09-15 to 2026-11-29): L4 per-exposure catalogues
    and L2 calibrated images, public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. JPL small-body identification and Horizons; Minor Planet Center isolated-tracklet file.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 ''CAR-168: Backgrounds'' (PI Thomas Barclay) and 1049 ''RAPID CAR-198 Implementation'' (PI Jacob Jencson);
    data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1049
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'JPL small-body identification computed for Roman''s own position at each stare (queried 20:15 to 20:58 UT): no known object within 600 arcsec with a rate within 0.5 arcsec/h of any candidate; the nearest
    in rate are 18 to 70 arcmin away. The same query recovers the four known Kuiper belt objects in the fields'
  - 'Minor Planet Center isolated-tracklet file (fetched 20:17 UT): no observation within 1.5 degrees and 30 days of any candidate'
  - 'Skydex position index (commit 0955318): no moving-object entry within 0.5 degrees of the six program 1020 candidates. In COSMOS, the 18 Euclid objects of 2024 (euclid-dr1-cosmos-18-tnos) were tested
    for links: those at matching distances have moved 2 to 3.5 degrees and left the field, and the only ones whose motion could bring them to the candidates lie at 49 au or more, beyond the candidates''
    ranges. The two candidates are 0.12 and 0.70 degrees from our own CT1 on the same dates and are different objects'
  - 'Published Roman program 1020 tracks (roman-1020-kbo-candidates): none of the eight is in the list; the six program 1020 candidates are in stares that search did not cover'
  - 'Skydex checker on the lead position (MOV-1020-E): IMCCE SkyBoT (geocentric) lists one object within its radius, the main-belt asteroid 2008 AC150 at 314 arcsec, V 22.5, about four magnitudes brighter
    than the candidate; ALeRCE lists two single-detection ZTF alerts 14 arcsec away, far brighter than the candidate could be'
  - 'NOT CHECKED: the Minor Planet Center MPChecker; links to isolated tracklets from earlier seasons; Rubin alerts along the tracks'
  result: No known object and no earlier report matches any of the eight in the lists checked.
reported_to: not yet
---

## Evidence
- **How they were found.** A search of the per-exposure catalogues of two Roman programs for point sources that move in a straight line at 0.2 to 6 arcsec per hour: program 1049 (COSMOS; three dates, 16 exposures each in F062 and F158) and all 20 stares of program 1020 (14 or 28 exposures over 2.5 to 7.7 hours, seven filters). 468 exposures in all. The rules were written down before any survivor was examined; eight amendments are dated in the attached file, two of them made after results had been seen.
- **Which fields are new.** Seven of the program 1020 stares (about 2.6 square degrees) are not in the search already published on Skydex (`roman-1020-kbo-candidates`). The eight candidates here are in those fields and in COSMOS. The other 13 stares served as an outside check: 56 of the 57 published tracks there were recovered blind.
- **Each one is in the pixels.** Forced photometry on the calibrated images at the predicted position in every covering exposure detects each candidate every time (6 to 24 exposures each; the shallow F213 exposures are excluded). The same sky positions at other times show nothing above 2.4 sigma. The cutouts are stacks along each track and at those same positions at other times.
- **Stacks against displaced tracks.** For each candidate the stack along its own track is compared with about 120 stacks along the same track displaced on the sky. None of the displaced stacks is as high for seven of the eight. For MOV-1020-A one of 120 is higher, because it lands on a bright galaxy 2 arcsec away.
- **Controls of the search.** Shuffling the exposure times, displacing and mirroring the linking leave an average of 0 to 0.14 tracks per stare at the length required. For COSMOS the real counts at that length are 0, 1 and 2 on the three dates: MOV-1049-B on 2026-11-12, and our earlier object CT1 and MOV-1049-A on 2026-12-08.
- **Known objects.** Three catalogued Kuiper belt objects in the program 1020 fields (131696, 523730, 2001 ON108) were recovered within 0.06 to 0.16 arcsec of their positions as seen from Roman, and a fourth (2025 NP548) 12 arcsec from its predicted place. CT1 was recovered blind on both of its dates.

## Measured
Positions are at the mid-time; rates are as seen from Roman (at the Sun-Earth L2 point); errors are formal.

| Label | UTC mid-time | RA, Dec (deg) | Rate (arcsec/h), position angle | Detections, arc | AB F062 / F158 |
|---|---|---|---|---|---|
| MOV-1049-A | 2026-12-08 02:59 | 150.09676, +2.31431 | 1.32 ± 0.05, 188° | 6 in 24 min, three detectors | 24.72 / 24.27 |
| MOV-1049-B | 2026-11-12 01:23 | 150.27722, +1.85673 | 1.37 ± 0.02, 143° | 8 in 64 min | 25.14 / 24.59 |
| MOV-1020-A | 2026-11-29 18:36 | 324.6153, -34.0460 | 2.102 ± 0.002, 40.6° | 12 in 7.65 h, two detectors | 25.20 / 24.42 |
| MOV-1020-B | 2026-11-29 19:08 | 326.0740, -38.5165 | 2.026 ± 0.003, 35.5° | 6 in 7.6 h | 25.28 / 24.78 |
| MOV-1020-C | 2026-11-29 18:40 | 326.1444, -38.6164 | 2.273 ± 0.003, 38.2° | 6 in 7.6 h | 25.17 / 24.62 |
| MOV-1020-D | 2026-11-29 18:28 | 327.0471, -43.1694 | 2.220 ± 0.002, 25.9° | 6 in 7.6 h | 24.85 / 24.16 |
| MOV-1020-E | 2026-09-15 12:03 | 239.73053, +6.00781 | 2.561 ± 0.008, 131.9° | 24 in 127 min, two detectors | 26.37 / 25.49 |
| MOV-1020-F | 2026-09-15 12:05 | 239.74008, +6.14174 | 3.026 ± 0.005, 135.2° | 24 in 145 min | 25.77 / 24.70 |

- Forced signal-to-noise per exposure: 4.1 to 23; lowest per candidate 4.1 (MOV-1049-B) to 8.1 (MOV-1020-A).
- Stack signal-to-noise along the track against the highest displaced stack: 19 against 2.7 (1049-A), 17 against 2.5 (1049-B), 38 against 55 (1020-A, the galaxy), 23 against 3.4 (B), 21 against 6.9 (C), 29 against 7.0 (D), 36 against 3.3 (E), 65 against 4.1 (F).
- Every detection with its time, position and Roman's position is in `detections.csv`.

## Inferred
- **Distances are inferred from orbit fits to single short arcs, not measured.** For prograde orbits with inclination below 40 degrees and perihelion beyond 4 au the fits give: MOV-1049-A 7 to 18 au; MOV-1049-B 40 to 48 au; MOV-1020-A 39 to 46; B 43 to 50; C 39 to 44; D 45 to 51; E 38 to 42; F 32 to 38 au.
- **What the fits exclude.** No main-belt or Hilda orbit fits any of the eight. For the four with 7.6-hour arcs (MOV-1020-A to D) nothing nearer than 9 to 18 au fits at all.
- **What they do not exclude.** Retrograde orbits at 9 to 37 au fit MOV-1020-A to D. For MOV-1049-A, MOV-1049-B, MOV-1020-E and MOV-1020-F, bound orbits much nearer than the ranges above also fit if the orbit is very eccentric (eccentricity above 0.36 for MOV-1049-A, 0.43 for MOV-1049-B and 0.73 for MOV-1020-E and F) or retrograde.
- **Classes.** If the favoured ranges hold, seven are trans-Neptunian objects and MOV-1049-A is a Centaur. MOV-1020-C's range touches the Neptune L5 Trojan region; a known plutino in the same fields passes the same test, so the arc cannot tell a Trojan from other classes and none is called a Trojan.
- MOV-1020-F's straight-line fit is poor (chi-squared 138 for 42 degrees of freedom), which is read as trailing of a brighter, faster source and not as curvature.

## Confidence
- Real moving sources: high for all eight. Each is detected in every covering exposure at pixel level, is absent at other times, and stands far above displaced stacks. Judgment call.
- Distant (beyond Saturn): likely, on the grounds that the excluded alternatives are the common ones. Not established for any of them: every arc is a single visit.
- New: no known object matches in the lists checked, as seen from Roman. No orbit exists to compare with long-lost objects.

## Left out
- **Single visits.** None of the eight has a second night. MOV-1049-B's allowed orbits put it inside the 2026-10-24 COSMOS footprint in 84 percent of cases and it was not found there; it would have been near the detection limit (expected signal-to-noise about 5, estimated recovery chance 0.6 to 0.7), so this neither confirms nor refutes it.
- **Slow end of the search.** In the 28-exposure stares most survivors slower than 0.6 arcsec per hour look like extended static sources whose centroid depends on the filter, and the time-shuffled controls do not reproduce them. No claim is made below 0.6 arcsec per hour there, and those survivors were not vetted. One fast-survivor field (r337, where main-belt asteroids are near their stationary point) was not vetted either.
- **Efficiency.** Injections into the catalogues give 50 percent recovery at AB 24.7 to 25.0 in COSMOS and 25.6 to 26.2 in the program 1020 stares for motion above 0.5 arcsec per hour. Known bright asteroids are recovered less often than that predicts (11 of 25), because trailed and flagged sources fail the fit; the tables overstate efficiency for objects brighter than about magnitude 23.5 moving faster than 2 arcsec per hour.
- **Other detections not claimed here.** In fields already searched by others the same pipeline finds 11 single-visit movers that are not in the published list, and one object seen on two dates eight days apart whose two tracks link at about 52 au but which fails one control on the second date. They are left for a separate note.
- **Roman's position.** The spacecraft positions in `detections.csv` come from the exposure metadata, which uses an older Solar System barycentre than JPL's current one; they differ by a constant 116 km. Subtract (7.07e-7, 3.16e-7, 6.0e-8) au to use them with DE440 or DE441. The effect is 0.004 arcsec at 40 au. The metadata time is the whole minute in which the exposure starts, so positions were propagated to mid-exposure with the metadata velocity.
- Shift-and-stack on the pixels, which would go deeper, was not done.

## Open questions
- Second-night positions. For the COSMOS pair the next public Roman visit, if any, would settle the distances; for the program 1020 candidates no other Roman visit exists in this release.
- Whether the Rubin alert stream holds detections of the two brighter ones (MOV-1049-A, MOV-1020-D), as it may for CT1.

## Reproduce
Scripts, rules and tables are under `findings/code/roman-eight-distant-mover-candidates/`. `run_all.sh` lists the commands in order; they read the public Roman bucket anonymously and query JPL and the Minor Planet Center. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, roman_datamodels, astropy and pillow.

## Corrections
None yet.
