---
id: roman-j174023p730300-transient
name: Roman J174023.13+730300.6
short_description: 'New red point of light by a faint galaxy in Roman images: absent to 14 Oct 2026, rising 29 Oct to 7 Dec; type unknown'
claim: 'Candidate transient: a stationary point source that is absent in Roman WFI images of 2026-10-01 to 2026-10-14 (15 ± 5 nJy in F158, ten exposures) and present from 2026-10-29, rising to 177 ± 14
  nJy in F158 (AB 25.78 ± 0.09, 2026-12-07) and 232 ± 18 nJy in F184 (AB 25.49 ± 0.09, 2026-12-01); detected on four dates, in four filters (F106 to F184) and on five detectors, not detected in F087; 0.78
  arcsec from a compact galaxy of unknown redshift. Supernova templates of four classes fit at redshift 1.4 or above and are not separated; no spectrum, no measured redshift.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j174023p730300-transient/f158_before.webp
    label: 2026-10-01 to 10-14 · F158, mean of 10 exposures (N up, E left)
  - src: findings/assets/roman-j174023p730300-transient/f158_d1029.webp
    label: 2026-10-29 · F158, 2 exposures (same pointing as 10-14)
  - src: findings/assets/roman-j174023p730300-transient/f158_d1106.webp
    label: 2026-11-06 · F158, 2 exposures
  - src: findings/assets/roman-j174023p730300-transient/f158_d12.webp
    label: 2026-12-07 · F158, 2 exposures
  - src: findings/assets/roman-j174023p730300-transient/f158_diff.webp
    label: F158 · all from 2026-10-29 minus before
  - src: findings/assets/roman-j174023p730300-transient/f184_before.webp
    label: 2026-10-01 to 10-14 · F184, mean of 10 exposures
  - src: findings/assets/roman-j174023p730300-transient/f184_d12.webp
    label: 2026-12-01 · F184, 2 exposures
  - src: findings/assets/roman-j174023p730300-transient/f184_diff.webp
    label: F184 · all from 2026-10-29 minus before
  - src: findings/assets/roman-j174023p730300-transient/f129_diff.webp
    label: F129 · 2026-11-06 and 12-01 minus 2026-10-03 and 10-07
  - src: findings/assets/roman-j174023p730300-transient/f106_d12.webp
    label: 2026-12-01 · F106, 2 exposures
  - src: findings/assets/roman-j174023p730300-transient/f087_d12.webp
    label: 2026-12-06 · F087, 2 exposures (not detected)
  cutout_label: Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre; the compact galaxy is 0.78" to the
    south-south-east, the larger galaxy 4.6" to the west (right)
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 265.096375
  dec_deg: 73.050169
  epoch_mjd: 61342.54
identifiers:
- Roman PFAC-field transient candidate P1084_T57
- ICRS 265.096375 +73.050169
summary_rows:
- label: brightness
  value: AB 25.78 ± 0.09 (F158, 2026-12-07)
  dim: F184 25.49 ± 0.09 and F129 25.65 ± 0.07 and F106 26.20 ± 0.10 (2026-12-01); F087 not detected (18 ± 10 nJy, 2026-12-06)
- label: before
  value: 15 ± 5 nJy in F158 (AB > 27.7)
  dim: ten exposures, 2026-10-01 to 10-14; bound = measured flux + 3 sigma; F184 17 ± 9, F129 17 ± 9 nJy
- label: rise
  value: 98 -> 163 -> 177 nJy in F158
  dim: 2026-10-29, 11-06, 12-07; F184 92 -> 157 -> 232 nJy (10-29, 11-06, 12-01); still rising at the last date
- label: detections
  value: 4 dates, 4 filters, 5 detectors
  dim: WFI04, WFI13, WFI11, WFI14, WFI01; rise of 4.7 sigma in F158 between two dates with identical roll and pixel position
- label: motion
  value: < 0.0015 arcsec/day
  dim: 2 sigma, 15 exposures over 38.5 days; ecliptic latitude +83 deg
