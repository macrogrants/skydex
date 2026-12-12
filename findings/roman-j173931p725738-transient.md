---
id: roman-j173931p725738-transient
name: Roman J173931.87+725738.7
short_description: 'New point of light by faint galaxies in Roman images: absent to 14 Oct 2026, bright from 29 Oct; fits a Type Ia SN'
claim: 'Candidate supernova: a stationary point source that is absent in Roman WFI images of 2026-10-01 to 2026-10-14 (31 ± 4 nJy of underlying light in F158, ten exposures) and present from 2026-10-29
  (237 ± 14 nJy in F158), brightest in F158 on 2026-11-06 (328 ± 13 nJy, AB 25.11 ± 0.04) and at AB 24.32 ± 0.02 in F106 on 2026-12-01; detected on five dates, in five filters and on five detectors, 0.39
  arcsec from a faint extended source of unknown redshift. Of five supernova classes only a Type Ia template fits (chi-square 13.2 for 15 degrees of freedom at a fitted redshift of 0.95); no spectrum and
  no host redshift, so the class is not confirmed.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao, Ayan Mitra'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j173931p725738-transient/f158_before.webp
    label: 2026-10-01 to 10-14 · F158, mean of 10 exposures (N up, E left)
  - src: findings/assets/roman-j173931p725738-transient/f158_d1029.webp
    label: 2026-10-29 · F158, 2 exposures (same pointing as 10-14)
  - src: findings/assets/roman-j173931p725738-transient/f158_d1106.webp
    label: 2026-11-06 · F158, 2 exposures
  - src: findings/assets/roman-j173931p725738-transient/f158_d12.webp
    label: 2026-12-07 · F158, 2 exposures
  - src: findings/assets/roman-j173931p725738-transient/f158_diff.webp
    label: F158 · all from 2026-10-29 minus before
  - src: findings/assets/roman-j173931p725738-transient/f184_diff.webp
    label: F184 · all from 2026-10-29 minus before
  - src: findings/assets/roman-j173931p725738-transient/f129_before.webp
    label: 2026-10-03 and 10-07 · F129, mean of 4 exposures
  - src: findings/assets/roman-j173931p725738-transient/f129_d12.webp
    label: 2026-12-01 · F129, 2 exposures
  - src: findings/assets/roman-j173931p725738-transient/f106_diff.webp
    label: F106 · 2026-12-01 minus 2026-10-10 and 10-17
  - src: findings/assets/roman-j173931p725738-transient/f087_before.webp
    label: 2026-10-14 · F087, 2 exposures
  - src: findings/assets/roman-j173931p725738-transient/f087_d12.webp
    label: 2026-12-06 · F087, 2 exposures
  cutout_label: Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre; a faint extended source lies 0.39"
    to its east (left), a compact galaxy 1.0" to the north-west
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 264.882793
  dec_deg: 72.960745
  epoch_mjd: 61342.55
identifiers:
- Roman PFAC-field transient candidate P1084_T60
- ICRS 264.882793 +72.960745
summary_rows:
- label: brightness
  value: AB 25.11 ± 0.04 (F158, 2026-11-06)
  dim: F184 25.20 ± 0.07 and F129 24.76 ± 0.03 (2026-11-06); F106 24.32 ± 0.02 (2026-12-01); F087 24.68 ± 0.02 (2026-12-06)
- label: before
  value: 31 ± 4 nJy in F158 (AB 27.7)
  dim: 'ten exposures, 2026-10-01 to 10-14: steady light of the faint extended source beside it; no catalogue source at the position'
- label: light curve
  value: 237 -> 328 -> 257 nJy in F158
  dim: 2026-10-29, 11-06, 12-07; F184 215 -> 302 -> 254 nJy (10-29, 11-06, 12-01)
- label: detections
  value: 5 dates, 5 filters, 5 detectors
  dim: WFI04, WFI13, WFI14, WFI17, WFI10; rise of 9.4 and 6.9 sigma in F158 between two dates with identical roll and pixel position
- label: motion
  value: < 0.0009 arcsec/day
  dim: 2 sigma, 20 exposures over 38.5 days; ecliptic latitude +83 deg
- label: location
  value: 0.39 arcsec from a faint extended source
  dim: AB 25.4 in F158, redshift unknown; compact galaxy 1.02 arcsec away; Galactic latitude +31 deg
