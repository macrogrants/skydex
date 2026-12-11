---
id: roman-1083-12-unlisted-movers
name: 12 Faint Moving-Object Candidates in the Roman Program 1083 Ecliptic Stare
batch_count: 12
short_description: 12 faint moving objects tracked for 3-12 h in one Roman stare; none matches a known asteroid or a Skydex entry
claim: '12 candidate moving objects in the Roman WFI ecliptic stare of 2026-09-30/10-01 (program 1083, pass 01), each linked from 15-31 catalogue detections over 3.2-12.2 h on one detector and confirmed in the L2 pixels, with no match in JPL SB Identification, IMCCE SkyBoT, MPChecker/Horizons or any existing Skydex entry as of 2026-12-11. Single-night arcs: no orbits, no designations, and they are too faint (24.7-25.6 AB) for ground follow-up. Graded by documented weaknesses: 7 grade A (0-2), 4 grade B (3-4), 1 grade C (5 or more).'
claim_type: new discovery
status: candidate
kind: asteroid-candidates
moving: true
discoverer: Alhwyn Geonzon (@Alhwyn) with Grok Bot
github:
- Alhwyn
discovered_date: '2026-12-10'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0083_stack.webp
    label: OL-0083 · Roman WFI wfi11 · co-moving difference stack · S/N 29
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0180_stack.webp
    label: OL-0180 · Roman WFI wfi06 · co-moving difference stack · S/N 28
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0494_stack.webp
    label: OL-0494 · Roman WFI wfi05 · co-moving difference stack · S/N 8
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0537_stack.webp
    label: OL-0537 · Roman WFI wfi11 · co-moving difference stack · S/N 36
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0540_stack.webp
    label: OL-0540 · Roman WFI wfi18 · co-moving difference stack · S/N 25
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0550_stack.webp
    label: OL-0550 · Roman WFI wfi02 · co-moving difference stack · S/N 32
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0574_stack.webp
    label: OL-0574 · Roman WFI wfi09 · co-moving difference stack · S/N 21
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0596_stack.webp
    label: OL-0596 · Roman WFI wfi14 · co-moving difference stack · S/N 18
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0659_stack.webp
    label: OL-0659 · Roman WFI wfi14 · co-moving difference stack · S/N 30
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0681_stack.webp
    label: OL-0681 · Roman WFI wfi07 · co-moving difference stack · S/N 31
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0690_stack.webp
    label: OL-0690 · Roman WFI wfi12 · co-moving difference stack · S/N 41
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/roman-1083-12-unlisted-movers/OL-0721_stack.webp
    label: OL-0721 · Roman WFI wfi03 · co-moving difference stack · S/N 29
    crosshair:
    - 0.5
    - 0.5
  cutout_label: Roman WFI L2 data minus static template, stacked along each track (N up, E left); trails appear as streaks because exposures are 294 s
  fov_arcsec: 5.6
  scale_label: 5.6" box
coords:
  ra_deg: 303.12
  dec_deg: -19.93
  epoch_mjd: 61313.97
identifiers:
- Roman WFI program 1083 pass 01 (CAR-916; 24 F146 + 48 F106 + 48 F158 exposures, one pointing)
- OL-0083
- OL-0180
- OL-0494
- OL-0537
- OL-0540
- OL-0550
- OL-0574
- OL-0596
- OL-0659
- OL-0681
- OL-0690
- OL-0721
summary_rows:
- label: candidates
  value: 12 moving objects
  dim: not on Skydex under any user; no known-object match
- label: detections
  value: 238 catalogue detections
  dim: 15-31 per object, all published in detections.csv
- label: motion
  value: 13.2-29.8 arcsec/h
  dim: position angle 46-139 deg
- label: arcs
  value: 3.2-12.2 h
  dim: one night, one detector each; no second night exists in the public data
- label: brightness
  value: 24.7-25.6 AB (pipeline Kron)
  dim: biased faint for trailed sources, see Measured
- label: pixel test
  value: S/N 9.1-34.5 on exposures never used to link
  dim: '61 decoy tracks: median 0.0, maximum 3.2'