- label: location
  value: 0.78 arcsec from a compact galaxy
  dim: not adopted as host (5.2 times its size); redshift unknown; Galactic latitude +31 deg
- label: class
  value: not determined
  dim: Ia, II, IIn and stripped-envelope templates all fit, at redshift 1.4 to 2.5 (inferred); superluminous stand-in excluded
viewer_data:
  export_pill: Absent on five dates to 2026-10-14 · rising on four dates from 2026-10-29 · red
  plot:
    mode: timeseries
    x_label: Days since 2026-10-01 00:00 UT (MJD 61314.0)
    y_label: Forced 0.2 arcsec aperture flux (nJy)
    x_min: -2
    x_max: 70
    y_min: -60
    y_max: 290
    y_ref: 0
    legend_pos: top-left
    series:
    - label: F087
      color: '#2563eb'
      style: points
      points:
      - - 13.215
        - 11.7
        - 11.2
      - - 66.851
        - 17.6
        - 10.0
    - label: F106
      color: '#0d9488'
      style: line+points
      points:
      - - 9.544
        - -4.5
        - 12.0
      - - 16.619
        - 51.6
        - 12.1
      - - 61.129
        - 119.8
        - 11.1
    - label: F129
      color: '#65a30d'
      style: line+points
      points:
      - - 2.931
        - 22.2
        - 12.9
      - - 6.052
        - 12.0
        - 13.1
      - - 36.14
        - 151.3
        - 10.0
      - - 61.19
        - 199.7
        - 12.0
    - label: F146
      color: '#a16207'
      style: points
      points:
      - - 4.589
        - 49.9
        - 20.3
    - label: F158
      color: '#ea580c'
      style: line+points
      points:
      - - 0.385
        - 12.2
        - 9.3
      - - 4.721
        - 26.1
        - 12.6
      - - 6.169
        - 10.7
        - 8.9
      - - 9.633
        - 21.3
        - 12.4
      - - 13.303
        - 10.1
        - 13.1
      - - 28.551
        - 97.5
        - 13.1
      - - 36.236
        - 162.7
        - 13.2
      - - 67.036
        - 176.5
        - 13.9
    - label: F184
      color: '#dc2626'
      style: line+points
      points:
      - - 0.333
        - -2.1
        - 18.8
      - - 2.975
        - 9.1
        - 20.6
      - - 6.097
        - 6.3
        - 21.3
      - - 9.589
        - 44.9
        - 21.0
      - - 13.259
        - 33.1
        - 21.1
      - - 28.596
        - 91.9
        - 20.9
      - - 36.185
        - 157.3
        - 20.5
      - - 61.226
        - 231.7
        - 18.4