- label: class
  value: fits Type Ia only (not confirmed)
  dim: chi-square 13.2/15 at fitted redshift 0.95 ± 0.06 (inferred); II, IIn, stripped-envelope and superluminous stand-in excluded (chi-square worse by 37.7 or more)
viewer_data:
  export_pill: Absent on five dates to 2026-10-14 · present from 2026-10-29 · peak in F158 near 2026-11-06
  plot:
    mode: timeseries
    x_label: Days since 2026-10-01 00:00 UT (MJD 61314.0)
    y_label: Forced 0.2 arcsec aperture flux (nJy)
    x_min: -2
    x_max: 70
    y_min: -80
    y_max: 760
    y_ref: 0
    legend_pos: top-left
    series:
    - label: F087
      color: '#2563eb'
      style: points
      points:
      - - 13.226
        - 11.5
        - 10.9
      - - 66.851
        - 488.4
        - 9.2
    - label: F106
      color: '#0d9488'
      style: line+points
      points:
      - - 9.522
        - 13.8
        - 12.6
      - - 16.635
        - 50.0
        - 13.7
      - - 61.127
        - 679.3
        - 10.7
    - label: F129
      color: '#65a30d'
      style: line+points
      points:
      - - 2.931
        - 13.8
        - 10.1
      - - 6.052
        - 19.2
        - 10.1
      - - 36.151
        - 451.2
        - 12.7
      - - 61.188
        - 524.7
        - 10.5
    - label: F146
      color: '#a16207'
      style: points
      points:
      - - 4.589
        - 0.6
        - 21.3
    - label: F158
      color: '#ea580c'
      style: line+points
      points:
      - - 0.385
        - 33.5
        - 8.4
      - - 4.721
        - 30.2
        - 11.7
      - - 6.169
        - 25.1
        - 8.2
      - - 9.611
        - 43.3
        - 12.1
      - - 13.314
        - 25.0
        - 12.5
      - - 28.562
        - 237.4
        - 13.5
      - - 36.24
        - 328.3
        - 12.6
      - - 67.036
        - 256.7
        - 12.5
    - label: F184
      color: '#dc2626'
      style: line+points
      points:
      - - 0.333
        - 35.3
        - 20.7
      - - 2.975
        - 19.5
        - 19.4
      - - 6.097
        - 11.5
        - 20.0
      - - 9.567
        - -3.3
        - 20.3
      - - 13.27
        - 53.4
        - 20.5
      - - 28.608
        - 214.7
        - 21.3
      - - 36.196
        - 301.9
        - 19.7
      - - 61.224
        - 254.4
        - 18.7