- label: known objects
  value: 0 of 12 match
  dim: JPL sb_ident, SkyBoT, MPChecker + Horizons, Gaia DR3, PS1 DR2, MPC ITF (coarse)
- label: grades
  value: 7 A, 4 B, 1 C
  dim: grade = number of documented weaknesses, defined under Confidence
- label: field
  value: RA 303.12 deg, Dec -19.93 deg
  dim: ecliptic latitude 0 deg, 13.8 h stare, 2026-09-30 16:25 to 2026-10-01 06:11 UTC
viewer_data:
  export_pill: 12 movers in one 13.8 h Roman stare, none known
  plot:
    mode: scatter
    x_label: Sky motion (arcsec per hour)
    y_label: Pipeline Kron AB magnitude (median of detections; biased faint for trails)
    invert_y: true
    series:
    - label: Grade A (7)
      color: '#d97706'
      style: points
      points:
      - - 19.67
        - 25.58
      - - 27.21
        - 24.95
      - - 29.75
        - 24.78
      - - 20.33
        - 25.36
      - - 16.48
        - 25.35
      - - 24.49
        - 24.84
      - - 19.64
        - 24.81
    - label: Grade B/C (5)
      color: '#6b7280'
      style: points
      points:
      - - 21.31
        - 24.8
      - - 22.01
        - 24.93
      - - 13.19
        - 25.39
      - - 28.58
        - 24.74
      - - 17.67
        - 25.1
reproduce:
  command: python3 findings/code/roman-1083-12-unlisted-movers/known_object_check.py && python3 findings/code/roman-1083-12-unlisted-movers/skydex_crossmatch.py --repo . && python3 findings/code/roman-1083-12-unlisted-movers/build_catalog.py && python3 findings/code/roman-1083-12-unlisted-movers/make_entry.py
  files:
  - path: findings/code/roman-1083-12-unlisted-movers/README.md
    label: Pipeline order, inputs, commands and what is not committed
  - path: findings/code/roman-1083-12-unlisted-movers/catalog.csv
    label: 'All 12 candidates: astrometry, motion, magnitudes, pixel statistics, cross-check results, flags, grade'
  - path: findings/code/roman-1083-12-unlisted-movers/inputs/detections.csv
    label: 'Every linked detection: UTC mid-exposure, RA, Dec, filter, detector, flux, Kron AB, fit residual'
  - path: findings/code/roman-1083-12-unlisted-movers/inputs/pipeline_flags.csv
    label: Per-object null threshold, streak test, pixel-test and ranging values carried over from the pipeline
  - path: findings/code/roman-1083-12-unlisted-movers/crosschecks_known.csv
    label: Nearest known objects (JPL sb_ident, Horizons 3-sigma, SkyBoT, MPChecker, MPC ITF, Gaia, PS1)
  - path: findings/code/roman-1083-12-unlisted-movers/skydex_crossmatch.csv
    label: Closest existing Skydex track for each candidate, with rate difference
  - path: findings/code/roman-1083-12-unlisted-movers/summary.json
    label: Every aggregate number quoted in this entry
  - path: findings/code/roman-1083-12-unlisted-movers/build_catalog.py
    label: Builds catalog.csv and summary.json from inputs/
  - path: findings/code/roman-1083-12-unlisted-movers/known_object_check.py
    label: Known-object comparison at the three sb_ident epochs
  - path: findings/code/roman-1083-12-unlisted-movers/skydex_crossmatch.py
    label: Cross-match against every moving-object track on Skydex
  - path: findings/code/roman-1083-12-unlisted-movers/make_stamps.py
    label: North-up co-moving difference stacks and montage
  - path: findings/code/roman-1083-12-unlisted-movers/make_entry.py
    label: Writes this entry from the tables
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/link_tracklets.py
    label: Blind linker (static mask, triplet seeds, growth, null scrambles)
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/postprocess_tracks.py
    label: Fragment merging, refit and flags
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/merge_all.py
    label: Per-chip null-calibrated confidence and cross-detector merge
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/streak_test.py
    label: Static-streak test
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/rank_stat.py
    label: Statistical ranging (distance intervals)
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/assemble_final.py
    label: Final object table
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/pixel_extract.py
    label: L2 pixel boxes and static templates for every exposure
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/pixel_analyze.py
    label: Independent-epoch stacks, decoys, split halves, rate grid
  - path: findings/code/roman-1083-12-unlisted-movers/pipeline/pixel_prep_targets.py
    label: Target list for the pixel test
  - path: findings/assets/roman-1083-12-unlisted-movers/montage.webp
    label: Montage of the co-moving stacks
  repo: null
  data_inputs: 'Public Roman data, anonymous: s3://stpubdata/roman/public/1083/ (L4 *_cat.parquet for the 2,160 pass-01 detector-exposures, 7.8 GB, for the search; L2 *_cal.asdf images, about 26 GB per detector, for the pixel test). JPL SB Identification and Horizons (Roman = -211, observatory-centred state vectors), IMCCE SkyBoT, MPC MPChecker and Isolated Tracklet File, Gaia DR3 and Pan-STARRS1 DR2 cone searches. Skydex: github.com/macrogrants/skydex main at 5fcf38a.'
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, Wide Field Instrument, commissioning program 1083 (CAR-916, PI Hedges); public data from STScI/MAST
  measured_by: Roman Science Operations Center pipeline at STScI (L2 images, L4 source catalogues); tracklet linking, null calibration, known-object matching and pixel verification by Alhwyn Geonzon with Grok Bot (Orbit Lab and a second verification run)
  found_by: Alhwyn Geonzon (@Alhwyn)