reproduce:
  command: sh findings/code/roman-j174023p730300-transient/run_p1084_t57.sh
  files:
  - path: findings/code/roman-j174023p730300-transient/photometry.csv
    label: Forced photometry per date and filter (the plotted points), with limits and gained flux
  - path: findings/code/roman-j174023p730300-transient/forced_exposures.csv
    label: 'Forced photometry per exposure: detector, pixel position, roll angle, flags, centroid'
  - path: findings/code/roman-j174023p730300-transient/reference.csv
    label: Combined level and limits before the rise, per filter
  - path: findings/code/roman-j174023p730300-transient/measure.txt
    label: Time ranges, per-date and per-exposure results, pair consistency, aperture ratio, motion, coordinates
  - path: findings/code/roman-j174023p730300-transient/motion.json
    label: Motion fit over all detections and within single nights
  - path: findings/code/roman-j174023p730300-transient/roll.txt
    label: Roll angle per date, nearby Gaia stars and their direction in the telescope frame, identical-pointing comparison, ring test
  - path: findings/code/roman-j174023p730300-transient/roll_ring.csv
    label: 'Ring test: flux gained at twelve points 1.5 arcsec from the position'
  - path: findings/code/roman-j174023p730300-transient/pixels.txt
    label: Pixels and flags around the position, exposure by exposure
  - path: findings/code/roman-j174023p730300-transient/pixels.csv
    label: Aperture sums on all, unflagged and flagged pixels
  - path: findings/code/roman-j174023p730300-transient/neighbours.txt
    label: Pipeline catalogue rows at and around the position
  - path: findings/code/roman-j174023p730300-transient/hosts.csv
    label: Nearest extended Roman catalogue sources and the association measure
  - path: findings/code/roman-j174023p730300-transient/objects.csv
    label: Input to the class fits (flux mode, reddening, host fields)
  - path: findings/code/roman-j174023p730300-transient/classes.csv
    label: Class verdicts with chi-square, redshift and luminosity of each best fit
  - path: findings/code/roman-j174023p730300-transient/class_row.json
    label: Label, confidence and Type Ia fit parameters
  - path: findings/code/roman-j174023p730300-transient/class_fit.webp
    label: Best fit of each class on the light curve
  - path: findings/code/roman-j174023p730300-transient/RULES_classification.txt
    label: Classification rules fixed before the fits, with dated amendments and the simulation check
  - path: findings/code/roman-j174023p730300-transient/host.json
    label: NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)
  - path: findings/code/roman-j174023p730300-transient/host2.json
    label: SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls
  - path: findings/code/roman-j174023p730300-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls (both PFAC-field candidates)
  - path: findings/code/roman-j174023p730300-transient/rubin_cone.csv
    label: ALeRCE cone search for Rubin alert objects, with a control
  - path: findings/code/roman-j174023p730300-transient/archive_summary.csv
    label: Which public archives cover the position, with control results (the row lists behind it are rebuilt by coverage.py)
  - path: findings/code/roman-j174023p730300-transient/spec_coverage.csv
    label: Roman prism and grism exposures containing the position (listed, not reduced)
  - path: findings/code/roman-j174023p730300-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j174023p730300-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j174023p730300-transient/cutflow_T_pfac1084.csv
    label: Real versus scrambled-date and same-night control counts at each cut, PFAC field
  - path: findings/code/roman-j174023p730300-transient/amend_counts_pfac1084.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j174023p730300-transient/cat_candidates_pfac1084.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j174023p730300-transient/vet_p1084_multiepoch.csv
    label: Pixel-level F158 and F184 light curves of the 65 strongest-tier positions of the field
  - path: findings/code/roman-j174023p730300-transient/vet_p1084_roll.csv
    label: Roll-angle test of those positions
  - path: findings/code/roman-j174023p730300-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j174023p730300-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j174023p730300-transient/ztf_alerce.json
    label: The single ZTF alert object 4.0 arcsec away, as returned by ALeRCE
  - path: findings/code/roman-j174023p730300-transient/run_p1084_t57.sh
    label: Command sequence
  - path: findings/code/roman-j174023p730300-transient/p1084_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j174023p730300-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j174023p730300-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j174023p730300-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j174023p730300-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j174023p730300-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j174023p730300-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j174023p730300-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j174023p730300-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j174023p730300-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j174023p730300-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j174023p730300-transient/19_multiepoch_verdict.py
    label: Pixel-level change of each listed position
  - path: findings/code/roman-j174023p730300-transient/20_roll_check.py
    label: Roll-angle test of the listed positions
  - path: findings/code/roman-j174023p730300-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j174023p730300-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j174023p730300-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j174023p730300-transient/cls_host.py
    label: Host association from the Roman catalogues
  - path: findings/code/roman-j174023p730300-transient/cls_classify.py
    label: Class verdicts under the fixed rules
  - path: findings/code/roman-j174023p730300-transient/cls_fit.py
    label: Template classes, luminosity ranges and fitter
  - path: findings/code/roman-j174023p730300-transient/p1084_measure.py
    label: Per-date results, limits, pair consistency and motion
  - path: findings/code/roman-j174023p730300-transient/p1084_roll.py
    label: Roll angles, bright stars, identical pointings, ring test
  - path: findings/code/roman-j174023p730300-transient/p1084_pixels.py
    label: Pixel and flag check
  - path: findings/code/roman-j174023p730300-transient/p1084_neighbours.py
    label: Neighbourhood
  - path: findings/code/roman-j174023p730300-transient/p1084_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-j174023p730300-transient/p1084_host.py
    label: Host and extinction queries
  - path: findings/code/roman-j174023p730300-transient/p1084_host2.py
    label: Redshift catalogues through endpoints that answered
  - path: findings/code/roman-j174023p730300-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j174023p730300-transient/17_rubin_cone.py
    label: Rubin alert cone search
  - path: findings/code/roman-j174023p730300-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j174023p730300-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j174023p730300-transient/match.py
    label: Skydex index match
  - path: findings/code/roman-j174023p730300-transient/coverage.py
    label: Archive coverage check
  repo: null
  data_inputs: 'Roman WFI programs 1084 (CAR-917: PFAC Deep Field), 1088 and 1028, L2 calibrated images and L4 per-exposure catalogues of 2026-10-01 to 2026-12-07, public bucket s3://stpubdata/roman/public/
    (anonymous HTTPS), as listed on 2026-12-11. Up to two detector-exposures per filter and date were read. Catalogue and archive queries as logged in the files above.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 ''CAR-917: PFAC Deep Field'' (PI Thomas Barclay), 1088 ''CAR-919: Dithered Grism Opportunity CAR'' (PI
    James Rhoads) and 1028 ''CAR-086 Alignment Star Tracker to WFI'' (PI Begona Vila), titles and investigators as given in the image metadata; data processed and served by the Roman Science Operations
    Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1088 and 1028
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-12'
  sources:
  - 'Transient Name Server, checked through the Fink mirror on 2026-12-12 02:46 UT (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec):
    nothing within 30 arcsec; nearest AT 2026ebu (ZTF26aahkasy, discovered 2026-02-23) at 641 arcsec. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (30 arcsec): none. NED (15 arcsec): two WISE sources at 9.9 and 13.5 arcsec, no redshift. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none'
  - 'Legacy Surveys DR10 (5 arcsec): one source 4.6 arcsec away (the larger galaxy; g 24.2, r 22.9, z 22.3), with a DR8 photometric redshift of 0.50 ± 0.18 (Duncan 2022, through a VizieR mirror). Pan-STARRS
    DR2 stack catalogue (5 arcsec): the same galaxy at 4.3 arcsec. SDSS DR16 (10 arcsec, VizieR mirror): none. DESI DR1 (10 arcsec): none. Euclid Q1/DR1 (5 arcsec): none'
  - 'Rubin alerts (ALeRCE, Fink; 5 arcsec): none; declination +73 is outside the Rubin survey area (the ALeRCE control object was returned). ZTF alerts: Fink none within 5 arcsec; ALeRCE lists ZTF20aauxlyw
    4.0 arcsec away, a single r = 19.1 alert on 2020-04-15 with real-bogus score 0.23 (not this source)'
  - 'X-ray: Chandra Source Catalog 2 and HEASARC: none'
  - 'Solar System, at 2026-10-29 13:03 UT: JPL SB-ident from Roman''s own position (Horizons -211), 0.5 deg box: 0 known objects. SkyBoT: 0. MPChecker (geocentric, 30 arcmin, V < 26): 0. MPC isolated tracklets
    within 0.6 deg and 3 days: 0. The position is at ecliptic latitude +83 degrees and the source is stationary for 38.5 days'
  - 'Other data at MAST: Roman WFI (the programs used here and their dispersed exposures), TESS, Pan-STARRS and GALEX; no HST or JWST observation'
  - 'Skydex position index (commit cc2d46c, 494 findings): no entry within 10 arcsec. Within 120 arcsec: three rows of roman-wfi-hot-pixel-false-transients at about 90 arcsec; none is this source'
  - 'Lists of known transients kept for this search (the reported PFAC-field transients and the mirror tables): none within 5 arcsec; nearest AT 2026amvq at 1052 arcsec'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (HTTP 500); XMM archive (down); SMOKA (connection failed); NOIRLab catalogue service (database error); VizieR at CDS (timeout; a mirror
    was used); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); eROSITA-DE DR1 (no coverage of this half of the sky); pre-event Legacy Surveys, Pan-STARRS, GALEX, ZTF and WISE images (not inspected);
    the Transient Name Server directly'
  result: No catalogued source, alert or reported transient at this position. Queries were made on 2026-12-12 between 02:46 and 03:14 UT and validated on known objects; the Transient Name Server check is
    indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of the Roman PFAC deep field (programs 1084, 1088 and 1033) between its dates, with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This position came out in the strongest tier: a source present on a later date and absent on an earlier one in two filters (F129 and F184) and in four date pairs. After the first two amendments that tier holds 53 positions in the real data of this field against 2 in the scrambled-date control (see Left out for the third control).