reproduce:
  command: sh findings/code/roman-j173931p725738-transient/run_p1084_t60.sh
  files:
  - path: findings/code/roman-j173931p725738-transient/photometry.csv
    label: Forced photometry per date and filter (the plotted points), with limits and gained flux
  - path: findings/code/roman-j173931p725738-transient/forced_exposures.csv
    label: 'Forced photometry per exposure: detector, pixel position, roll angle, flags, centroid'
  - path: findings/code/roman-j173931p725738-transient/reference.csv
    label: Combined level and limits before the rise, per filter
  - path: findings/code/roman-j173931p725738-transient/measure.txt
    label: Time ranges, per-date and per-exposure results, pair consistency, aperture ratio, motion, coordinates
  - path: findings/code/roman-j173931p725738-transient/motion.json
    label: Motion fit over all detections and within single nights
  - path: findings/code/roman-j173931p725738-transient/roll.txt
    label: Roll angle per date, nearby Gaia stars and their direction in the telescope frame, identical-pointing comparison, ring test
  - path: findings/code/roman-j173931p725738-transient/roll_ring.csv
    label: 'Ring test: flux gained at twelve points 1.5 arcsec from the position'
  - path: findings/code/roman-j173931p725738-transient/pixels.txt
    label: Pixels and flags around the position, exposure by exposure
  - path: findings/code/roman-j173931p725738-transient/pixels.csv
    label: Aperture sums on all, unflagged and flagged pixels
  - path: findings/code/roman-j173931p725738-transient/neighbours.txt
    label: Pipeline catalogue rows at and around the position
  - path: findings/code/roman-j173931p725738-transient/hosts.csv
    label: Nearest extended Roman catalogue sources and the association measure
  - path: findings/code/roman-j173931p725738-transient/objects.csv
    label: Input to the class fits (flux mode, reddening, host fields)
  - path: findings/code/roman-j173931p725738-transient/classes.csv
    label: Class verdicts with chi-square, redshift and luminosity of each best fit
  - path: findings/code/roman-j173931p725738-transient/class_row.json
    label: Label, confidence and Type Ia fit parameters
  - path: findings/code/roman-j173931p725738-transient/class_fit.webp
    label: Best fit of each class on the light curve
  - path: findings/code/roman-j173931p725738-transient/RULES_classification.txt
    label: Classification rules fixed before the fits, with dated amendments and the simulation check
  - path: findings/code/roman-j173931p725738-transient/host.json
    label: NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)
  - path: findings/code/roman-j173931p725738-transient/host2.json
    label: SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls
  - path: findings/code/roman-j173931p725738-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls (both PFAC-field candidates)
  - path: findings/code/roman-j173931p725738-transient/rubin_cone.csv
    label: ALeRCE cone search for Rubin alert objects, with a control
  - path: findings/code/roman-j173931p725738-transient/archive_summary.csv
    label: Which public archives cover the position, with control results (the row lists behind it are rebuilt by coverage.py)
  - path: findings/code/roman-j173931p725738-transient/spec_coverage.csv
    label: Roman prism and grism exposures containing the position (listed, not reduced)
  - path: findings/code/roman-j173931p725738-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j173931p725738-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j173931p725738-transient/cutflow_T_pfac1084.csv
    label: Real versus scrambled-date and same-night control counts at each cut, PFAC field
  - path: findings/code/roman-j173931p725738-transient/amend_counts_pfac1084.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j173931p725738-transient/cat_candidates_pfac1084.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j173931p725738-transient/vet_p1084_multiepoch.csv
    label: Pixel-level F158 and F184 light curves of the 65 strongest-tier positions of the field
  - path: findings/code/roman-j173931p725738-transient/vet_p1084_roll.csv
    label: Roll-angle test of those positions
  - path: findings/code/roman-j173931p725738-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j173931p725738-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j173931p725738-transient/run_p1084_t60.sh
    label: Command sequence
  - path: findings/code/roman-j173931p725738-transient/p1084_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j173931p725738-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j173931p725738-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j173931p725738-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j173931p725738-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j173931p725738-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j173931p725738-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j173931p725738-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j173931p725738-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j173931p725738-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j173931p725738-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j173931p725738-transient/19_multiepoch_verdict.py
    label: Pixel-level change of each listed position
  - path: findings/code/roman-j173931p725738-transient/20_roll_check.py
    label: Roll-angle test of the listed positions
  - path: findings/code/roman-j173931p725738-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j173931p725738-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j173931p725738-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j173931p725738-transient/cls_host.py
    label: Host association from the Roman catalogues
  - path: findings/code/roman-j173931p725738-transient/cls_classify.py
    label: Class verdicts under the fixed rules
  - path: findings/code/roman-j173931p725738-transient/cls_fit.py
    label: Template classes, luminosity ranges and fitter
  - path: findings/code/roman-j173931p725738-transient/p1084_measure.py
    label: Per-date results, limits, pair consistency and motion
  - path: findings/code/roman-j173931p725738-transient/p1084_roll.py
    label: Roll angles, bright stars, identical pointings, ring test
  - path: findings/code/roman-j173931p725738-transient/p1084_pixels.py
    label: Pixel and flag check
  - path: findings/code/roman-j173931p725738-transient/p1084_neighbours.py
    label: Neighbourhood
  - path: findings/code/roman-j173931p725738-transient/p1084_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-j173931p725738-transient/p1084_host.py
    label: Host and extinction queries
  - path: findings/code/roman-j173931p725738-transient/p1084_host2.py
    label: Redshift catalogues through endpoints that answered
  - path: findings/code/roman-j173931p725738-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j173931p725738-transient/17_rubin_cone.py
    label: Rubin alert cone search
  - path: findings/code/roman-j173931p725738-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j173931p725738-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j173931p725738-transient/match.py
    label: Skydex index match
  - path: findings/code/roman-j173931p725738-transient/coverage.py
    label: Archive coverage check
  repo: null
  data_inputs: 'Roman WFI programs 1084 (CAR-917: PFAC Deep Field), 1088 and 1028, L2 calibrated images and L4 per-exposure catalogues of 2026-10-01 to 2026-12-07, public bucket s3://stpubdata/roman/public/
    (anonymous HTTPS), as listed on 2026-12-11. Up to two detector-exposures per filter and date were read. Catalogue and archive queries as logged in the files above.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 ''CAR-917: PFAC Deep Field'' (PI Thomas Barclay), 1088 ''CAR-919: Dithered Grism Opportunity CAR'' (PI
    James Rhoads) and 1028 ''CAR-086 Alignment Star Tracker to WFI'' (PI Begona Vila), titles and investigators as given in the image metadata; data processed and served by the Roman Science Operations
    Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao, Alex Cao and Ayan Mitra, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao, Alex Cao and Ayan Mitra, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1088 and 1028
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-12'
  sources:
  - 'Transient Name Server, checked through the Fink mirror on 2026-12-12 02:46 UT (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec):
    nothing within 30 arcsec; nearest AT 2026ebu (ZTF26aahkasy, discovered 2026-02-23) at 545 arcsec. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (30 arcsec): none; the variable star GT Dra (Gaia G 8.2) is 84.5 arcsec away. NED (15 arcsec): one WISE source at 14.0 arcsec, no redshift. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none'
  - 'Legacy Surveys DR10 (5 arcsec): one source 0.99 arcsec away (the compact galaxy to the north-west; g 24.25, r 24.63, z 24.68). Legacy Surveys DR8 photometric redshifts (Duncan 2022, through a VizieR
    mirror; 10 arcsec): none. Pan-STARRS DR2 stack catalogue (5 arcsec): none. SDSS DR16 (10 arcsec, VizieR mirror): none. DESI DR1 (10 arcsec): none. Euclid Q1/DR1 (5 arcsec): none'
  - 'Rubin alerts (ALeRCE, Fink; 5 arcsec): none; declination +73 is outside the Rubin survey area (the ALeRCE control object was returned). ZTF alerts (ALeRCE, Fink; 5 arcsec): none'
  - 'X-ray: Chandra Source Catalog 2 and HEASARC: none'
  - 'Solar System, at 2026-10-29 13:03 and 13:19 UT: JPL SB-ident from Roman''s own position (Horizons -211), 0.5 deg box: 0 known objects. SkyBoT: 0. MPChecker (geocentric, 30 arcmin, V < 26): 0. MPC isolated
    tracklets within 0.6 deg and 3 days: 0. The position is at ecliptic latitude +83 degrees and the source is stationary for 38.5 days'
  - 'Other data at MAST: Roman WFI (the programs used here and their dispersed exposures), TESS, Pan-STARRS and GALEX; no HST or JWST observation'
  - 'Skydex position index (commit cc2d46c, 494 findings): no entry within 10 arcsec. Within 120 arcsec: two rows of roman-pfac-t-dwarf-candidates at 32 and 34 arcsec and table rows of roman-j173416p731800-lens-candidate
    at 78 to 117 arcsec; none is this source'
  - 'Lists of known transients kept for this search (the reported PFAC-field transients and the mirror tables): none within 5 arcsec; nearest AT 2026amvq at 1110 arcsec'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (connection failed); XMM archive (down); SMOKA (connection failed); NOIRLab catalogue service (database error); VizieR at CDS (timeout;
    a mirror was used); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); eROSITA-DE DR1 (no coverage of this half of the sky); pre-event Legacy Surveys, Pan-STARRS, GALEX, ZTF and WISE images
    (not inspected); the Transient Name Server directly'
  result: No catalogued source, alert or reported transient at this position. Queries were made on 2026-12-12 between 02:46 and 03:14 UT and validated on known objects; the Transient Name Server check is
    indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of the Roman PFAC deep field (programs 1084, 1088 and 1033) between its dates, with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This position came out in the strongest tier: a source present on a later date and absent on an earlier one in two filters (F129 and F184) and in four date pairs. After the first two amendments that tier holds 53 positions in the real data of this field against 2 in the scrambled-date control (see Left out for the third control).