data:
  survey: Roman WFI, program 1083, pass 01 (visits r0108301001001001001, r0108301002001001001, r0108301003001001001)
  release: public archive release of 2026-12-08 (S3 bucket stpubdata)
  usage_rules: Public, non-embargoed Roman data; no proprietary pixels. Only derived stacks (5.6 arcsec boxes) and catalogue astrometry are republished.
known_check:
  date: '2026-12-11'
  sources:
  - JPL SB Identification from Roman's own position (Horizons -211 state vector) at 2026-09-30 16:25, 23:15 and 2026-10-01 06:05 UTC, 0.55 deg half-width box (run 2026-12-10)
  - IMCCE SkyBoT cone search at 3 epochs, shifted from the geocentre to Roman (parallax about 640 arcsec) (2026-12-10)
  - MPC MPChecker at 3 epochs; the 24 MPChecker-only objects re-run in JPL Horizons from Roman with 3-sigma errors (2026-12-10)
  - 'MPC Isolated Tracklet File: the 4 tracklets within about 4 deg of the field (list pulled 2026-12-10 by @lbillings-pixel), coarse comparison only'
  - Gaia DR3 (17,457 sources) and Pan-STARRS1 DR2 cone searches on every detection (2026-12-10)
  - 'Skydex main at 5fcf38a: all 208 moving-object tracks in roman-ecliptic-stare-asteroids, roman-1083-13-ultrafaint-tnos, roman-1083-tnos-mpc-2026-12-10 and roman-e122-f146-precovery (2026-12-11)'
  - 'Pinho (@rpinho_sci) Hugging Face list of 176 tracks: none of the candidates lies within 55 arcsec of a track at its epoch'
  result: '0 of 12 match a known object or an existing Skydex track. The nearest JPL object at any of the three epochs is 31-143 arcsec away and differs in rate by 5-27 arcsec/h. Searches cover only known objects: a poorly observed asteroid missing from all of these lists cannot be excluded.'
reported_to: not yet
---

## Evidence

Roman stared at one ecliptic field (RA 303.12 deg, Dec -19.93 deg, latitude 0 deg) for 13.8 h from 2026-09-30 16:25 UTC without moving: 24 exposures in F146, then 48 in F106, then 48 in F158, 294 s each, on 18 detectors. With a fixed pointing, anything that moves stands out and one exposure can be subtracted from another pixel for pixel. This entry holds 12 moving objects that the search and the checks below support and that appear in no known-object list and on no Skydex page. The search used the per-exposure L4 source catalogues; the checks use the L2 images.