- **Absent on five dates, then rising on four.** Forced 0.2 arcsec aperture photometry on the calibrated images gives 15 ± 5 nJy in F158 over the ten exposures of 2026-10-01 to 2026-10-14, then 98 ± 13, 163 ± 13 and 177 ± 14 nJy on 2026-10-29, 2026-11-06 and 2026-12-07. F184 gives 17 ± 9 nJy before, then 92 ± 21, 157 ± 21 and 232 ± 18 nJy on 2026-10-29, 2026-11-06 and 2026-12-01. F129 gives 17 ± 9 nJy before, then 151 ± 10 (2026-11-06) and 200 ± 12 (2026-12-01).
- **Red.** F106 shows 120 ± 11 nJy on 2026-12-01. F087 shows 18 ± 10 nJy on 2026-12-06, which is not a detection, one day before 177 ± 14 nJy in F158.
- **Five detectors.** The detections fall on WFI04, WFI13, WFI11, WFI14 and WFI01 at eight pixel positions. Over the ten exposure pairs of the detection dates the differences have an rms of 1.3 in units of their errors (largest 2.6).
- **It appeared while the telescope pointing was unchanged.** On 2026-10-14, 2026-10-29 and (F184) 2026-11-06 the exposures used the same roll angle (236.7 degrees) and put the position on the same detector pixels (WFI04, x 3216 y 2973 and x 3222 y 1077). On those pixels F158 went from 10 ± 13 nJy (2026-10-14) to 98 ± 13 (2026-10-29), a gain of 4.7 sigma, and F184 from 33 ± 21 (2026-10-14) to 157 ± 21 (2026-11-06), 4.2 sigma. Anything fixed to the detector or to the telescope's orientation would be the same on those dates. The source then stays, and brightens, at two further roll angles and on three other detectors.
- **Point-like, with nothing around it changing.** The flux gained in a 0.4 arcsec aperture is 0.93 ± 0.07 times that in a 0.2 arcsec one after stellar aperture corrections (eight filter-dates). At twelve points on a circle 1.5 arcsec around the position the flux gained after 2026-10-29 is consistent with zero: rms 10 nJy in F129 against 154 ± 12 at the position, 10 nJy in F158 against 130 ± 10, 13 nJy in F184 against 149 ± 15 (largest single point 2.6 sigma).
- **It does not move.** Centroids in 15 exposures over 38.5 days give a rate of (-0.0005 ± 0.0004, -0.0001 ± 0.0003) arcsec per day east and north, a 2 sigma limit of 0.0015 arcsec per day. Within single nights the limits are 0.024 arcsec per hour (2026-11-06, 2.8 hours) and 0.041 (2026-12-01).
- **Where it is.** 0.78 arcsec north-north-west of a compact galaxy (AB 24.8 in F158; the candidate is at position angle 340 degrees from it), and 4.6 arcsec east of a larger galaxy (AB 21.9 in F158). No spectroscopic redshift is available for either.