- **Absent on five dates, then present on five.** Forced 0.2 arcsec aperture photometry on the calibrated images gives 31 ± 4 nJy in F158 over the ten exposures of 2026-10-01 to 2026-10-14, and 237 ± 14, 328 ± 13 and 257 ± 13 nJy on 2026-10-29, 2026-11-06 and 2026-12-07. F184 gives 23 ± 9 nJy before and 215 ± 21, 302 ± 20 and 254 ± 19 nJy on 2026-10-29, 2026-11-06 and 2026-12-01.
- **Five filters.** After the rise it is detected in every filter that observed it, F158 and F184 as above and F087 at 488 ± 9 nJy (2026-12-06), F106 at 679 ± 11 (2026-12-01), F129 at 451 ± 13 (2026-11-06) and 525 ± 10 (2026-12-01).
- **Five detectors.** The detections fall on WFI04, WFI13, WFI14, WFI17 and WFI10 at eight pixel positions. The two exposures of each filter and date agree: over ten such pairs the differences have an rms of 0.9 in units of their errors (largest 1.7).
- **It appeared while the telescope pointing was unchanged.** On 2026-10-14 and 2026-10-29 the F158 and F184 exposures used the same roll angle (236.5 to 236.7 degrees) and put the position on the same detector pixels (WFI04, x 2853 y 3912 and x 987 y 3939). At those two pointings F158 gave 10 ± 18 and 40 ± 18 nJy on 2026-10-14 and 255 ± 19 and 220 ± 19 nJy on 2026-10-29 (gains of 9.4 and 6.9 sigma); F184 gained 4.6 and 6.9 sigma. Anything fixed to the detector or to the telescope's orientation would be the same on both dates.
- **Point-like, with nothing around it changing.** The flux gained in a 0.4 arcsec aperture is 0.997 ± 0.023 times that in a 0.2 arcsec one after stellar aperture corrections (ten filter-dates). At twelve points on a circle 1.5 arcsec around the position the flux gained after 2026-10-29 is consistent with zero: rms 5 nJy in F158 against 247 ± 9 at the position, 10 nJy in F129 against 478 ± 11, 13 nJy in F184 against 230 ± 15.
- **It does not move.** Centroids in 20 exposures over 38.5 days give a rate of (-0.0003 ± 0.0002, +0.0000 ± 0.0002) arcsec per day east and north, a 2 sigma limit of 0.0009 arcsec per day. Within single nights the limits are 0.03 to 0.07 arcsec per hour.
- **Where it is.** 0.39 arcsec west of a faint extended source that the pipeline lists in 12 of the 30 pre-rise exposures (AB 25.4 in F158), and 1.02 arcsec south-east of a brighter compact galaxy (AB 24.3 in F158). No redshift is available for either.