- **Search.** On each detector separately, stationary sources were masked, triplets of detections seeded straight-line hypotheses, hypotheses were grown over all 120 exposures (quadratic fit for arcs over 3 h), and fragments of one mover were merged (see pipeline/). A track is kept as confident when its detection count reaches a per-detector threshold: 1 + the largest count of any track found on that detector in three time-scrambled runs of the same linker. The threshold is 15 on 17 detectors and 16 on wfi09 (the scrambled runs gave 0-87 spurious tracks per detector, the longest with 11-15 detections on every detector but wfi17, which gave none). Thresholds were fixed from the scrambled runs, not tuned per candidate. Tracks lying on the static diagonal streaks that can fake movers (streak ratio above 3) were demoted; none of these 12 is above 1.58.
- **Pixels, second analysis.** A separate analysis on the L2 calibrated images cut a 51 x 51 pixel box at each track's predicted position in all 120 exposures and subtracted a static-sky template (median of up to 10 same-filter exposures in which the object is more than 0.6 arcsec away). Stacking only the exposures the linker never used (19-102 per object) gives S/N 9.1-34.5; stacking the linked arc gives 7.8-40.7. This is not a repeat of the linker's own detections, but it is the same operator with different code and different inputs, not an independent team.
- **Control on the pixel test.** 61 decoy tracks (copies of real tracks shifted by about 25 and 35 arcsec, run through identical stacking) give independent-epoch S/N of median 0.0, 95th percentile 2.3 and maximum 3.2. The lowest of the 12 is 9.1. A track counts as confirmed at S/N 6, above the decoy maximum.
- **Steady, not a spike.** Both halves of the in-arc stack are positive for all 12 (lowest half S/N 9.7); the best rate in a grid of rate offsets lies within 0.34 arcsec/h of the fitted rate for all 12; the median template S/N under the track is between -0.4 and 0.2 for all, so no static source sits on the track over its arc.
- **Known asteroids recovered by the same pipeline.** 53 known asteroids were recovered and identified against JPL Horizons predictions from Roman (49 with well-determined orbits agree within 0.01-0.73 arcsec and in rate; the rest lie within their 3-sigma). 8 known objects that cross a chip for at least 2 h were not linked, so recovery is about 53 of 61 (87%); faint fast movers are the ones lost.
- **Known-object and duplicate checks** (table below). None of the 12 matches a known object: the nearest JPL object at any of the three epochs is 31-143 arcsec away and differs in sky rate by at least 5 arcsec/h. No detection of any candidate lies within 0.5 arcsec of a Gaia DR3 or Pan-STARRS1 DR2 source. None is within 30 arcsec of an existing Skydex track and none agrees in rate (smallest rate difference 5.3 arcsec/h). The same cross-match recovers OL-0132 as K0175 (0.6 arcsec, 0.2 arcsec/h) and OL-0701 as probably K0040 (5.3 arcsec, 0.7 arcsec/h, arcs 8 h apart); those two are left out of this entry for that reason.