## Measured
Forced 0.2 arcsec aperture photometry, means over the exposures of each filter and date (two, except three in F106 on 2026-10-17); fluxes in nJy:

| Date (UT) | F087 | F106 | F129 | F146 | F158 | F184 |
|---|---|---|---|---|---|---|
| 2026-10-01 | | | | | 12 ± 9 | -2 ± 19 |
| 2026-10-03 | | | 22 ± 13 | | | 9 ± 21 |
| 2026-10-05 | | | | 50 ± 20 | 26 ± 13 | |
| 2026-10-07 | | | 12 ± 13 | | 11 ± 9 | 6 ± 21 |
| 2026-10-10 | | -5 ± 12 | | | 21 ± 12 | 45 ± 21 |
| 2026-10-14 | 12 ± 11 | | | | 10 ± 13 | 33 ± 21 |
| 2026-10-17 | | 52 ± 12 | | | | |
| 2026-10-29 | | | | | 98 ± 13 | 92 ± 21 |
| 2026-11-06 | | | 151 ± 10 | | 163 ± 13 | 157 ± 21 |
| 2026-12-01 | | 120 ± 11 | 200 ± 12 | | | 232 ± 18 |
| 2026-12-06 | 18 ± 10 | | | | | |
| 2026-12-07 | | | | | 177 ± 14 | |