## Measured
Forced 0.2 arcsec aperture photometry, means over the two exposures of each filter and date; fluxes in nJy:

| Date (UT) | F087 | F106 | F129 | F146 | F158 | F184 |
|---|---|---|---|---|---|---|
| 2026-10-01 | | | | | 34 ± 8 | 35 ± 21 |
| 2026-10-03 | | | 14 ± 10 | | | 19 ± 19 |
| 2026-10-05 | | | | 1 ± 21 | 30 ± 12 | |
| 2026-10-07 | | | 19 ± 10 | | 25 ± 8 | 11 ± 20 |
| 2026-10-10 | | 14 ± 13 | | | 43 ± 12 | -3 ± 20 |
| 2026-10-14 | 12 ± 11 | | | | 25 ± 13 | 53 ± 21 |
| 2026-10-17 | | 50 ± 14 | | | | |
| 2026-10-29 | | | | | 237 ± 14 | 215 ± 21 |
| 2026-11-06 | | | 451 ± 13 | | 328 ± 13 | 302 ± 20 |
| 2026-12-01 | | 679 ± 11 | 525 ± 10 | | | 254 ± 19 |
| 2026-12-06 | 488 ± 9 | | | | | |
| 2026-12-07 | | | | | 257 ± 13 | |

- AB magnitudes of the direct fluxes: F158 25.46 ± 0.06 (2026-10-29), 25.11 ± 0.04 (2026-11-06), 25.38 ± 0.05 (2026-12-07); F184 25.57 ± 0.11, 25.20 ± 0.07, 25.39 ± 0.08; F129 24.76 ± 0.03 (2026-11-06), 24.60 ± 0.02 (2026-12-01); F106 24.32 ± 0.02 (2026-12-01); F087 24.68 ± 0.02 (2026-12-06).
- Level before the rise, all exposures through 2026-10-14 combined: F158 31 ± 4 nJy (ten exposures on five dates; AB 27.7), F184 23 ± 9, F129 17 ± 7, F087 12 ± 11, F106 14 ± 13 (2026-10-10), F146 1 ± 21. The F158 level is 6.8 sigma above zero and steady from date to date: light of the faint extended source 0.39 arcsec away falls in the aperture. Subtracting it gives gained fluxes of 207 ± 14, 298 ± 13 and 226 ± 13 nJy in F158 (AB 25.61, 25.22, 25.52).
- Brightening in F158 between 2026-10-14 and 2026-10-29: a factor of at least 3.8 (from less than 62 nJy, the measured flux plus 3 sigma, to 237 nJy).
- F158 and F184 rise from 2026-10-29 to 2026-11-06 and are lower again on 2026-12-01 and 2026-12-07. The bluer filters were observed only on single later dates (F087, F106) or twice (F129), so there is no colour at one time except on 2026-12-01: F106 minus F129 = -0.28 ± 0.03 and F129 minus F184 = -0.79 ± 0.08 (AB), blue.
- 2026-10-17, F106: 50 ± 14 nJy (3.6 sigma) in two exposures of program 1088. The other candidate from this search, 15 arcmin away, shows the same excess in the same visit (52 ± 12 nJy), and neither is seen in F158 or F184 three days earlier. This is treated as a zero-level offset of that visit, not as a detection. It was not tested further.
- Exposures: 52 detector-exposures were measured (up to two per filter and date; more exist on several dates), 294 s each except 601 s (some F158) and 60 s (F146, program 1028). Six apertures contain a do-not-use pixel, all on 2026-10-10, before the rise (F106, F158 and F184 on WFI01 and WFI04; the F158 pair of that date disagrees, 75 ± 17 and 10 ± 17 nJy). On the detection dates no aperture contains one. The smallest distance to a detector edge is 149 pixels.
- The telescope roll angle was 266 degrees through 2026-10-07, 237 degrees from 2026-10-10 to 2026-11-06, 211 degrees on 2026-12-01 and 179 degrees on 2026-12-06 and 2026-12-07.
- Bright stars nearby: the variable star GT Dra (Gaia G 8.2) is 84.5 arcsec away, with the candidate at position angle 260 degrees from it, and a pair of G 8.0 and 8.4 stars is 127 arcsec away. In the telescope frame the direction from GT Dra to the candidate was 355, 24, 50 and 82 degrees at the four roll angles. The directions of the diffraction spikes were not computed; the tests above (unchanged pointing, ring, aperture ratio, five detectors) are used instead.
- Milky Way reddening at the position is E(B-V) = 0.030 (IRSA dust service, Schlafly and Finkbeiner scale); no correction is applied to the table.
- The pipeline catalogues have no source within 0.2 arcsec in any of the 32 exposures before 2026-10-29 and one in 19 of the 20 later exposures measured. Their width (median 0.32 arcsec) is larger than that of compact sources nearby (0.20), and 13 of 19 carry the extended flag: the catalogue blends the new source with the faint extended source beside it.