| ID | nearest JPL sb_ident object (sep, rate diff) | nearest MPC-only / uncertain-orbit object (sep vs 3-sigma) | nearest SkyBoT object (sep) | closest Skydex track (sep, rate diff) | nearest MPC ITF tracklet |
|---|---|---|---|---|---|
| OL-0083 | 765874 (2014 BR77) (58", 13"/h) | 2021 RB235 (228" vs 369") | 2014 BR77 (115") | K0050 (109", 13.2"/h) | 2376" |
| OL-0180 | 305365 (2008 BA47) (77", 14"/h) | 2012 QD71 (118" vs 5") | 305365 (2008 BA47) (106") | K0109 (94", 13.2"/h) | 1740" |
| OL-0494 | 189674 (2001 SN22) (126", 6"/h) | 2004 DN69 (461" vs 6") | 189674 (2001 SN22) (132") | K0022 (131", 14.1"/h) | 1265" |
| OL-0537 | 765874 (2014 BR77) (86", 7"/h) | 2021 RB235 (334" vs 369") | 2014 BR77 (85") | K0050 (85", 7.3"/h) | 2544" |
| OL-0540 | (2019 SS247) (129", 26"/h) | 2019 QR45 (405" vs 600") | 2011 AV85 (186") | NMSR02 (169", 28.0"/h) | 3434" |
| OL-0550 | (2017 BN187) (36", 22"/h) | 2021 RB235 (236" vs 369") | 2017 BN187 (113") | K0076 (60", 21.8"/h) | 1934" |
| OL-0574 | (2004 DN69) (96", 27"/h) | 2004 DN69 (96" vs 6") | 2015 FY515 (193") | K0099 (120", 19.1"/h) | 1316" |
| OL-0596 | (2019 QY133) (127", 17"/h) | 2019 QY133 (127" vs 5") | 286718 (2002 GL92) (182") | K0137 (42", 10.0"/h) | 3067" |
| OL-0659 | 286718 (2002 GL92) (143", 11"/h) | 2019 QY133 (173" vs 5") | 805180 (2016 CY371) (244") | K0137 (30", 12.7"/h) | 3011" |
| OL-0681 | 273081 (2006 EP14) (111", 5"/h) | 2015 BB407 (850" vs 600") | 2018 PK114 (96") | K0081 (119", 5.3"/h) | 1017" |
| OL-0690 | 58170 (1990 SB5) (31", 11"/h) | 2020 BS153 (354" vs 76") | 58170 (1990 SB5) (49") | K0172 (51", 10.5"/h) | 2634" |
| OL-0721 | (2019 RK87) (76", 18"/h) | 2020 BS153 (293" vs 76") | 2020 BS153 (305") | K0117 (96", 17.7"/h) | 2377" |

## Measured

Positions, times and brightnesses are as delivered by the STScI pipeline (WCS as delivered, not re-registered to Gaia; UTC mid-exposure). Every linked detection is in `detections.csv`. Rates and positions come from a quadratic fit (linear if the arc is under 3 h) evaluated at the reference epoch; the RA rate includes cos(Dec). Detections are listed as total (F146/F106/F158). Pixel S/N is the in-arc co-moving stack / the stack of exposures not used for linking.

| ID | detector | detections | UTC arc (month-day hh:mm) | rate RA cos Dec, Dec (speed), arcsec/h | PA deg | Kron AB | pixel S/N: in-arc / unlinked | grade |
|---|---|---|---|---|---|---|---|---|
| OL-0083 | wfi11 | 18 (6/11/1) | 09-30 16:22 to 10-01 02:42 (10.3 h) | +19.4, +3.3 (19.7) | 80 | 25.6 | 29 / 26 | A |
| OL-0180 | wfi06 | 17 (12/5/0) | 09-30 16:22 to 09-30 21:22 (5.0 h) | +17.4, +12.3 (21.3) | 55 | 24.8 | 28 / 13 | B |
| OL-0494 | wfi05 | 15 (3/12/0) | 09-30 17:14 to 09-30 22:50 (5.6 h) | +18.7, +11.6 (22.0) | 58 | 24.9 | 8 / 9 | C |
| OL-0537 | wfi11 | 31 (2/13/16) | 09-30 17:55 to 10-01 06:09 (12.2 h) | +12.7, +3.7 (13.2) | 74 | 25.4 | 36 / 34 | B |
| OL-0540 | wfi18 | 17 (3/14/0) | 09-30 18:01 to 10-01 00:07 (6.1 h) | +26.6, +5.9 (27.2) | 78 | 24.9 | 25 / 18 | A |
| OL-0550 | wfi02 | 21 (1/6/14) | 09-30 18:16 to 10-01 06:03 (11.8 h) | +27.9, +10.4 (29.8) | 70 | 24.8 | 32 / 22 | A |
| OL-0574 | wfi09 | 16 (0/16/0) | 09-30 20:20 to 10-01 00:18 (4.0 h) | +20.6, +19.8 (28.6) | 46 | 24.7 | 21 / 11 | B |
| OL-0596 | wfi14 | 16 (0/16/0) | 09-30 20:46 to 10-01 00:02 (3.3 h) | +16.2, +7.1 (17.7) | 66 | 25.1 | 18 / 19 | B |
| OL-0659 | wfi14 | 23 (0/4/19) | 09-30 22:50 to 10-01 05:58 (7.1 h) | +19.7, -4.9 (20.3) | 104 | 25.4 | 30 / 25 | A |
| OL-0681 | wfi07 | 21 (0/1/20) | 10-01 00:07 to 10-01 05:43 (5.6 h) | +16.5, -0.3 (16.5) | 91 | 25.4 | 31 / 18 | A |
| OL-0690 | wfi12 | 26 (0/0/26) | 10-01 02:06 to 10-01 06:09 (4.0 h) | +22.9, +8.5 (24.5) | 70 | 24.8 | 41 / 9 | A |
| OL-0721 | wfi03 | 17 (0/0/17) | 10-01 02:57 to 10-01 06:09 (3.2 h) | +12.8, -14.9 (19.6) | 139 | 24.8 | 29 / 21 | A |

| ID | RA deg (ICRS, pipeline WCS) | Dec deg | reference epoch MJD (UTC) | fit rms arcsec | ranging distance r from the Sun, au (16/50/84%) | pipeline class guess |
|---|---|---|---|---|---|---|
| OL-0083 | 303.04179 | -19.83807 | 61313.89773 | 0.16 | 1.1 / 1.2 / 1.3 | NEA/Hungaria/MarsX_cand |
| OL-0180 | 303.43006 | -19.74267 | 61313.78662 | 0.14 | 1.1 / 1.2 / 2.0 | NEA/Hungaria/MarsX_cand |
| OL-0494 | 303.39630 | -19.91792 | 61313.83503 | 0.13 | 1.2 / 1.8 / 2.6 | NEA/Hungaria/MarsX_cand |
| OL-0537 | 303.02563 | -19.81133 | 61314.00170 | 0.11 | 1.5 / 2.0 / 2.3 | MBA_cand |
| OL-0540 | 302.76440 | -19.67403 | 61313.87805 | 0.15 | 1.1 / 1.2 / 1.3 | NEA/Hungaria/MarsX_cand |
| OL-0550 | 303.19289 | -19.84949 | 61314.00708 | 0.17 | 1.5 / 2.0 / 2.5 | MBA_cand |
| OL-0574 | 303.54192 | -19.83465 | 61313.93008 | 0.14 | 1.1 / 1.2 / 1.9 | NEA/Hungaria/MarsX_cand |
| OL-0596 | 302.87779 | -19.74890 | 61313.93367 | 0.14 | 1.2 / 1.8 / 2.7 | NEA/Hungaria/MarsX_cand |
| OL-0659 | 302.89245 | -19.76249 | 61314.10034 | 0.15 | 1.5 / 2.1 / 2.8 | MBA_cand |
| OL-0681 | 303.39378 | -20.15423 | 61314.12185 | 0.12 | 1.4 / 1.9 / 2.7 | MBA_cand |
| OL-0690 | 303.07273 | -19.70894 | 61314.17201 | 0.17 | 1.2 / 1.7 / 2.4 | NEA/Hungaria/MarsX_cand |
| OL-0721 | 303.22256 | -19.65235 | 61314.18993 | 0.16 | 1.2 / 1.9 / 2.9 | MBA_cand |

- **Astrometry.** Fit scatter per object is 0.11-0.17 arcsec (single detections of trailed sources at S/N of roughly 10), larger than the 0.09 arcsec median reported for brighter objects of the same stare by @lbillings-pixel. Treat positions as good to about 0.1 arcsec until the WCS is re-registered.
- **Brightness is a weak point.** The AB values are the median over detections of the pipeline's Kron magnitude. The ramp fit treats a moving source as a jump and moves part of its flux out of the `data` image, so catalogue Kron fluxes of trailed sources are too low (a published analysis of the same stare found factors of 1.2 to 6 for trails of under 5 to over 20 pixels), which makes these magnitudes too faint. Difference-image apertures of 2.5 px radius lose the trail instead (catalog.csv gives them as `diffap_ab_*`, 25.5-26.5 AB, as lower flux bounds). Neither is a clean magnitude. The stacks use the `data` image only, which is why bright trails look hollow.
- **Trail length.** At 13-30 arcsec/h a 294 s exposure trails the object by 1.1-2.4 arcsec (10-22 px).

## Inferred

- **Distance (assumption-dependent).** Roman's own motion curves the paths of nearby objects, so a 3-12 h arc carries weak distance information. Statistical ranging (uniform prior in geocentric distance, noise scale calibrated on 60 known main-belt asteroids at 1.9-3.5 au) gives median r = 1.2-2.1 au from the Sun, with 16-84% intervals spanning 1.1-2.9 au. All 12 come out as inner Solar System objects, none as a distant body. The calibration holds only above 1.9 au, so values below that are extrapolations.
- **Class (weak).** The pipeline's class guess is main belt for 5 and NEA / Hungaria / Mars-crosser zone for 7. That split rests on short arcs and a weak curvature signal and is the least reliable output of the pipeline; do not read any object as an NEA or Mars-crosser from it.
- **Size.** Not given: the magnitudes are biased, the phase angle is a guess and no distance is better than a factor of about 1.5-2.

## Confidence

- **That these are real moving sources: high (computed against noise and decoys).** Each track passes a pixel test on exposures not used for linking at S/N of at least 9.1 against a decoy maximum of 3.2. The time-scrambled linker control produces tracks of up to 15 detections on the noisiest detectors, so the detection count alone is not enough for the shortest tracks; the pixel test carries those. This says nothing about orbit or class.
- **That none is a known object: medium.** "No match" means no match in the listed catalogues on the listed dates. A short-arc known asteroid can be tens of arcsec off its predicted place, and some lost objects have errors of hundreds of arcsec; the 3 uncertain-orbit objects and the 24 MPChecker-only objects were compared with their 3-sigma errors and none fits. The MPC Isolated Tracklet File comparison is coarse (see Open questions).
- **Grades are a count of documented weaknesses (a judgment call, not a probability):** A has at most 2, B has 3 or 4, C has 5 or more. The counted weaknesses: detection count at the detector's null threshold; independent-epoch S/N below 10; track within 10 px of a detector edge; position angle near the detector diagonal where static streaks lie; one filter only; streak ratio above 1.4; the earlier eye rating 'not_seen' or 'marginal' (all such objects later passed the pixel test); either half of the stack below S/N 10. The rules were fixed before the grades were read. None of these is a veto.

- **OL-0083** (grade A): streak ratio > 1.4.
- **OL-0180** (grade B): track within 10 px of a detector edge | PA near the detector diagonal (streak direction) | streak ratio > 1.4.
- **OL-0494** (grade C): n_det at the chip's null-run threshold | independent-epoch S/N < 10 | track within 10 px of a detector edge | PA near the detector diagonal (streak direction) | streak ratio > 1.4 | eye vet 'not_seen' (pixel test later passed) | a split half S/N < 10.
- **OL-0537** (grade B): track within 10 px of a detector edge | streak ratio > 1.4 | eye vet 'marginal' (pixel test later passed).
- **OL-0540** (grade A): eye vet 'not_seen' (pixel test later passed).
- **OL-0574** (grade B): n_det at the chip's null-run threshold | one filter only | eye vet 'marginal' (pixel test later passed).
- **OL-0596** (grade B): track within 10 px of a detector edge | one filter only | eye vet 'not_seen' (pixel test later passed).
- **OL-0681** (grade A): track within 10 px of a detector edge | eye vet 'marginal' (pixel test later passed).
- **OL-0690** (grade A): independent-epoch S/N < 10 | one filter only.
- **OL-0721** (grade A): one filter only.

- **Eye vetting disagreement.** In a first look at difference stamps by eye, OL-0494, OL-0540 and OL-0596 were rated 'nothing visible' and OL-0537, OL-0574 and OL-0681 'marginal'. The pixel test on unlinked exposures later found these six at S/N 9.1-34.5. Both ratings are kept in catalog.csv. Faint trails are hard to see in single frames.
- **OL-0494 is the weakest entry.** It sits exactly one detection above the null threshold on the detector with the most spurious scrambled tracks (wfi05: 87 in three runs), lies about 3 px from the chip edge, has a position angle near the diagonal streak direction, and one half of its stack reaches only S/N 9.7. It is included and marked; if you want only entries without an edge or streak-direction risk, drop it with --exclude OL-0494 (batch_count becomes 11).

## Left out

- **OL-0132 and OL-0701** (also unreported by the pipeline) are already on Skydex as K0175 and, probably, K0040 in @lbillings-pixel's roman-ecliptic-stare-asteroids. They are not repeated here; our detections of them agree with those entries in position and rate.
- **No detection was dropped** from the 12 tracks: all 238 linked detections are published. The unlinked exposures used in the pixel test (631 in total) are measured in pixels only and are not given as astrometry.
- **Everything else the pipeline found** (200 confident objects: 55 known, 145 candidates) is outside this entry. Of the 39 candidates that are not in the Pinho dataset, 4 distant objects were reported to the MPC by Paul Barbaste (PBR166/281/352/500, Skydex roman-1083-tnos-mpc-2026-12-10), 21 are on lbillings' Skydex list, and 14 are in none of those lists (the 12 here plus OL-0132 and OL-0701). The other 106 candidates are in the Pinho dataset. One further track (OL-0062) was rejected as an artifact and one (OL-0532) has a partly wrong linkage; neither is in this entry.
- **No ADES file.** Roman has MPC observatory code 289 and Paul Barbaste's ICRF_KM ADES files are a working template, but the MPC's SARC asks archival submitters to contact it first, a single-night tracklet of a 25th-magnitude object adds little at the MPC, and nothing has been sent. Not prepared.

## Open questions

- **Second night.** None exists in the public data: the only other program-1083 visit (pass 02) points 133.8 degrees away. Confirmation needs a later Roman visit to the same field or a ground telescope deep enough for AB 25, which is not realistic.
- **Gaia re-registration.** Positions use the pipeline WCS; re-registering each exposure to Gaia would lower the astrometric floor and tighten the curvature.
- **Adding the `dumo` flux** to the stacks and the photometry would give honest magnitudes and sizes.
- **Full MPC ITF comparison** with Earth-Roman parallax against the current ITF file, not only the four tracklets near the field (all are over 1,000 arcsec from every candidate, which is more than the parallax of about 640 arcsec, but that is not a parallax-corrected test).
- **Distances** would sharpen with astrometry from all 120 exposures instead of the 15-31 linked.

## Reproduce

All code and inputs are in `findings/code/roman-1083-12-unlisted-movers/`. The tables and this entry rebuild from the committed inputs without downloading Roman data:

```
python3 findings/code/roman-1083-12-unlisted-movers/known_object_check.py
python3 findings/code/roman-1083-12-unlisted-movers/skydex_crossmatch.py --repo .
python3 findings/code/roman-1083-12-unlisted-movers/build_catalog.py
python3 findings/code/roman-1083-12-unlisted-movers/make_entry.py
```

Rebuilding the detections and the pixel boxes needs the public Roman data (`pipeline/` and README.md give the order). Bulk intermediates (L2 boxes, parquet catalogues) are not committed. Tools: Python 3, numpy, pandas, scipy, astropy, asdf, gwcs, pyarrow; JPL SB Identification and Horizons APIs; checker `scripts/check_finding.py` from macrogrants/skydex main at 5fcf38a.

## Corrections

None yet (first posting).