- AB magnitudes of the direct fluxes: F158 26.43 ± 0.15 (2026-10-29), 25.87 ± 0.09 (2026-11-06), 25.78 ± 0.09 (2026-12-07); F184 26.49 ± 0.25, 25.91 ± 0.14, 25.49 ± 0.09 (2026-12-01); F129 25.95 ± 0.07 (2026-11-06), 25.65 ± 0.07 (2026-12-01); F106 26.20 ± 0.10 (2026-12-01).
- Level before the rise, all exposures through 2026-10-14 combined: F158 15 ± 5 nJy (ten exposures on five dates), F184 17 ± 9, F129 17 ± 9, F087 12 ± 11, F106 -5 ± 12 (2026-10-10), F146 50 ± 20 (60 s exposures). In AB, the measured flux plus 3 sigma: fainter than 27.7 in F158, 27.3 in F184 and F129. The F158 level is 3.1 sigma above zero; the wings of the compact galaxy 0.78 arcsec away may contribute.
- Brightening in F158: a factor of at least 6 from before 2026-10-14 (less than 29 nJy) to 2026-12-07.
- It is still rising at the last date in every filter with two or more detections: F158 by a factor 1.8 between 2026-10-29 and 2026-12-07, F184 by 2.5 between 2026-10-29 and 2026-12-01, F129 by 1.3 between 2026-11-06 and 2026-12-01.
- Colours on 2026-12-01 (same visit): F106 minus F129 = 0.55 ± 0.12, F129 minus F184 = 0.16 ± 0.11 (AB). F087 on 2026-12-06 against F158 on 2026-12-07: F087 minus F158 greater than 1.4 (F087 taken as less than its measured flux plus 3 sigma, 48 nJy, AB 27.2).
- 2026-10-17, F106: 52 ± 12 nJy (4.3 sigma) in three exposures of program 1088. The other candidate from this search, 15 arcmin away, shows the same excess in the same visit (50 ± 14 nJy), and neither is seen in F158 or F184 three days earlier or in F106 seven days earlier. This is treated as a zero-level offset of that visit, not as a detection. It was not tested further.
- Two exposure pairs on detection dates disagree more than their errors suggest: F158 on 2026-12-07 (141 ± 20 and 212 ± 20 nJy; the first has one do-not-use pixel in the aperture, which carries 0.3 percent of the aperture sum) and F184 on 2026-12-01 (chi-square 4.2 for one degree of freedom, detectors WFI11 and WFI14).
- Exposures: 53 detector-exposures were measured (up to two per filter and date, three once; more exist on several dates), 294 s each except 601 s (some F158) and 60 s (F146, program 1028). Two apertures contain a do-not-use pixel (2026-12-06 F087 and 2026-12-07 F158, the same detector pixel). The smallest distance to a detector edge is 63 pixels (2026-10-03 to 2026-10-07, before the rise); on detection dates it is 147 pixels or more.
- The telescope roll angle was 266 degrees through 2026-10-07, 237 degrees from 2026-10-10 to 2026-11-06, 211 degrees on 2026-12-01 and 179 degrees on 2026-12-06 and 2026-12-07.
- Bright stars nearby: the nearest Gaia star brighter than G 16 is 65.8 arcsec away (G 15.0, the candidate at position angle 353 degrees from it); three more of G 14.8 to 15.3 lie at 72 to 97 arcsec. The nearest star brighter than G 12 is 185 arcsec away (G 11.9). In the telescope frame the direction from the G 15.0 star to the candidate was 87, 117, 142 and 174 degrees at the four roll angles. The directions of the diffraction spikes were not computed; the tests above (unchanged pointing, ring, aperture ratio, five detectors) are used instead.
- Milky Way reddening at the position is E(B-V) = 0.030 (IRSA dust service, Schlafly and Finkbeiner scale); no correction is applied to the table.
- The pipeline catalogues have no source within 0.2 arcsec in any of the 33 exposures before 2026-10-29 and one in 14 of the 20 later exposures measured (signal-to-noise 6.7 to 13.7). Their median width is 0.25 arcsec against 0.23 for point-like rows nearby.
- Neighbours in the Roman catalogues: the compact galaxy 0.78 arcsec away (width 0.33 arcsec; AB 25.3 in F087, 24.8 in F106 to F184); the larger galaxy 4.58 arcsec away at position angle 254 degrees (AB 22.4 in F087, 21.9 in F158), which is the Legacy Surveys source with g 24.2, r 22.9, z 22.3 and a photometric redshift of 0.50 ± 0.18 (Duncan 2022).