## Inferred
- **A supernova, most simply.** A stationary point source that appears between two dates, rises for at least eight days, and is fading 30 to 40 days later, next to faint galaxies at high Galactic latitude (+31 degrees) and 83 degrees from the ecliptic.
- **Class fits** under rules fixed before any new candidate was fitted (five classes, redshift free from 0.1 to 2.5 because no host redshift exists, one free constant per filter for the underlying light):

| Class | Verdict | Chi-square / dof | Difference from best | Redshift of best fit |
|---|---|---|---|---|
| Type Ia | allowed | 13.2 / 15 | 0 | 0.95 |
| Type IIn | excluded | 50.9 / 16 | +37.7 | 0.20 |
| Type II | excluded | 70.2 / 16 | +57.1 | 0.40 |
| Stripped-envelope | excluded | 76.3 / 16 | +63.1 | 0.30 |
| Superluminous stand-in | excluded | 98.5 / 14 | +85.3 | 1.90 |

- The Type Ia fit has redshift 0.95 ± 0.06, stretch x1 = -0.18 ± 0.82, colour c = -0.06 ± 0.06, maximum on 2026-11-18 (± 0.8 d) and peak absolute magnitude M_B = -19.16, all inside the normal range. The redshift comes from the light curve alone.
- Label under the fixed rules: "Ia-compatible (no host redshift)", confidence medium. The rules give "Type Ia candidate" only when a host redshift agrees with the fitted one, and none exists. Excluded means that no template of that class in the library fits; the core-collapse libraries have three to ten templates each and the superluminous one is a blackbody stand-in.
- The fixed rules were checked on simulated objects only for a two-date sampling pattern (small sets); their error rates for a light curve sampled like this one were not measured.
- **Not a Solar System object.** Its position is stable to 0.015 arcsec (rms) for 38.5 days.
- **Not an artefact of a bright star.** See the unchanged-pointing and ring tests under Evidence.
- **Host.** The faint extended source 0.39 arcsec east is the nearest galaxy light and passes the association rule used here (separation 2.3 times its size); the compact galaxy 1.02 arcsec away does not (4.9). Neither has a redshift, so the fitted redshift cannot be checked.

