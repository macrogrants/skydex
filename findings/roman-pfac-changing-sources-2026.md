---
id: roman-pfac-changing-sources-2026
name: Changing sources in the Roman PFAC deep field, October to December 2026
batch_count: 10
short_description: 'Ten sources brightening or fading in Roman PFAC deep-field images, Oct-Dec 2026: 5 transient, 5 variable candidates'
claim: 'Candidates: ten stationary sources in Roman WFI images of the PFAC deep field (programs 1084, 1088, 1033 and 1028) whose flux changes in the same sense in F158 and F184 between 2026-10-01 and 2026-12-07
  and that pass reality tests fixed before they were run (two detector positions, roll angle and diffraction spikes, persistence of bright stars, other filters). Five are transient candidates, with a rise
  from a flat or empty start; the lead, P1084_F07, rose from 315 ± 7 to 675 ± 18 nJy in F158 between 2026-10-07 and 10-29 and then declined. Five are variable-source candidates. Eight of the ten are recovered
  independently by a pixel-difference search with its own frozen rules. Four of the ten pass the roll-angle test only through amendments made after results were seen. No spectrum or host redshift; the classes
  are not established.'
claim_type: new discovery
status: candidate
kind: transient-and-variable-source-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-pfac-changing-sources-2026/F07_f158_ref.webp
    label: F07 · F158 · mean of 6 exposures on the reference dates (N up, E left)
  - src: findings/assets/roman-pfac-changing-sources-2026/F07_f158_chg.webp
    label: F07 · F158 · mean of 12 exposures on the change dates
  - src: findings/assets/roman-pfac-changing-sources-2026/F07_f158_diff.webp
    label: F07 · F158 · change minus reference
  - src: findings/assets/roman-pfac-changing-sources-2026/F04_f158_diff.webp
    label: F04 · F158 · change minus reference (6 and 14 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F11_f158_diff.webp
    label: F11 · F158 · change minus reference (2 and 6 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F13_f158_diff.webp
    label: F13 · F158 · change minus reference (12 and 4 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F15_f158_diff.webp
    label: F15 · F158 · change minus reference (8 and 4 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F19_f158_diff.webp
    label: F19 · F158 · change minus reference (6 and 2 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F23_f158_diff.webp
    label: F23 · F158 · change minus reference (4 and 14 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F00_f158_diff.webp
    label: F00 · F158 · change minus reference (6 and 4 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/F03_f158_diff.webp
    label: F03 · F158 · change minus reference (10 and 4 exposures)
  - src: findings/assets/roman-pfac-changing-sources-2026/T71_f158_diff.webp
    label: T71 · F158 · change minus reference (4 and 14 exposures)
  cutout_label: Roman WFI F158 · one linear stretch per object (the difference uses the same scale, centred on zero) · do-not-use, dead and hot pixels left out · each position is at the centre; the change-date
    image of every object is in the assets folder (<id>_f158_chg.webp)
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 263.028278
  dec_deg: 73.156938
  epoch_mjd: 61342.54
identifiers:
- Roman J173849.79+730815.3 (P1084_F04)
- Roman J173206.79+730925.0 (P1084_F07, lead object)
- Roman J173748.62+724818.2 (P1084_F11)
- Roman J173459.31+732119.2 (P1084_F13)
- Roman J174220.77+730703.5 (P1084_F15)
- Roman J173108.30+725533.8 (P1084_F19)
- Roman J173432.56+731741.2 (P1084_F23)
- Roman J174039.60+731047.5 (P1084_F00)
- Roman J173614.64+730707.0 (P1084_F03)
- Roman J173205.31+725854.6 (P1084_T71)
- PFAC deep field, Roman programs 1084, 1088, 1033, 1028
summary_rows:
- label: objects
  value: 10 of 13 claimed
  dim: transient candidates F07, F04, F11, F23, T71; variable-source candidates F13, F15, F19, F00, F03; F10 fails the roll test, T73 is a latent image, F21 withheld
- label: lead (F07)
  value: 315 -> 675 -> 507 nJy in F158
  dim: flat 2026-10-01 to 10-07; peak 10-29 at AB 24.33 ± 0.03; 12-07; rise inside one roll block at 10.1 sigma (F158) and 6.3 sigma (F184)
- label: amendments
  value: 4 of 10 pass the roll test only through an amendment
  dim: 'AM1 (post hoc): F04, F23; AM2 (before its ring test): F11, T71'
- label: second method
  value: 8 of 10 recovered by pixel differences
  dim: own rules frozen 2026-12-11; 110 real positions claimed, 0 of 485 controls
- label: persistence
  value: no bright star at the source pixel
  dim: 33 to 131 preceding exposures per object checked; T73 fails
- label: known
  value: none reported
  dim: 'Transient Name Server (Fink mirror), ZTF and Rubin alerts, SIMBAD: nothing within the search radii'
viewer_data:
  export_pill: 10 of 13 coherent changes claimed · 5 transient and 5 variable-source candidates · lead P1084_F07
  plot:
    mode: timeseries
    x_label: Days since 2026-10-01 00:00 UT (MJD 61314.0)
    y_label: F158 flux minus reference level (nJy)
    x_min: -2
    x_max: 70
    y_min: -100.0
    y_max: 1400.0
    y_ref: 0
    legend_pos: top-left
    series:
    - label: F04 (F158 minus its level on the reference dates)
      color: '#2563eb'
      style: line+points
      points:
      - - 0.406
        - 32.2
        - 26.7
      - - 4.721
        - -4.8
        - 27.6
      - - 6.169
        - 11.7
        - 26.3
      - - 9.611
        - -6.7
        - 27.0
      - - 13.31
        - -7.5
        - 27.4
      - - 28.558
        - -36.2
        - 26.4
      - - 36.24
        - 11.5
        - 27.6
      - - 37.631
        - 113.0
        - 29.8
      - - 61.307
        - 431.7
        - 35.4
      - - 67.044
        - 381.7
        - 34.3
    - label: F07 (F158 minus its level on the reference dates)
      color: '#dc2626'
      style: line+points
      points:
      - - 0.384
        - -6.5
        - 10.8
      - - 4.717
        - 5.1
        - 14.9
      - - 6.147
        - 3.9
        - 10.7
      - - 9.618
        - 125.9
        - 14.8
      - - 13.292
        - 267.1
        - 16.5
      - - 28.54
        - 359.8
        - 17.7
      - - 36.299
        - 287.8
        - 16.1
      - - 61.318
        - 179.0
        - 14.6
      - - 67.01
        - 191.6
        - 15.9
    - label: F11 (F158 minus its level on the reference dates)
      color: '#0d9488'
      style: line+points
      points:
      - - 4.719
        - 2.7
        - 18.5
      - - 6.18
        - 8.7
        - 18.3
      - - 36.248
        - -11.2
        - 18.2
      - - 67.044
        - 517.8
        - 26.2
    - label: F13 (F158 minus its level on the reference dates)
      color: '#a16207'
      style: line+points
      points:
      - - 0.428
        - 95.8
        - 15.7
      - - 4.668
        - 283.2
        - 21.0
      - - 6.126
        - 295.7
        - 19.2
      - - 13.303
        - 455.1
        - 23.8
      - - 28.551
        - 436.1
        - 23.6
      - - 36.301
        - 324.2
        - 21.7
      - - 37.631
        - 370.3
        - 22.4
      - - 61.307
        - 28.6
        - 17.6
      - - 67.006
        - -26.6
        - 17.0
    - label: F15 (F158 minus its level on the reference dates)
      color: '#7c3aed'
      style: line+points
      points:
      - - 0.377
        - 4.6
        - 9.0
      - - 9.633
        - -8.2
        - 12.0
      - - 13.303
        - 43.7
        - 12.7
      - - 28.551
        - 72.6
        - 12.5
      - - 36.232
        - 150.5
        - 13.7
      - - 61.329
        - 216.7
        - 14.6
      - - 67.044
        - 216.7
        - 14.8
    - label: F19 (F158 minus its level on the reference dates)
      color: '#65a30d'
      style: line+points
      points:
      - - 13.303
        - 0.0
        - 14.6
      - - 28.551
        - 400.4
        - 19.4
      - - 36.268
        - 593.6
        - 22.4
      - - 67.014
        - 1230.2
        - 33.1
    - label: F23 (F158 minus its level on the reference dates)
      color: '#db2777'
      style: line+points
      points:
      - - 0.406
        - 8.7
        - 9.3
      - - 4.67
        - -4.8
        - 13.1
      - - 6.115
        - 0.3
        - 12.0
      - - 13.303
        - -6.7
        - 13.4
      - - 28.551
        - -15.7
        - 11.7
      - - 36.287
        - 10.5
        - 12.7
      - - 37.631
        - 2.0
        - 12.6
      - - 61.318
        - 118.0
        - 12.9
      - - 67.021
        - 264.5
        - 15.2
    - label: F00 (F158 minus its level on the reference dates)
      color: '#0891b2'
      style: line+points
      points:
      - - 0.406
        - 171.2
        - 10.7
      - - 9.633
        - 157.6
        - 13.3
      - - 13.303
        - 140.1
        - 14.5
      - - 28.551
        - 123.2
        - 12.5
      - - 36.24
        - 77.5
        - 13.1
      - - 37.631
        - 84.3
        - 14.2
      - - 61.312
        - 24.3
        - 13.9
      - - 67.044
        - -21.9
        - 13.2
    - label: F03 (F158 minus its level on the reference dates)
      color: '#ea580c'
      style: line+points
      points:
      - - 0.384
        - 276.0
        - 11.6
      - - 4.67
        - 229.0
        - 13.9
      - - 6.136
        - 251.0
        - 11.1
      - - 9.622
        - 188.1
        - 13.3
      - - 13.303
        - 228.6
        - 15.6
      - - 28.551
        - 144.5
        - 12.7
      - - 36.281
        - 97.6
        - 12.1
      - - 37.631
        - 91.5
        - 12.5
      - - 61.318
        - 11.9
        - 12.9
      - - 67.029
        - -12.1
        - 13.0
    - label: T71 (F158 minus its level on the reference dates)
      color: '#475569'
      style: line+points
      points:
      - - 4.721
        - 1.1
        - 13.4
      - - 6.169
        - 5.6
        - 9.0
      - - 9.622
        - -8.3
        - 12.5
      - - 13.292
        - -1.8
        - 12.8
      - - 28.54
        - -12.1
        - 13.7
      - - 36.262
        - 16.9
        - 17.7
      - - 61.324
        - 63.1
        - 18.0
      - - 67.014
        - 141.2
        - 13.6
reproduce:
  command: sh findings/code/roman-pfac-changing-sources-2026/run_p1084_batch.sh
  files:
  - path: findings/code/roman-pfac-changing-sources-2026/photometry_by_date.csv
    label: 'Forced photometry per object, date and filter: flux, errors with and without the 2 per cent floor, AB or limit, reference level, difference and its significance'
  - path: findings/code/roman-pfac-changing-sources-2026/forced_exposures.csv
    label: 'Forced photometry per exposure: detector, pixel position, roll angle, both apertures, flags, centroid'
  - path: findings/code/roman-pfac-changing-sources-2026/reference_levels.csv
    label: Reference level per object and filter with the chi-square of the reference dates
  - path: findings/code/roman-pfac-changing-sources-2026/TESTS_2026-12-12.txt
    label: The tests as written before the measurements, with the three dated amendments and their reasons
  - path: findings/code/roman-pfac-changing-sources-2026/tests.csv
    label: Results of R1, R2 (as written and through each amendment), R4 and R5 for all thirteen positions
  - path: findings/code/roman-pfac-changing-sources-2026/verdicts.csv
    label: Verdict per position with the result of each test
  - path: findings/code/roman-pfac-changing-sources-2026/detector_positions.csv
    label: 'R1: detector positions, pair agreement and excess per change date'
  - path: findings/code/roman-pfac-changing-sources-2026/spikes_measured.csv
    label: Diffraction-spike directions measured on a G 8.2 star at three roll angles
  - path: findings/code/roman-pfac-changing-sources-2026/spike_reach.csv
    label: Excess along the spikes of that star against radius, in a 0.2 arcsec aperture
  - path: findings/code/roman-pfac-changing-sources-2026/spike_predictions.csv
    label: Predicted spike directions of Gaia stars brighter than G 14 within 120 arcsec, per position and date
  - path: findings/code/roman-pfac-changing-sources-2026/ring_summary.csv
    label: 'Ring test: change at the position against the changes at 12 points 1.5 arcsec away'
  - path: findings/code/roman-pfac-changing-sources-2026/persistence.csv
    label: 'Latent-image test: nearest Gaia star to the source''s detector pixel in the three preceding exposures, per exposure'
  - path: findings/code/roman-pfac-changing-sources-2026/difference_centroids.json
    label: 'R4: centroid of the change-minus-reference image against the centroid of the earlier source'
  - path: findings/code/roman-pfac-changing-sources-2026/roman_source_at_position.json
    label: Pipeline catalogue rows at each position on the reference and change dates (size, extended flag, magnitudes)
  - path: findings/code/roman-pfac-changing-sources-2026/roman_neighbours.csv
    label: Catalogue sources within 6 arcsec of each position
  - path: findings/code/roman-pfac-changing-sources-2026/objects.csv
    label: Input to the class fits (flux mode, reddening)
  - path: findings/code/roman-pfac-changing-sources-2026/class_verdicts.csv
    label: Class verdicts with chi-square, redshift and luminosity of each best fit
  - path: findings/code/roman-pfac-changing-sources-2026/class_rows.json
    label: Label, confidence and Type Ia fit parameters per position
  - path: findings/code/roman-pfac-changing-sources-2026/RULES_classification.txt
    label: Classification rules fixed on 2026-12-11, with dated amendments and the simulation check
  - path: findings/code/roman-pfac-changing-sources-2026/checks.json
    label: Fink copy of the Transient Name Server, Skydex index, ZTF and Rubin alert cones and Legacy Surveys, with controls and times
  - path: findings/code/roman-pfac-changing-sources-2026/archive_summary.csv
    label: Euclid, NED, SIMBAD, Gaia, Pan-STARRS, WISE, Chandra and alert-broker queries per position, with control results and times
  - path: findings/code/roman-pfac-changing-sources-2026/redshift_catalogues.txt
    label: SDSS DR16, Legacy Surveys photometric redshifts, DESI DR1 and Milky Way reddening per position, with controls
  - path: findings/code/roman-pfac-changing-sources-2026/xmatch_first_pass.json
    label: First cross-match of the field's flagged positions (SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, Solar System), 2026-12-12 02:48 to 03:20 UT
  - path: findings/code/roman-pfac-changing-sources-2026/spec_coverage_summary.csv
    label: Roman prism and grism exposures containing each position (listed, not reduced)
  - path: findings/code/roman-pfac-changing-sources-2026/vet_p1084_multiepoch.csv
    label: 'Screening: F158 and F184 light curves of the 65 strongest-tier positions of the field'
  - path: findings/code/roman-pfac-changing-sources-2026/positions.csv
    label: The thirteen positions
  - path: findings/code/roman-pfac-changing-sources-2026/plot_series.json
    label: The plotted points
  - path: findings/code/roman-pfac-changing-sources-2026/run_p1084_batch.sh
    label: Command sequence
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_lib.py
    label: Reference and change dates per object; shared helpers
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_table.py
    label: Light-curve tables
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_spikes.py
    label: Spike directions
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_spikereach.py
    label: Spike reach
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_tests.py
    label: Tests R1, R2, R4, R5
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_ring.py
    label: Ring test
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_persist.py
    label: Latent-image test
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_host.py
    label: Catalogue view of each position
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_hostz.py
    label: Redshift catalogues and reddening
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_checks.py
    label: Known-object checks
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_classprep.py
    label: Inputs to the class fits
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_verdict.py
    label: Verdicts
  - path: findings/code/roman-pfac-changing-sources-2026/p1084b_entry.py
    label: Assembles this entry
  - path: findings/code/roman-pfac-changing-sources-2026/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-pfac-changing-sources-2026/s3util.py
    label: Public bucket access
  - path: findings/code/roman-pfac-changing-sources-2026/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-pfac-changing-sources-2026/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-pfac-changing-sources-2026/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-pfac-changing-sources-2026/cls_classify.py
    label: Class verdicts under the fixed rules
  - path: findings/code/roman-pfac-changing-sources-2026/cls_fit.py
    label: Template classes, luminosity ranges and fitter
  - path: findings/code/roman-pfac-changing-sources-2026/19_multiepoch_verdict.py
    label: Screening of the listed positions
  - path: findings/code/roman-pfac-changing-sources-2026/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-pfac-changing-sources-2026/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-pfac-changing-sources-2026/match.py
    label: Skydex index match
  - path: findings/code/roman-pfac-changing-sources-2026/class_fit_lead.webp
    label: class_fit_lead.webp
  repo: null
  data_inputs: 'Roman WFI programs 1084 (CAR-917: PFAC Deep Field), 1088, 1033 and 1028, L2 calibrated images and L4 per-exposure catalogues of 2026-10-01 to 2026-12-07, public bucket s3://stpubdata/roman/public/
    (anonymous HTTPS), as listed on 2026-12-11. Two detector-exposures per date were read in F158 and F184 and up to six in F087, F106, F129 and F146. Catalogue and archive queries as logged in the files
    above.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 ''CAR-917: PFAC Deep Field'' (PI Thomas Barclay), 1088 ''CAR-919: Dithered Grism Opportunity CAR'' (PI
    James Rhoads), 1033 ''CAR-087 WSM GRISM Checkout'' (PI Begona Vila) and 1028 ''CAR-086 Alignment Star Tracker to WFI'' (PI Begona Vila), titles and investigators as given in the image metadata; data
    processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1088, 1033 and 1028
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-12'
  sources:
  - 'Transient Name Server, checked through the Fink mirror on 2026-12-12 03:49 UT (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp was returned): nothing within
    30 arcsec of any of the thirteen. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'ZTF alerts (ALeRCE; Fink through the archive tool) and Rubin alerts (ALeRCE, Fink), 5 arcsec: none for any; controls returned. A direct Fink ZTF cone request failed (HTTP 500)'
  - 'SIMBAD: none. NED: sources within the cone for all, no redshift at any position. Gaia DR3: only a star 4.5 arcsec from P1084_F19. Euclid (IRSA and ESA): none. Chandra Source Catalog: none. Pan-STARRS
    DR2 stacks: catalogue objects within 5 arcsec only for P1084_F04, F19 and F21'
  - 'Legacy Surveys DR9 north (6 arcsec): a point source 0.06 arcsec from P1084_F04 (g 23.54, r 23.01, z 22.54); a star-like source 1.99 arcsec from P1084_F19; a galaxy 1.7 arcsec from P1084_F21. Legacy
    Surveys DR8 photometric redshifts (Duncan 2022, VizieR): 0.405 ± 0.246 for P1084_F04; SDSS DR16: no spectrum; DESI DR1 viewer: control returned nothing, not checked'
  - 'Skydex position index (10 arcsec): only table rows of our own entries (see Relation to other entries)'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403), ANTARES (HTTP 500), NOIRLab Data Lab (database error), DESI DR1 (control failed), the Transient Name Server directly; WISE and 2MASS cones returned sources for every
    position at 4 to 6 arcsec, not examined at the 6 arcsec WISE resolution'
  result: No reported transient, alert or catalogued variable at any of the thirteen positions. Queries were made on 2026-12-12 between 03:49 and 05:33 UT and checked on known objects; the Transient Name
    Server check is indirect.
reported_to: not yet
---

## Evidence
- **What was done.** The PFAC deep field (Roman programs 1084, 1088, 1033 and 1028; RA 262.4 to 265.6, Dec +72.8 to +73.4) was imaged on 10 dates in F158 and 8 in F184 between 2026-10-01 and 2026-12-07, with F129 on 4 to 6 dates, F106 on 3, F087 on 2 and F146 on 1 or 2. A catalogue search of the per-exposure source lists (cuts frozen before unblinding; the same search that gave our entries `roman-j174023p730300-transient` and `roman-j173931p725738-transient`) left 65 strongest-tier positions; forced 0.2 arcsec aperture photometry on the calibrated images in F158 and F184 showed that thirteen of them change coherently in both filters. This entry is the vetting of those thirteen: 10 are claimed (5 as transient candidates, 5 as variable-source candidates); 2 fail the tests below and 1 that passes them was withheld on review.
- **Photometry.** Forced apertures at fixed sky positions on every exposure used: two per date in F158 and F184, up to six per date in the other filters. Errors come from blank-sky apertures in the same cutouts; every significance quoted here adds 2 per cent of the flux in quadrature. "Reference" and "change" dates are fixed per object in `p1084b_lib.py`; for a fading source the reference is its faint state on the last dates.
- **Tests fixed beforehand.** `TESTS_2026-12-12.txt` was written before the F087, F106, F129 and F146 photometry existed and before any test was run: R1, at least two detector positions that agree on the dates carrying the change; R2, the change must not be tied to the telescope roll angle (four roll angles were used: 266, 237, 210 and 179 degrees); R3, no persistence from a bright star at the same pixels; R4, where the varying light sits relative to the earlier source; R5, no contradiction in the other filters.
- **Amendments, with what had been seen.** All are dated in `TESTS_2026-12-12.txt`; the result of R2 as written is kept in `tests.csv`. R2 as written asks for a change between two dates at the same roll angle in two filters. F184 was not observed on 2026-11-07 or 2026-12-06/07, and the December dates each have their own roll angle, so a source that changed in December could not meet it whatever its nature. AM1 (03:54 UT, POST HOC, after the first R2 results): one filter changes by 4 sigma or more inside a roll block, the changed level is seen at two or more roll angles, and the other filter is above its reference. AM2 (03:56 UT, after the R2 results but before any ring test or other-filter photometry existed): the changed level is seen at two or more roll angles, no predicted diffraction spike reaches the position on a change date, and a ring test passes. AM3 (04:31 UT, before the persistence test was run on any object) replaced R3 after our transient analysis of this field found that latent images of saturated stars repeat on one sky position at two pixel positions within a dithered visit. AM4 (05:36 UT, post hoc) was withdrawn a minute later because it rested on a misreading of dates; it changed no verdict. Objects that pass only through AM1 or AM2 are marked in the table.
- **Data left out, decided on first sight of the light curves and before any test was run on them.** The F129 exposures of 2026-11-05 (program 1028) have no star calibration and read 0.66 to 0.72 of the next day for every object, including objects that are constant in all other filters: left out everywhere. F146 (programs 1028 and 1033) has no star check of its zero point: kept in the tables, not used in R5 or in the class fits.
- **Diffraction spikes.** Twelve spike directions were measured on a Gaia G 8.2 star in F158 images at three roll angles and on three detectors; they are fixed in the telescope frame to 0.5 degrees (`spikes_measured.csv`). For every Gaia star brighter than G 14 within 120 arcsec of a position the spike directions were predicted for each date (`spike_predictions.csv`). The reach of the spikes was measured on the same star: 280 to 400 nJy per 0.2 arcsec aperture at 72 arcsec and 90 to 180 nJy at 105 arcsec (`spike_reach.csv`); scaled by Gaia flux, every spike that passes near one of these positions adds at most a few nJy on axis, except the G 9.7 star near P1084_F21 (about 100 nJy on axis, but its spikes pass 4.4 arcsec from the source at closest). The reach used inside `p1084b_tests.py` is an assumed formula; with the measured reach no date changes its flag.
- **Ring test.** The same forced measurement at 12 points on a circle of 1.5 arcsec around each position: a spike or a scattered-light gradient would change the ring points as well (`ring_summary.csv`).
- **Known-object checks.** See the list under Known check; each query path was first run on a known object.

## Measured
Fluxes in nJy in a 0.2 arcsec aperture corrected to total; AB = 31.4 - 2.5 log10(flux). "Before" is the weighted mean of the reference dates; for the fading sources it is the faint state at the end.

| Object | Verdict | F158 reference level | Largest F158 difference (date) | Largest F184 difference (date) | Varying light | Earlier source |
|---|---|---|---|---|---|---|
| Roman J173849.79+730815.3 (F04) | transient candidate (roll test through AM1) | 1236 ± 10 | +432 ± 37, 11.7 sigma (12-01) | +382 ± 39, 9.8 sigma (12-01) | offset 0.04 ± 0.02 arcsec | extended |
| Roman J173206.79+730925.0 (F07) | transient candidate | 316 ± 7 | +360 ± 19, 18.9 sigma (10-29) | +339 ± 27, 12.5 sigma (10-29) | at the centre of the earlier source (0.03 ± 0.02 arcsec) | point-like |
| Roman J173748.62+724818.2 (F11) | transient candidate (roll test through AM2) | 681 ± 11 | +518 ± 28, 18.3 sigma (12-07) | +314 ± 37, 8.4 sigma (12-01) | offset 0.07 ± 0.03 arcsec | extended |
| Roman J173459.31+732119.2 (F13) | variable-source candidate | 574 ± 12 | +455 ± 27, 17.0 sigma (10-14) | +334 ± 35, 9.7 sigma (11-06) | at the centre of the earlier source (0.01 ± 0.02 arcsec) | point-like |
| Roman J174220.77+730703.5 (F15) | variable-source candidate | 202 ± 7 | +217 ± 16, 13.3 sigma (12-01) | +166 ± 25, 6.6 sigma (12-01) | at the centre of the earlier source (0.06 ± 0.03 arcsec) | extended |
| Roman J173108.30+725533.8 (F19) | variable-source candidate | 262 ± 15 | +1230 ± 36, 34.0 sigma (12-07) | +915 ± 37, 24.7 sigma (12-01) | at the centre of the earlier source (0.00 ± 0.03 arcsec) | point-like |
| Roman J173432.56+731741.2 (F23) | transient candidate (roll test through AM1) | 205 ± 4 | +265 ± 16, 16.7 sigma (12-07) | +125 ± 22, 5.8 sigma (12-01) | offset 0.06 ± 0.02 arcsec | point-like |
| Roman J174039.60+731047.5 (F00) | variable-source candidate | 130 ± 10 | +171 ± 14, 11.9 sigma (10-01) | +173 ± 30, 5.7 sigma (10-01) | at the centre of the earlier source (0.02 ± 0.02 arcsec) | point-like |
| Roman J173614.64+730707.0 (F03) | variable-source candidate | 144 ± 9 | +276 ± 15, 18.7 sigma (10-01) | +236 ± 28, 8.6 sigma (10-01) | at the centre of the earlier source (0.01 ± 0.02 arcsec) | extended |
| Roman J173205.31+725854.6 (T71) | transient candidate (roll test through AM2) | 4 ± 5 | +141 ± 15, 9.7 sigma (12-07) | +68 ± 21, 3.2 sigma (12-01) | nothing there before | none |

- **Roman J173849.79+730815.3 (F04; RA 264.707445, Dec +73.137585).** Brightening of an extended galaxy (Kron AB 22.9 in F158, semi-major axis 0.29 arcsec) after seven flat F158 dates (2026-10-01 to 11-06, reference 1236 ± 10 nJy): +432 ± 37 nJy on 2026-12-01, the same sense in F184, F129, F106 and F087. The varying light is 0.04 ± 0.02 arcsec from the galaxy centroid; Legacy Surveys DR8 gives the galaxy a photometric redshift of 0.41 ± 0.25. F158 by date: 10-01: 1268 ± 27, 10-05: 1231 ± 28, 10-07: 1248 ± 26, 10-10: 1229 ± 27, 10-14: 1229 ± 27, 10-29: 1200 ± 26, 11-06: 1248 ± 28, 11-07: 1349 ± 30, 12-01: 1668 ± 35, 12-07: 1618 ± 34. F184: 10-01: 1205 ± 30, 10-03: 1178 ± 32, 10-07: 1177 ± 31, 10-10: 1152 ± 30, 10-14: 1174 ± 31, 10-29: 1241 ± 32, 11-06: 1178 ± 29, 12-01: 1568 ± 37. Other filters: F087 10-14: 1345 ± 28, 12-06: 1961 ± 40; F106 10-10: 1498 ± 31, 10-17: 1458 ± 33, 12-01: 2110 ± 44; F129 10-03: 1063 ± 22, 10-07: 1095 ± 23, 11-06: 1090 ± 23, 12-01: 1578 ± 33; F146 10-05: 1273 ± 32, 11-07: 1279 ± 29. Detectors on the change dates: WFI 1, 2, 3, 4, 15; changed level seen on 7 dates at 2 roll angles (all filters). Roll test: pass through AM1 only (one filter changes inside a roll block; changed level at >= 2 roll angles; second filter above reference). Persistence: pass: 18 change-date exposures, 44 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 0.93 +- 0.05 (stars raw 1.16); F106 1.07 +- 0.05 (stars raw 1.19); F129 0.98 +- 0.05 (stars raw 1.24); F158 1.07 +- 0.06 (stars raw 1.33); F184 1.09 +- 0.10 (stars raw 1.50). Ring test in F158: own change +291 nJy, ring mean -2.3, rms 6.4 (12 points). On the reference dates the position holds an extended source (semi-major axis 0.29 arcsec, half-light radius 0.27 arcsec, Kron AB 22.94 in F158); nearby: extended source 2.10 arcsec away at position angle 203 deg (Kron AB 25.21 in F158, semi-major axis 0.15 arcsec). R2 is met only through AM1, written after the R2 results had been seen. A Gaia G 12.9 star 99 arcsec away has a predicted spike 1.1 deg from the source on the rise dates; the spike reach measured on a G 8.2 star scales to about 2 nJy there, 200 times less than the change. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its strongest tier (D84_013).
- **Roman J173206.79+730925.0 (F07; RA 263.028278, Dec +73.156938).** A point-like source (Kron AB 25.1 in F158) that was flat on the first three dates (315 ± 7 nJy in F158, 318 ± 12 in F184), rose from 2026-10-10, peaked on 2026-10-29 at 675 ± 18 nJy (AB 24.33 ± 0.03) and declined to 507 ± 16 nJy by 2026-12-07. The rise is seen inside one constant-roll block (roll 235 deg, 2026-10-10 to 10-29) at 10.1 sigma in F158 and 6.3 sigma in F184, so it passes R2 as written, without an amendment. F129 agrees (+396 ± 17 nJy on 10-29). F158 by date: 10-01: 309 ± 11, 10-05: 321 ± 15, 10-07: 319 ± 11, 10-10: 441 ± 15, 10-14: 583 ± 17, 10-29: 675 ± 18, 11-06: 603 ± 16, 12-01: 494 ± 15, 12-07: 507 ± 16. F184: 10-01: 320 ± 20, 10-03: 317 ± 22, 10-07: 317 ± 19, 10-10: 452 ± 21, 10-14: 561 ± 24, 10-29: 657 ± 24, 11-06: 618 ± 22, 12-01: 517 ± 22. Other filters: F087 10-14: 810 ± 17, 12-06: 489 ± 13; F106 10-10: 627 ± 15, 10-17: 790 ± 18, 12-01: 609 ± 15; F129 10-03: 352 ± 10, 10-07: 353 ± 10, 10-29: 749 ± 16, 11-06: 683 ± 15, 12-01: 589 ± 15; F146 10-05: 273 ± 19. Detectors on the change dates: WFI 1, 2, 5, 10, 11, 12, 15, 17, 18; changed level seen on 14 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 59 change-date exposures, 131 preceding exposures checked (6 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F129 1.01 +- 0.04 (stars raw 1.24); F158 1.01 +- 0.06 (stars raw 1.33); F184 1.01 +- 0.11 (stars raw 1.50). Ring test in F158: own change +230 nJy, ring mean -0.5, rms 7.0 (12 points). On the reference dates the position holds a point-like source (semi-major axis 0.14 arcsec against 0.14 for stars in the same exposures; AB 25.34 in F158); nearby: no catalogue source within 3 arcsec. The varying light sits 0.03 ± 0.02 arcsec from the centroid of the earlier source and is as compact as a star in F129, F158 and F184 (0.4/0.2 arcsec aperture ratio 1.01). Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its strongest tier (D84_026).
- **Roman J173748.62+724818.2 (F11; RA 264.452572, Dec +72.805050).** An edge-on galaxy (Kron AB 23.1 in F158) that was flat on three dates to 2026-11-06 (683, 689, 669 nJy in F158) and brighter on the December dates only: 1198 nJy on 12-07, with F129 +640 ± 28 and F184 +314 ± 37 nJy on 12-01. The varying light is 0.07 ± 0.03 arcsec from the galaxy centroid. F158 by date: 10-05: 683 ± 18, 10-07: 689 ± 18, 11-06: 669 ± 18, 12-07: 1198 ± 26. F184: 10-03: 896 ± 26, 10-07: 831 ± 32, 12-01: 1184 ± 31. Other filters: F087 12-06: 1388 ± 30; F106 12-01: 1477 ± 32; F129 10-03: 538 ± 13, 10-07: 531 ± 14, 12-01: 1175 ± 26. Detectors on the change dates: WFI 7, 8, 14; changed level seen on 3 dates at 2 roll angles (all filters). Roll test: pass through AM2 only (changed level at 2 roll angles; no spike predicted; ring test passed). Persistence: pass: 10 change-date exposures, 30 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F129 1.10 +- 0.04 (stars raw 1.23); F158 1.06 +- 0.05 (stars raw 1.32); F184 1.06 +- 0.14 (stars raw 1.48). Ring test in F158: own change +526 nJy, ring mean +4.1, rms 13.2 (12 points). On the reference dates the position holds an extended source (semi-major axis 0.47 arcsec, half-light radius 0.37 arcsec, Kron AB 23.11 in F158); nearby: extended source 2.94 arcsec away at position angle 269 deg (Kron AB 26.16 in F158, semi-major axis 0.10 arcsec). R2 is met only through AM2 (written after the R2 results, before the ring test and the other-filter photometry existed). With three reference dates and two change dates per filter, the class fits are uninformative. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its second tier (D84_040).
- **Roman J173459.31+732119.2 (F13; RA 263.747112, Dec +73.355340).** A point-like source (Kron AB 24.5 in F158) that was already rising on the first date: F158 670 nJy on 2026-10-01, about 1030 on 10-14, 900 to 1010 to 11-07, and back to 603 and 548 nJy in December, which is used as the reference. The change is seen inside a constant-roll block in F158 and F184 and the varying light is centred on the source (0.01 ± 0.02 arcsec). F158 by date: 10-01: 670 ± 16, 10-05: 858 ± 21, 10-07: 870 ± 19, 10-14: 1029 ± 24, 10-29: 1010 ± 24, 11-06: 899 ± 22, 11-07: 945 ± 22, 12-01: 603 ± 18, 12-07: 548 ± 17. F184: 10-01: 616 ± 23, 10-03: 648 ± 23, 10-07: 758 ± 23, 10-14: 851 ± 26, 10-29: 928 ± 27, 11-06: 951 ± 26, 12-01: 617 ± 23. Other filters: F087 10-14: 1215 ± 25, 12-06: 296 ± 11; F106 10-17: 1350 ± 29, 12-01: 577 ± 15; F129 10-03: 673 ± 15, 10-07: 802 ± 17, 10-29: 957 ± 20, 11-06: 880 ± 19, 12-01: 576 ± 15; F146 11-07: 887 ± 21. Detectors on the change dates: WFI 5, 7, 12, 15; changed level seen on 17 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 53 change-date exposures, 110 preceding exposures checked (6 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 1.01 +- 0.03 (stars raw 1.16); F106 1.02 +- 0.07 (stars raw 1.19); F129 1.04 +- 0.07 (stars raw 1.25); F158 1.00 +- 0.06 (stars raw 1.34); F184 0.90 +- 0.15 (stars raw 1.50). Ring test in F158: own change +351 nJy, ring mean +2.1, rms 10.7 (12 points). On the reference dates the position holds a point-like source (semi-major axis 0.14 arcsec against 0.15 for stars in the same exposures; AB 24.57 in F158); nearby: no catalogue source within 3 arcsec. Because the level before the brightening is not known, this is a variable-source candidate; a supernova on a compact host and a variable nucleus are both possible. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its second tier (D84_086, fading from the bright state).
- **Roman J174220.77+730703.5 (F15; RA 265.586548, Dec +73.117648).** A faint extended source (Kron AB 24.9 in F158) that brightened steadily from about 200 nJy (2026-10-01 and 10-10) to 419 nJy on 12-01 and 12-07 in F158; F184 and F106 agree in sense. The varying light is centred on the source (0.06 ± 0.03 arcsec). F158 by date: 10-01: 207 ± 9, 10-10: 194 ± 12, 10-14: 246 ± 13, 10-29: 275 ± 13, 11-06: 353 ± 14, 12-01: 419 ± 15, 12-07: 419 ± 15. F184: 10-01: 239 ± 19, 10-10: 235 ± 18, 10-14: 206 ± 20, 10-29: 245 ± 19, 11-06: 338 ± 20, 12-01: 402 ± 21. Other filters: F087 10-14: 164 ± 7, 12-06: 206 ± 9; F106 10-10: 184 ± 7, 10-17: 219 ± 15, 12-01: 348 ± 13; F129 11-06: 337 ± 9, 12-01: 396 ± 14; F146 10-05: 239 ± 18. Detectors on the change dates: WFI 1, 2, 4, 7, 8, 10; changed level seen on 8 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 28 change-date exposures, 75 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F106 0.97 +- 0.16 (stars raw 1.19); F158 0.94 +- 0.11 (stars raw 1.32); F184 0.84 +- 0.32 (stars raw 1.49). Ring test in F158: own change +158 nJy, ring mean -1.8, rms 9.0 (12 points). On the reference dates the position holds an extended source (semi-major axis 0.18 arcsec, half-light radius 0.24 arcsec, Kron AB 24.85 in F158); nearby: extended source 0.95 arcsec away at position angle 206 deg (Kron AB 25.53 in F158, semi-major axis 0.14 arcsec); extended source 1.00 arcsec away at position angle 205 deg (Kron AB 25.51 in F158, semi-major axis 0.13 arcsec). Only two reference dates, so the level before the change is not established. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its strongest tier (D84_023).
- **Roman J173108.30+725533.8 (F19; RA 262.784575, Dec +72.926046).** A point-like source (Kron AB 25.2 in F158; 262 nJy on 2026-10-14, its first F158 date) that brightened on every later date and in every filter: F158 662 (10-29), 855 (11-06) and 1492 nJy (12-07); F087 1871 nJy on 12-06 against 263 on 10-14. The varying light is centred on the source (0.00 ± 0.03 arcsec). F158 by date: 10-14: 262 ± 15, 10-29: 662 ± 19, 11-06: 855 ± 22, 12-07: 1492 ± 33. F184: 10-14: 259 ± 19, 10-29: 585 ± 25, 11-06: 686 ± 26, 12-01: 1174 ± 32. Other filters: F087 10-14: 263 ± 8, 12-06: 1871 ± 38; F106 10-17: 400 ± 15, 12-01: 1779 ± 37; F129 11-06: 1039 ± 22, 12-01: 1626 ± 34. Detectors on the change dates: WFI 1, 12, 16, 18; changed level seen on 7 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 28 change-date exposures, 75 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 1.01 +- 0.01 (stars raw 1.17); F158 1.02 +- 0.05 (stars raw 1.33); F184 0.95 +- 0.08 (stars raw 1.49). Ring test in F158: own change +632 nJy, ring mean -0.4, rms 20.0 (12 points). On the reference dates the position holds a point-like source (semi-major axis 0.12 arcsec against 0.20 for stars in the same exposures; AB 25.32 in F158); nearby: compact source 1.97 arcsec away at position angle 6 deg (Kron AB 20.97 in F158, semi-major axis 0.18 arcsec); extended source 2.68 arcsec away at position angle 193 deg (Kron AB 23.90 in F158, semi-major axis 0.30 arcsec). The compact source of Kron AB 21.0 1.97 arcsec to the north is the star-like source listed by Legacy Surveys DR9 and SDSS at 1.99 arcsec; Gaia lists a star 4.5 arcsec away. Neither is at the position, and the 1.5 arcsec ring test passes in F087, F158 and F184 (the largest single ring point is 4.5 sigma, in F184). Our pixel-difference search (full run) detects it at S/N 12 to 15.5 in both filters but vetoes it with its rule against detections near stars (the AB 21 neighbour), so it gives no independent confirmation.
- **Roman J173432.56+731741.2 (F23; RA 263.635654, Dec +73.294786).** A faint compact source (Kron AB 25.6 in F158) flat on seven F158 dates from 2026-10-01 to 11-07 (189 to 216 nJy) and brighter on 2026-12-01 (323 nJy) and 12-07 (470 nJy); F184 327 nJy on 12-01 against 178 to 248 before; F087 528 nJy on 12-06 against 149 on 10-14. The varying light is 0.06 ± 0.02 arcsec from the centroid of the earlier source. F158 by date: 10-01: 214 ± 9, 10-05: 200 ± 13, 10-07: 205 ± 12, 10-14: 199 ± 13, 10-29: 189 ± 12, 11-06: 216 ± 13, 11-07: 207 ± 13, 12-01: 323 ± 13, 12-07: 470 ± 15. F184: 10-01: 214 ± 19, 10-03: 248 ± 19, 10-07: 201 ± 25, 10-14: 191 ± 19, 10-29: 178 ± 17, 11-06: 189 ± 19, 12-01: 327 ± 20. Other filters: F087 10-14: 149 ± 6, 12-06: 528 ± 13; F106 10-17: 174 ± 10, 12-01: 379 ± 13; F129 10-03: 189 ± 7, 10-07: 180 ± 8, 10-29: 180 ± 5, 11-06: 183 ± 7, 12-01: 326 ± 12; F146 10-05: 221 ± 19, 11-07: 179 ± 12. Detectors on the change dates: WFI 2, 8, 12, 18; changed level seen on 6 dates at 2 roll angles (all filters). Roll test: pass through AM1 only (one filter changes inside a roll block; changed level at >= 2 roll angles; second filter above reference). Persistence: pass: 13 change-date exposures, 35 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 1.07 +- 0.06 (stars raw 1.16); F106 1.09 +- 0.21 (stars raw 1.19); F129 0.95 +- 0.15 (stars raw 1.25); F158 0.97 +- 0.09 (stars raw 1.34); F184 0.82 +- 0.29 (stars raw 1.50). Ring test in F158: own change +206 nJy, ring mean -0.4, rms 11.1 (12 points). On the reference dates the position holds a point-like source (semi-major axis 0.14 arcsec against 0.20 for stars in the same exposures; AB 25.80 in F158); nearby: extended source 1.04 arcsec away at position angle 321 deg (Kron AB 25.08 in F158, semi-major axis 0.16 arcsec). R2 is met only through AM1, written after the R2 results had been seen. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its second tier (D84_041).
- **Roman J174039.60+731047.5 (F00; RA 265.164985, Dec +73.179869).** A faint compact source fading steadily from 302 nJy on 2026-10-01 to 109 nJy on 12-07 in F158 (reference: the faint December state), with the same sense in F184, F106 and F087. F158 by date: 10-01: 302 ± 11, 10-10: 288 ± 13, 10-14: 271 ± 14, 10-29: 254 ± 13, 11-06: 208 ± 13, 11-07: 215 ± 14, 12-01: 155 ± 14, 12-07: 109 ± 13. F184: 10-01: 288 ± 21, 10-10: 269 ± 24, 10-14: 280 ± 20, 10-29: 235 ± 22, 11-06: 176 ± 20, 12-01: 115 ± 22. Other filters: F087 10-14: 193 ± 7, 12-06: 49 ± 9; F106 10-10: 274 ± 8, 10-17: 263 ± 12, 12-01: 107 ± 11; F129 11-06: 213 ± 8, 12-01: 123 ± 12; F146 10-05: 272 ± 20, 11-07: 192 ± 14. Detectors on the change dates: WFI 6, 8, 9; changed level seen on 14 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 26 change-date exposures, 69 preceding exposures checked (2 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 0.83 +- 0.17 (stars raw 1.16); F106 1.07 +- 0.18 (stars raw 1.19); F158 0.93 +- 0.16 (stars raw 1.33); F184 1.21 +- 0.30 (stars raw 1.50). Ring test in F158: own change +153 nJy, ring mean +1.9, rms 7.4 (12 points). On the reference dates the position holds a point-like source (semi-major axis 0.11 arcsec against 0.30 for stars in the same exposures; AB 25.92 in F158); nearby: extended source 0.77 arcsec away at position angle 139 deg (Kron AB 24.44 in F158, semi-major axis 0.28 arcsec); extended source 0.82 arcsec away at position angle 143 deg (Kron AB 24.30 in F158, semi-major axis 0.28 arcsec). No catalogue redshift; a Legacy Surveys galaxy with photometric redshift 0.89 lies 4.1 arcsec away and is not taken as the host. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its strongest tier (D84_032, fading).
- **Roman J173614.64+730707.0 (F03; RA 264.060990, Dec +73.118605).** A compact source fading from 420 nJy on 2026-10-01 to 132 nJy on 12-07 in F158 (reference: the faint December state); F184, F129, F106 and F087 agree in sense. F158 by date: 10-01: 420 ± 12, 10-05: 373 ± 14, 10-07: 395 ± 11, 10-10: 332 ± 13, 10-14: 373 ± 16, 10-29: 289 ± 13, 11-06: 242 ± 12, 11-07: 236 ± 13, 12-01: 156 ± 13, 12-07: 132 ± 13. F184: 10-01: 436 ± 21, 10-03: 396 ± 22, 10-07: 411 ± 19, 10-10: 392 ± 20, 10-14: 361 ± 20, 10-29: 304 ± 20, 11-06: 278 ± 20, 12-01: 200 ± 18. Other filters: F087 10-14: 198 ± 7, 12-06: 107 ± 12; F106 10-10: 286 ± 9, 10-17: 295 ± 16, 12-01: 158 ± 8; F129 10-03: 403 ± 10, 10-07: 365 ± 10, 10-29: 244 ± 7, 11-06: 223 ± 8, 12-01: 147 ± 8; F146 10-05: 363 ± 22, 11-07: 213 ± 13. Detectors on the change dates: WFI 1, 2, 10, 11; changed level seen on 21 dates at 3 roll angles (all filters). Roll test: pass (change inside a constant-roll block in both filters). Persistence: pass: 46 change-date exposures, 102 preceding exposures checked (2 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 1.00 +- 0.31 (stars raw 1.16); F106 0.83 +- 0.18 (stars raw 1.19); F129 1.04 +- 0.08 (stars raw 1.24); F158 0.93 +- 0.08 (stars raw 1.33); F184 1.04 +- 0.18 (stars raw 1.49). Ring test in F158: own change +243 nJy, ring mean +3.4, rms 8.4 (12 points). On the reference dates the position holds an extended source (semi-major axis 0.12 arcsec, half-light radius 0.18 arcsec, Kron AB 25.67 in F158); nearby: compact source 1.81 arcsec away at position angle 218 deg (Kron AB 26.13 in F158, semi-major axis 0.12 arcsec); compact source 1.83 arcsec away at position angle 219 deg (Kron AB 26.31 in F158, semi-major axis 0.11 arcsec). A Legacy Surveys galaxy with photometric redshift 0.60 lies 3.9 arcsec away and is not taken as the host. A Gaia G 11.9 star 106 arcsec away is predicted to add 3 to 6 nJy along its spikes, far below the change. Our pixel-difference search of the same field (cuts frozen 2026-12-11 before any survivor was looked at; full run of 207 F158 and 197 F184 tiles; 0 control positions claimed against 110 real) found this position independently in its strongest tier (D84_037, fading).
- **Roman J173205.31+725854.6 (T71; RA 263.022108, Dec +72.981823).** Nothing at the position on six reference dates (F158 4 ± 5 nJy), then 67 nJy on 2026-12-01 and 145 nJy on 12-07 in F158, and detected on the December dates in F087 (183 nJy), F106 (109) and F129 (90); in F184 it is only 3.2 sigma above zero (+68 ± 21). The nearest catalogue sources are faint extended ones 2.3 arcsec (Kron AB 26.2) and 2.6 arcsec (Kron AB 22.6) away. F158 by date: 10-05: 5 ± 13, 10-07: 10 ± 9, 10-10: -4 ± 12, 10-14: 2 ± 13, 10-29: -8 ± 14, 11-06: 21 ± 18, 12-01: 67 ± 18, 12-07: 145 ± 14. F184: 10-03: -2 ± 20, 10-07: -19 ± 21, 10-10: -14 ± 20, 10-14: 33 ± 20, 10-29: 4 ± 20, 11-06: 21 ± 21, 12-01: 72 ± 20. Other filters: F087 10-14: 13 ± 6, 12-06: 183 ± 10; F106 10-10: 1 ± 6, 10-17: -5 ± 15, 12-01: 109 ± 10; F129 10-03: 1 ± 7, 10-07: -1 ± 7, 11-06: 4 ± 7, 12-01: 90 ± 9. Detectors on the change dates: WFI 1, 3, 14, 17, 18; changed level seen on 6 dates at 2 roll angles (all filters). Roll test: pass through AM2 only (changed level at 2 roll angles; no spike predicted; ring test passed). Persistence: pass: 15 change-date exposures, 37 preceding exposures checked (0 not checked): star within 5 px of the source's pixel in 0; rows in the latent list 0; 0.4/0.2 arcsec ratio of the varying light: F087 0.91 +- 0.12 (stars raw 1.16); F106 1.27 +- 0.36 (stars raw 1.20); F129 0.84 +- 0.24 (stars raw 1.25); F158 1.07 +- 0.22 (stars raw 1.33); brightest-pixel share F087 0.37; F087 0.33; F087 0.28; F106 0.34; F106 0.24; F106 0.22; F129 0.40; F129 0.30; F129 0.33; F158 0.35; F158 0.27. Ring test in F158: own change +95 nJy, ring mean +0.3, rms 11.6 (12 points). On the reference dates the position holds no catalogue source at the position on the reference dates; nearby: extended source 2.31 arcsec away at position angle 143 deg (Kron AB 26.23 in F158, semi-major axis 0.09 arcsec); extended source 2.59 arcsec away at position angle 63 deg (Kron AB 22.63 in F158, semi-major axis 0.30 arcsec). R2 is met only through AM2. The December rise is seen at two roll angles (211 and 179 deg) only. Our pixel-difference search of the field (full run) placed it only in its unclaimed third tier (one filter, one comparison).

## Inferred
- **Class fits.** Supernova templates of five classes (Type Ia, II, IIn, stripped-envelope, and a hot-blackbody stand-in for superluminous events) were fitted under rules fixed on 2026-12-11 for our earlier entries (`RULES_classification.txt`; excluded means chi-square worse than the best class by 11.8 or more and a poor fit of its own). No host redshift was found for any object, so the redshift is free (0.1 to 2.5). For every object that already had light at the position on its first date the fit uses one free constant per filter, so only changes of flux are fitted; where the source was already changing on the first date the level before the event is unknown, and a fit can then only say whether the observed piece of light curve is compatible with a class.

| Object | Flux mode | Label under the rules | Classes (chi-square/dof, difference from the best) |
|---|---|---|---|
| F04 | baseline | Ia-compatible (not separated from II/IIn/SE/SLSN) | Ia allowed (3.6/17, +0.5); II allowed (3.1/18); IIn allowed (3.1/18, +0.1); SE allowed (5.0/18, +2.0); SLSN allowed (7.7/16, +4.7) |
| F07 | baseline | core-collapse candidate (IIn) | Ia excluded (58.0/17, +43.7); II excluded (37.0/18, +22.7); IIn allowed (14.3/18); SE excluded (36.0/18, +21.8); SLSN excluded (78.9/16, +64.6) |
| F11 | baseline | Ia-compatible (not separated from II/IIn/SE/SLSN) | Ia allowed (1.1/2); II allowed (1.9/3, +0.8); IIn allowed (1.1/3); SE allowed (1.1/3, +0.0); SLSN allowed (3.5/1, +2.4) |
| F13 | baseline | non-Ia candidate (IIn/SLSN) | Ia excluded (44.8/15, +30.9); II excluded (107.9/16, +94.0); IIn allowed (13.9/16); SE excluded (46.0/16, +32.1); SLSN allowed (18.9/14, +5.0) |
| F15 | baseline | Ia-compatible (not separated from II/IIn/SE) | Ia allowed (12.6/10, +0.7); II allowed (12.6/11, +0.8); IIn allowed (14.5/11, +2.6); SE allowed (11.9/11); SLSN excluded (27.6/9, +15.7) |
| F19 | baseline | non-Ia candidate (SLSN) | Ia excluded (43.6/4, +41.4); II excluded (135.8/5, +133.6); IIn excluded (49.0/5, +46.8); SE excluded (92.9/5, +90.7); SLSN allowed (2.2/3) |
| F23 | baseline | Ia-compatible (not separated from II/IIn/SE/SLSN) | Ia allowed (10.9/15, +0.6); II allowed (10.5/16, +0.2); IIn allowed (10.3/16); SE allowed (12.0/16, +1.7); SLSN allowed (12.3/14, +2.0) |
| F00 | baseline | Ia-compatible (not separated from II/IIn/SE/SLSN) | Ia allowed (11.1/11, +4.8); II allowed (8.6/12, +2.3); IIn allowed (6.4/12, +0.1); SE allowed (11.2/12, +4.9); SLSN allowed (6.3/10) |
| F03 | baseline | non-Ia favoured (II/IIn/SLSN; Ia disfavoured) | Ia disfavoured (23.5/18, +12.3); II allowed (12.5/19, +1.4); IIn allowed (11.1/19); SE disfavoured (20.0/19, +8.9); SLSN allowed (13.8/17, +2.7) |
| T71 | raw | Ia-compatible (not separated from II/IIn/SE/SLSN) | Ia allowed (13.8/19, +1.3); II allowed (13.7/20, +1.2); IIn allowed (13.9/20, +1.4); SE allowed (14.7/20, +2.2); SLSN allowed (12.5/18) |

- The fit set holds supernova templates only. None of the fits tests a variable nucleus or a variable star; an allowed class means the piece of light curve is compatible with it, not that the object is a supernova.
- P1084_F07: only the Type IIn template fits (chi-square 14.3 for 18 degrees of freedom at a fitted redshift of 0.2, peak M_B -16.3, inferred); Type Ia, II, stripped-envelope and the superluminous stand-in are excluded (worse by 21.8 or more). M_B -16.3 is faint for a Type IIn, and the earlier source at AB 25.1 would then be a dwarf host; a variable nucleus or star is not tested.
- P1084_F19: every supernova template is excluded (worse by 41 or more) and only the hot-blackbody stand-in fits (2.2/3 at z 1.1, M_B -22.3). A point source that brightened by a factor of 5.7 over at least 54 days in every filter is as easily a variable nucleus or a Galactic variable; this fit does not choose.
- P1084_F13: Type IIn (13.9/16) and the superluminous stand-in (18.9/14) are allowed; Type Ia, II and stripped-envelope are excluded.
- P1084_F03: the rules label Type Ia and stripped-envelope disfavoured; the other classes are allowed. P1084_F04, P1084_F11, P1084_F15, P1084_F23, P1084_F00 and P1084_T71: most or all classes allowed, so the fits are uninformative. For P1084_F04 the Legacy Surveys photometric redshift (0.41 ± 0.25), used as a prior, disfavours the superluminous stand-in; the free-redshift result is quoted first.
- Light-curve shapes, not fits: the five transient candidates rise from a flat or empty start; P1084_F07 has also declined. P1084_F00 and P1084_F03 fade throughout the 67 days, P1084_F15 and P1084_F19 rise throughout and P1084_F13 rises and returns.

## Confidence
- **Measured.** The fluxes, their dates, the detector positions, the roll-angle tests, the ring tests, the persistence check and the position of the varying light are measurements on the public calibrated images; the tables in the code folder hold every exposure.
- **Amendments.** Four of the ten pass R2 only through an amendment made after R2 results had been seen: P1084_F04 and P1084_F23 through AM1, written after seeing that they failed R2 as written (post hoc); P1084_F11 and P1084_T71 through AM2, written after the R2 results but before the ring test it relies on had been run. P1084_F07, P1084_F13, P1084_F15, P1084_F19, P1084_F00 and P1084_F03 pass R2 as first written. R3 (persistence) was rewritten as AM3 for all thirteen before it was run.
- **Second method.** A pixel-difference search of the whole field with its own rules, frozen on 2026-12-11 before any survivor was looked at, claims 110 real positions and none of 485 control positions (scrambled dates, pseudo-dates, same-date splits). It recovers eight of the ten independently (F04, F07, F15, F00, F03 in its first tier; F11, F13, F23 in its second); T71 is in its unclaimed third tier; F19 is detected but vetoed by its star-proximity rule. Of ten known objects of the field (reported transients and variables) it puts five in its first tier, one in its third and four below its thresholds. P1084_F07 is the strongest single case: a flat start on three dates, a rise inside one roll block in two filters, a peak and a decline, a compact centred change, and the independent recovery.
- **Withheld.** P1084_F21 passes the frozen tests but was withheld on review (see Left out).
- **Nature.** None has a spectrum or a host redshift. A transient candidate here means a rise from a flat or empty start; it may be a supernova, a nuclear flare or a variable nucleus caught at the start of a rise. The variable-source candidates may be variable nuclei, variable stars or supernovae caught after their start.
- **Calibration.** The F158 and F184 zero points come from stars on each exposure; a 2 per cent flux floor is added to every error. The F129 visit of 2026-11-05 (program 1028) reads 0.66 to 0.72 of the next day for every object and is left out; F146 has no star check and is not used in the tests or fits.

## Left out
- **Roman J174034.41+731532.1 (F21; RA 265.143375, Dec +73.258910): withheld on review although it passes as a variable-source candidate (R2 through an amendment): reference level not established (fewer than 3 reference dates).** R1: pass. R2: pass through AM2 only (changed level at 3 roll angles; no spike predicted; ring test passed). An extended source (Kron AB 24.3 in F158) whose F158 flux declined from 770 to 791 nJy in early October to 587 nJy on 2026-12-07. It passes R2 only through AM2, but no drop inside a roll block reaches 5 sigma (the largest is 3.3 sigma, 11-07 to 12-01), the ring test fails in F106 and F184, and a galaxy of Kron AB 21.8 lies 1.7 arcsec away (a Gaia G 9.7 star 67 arcsec away). Light from the neighbouring galaxy that depends on the roll angle is not excluded, so it is not claimed. Our pixel-difference search gives no passing detection at this position.
- **Roman J172944.77+731340.1 (F10; RA 262.436541, Dec +73.227817): fails: R2.** R1: pass. R2: ambiguous (between blocks only); AM2 not met: changed level at one roll angle only. Its brighter state (F158 721 and 709 nJy, F184 786 and 730, F129 738 and 707, all on 2026-10-03 to 10-07) is seen at one roll angle only and on one detector; the change to the fainter state (623 nJy in F158) falls between roll blocks. That is the pattern R2 is meant to reject, and AM2 condition (a) is not met.
- **Roman J173238.93+725525.2 (T73; RA 263.162195, Dec +72.923666): fails: R1; R2; R3.** R1: fail (2 of 2 groups have a pair chi2 >= 9). R2: ambiguous (between blocks only); AM2 not met: changed level at one roll angle only. A latent image: in 6 of the 10 exposures that preceded its change-date exposures on the same detector, a Gaia G 17.7 star sat 0.1 to 0.6 pixel from the same detector pixel, and the position is in the latent-image list of our transient analysis of this field on 2026-12-06/07. We did not check that the star saturated (Gaia position only).
- Of the 65 strongest-tier positions of the catalogue search, the other 52 did not change coherently in F158 and F184 in the forced photometry and were not vetted here; P1084_T57 and P1084_T60 have their own entries.
- Not checked for persistence: 2 to 6 change-date exposures each of P1084_F07, F13, F00, F03 and F21 that belong to programs missing from the field's exposure table (their preceding exposures could not be listed). The other 33 to 131 preceding exposures per object were checked.
- F087 exposure pairs of 2026-12-06 disagree for P1084_F04 and P1084_F19 (pair chi-square 30.6 and 11.9); the 2 per cent floor is probably too small for the undersampled F087 image. Not investigated; F087 enters R5 only.

## Relation to other entries
- Same search and field as our entries `roman-j174023p730300-transient` (P1084_T57) and `roman-j173931p725738-transient` (P1084_T60); the thirteen positions appear as table rows of their candidate lists.
- All thirteen positions are rows of the lead-recovery table of our `roman-commissioning-tde-search-null` (Skydex index commit 3303c10, 2026-12-12 06:00 UT, 10 arcsec). Four are objects of its galaxy sample: P1084_F04 (pfac1084_11692) and P1084_F11 (pfac1084_42020) as rising sources on galaxies, P1084_F13 (pfac1084_30918) as a compact object with active-nucleus indicators and P1084_F19 (pfac1084_95025) as a compact object (star or quasar); that entry rules them out as tidal-disruption candidates and makes no other claim. This entry is the first claim for any of the thirteen.
- The Roman project's own transient reports in this field (AT 2026amvp and others) and `roman-pfac-sn149014`, `roman-pfac-sn-r1`, `roman-1084-at2026amwd` are at other positions: none of the thirteen lies within 30 arcsec of a reported transient.

## Open questions
- Roman prism exposures of 2026-12-06 cover P1084_F04, P1084_F11, P1084_F23 and P1084_T71 after their rise, and prism and grism exposures of 2026-10-16/17 cover P1084_F07 near its peak (`spec_coverage_summary.csv`). They were listed, not reduced; a spectrum would settle the nature and the redshift.
- P1084_F19: a supernova, a variable nucleus or a Galactic variable? A longer light curve or a spectrum would decide.
- Host redshifts: none spectroscopic; only P1084_F04 has a photometric one.
- Later Roman visits of the field would show whether the transient candidates fade and whether the variable sources keep changing.

## Reproduce
Scripts and tables in `findings/code/roman-pfac-changing-sources-2026/`; the command sequence is `run_p1084_batch.sh` (run step by step, not re-executed end to end). Inputs: Roman WFI L2 calibrated images and L4 per-exposure catalogues of programs 1084, 1088, 1033 and 1028 in the STScI public bucket; Gaia DR3; the catalogue and broker services named under Known check.