## Inferred
- **A supernova at high redshift, most simply; the type cannot be told.** A stationary point source that appears between two dates and keeps rising for at least 39 days, red, beside a faint galaxy, at Galactic latitude +31 degrees and 83 degrees from the ecliptic.
- **Class fits** under rules fixed before any new candidate was fitted (five classes, redshift free from 0.1 to 2.5 because no host redshift exists, one free constant per filter for the underlying light):

| Class | Verdict | Chi-square / dof | Difference from best | Redshift of best fit | Peak M_B of best fit |
|---|---|---|---|---|---|
| Stripped-envelope | allowed | 14.0 / 16 | 0 | 1.4 | -18.9 |
| Type IIn | allowed | 14.2 / 16 | +0.2 | 2.5 | -20.8 |
| Type Ia | allowed | 15.0 / 15 | +1.0 | 1.9 | -19.1 |
| Type II | allowed | 19.9 / 16 | +5.9 | 1.9 | -19.2 |
| Superluminous stand-in | excluded | 39.6 / 14 | +25.6 | 2.5 | -20.3 |

- Four of the five classes fit and are not separated. Label under the fixed rules: "Ia-compatible (not separated from II, IIn and stripped-envelope)", confidence low. The Type Ia fit has redshift 1.90 ± 0.08, x1 = -1.4 ± 1.4, c = 0.17 ± 0.11 and maximum on 2026-11-24 (± 2.4 d).
- Every acceptable fit puts the source at redshift 1.4 or above: the fits need the drop between F106 and F087 and the slow rise. This is a statement about the templates, not a measured redshift. The Type IIn fit sits at the edge of the redshift grid and the Type II fit at the bright edge of its allowed luminosity range.
- **Host not identified.** The compact galaxy 0.78 arcsec away is the nearest, but at 5.2 times its catalogue size it fails the association rule used here (4). Its colours are flat from F106 to F184 and 0.5 mag fainter in F087. The larger galaxy 4.6 arcsec away is at 6.7 times its size. If the source were at that galaxy's photometric redshift of 0.5 it would have an absolute magnitude of only -16.0 at a rest wavelength of 1.05 micron on 2026-12-07, and 4.6 arcsec would be 28 kpc; the template fits do not favour this.
- **Not a Solar System object.** Its position is stable to 0.02 arcsec for 38.5 days.
- **Not an artefact of a bright star.** No star brighter than G 14.8 lies within 150 arcsec and none brighter than G 12 within 185 arcsec; see the unchanged-pointing and ring tests under Evidence.
- **Galactic alternatives.** A red variable star or a cool dwarf in the halo would have to brighten by more than a factor of 6 from below AB 27.7 in F158 and keep rising for 39 days. This was not tested against any model and is not excluded by the data alone.