## Confidence
- A real, stationary, new point source: high. Five detectors, five filters, five dates, and a rise between two dates with identical pointing.
- A supernova: likely. Rise and decline over weeks at a fixed position beside faint galaxies. Judgment call; no spectrum.
- Type Ia at redshift about 0.95: the only class in the library that fits, but unconfirmed. It rests on template fits with a free redshift and no host redshift.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through the Fink mirror, not directly.

## Left out
- **Catalogue-level search, amended after freezing.** The cuts were frozen on 2026-12-11 (20:43 UT) before any field was unblinded. Amendments AM1 to AM5 and AM1b followed, made from what the unblinded lists and cut-flow counts of other fields showed; each is dated in the attached cut file. No amendment was made from this field's list.
- **One control is not clean.** The scrambled-date control gives 2 positions in this tier against 53 real. The control that splits single nights in two gives 101, so effects that differ between the exposures of one night (detector artefacts at one pointing, among others) produce more such positions than the sky does. Catalogue membership of this tier is therefore not the evidence; the forced photometry on the pixels is.
- **Not every position of the tier is real.** Of the 65 strongest-tier positions of this field measured on the pixels, 16 (this one included) change by 5 sigma in both F158 and F184. Several of those change only when the roll angle changes and lie near bright stars; they are rejected. Three rejected positions are within 2 arcmin of GT Dra, the star 84.5 arcsec from this candidate. This candidate differs from them in the tests under Evidence: it changes while roll and pixel position are unchanged, it is point-like, and the ring around it does not change.
- **Detection efficiency in this field was not measured.** The injection tests recorded in the cut file were made in another field (program 1062).
- **No spectrum extracted.** Roman prism and grism exposures contain the position; they are listed in the attached table and were not reduced. Before the rise: 6 prism exposures (1,141 s) and 30 grism exposures (5,706 s) on 2026-10-17 (program 1088). After the rise: 8 prism exposures of 699 s (5,594 s in all) on 2026-12-06, 22:22 to 23:48 UT, on detectors WFI10 and WFI11 (program 1084), with the expected trace on the detector in six of the eight.
- **Photometry is a subset.** Up to two exposures per filter and date were measured. The field has more on several dates.
- **Colours are not simultaneous** except on 2026-12-01; the fit, not the table, connects the filters.
- **Redshift.** No catalogue queried gives a redshift for either neighbouring galaxy. Legacy Surveys DR10 lists a source 0.99 arcsec away, at the compact galaxy's position (g 24.25, r 24.63, z 24.68, fitted as a point source); the DR8 photometric-redshift table has no entry within 10 arcsec.
- **Pre-event and other images not inspected.** The Legacy Surveys (2017 to 2018, catalogue depth g about 24.3), Pan-STARRS, ZTF (public data to 2026-02-05, about 22.6 mag at best), WISE and TESS cover the position; none was examined beyond catalogue queries and none reaches AB 24.3. MAST lists Roman, TESS, Pan-STARRS and GALEX data here and no HST or JWST image; the Euclid archive has nothing.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). ANTARES (connection failed), the XMM archive (down), SMOKA (connection failed), the NOIRLab catalogue service (database error) and VizieR at CDS (timeout) were unavailable; SDSS DR16 and the Legacy Surveys redshift table were reached through a VizieR mirror instead. Lasair, the Rubin Science Platform and HSC-SSP need accounts. eROSITA-DE DR1 does not cover this half of the sky. The Transient Name Server itself was not queried.
- The forced-photometry errors come from blank apertures in each cutout; they were not tuned. A 5 percent flux term is added in the fits.

## Open questions
- What are the redshifts of the two neighbouring galaxies, and does either agree with 0.95?
- Do the prism or grism exposures of this field, taken before and after the rise, show the source or a host emission line?
- What do the exposures not measured here (the full F158 and F129 sets) add to the light curve?

## Corrections
- 2026-12-12: Ayan Mitra added to the credit lines. No change to the measurements or the claim.