## Confidence
- A real, stationary, new point source: high. Five detectors, four filters, four dates, signal-to-noise 13 in the gained flux of each of F129 and F158. The rise at unchanged pointing is 4.7 sigma in F158.
- A supernova: likely. Judgment call; no spectrum and no decline observed yet.
- Class and redshift: not determined. Four classes fit; the redshift is not measured.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through the Fink mirror, not directly.

## Left out
- **Catalogue-level search, amended after freezing.** The cuts were frozen on 2026-12-11 (20:43 UT) before any field was unblinded. Amendments AM1 to AM5 and AM1b followed, made from what the unblinded lists and cut-flow counts of other fields showed; each is dated in the attached cut file. No amendment was made from this field's list.
- **One control is not clean.** The scrambled-date control gives 2 positions in this tier against 53 real. The control that splits single nights in two gives 101, so effects that differ between the exposures of one night (detector artefacts at one pointing, among others) produce more such positions than the sky does. Catalogue membership of this tier is therefore not the evidence; the forced photometry on the pixels is.
- **Not every position of the tier is real.** Of the 65 strongest-tier positions of this field measured on the pixels, 16 (this one included) change by 5 sigma in both F158 and F184. Several of those change only when the roll angle changes and lie near bright stars; they are rejected.
- **Detection efficiency in this field was not measured.** The injection tests recorded in the cut file were made in another field (program 1062).
- **A single ZTF alert 4 arcsec away is not this source.** ZTF20aauxlyw: one r-band alert of magnitude 19.1 on 2020-04-15, 4.0 arcsec north, with a real-bogus score of 0.23 and no other detection in 2,217 visits. It is 6.5 years earlier and more than 6 magnitudes brighter than this source.
- **No spectrum extracted.** Roman prism and grism exposures contain the position; they are listed in the attached table and were not reduced. Before the rise: 15 prism exposures (2,889 s) and 50 grism exposures (9,669 s) on 2026-10-16 and 2026-10-17 (programs 1036 and 1088). After the rise: 6 prism exposures of 699 s (4,195 s in all) on 2026-12-06, 22:22 to 23:48 UT, on detectors WFI01 and WFI02 (program 1084), with the expected trace on the detector in all six. At AB 25.8 the source is faint for these.
- **Photometry is a subset.** Up to two exposures per filter and date were measured (three once). The field has more on several dates.
- **Colours are not simultaneous** except on 2026-12-01.
- **Redshift.** No catalogue queried gives a redshift for the compact galaxy. The photometric redshift quoted for the larger galaxy has an error of 0.18.
- **Pre-event and other images not inspected.** The Legacy Surveys (2017 to 2018, catalogue depth g about 24.3), Pan-STARRS, ZTF (public data to 2026-02-05, about 22.6 mag at best), WISE and TESS cover the position; none was examined beyond catalogue queries and none reaches AB 25.8. MAST lists Roman, TESS, Pan-STARRS and GALEX data here and no HST or JWST image; the Euclid archive has nothing.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). ANTARES (HTTP 500), the XMM archive (down), SMOKA (connection failed), the NOIRLab catalogue service (database error) and VizieR at CDS (timeout) were unavailable; SDSS DR16 and the Legacy Surveys redshift table were reached through a VizieR mirror instead. Lasair, the Rubin Science Platform and HSC-SSP need accounts. eROSITA-DE DR1 does not cover this half of the sky. The Transient Name Server itself was not queried.
- The fixed classification rules were checked on simulated objects only for a two-date sampling pattern (small sets); their error rates for a light curve sampled like this one were not measured.
- The forced-photometry errors come from blank apertures in each cutout; they were not tuned. A 5 percent flux term is added in the fits.

## Open questions
- Has it peaked, and how does it decline, in later images of this field?
- What is the redshift of the compact galaxy 0.78 arcsec away?
- Do the six prism exposures of 2026-12-06 show the source?
