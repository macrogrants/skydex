---
id: roman-carina-orion-trapezium-quadruple-search-null
name: 'No Trapezium-type quadruple star in Roman''s Carina and Orion images: a controlled Gaia search'
batch_count: 45668
short_description: No isolated co-moving four-star Trapezium among 45,668 Gaia stars in Roman's Carina and Orion images
claim: 'No Trapezium-type (non-hierarchical) four-star group is found in the Roman imagery searched. A blind Gaia DR3 search
  of the Roman Carina Nebula Complex release image (37,639 eligible stars) and of the Roman program 1083 Orion field (8,029)
  for four stars with comparable mutual separations (0.7 to 15 arcsec; largest over smallest at most 3, or at most 4 with
  no close pair), one parallax and proper motion within the errors, no other co-moving star within 2.5 group radii and a chance
  probability below 1e-3 returns 0 quartets in each field, against 0.04 to 0.37 expected from scrambled catalogues. From the
  non-hierarchical stage to the co-moving stage the real counts lie within 1.2 standard deviations of both local controls
  (co-moving quartets: Carina 14 against 13.15 +/- 6.07 and 11.20 +/- 8.21; Orion 55 against 52.30 +/- 10.16 and 34.09 +/-
  18.53). Carina has 3 isolated quartets against 1.4 and 0.8 expected, a number reached in 15 and 4 percent of control realisations,
  and all 3 fail the chance cut. Injected quartets are recovered at 0.76 to 0.89 when the faintest member has G 11 to 17,
  0.65 at G 17 to 18 and 0.12 at G 18 to 19.1 in Carina, and at 0.93 to 0.98 in Orion. No catalogued quadruple (WDS, MSC,
  Salukvadze, Abt and Corbally) inside any public Roman image passes the same tests. The null bounds only what Gaia DR3 can
  test: stars to about G 17.5, separations of 0.7 to 15 arcsec (1,600 to 35,000 AU at Carina, to about 6,000 AU in Orion),
  and agreement in distance only to about 170 pc in depth at Carina. It says nothing about whether any group is bound.'
claim_type: null-result
status: candidate
kind: multiple-star-search
moving: false
discoverer: '@pmcao, Ayan Mitra'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-carina-orion-trapezium-quadruple-search-null/orion_trapezium_f106_f158_f213.webp
    label: 'theta1 Ori (Orion Trapezium), worked example, not a finding · Roman WFI colour composite F106 (blue), F158 (green),
      F213 (red), one 294 s exposure each, program 1083, 2026-10-08, composite made in this project from the public calibrated
      images · 56 arcsec across, north up, east left · circles: Gaia DR3 positions of A to E; all five cores are saturated'
  - src: findings/assets/roman-carina-orion-trapezium-quadruple-search-null/carina_nearest_miss_nm1.webp
    label: 'NM-1, the nearest miss of the Carina search, not a candidate · Roman Carina Nebula Complex release image (STScI
      2026-211a, colour composite of program 1059, 2026-10-23) · 37 arcsec across, native orientation: east is up, north is
      to the right (image up is 79.7 deg east of north) · circles: Gaia DR3 stars A to D (G 12.8 to 14.9), four members of
      NGC 3293; fails the chance-probability cut (0.0024 against 0.001)'
  cutout_label: 'Left panel of two. 1: the Orion Trapezium in Roman WFI images (56 arcsec, north up, east left). 2: the nearest
    miss of the Carina search in the Roman release image (37 arcsec, east up, north right). Circles and letters mark Gaia
    DR3 positions; neither panel shows a candidate.'
  crosshair: false
  fov_arcsec: 56
  survey: auto
  blink_surveys: []
  scale_label: 'Orion panel: 10" = 91 px; Carina panel: 10" = 137 px'
  figure: findings/assets/roman-carina-orion-trapezium-quadruple-search-null/orion_trapezium_ABCD.webp
  figure_caption: 'The Orion Trapezium (theta1 Orionis) as the worked example of the test. (a) Roman WFI colour composite,
    56 arcsec across, north up: F106, F158, F213, one 294 s exposure each (program 1083, 2026-10-08); saturated cores are
    white. (b) Gaia DR3 positions of the classical components A to D with their six separations and proper motions relative
    to their mean; E is not one of the four. (c) Gaia DR3 parallaxes with 1 sigma errors and the weighted mean of the four.
    The parallax of D differs, so {A,B,C,D} fails the common-distance test (chi-squared 55.4 for 9 degrees of freedom) while
    {A,B,C,E} passes (2.7). Each component is itself a multiple star; nothing here shows a bound four-body system.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman release STScI 2026-211a (Carina Nebula Complex; program 1059)
- Roman program 1083 (Orion Nebula field)
- theta1 Ori = WDS 05353-0523 (worked example, long known)
- WDS 10358-5814 (catalogued quadruple in NGC 3293; fails)
- WDS 10374-5837 = HD 92206 (fails)
- 'NM-1: Gaia DR3 5351446963566469504, 5351446963566466560, 5351446963571503488, 5351446963566470656 (nearest miss, not a
  candidate)'
- 'T2-SURVEY-1: Gaia DR3 5864667964577792896, 5864667964577793280, 5864667960245204608, 5864667960245862912 (by-product with
  no Roman image, not a candidate)'
summary_rows:
- label: Carina image
  value: 0 quartets of 37,639 stars
  dim: 2,636 four-star subsets within 15 arcsec; 14 co-moving; 3 isolated; controls expect 0.04 (C2) and 0.25 (C3) survivors
- label: Orion field
  value: 0 quartets of 8,029 stars
  dim: 163 subsets; 55 co-moving; 0 isolated; controls expect 0.04 (C2) and 0.37 (C3) survivors
- label: Co-moving quartets, real against control
  value: Carina 14; Orion 55
  dim: Carina controls 13.15 +/- 6.07 and 11.20 +/- 8.21; Orion 52.30 +/- 10.16 and 34.09 +/- 18.53 (mean and sd of 200);
    Carina's 3 isolated quartets exceed the control means of 1.4 and 0.8
- label: Injection recovery, Carina
  value: 730 of 1,000
  dim: 'by G of the faintest member: 0.82, 0.89, 0.82, 0.76, 0.79 for G 11 to 17; 0.65 at 17 to 18; 0.12 at 18 to 19.1; upper
    bounds'
- label: Injection recovery, Orion
  value: 944 of 1,000
  dim: 0.93 to 0.98 in every magnitude bin; quartets up to 15 arcsec (about 6,000 AU) only
- label: Catalogued quadruples in Roman images
  value: 0 pass
  dim: WDS 10358-5814 fails (hierarchical, 15.4 arcsec, 1 neighbour); 3 others fail or cannot be tested with Gaia DR3
- label: What the null bounds
  value: G <~ 17.5; 0.7 to 15 arcsec
  dim: 1,600 to 35,000 AU at Carina; distance agreement only to about 170 pc in depth; nothing about boundness
- label: Release-image astrometry
  value: 0.112 px = 12.3 mas rms
  dim: 40,109 Gaia DR3 stars at epoch 2026.81; cell medians within 0.113 px
- label: theta1 Ori (worked example)
  value: '{A,B,C,E} passes; {A,B,C,D} fails'
  dim: 1 pass among 715 testable subsets; D parallax 2.282 +/- 0.035 mas; RUWE 1.46 to 1.50 for A, B, E; long known, not a
    finding
- label: Planned survey fields (no Roman image)
  value: 1 quartet, not a candidate
  dim: T2-SURVEY-1; scrambled catalogues give one in 4 to 6 % of trials; stars assigned to NGC 5281 and NGC 5269
viewer_data:
  export_pill: No Trapezium-type quartet in Roman's Carina and Orion images
  plot:
    mode: scatter
    x_label: 'Cut stage: 1 eligible stars, 2 four-star subsets within 15 arcsec, 3 smallest separation >= 0.7 arcsec, 4 non-hierarchical,
      5 size, 6 common parallax and proper motion, 7 isolated, 8 P_false < 1e-3 (survivors)'
    y_label: log10(1 + count); controls are means of 200 scrambled catalogues
    series:
    - label: 'Carina release image: real'
      color: '#257de0'
      style: line
      points:
      - - 1
        - 4.5756
      - - 2
        - 3.4211
      - - 3
        - 3.4188
      - - 4
        - 3.1547
      - - 5
        - 3.099
      - - 6
        - 1.1761
      - - 7
        - 0.6021
      - - 8
        - 0.0
    - label: 'Carina release image: control C2 (astrometry shuffled within 5 arcmin cells), mean of 200'
      color: '#8a63d2'
      style: points
      points:
      - - 1
        - 4.5753
      - - 2
        - 3.4756
      - - 3
        - 3.4705
      - - 4
        - 3.1714
      - - 5
        - 3.1217
      - - 6
        - 1.1509
      - - 7
        - 0.3874
      - - 8
        - 0.0149
    - label: 'Carina release image: control C3 (positions scrambled by 20 to 60 arcsec), mean of 200'
      color: '#5aa469'
      style: points
      points:
      - - 1
        - 4.5763
      - - 2
        - 3.415
      - - 3
        - 3.403
      - - 4
        - 3.1319
      - - 5
        - 3.0807
      - - 6
        - 1.0862
      - - 7
        - 0.2492
      - - 8
        - 0.0969
    - label: 'Orion field (program 1083): real'
      color: '#d9534f'
      style: line
      points:
      - - 1
        - 3.9047
      - - 2
        - 2.2148
      - - 3
        - 2.2148
      - - 4
        - 1.9638
      - - 5
        - 1.9638
      - - 6
        - 1.7482
      - - 7
        - 0.0
      - - 8
        - 0.0
    - label: 'Orion field (program 1083): control C2 (astrometry shuffled within 5 arcmin cells), mean of 200'
      color: '#e0962f'
      style: points
      points:
      - - 1
        - 3.9044
      - - 2
        - 2.2198
      - - 3
        - 2.2193
      - - 4
        - 1.9637
      - - 5
        - 1.9637
      - - 6
        - 1.7267
      - - 7
        - 0.3274
      - - 8
        - 0.0191
    - label: 'Orion field (program 1083): control C3 (positions scrambled by 20 to 60 arcsec), mean of 200'
      color: '#888888'
      style: points
      points:
      - - 1
        - 3.9036
      - - 2
        - 2.1092
      - - 3
        - 2.0978
      - - 4
        - 1.8242
      - - 5
        - 1.8242
      - - 6
        - 1.5451
      - - 7
        - 0.3936
      - - 8
        - 0.1367
    - label: 'NM-1 (Carina cutout): one of the 3 quartets that reach stage 7; fails stage 8 with P_false = 0.0024'
      color: '#111111'
      style: points
      points:
      - - 7
        - 0.6021
    - label: 'theta1 Ori A, B, E + one star (Orion cutout): one of the 55 quartets that reach stage 6; fails stage 7 with
        2 co-moving neighbours'
      color: '#111111'
      style: points
      points:
      - - 6
        - 1.7482
reproduce:
  command: bash findings/code/roman-carina-orion-trapezium-quadruple-search-null/run_all.sh
  files:
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/00_render_query_log.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/01_release_wcs.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/02_gaia_download.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/03_refine_wcs.py
    label: Astrometric solution of the release image against Gaia DR3
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/04_l2_index.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/05_search.py
    label: Cut flow on the real catalogue
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/06_controls.py
    label: Control realisations
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/06b_controls_summary.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/07_injections.py
    label: Injection and recovery
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/08_tables.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/09_track1.py
    label: Catalogued systems inside the Carina image
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/10_audit.py
    label: Catalogue and literature audit of listed quartets
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/11_pixel_checks.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/12_plates.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/13_other_fields_coverage.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/14_other_fields_test.py
    label: Catalogued systems in other Roman fields and planned regions
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/15_orion_products.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/16_orion_gaia.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/17_targets.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/18_orion_track2_tables.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/19_catalogue_id_retry.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/20_elbadry_cones.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/21_l2_wcs_check.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/22_survey_footprints.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/23_survey_track2.py
    label: Pipeline step
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/24_orion_figure_data.py
    label: 'Figure of the Orion Trapezium: image data and Gaia values'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/25_orion_figure.py
    label: 'Figure of the Orion Trapezium: drawing'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/30_skydex_draft.py
    label: Tables, plot series, cutouts and this entry
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/fields.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/l2cut.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/photom.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/plates.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/qlog.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/quartets.py
    label: 'The search: enumeration, geometry, kinematic chi-squared, isolation, chance probability, controls'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/run_all.sh
    label: Commands in order
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/skydex_entry_body.md
    label: Body text of this entry before the numbers are filled in
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/tables.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/tlib.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/vz.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/wdslib.py
    label: Library
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/controls_per_realisation.csv
    label: Stage counts of every control realisation (200 per control and field; 50 per control and planned field)
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/figure_values.json
    label: 'Figure of the Orion Trapezium: every number shown in it, with the exposures used'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/full_report.md
    label: 'Full report of the search: imagery, astrometry, cut flows, controls, catalogued systems, not-checked list, rule
      changes'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/minor_tables.txt
    label: 'Minor tables concatenated: cut-flow CSVs, component matches, pixel checks, solved WCS, injection summaries, catalogue-identifier
      checks, audit summaries'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/orion_trapezium_ABCD.pdf
    label: 'Figure: the Orion Trapezium in Roman WFI F106/F158/F213 with Gaia DR3 geometry, relative motions and parallaxes
      (PDF)'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/query_log.md
    label: 'Every outside query: UTC time, service, exact query or URL, row count'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/query_log_summary.csv
    label: Query log summarised by service
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/rules_and_amendments.md
    label: Cuts, controls and ranking as written at 2026-12-11T22:30Z before any search, with amendments 1 to 4 and the event
      log
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/stars.csv
    label: 'Figure of the Orion Trapezium: Gaia DR3 values of components A to E as plotted'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_catalogued_systems.csv
    label: Every WDS and MSC system in the Carina cone with its position in the image
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_orion_trapezium.csv
    label: The same, one row per star
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_orion_trapezium.md
    label: 'theta1 Ori: subsets {A,B,C,D} and {A,B,C,E}, per-star Gaia values, pixel coordinates'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_other_fields.csv
    label: 'Classical Trapezium-catalogue systems inside other public Roman images: WDS match and verdict'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_survey_footprints.csv
    label: The same for planned survey regions (no Roman image)
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_tested_systems.csv
    label: The same, one row per star
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track1_tested_systems.md
    label: 'Catalogued systems inside the Carina image: Gaia matches and test results'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_cutflow_controls.md
    label: 'Carina: cut flow, real against controls C1 to C3, injection recovery'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_cutflow_controls_orion.md
    label: 'Orion: the same'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_near_misses.csv
    label: Carina nearest misses, one row per star
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_near_misses.md
    label: 'Carina: the six nearest misses with every per-star value'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_near_misses_orion.csv
    label: Orion nearest misses, one row per star
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_near_misses_orion.md
    label: 'Orion: the five nearest misses'
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_survey_footprints.csv
    label: The same, one row per star
  - path: findings/code/roman-carina-orion-trapezium-quadruple-search-null/track2_survey_footprints.md
    label: 'Planned survey fields with no Roman image: cut flow, controls, T2-SURVEY-1 and one near miss'
  repo: null
  data_inputs: Roman release image STScI 2026-211a (science.nasa.gov/asset/roman/carina-nebula-complex/, full-resolution TIFF);
    Roman calibrated images of programs 1059 and 1083 (public bucket stpubdata/roman/public/<program>/L2/); Gaia DR3 (ESA
    archive TAP); VizieR B/wds, J/ApJS/235/6, I/134, J/ApJ/541/841, J/MNRAS/506/2269, J/A+A/673/A114; public APT files of
    Roman programs 1400, 1420, 1430. The exact queries are in query_log.md.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument: commissioning program 1059 (Carina Nebula Complex;
    release image STScI 2026-211a, credit as printed on the release page: Image: NASA, STScI, Caltech/IPAC; Image Processing:
    Joseph DePasquale (STScI), Alyssa Pagan (STScI), Robert Hurt (Caltech/IPAC), Dario Fadda (STScI), Maxime Rizzo (NASA-GSFC))
    and commissioning program 1083 (Orion Nebula field); data processed and served by the Roman Science Operations Center
    at STScI (MAST). Gaia DR3 (ESA, DPAC). Washington Double Star Catalog (USNO); Multiple Star Catalog (Tokovinin); VizieR
    and SIMBAD (CDS, through the IDIA and CfA mirrors).'
  measured_by: '@pmcao and Ayan Mitra, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao and Ayan Mitra, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data (programs 1059 and 1083) with Gaia DR3
  release: Roman release STScI 2026-211a of 2026-12-07 and the first public Roman commissioning release (bucket listing of
    2026-12-11); Gaia DR3 (2022)
  usage_rules: Public, non-proprietary data from the NASA release page, the STScI public bucket and the ESA Gaia archive.
    Cutouts are derived from the public release image and the public calibrated images.
known_check:
  date: '2026-12-12'
  sources:
  - 'Skydex index, commit 133d6f9 of 2026-12-12T00:27Z: 60 arcsec positional match at theta1 Ori C, NM-1, NM-2, T2-SURVEY-1
    (and at WDS 10358-5814 and HD 92206 on 2026-12-11); text search of the findings for Trapezium, theta1 Ori and Orion Nebula'
  - 'WDS (B/wds), Multiple Star Catalog (J/ApJS/235/6), Abt and Corbally 2000 (J/ApJ/541/841), Salukvadze 1978 (I/134) on
    the IDIA VizieR mirror, 2026-12-11: 30 arcsec about each listed quartet and 3 arcsec about each star; controls at theta1
    Ori C returned 117 WDS rows and 4 MSC rows, and the Salukvadze position method placed entry 05304S0527 0.67 arcmin from
    theta1 Ori C'
  - 'El-Badry, Rix and Heintz 2021 (J/MNRAS/506/2269) on the CfA VizieR mirror, 2026-12-12: 60 arcsec about each listed quartet
    and theta1 Ori; a control cone returned 1 row'
  - 'SIMBAD (CfA mirror, 2026-12-11 and 12): objects within 30 arcsec and 3 arcsec, identifiers and parents of each star;
    Hunt and Reffert 2023 cluster members (J/A+A/673/A114)'
  - 'Literature opened on 2026-12-12: Costero et al. 2025 (arXiv:2511.03067, full text), Allen et al. 2017 (arXiv:1701.03440,
    abstract), Maiz Apellaniz et al. 2021 (arXiv:2110.08022, abstract), Kounkel et al. 2017 (arXiv:1609.04041, abstract),
    Menten et al. 2007 (arXiv:0709.0485, abstract); one web search for Gaia searches for non-hierarchical quadruples'
  result: 'No Skydex entry within 60 arcsec of any listed position, and no entry about the Trapezium or a Trapezium-type search.
    NM-1 and NM-2 are not in WDS, MSC, Abt and Corbally or Salukvadze as systems; all eight stars are SIMBAD children of the
    open cluster NGC 3293. T2-SURVEY-1 is not listed as a multiple system in any catalogue checked; Hunt and Reffert (2023)
    assign A and B to NGC 5281 and C to NGC 5269. theta1 Ori is the long-known Orion Trapezium (WDS 05353-0523, 42 catalogued
    components; Salukvadze 05304S0527) and nothing about it is claimed as new: Costero et al. (2025) already use the Gaia
    DR3 proper motions of components E and A, Allen et al. (2017) integrate the system and find lifetimes of 10 to 50 thousand
    years, and Maiz Apellaniz et al. (2021) propose from Gaia EDR3 that component F was ejected. The web search found no published
    Gaia search for non-hierarchical quartets in these Roman fields (arXiv:1809.03537 on Trapezium-type systems was seen by
    title only, not read). NOT CHECKED: the Strasbourg VizieR and SIMBAD services (unreachable on both days; mirrors used);
    SIMBAD identifiers of theta1 Ori B to E, the SIMBAD hierarchy of the Orion stars and the per-star identifier queries of
    T2-SURVEY-1 (HTTP 504 from the mirror; its per-star result comes from one successful 30 arcsec cone); Salukvadze V/44
    (not found on any reachable host; the 1978 list I/134 used); Abt and Corbally 2000 has no row south of declination -29
    deg, so it says nothing about Carina; the distance coverage of El-Badry et al. 2021 was not verified, so zero rows at
    1.6 to 2.35 kpc may be uninformative; Allen et al. 1974, Costero et al. 2008 and Olivares et al. 2013 were not opened
    (cited only as described in Costero et al. 2025); ADS full-text search; the Transient Name Server (not queried: these
    are not transients).'
reported_to: not yet
---

## Evidence
This is a non-detection with stated sensitivity. Nothing here is a detection, and nothing is called a candidate.

- **What was looked for.** Four stars with comparable mutual separations (a Trapezium-type, non-hierarchical arrangement) that share one distance and motion and stand apart from other co-moving stars, inside Roman Space Telescope imagery. Such systems are of interest as test cases for four-body dynamics. The search is astrometric: Gaia DR3 supplies the parallaxes and proper motions, and the Roman images define the footprint and show the stars.
- **Result.** No quartet passes in the Roman Carina Nebula Complex release image or in the Roman program 1083 Orion field. The number of co-moving groups is what scrambled catalogues of the same stars give, so the co-moving groups that do exist are what cluster members produce by chance. Where real and control counts differ is stated under the table.
- **Rules fixed first.** Cuts, controls and ranking were written to `rules_and_amendments.md` at 2026-12-11T22:30Z, before any search. A dry run on partial Gaia data at 22:52Z is recorded there. Later changes are listed under "Amendments" below with what had been seen at each.
- **Imagery.** (1) Release STScI 2026-211a, the full-resolution TIFF (45680 x 28406 px, 0.110 arcsec per px), a colour composite of program 1059 (2026-10-23). (2) Calibrated detector images of program 1083, visit `r0108303`, around the Orion Nebula (2,160 detector-exposures, 2026-10-08, 294 s; F062, F106, F158, F213, F146); the footprint is the union of detector outlines with a 50 px margin.
- **Astrometry of the release image.** Fitted here against 40,109 Gaia DR3 stars moved to epoch 2026.81 (tangent projection plus a 4th-order correction chosen by cross-validation): rms 0.112 px = 12.3 mas radial; medians in 12 x 8 cells within 0.113 px. The shipped WCS already had an rms of 0.154 px. Calibrated images use each exposure's pipeline WCS; a check with 40 unsaturated Gaia stars gives median offsets of (-0.04, +0.01) px in two Carina exposures and (-0.13, -0.74) px (rms 0.21 px) in the Orion F213 reference exposure.
- **Cuts, in order.** Stars: Gaia DR3 with five or six astrometric parameters and parallax over error at least 5 (at least 3.5 for G > 16.5 in quartets at the Carina distance). Groups: all six separations at most 15 arcsec; smallest at least 0.7 arcsec; largest over smallest at most 3, or at most 4 if second-smallest over smallest is below 2; projected size at most 15 arcsec at the Carina distance or 30,000 AU elsewhere; joint chi-squared of parallax and proper motion about the group mean with a 2 km/s internal floor, p at least 0.01 (9 degrees of freedom); no other co-moving star within 2.5 group radii and within 1.5 mag of the faintest member; chance probability P(N >= 3) below 1e-3 from the density of co-moving stars in the annulus from 3 to 12 group radii.

**Real against control, by stage** (controls: mean and standard deviation of 200 realisations; C2 shuffles the astrometry among stars of like magnitude inside 5 arcmin cells, C3 moves every star by 20 to 60 arcsec; C1, a whole-field shuffle, is in the attached tables).

| Stage | Carina real | Carina C2 | Carina C3 | Orion real | Orion C2 | Orion C3 |
|---|---|---|---|---|---|---|
| Eligible stars in the footprint | 37,639 | | | 8,029 | | |
| Four-star subsets within 15 arcsec | 2,636 | 2989 +/- 151 | 2599 +/- 161 | 163 | 165 +/- 14 | 128 +/- 54 |
| Non-hierarchical and within the size limit | 1,255 | 1322 +/- 76 | 1203 +/- 82 | 91 | 90.98 +/- 6.70 | 65.72 +/- 30.98 |
| One parallax and proper motion | 14 | 13.15 +/- 6.07 | 11.20 +/- 8.21 | 55 | 52.30 +/- 10.16 | 34.09 +/- 18.53 |
| Isolated | 3 | 1.44 +/- 0.95 | 0.78 +/- 0.82 | 0 | 1.12 +/- 0.92 | 1.48 +/- 1.28 |
| Chance probability below 1e-3 (survivors) | **0** | 0.04 +/- 0.21 | 0.25 +/- 0.51 | **0** | 0.04 +/- 0.21 | 0.37 +/- 0.60 |

- **Where real and control differ.** From the non-hierarchical stage to the co-moving stage every real count lies within 1.2 standard deviations of both local controls in both fields. Two differences are larger. (1) In Carina the purely geometric count of C2 is 2.3 standard deviations above the real one (1 of 200 realisations at or below the real count). C2 shuffles the astrometry and with it which stars are eligible, so its eligible stars sit differently on the sky from the real ones; the cause was not investigated. C3, which keeps each star's astrometry, agrees with the real count. (2) Carina has 3 isolated quartets against 1.4 and 0.8 expected; 30 (C2) and 8 (C3) of 200 realisations have 3 or more. All three fail the chance-probability cut, and the controls' own survivor counts (0.04 and 0.25) are not exceeded.
- The whole-field shuffle (C1) gives 0.06 co-moving quartets per realisation in Carina and 0.56 in Orion, far below the real counts: the real co-moving quartets come from the clusters' common motion, which the local controls keep and the whole-field shuffle destroys.
- With a looser isolation rule (only neighbours of comparable astrometric quality count) the result is the same: 0 survivors in both fields, against 0.14 and 0.40 (Carina) and 0.07 and 0.40 (Orion) in the controls.

**Injection and recovery** (1,000 synthetic co-moving quartets per field, placed at random in the footprint with the astrometric errors of real stars of the same magnitude and 1 km/s internal dispersion; fraction passing every cut, by G of the faintest member).

| Field | 11 to 13 | 13 to 14 | 14 to 15 | 15 to 16 | 16 to 17 | 17 to 18 | 18 to 19.1 | All |
|---|---|---|---|---|---|---|---|---|
| Carina (2350 pc) | 0.82 (107 of 130) | 0.89 (135 of 151) | 0.82 (139 of 170) | 0.76 (121 of 159) | 0.79 (117 of 148) | 0.65 (100 of 154) | 0.12 (11 of 88) | 730 of 1,000 |
| Orion (391 pc) | 0.93 (112 of 121) | 0.98 (158 of 161) | 0.93 (140 of 150) | 0.93 (146 of 157) | 0.94 (163 of 174) | 0.95 (139 of 146) | 0.95 (86 of 91) | 944 of 1,000 |

These are upper bounds: the injected stars inherit real Gaia errors but not Gaia's incompleteness for close pairs or in bright nebulosity.

**Catalogued systems inside Roman images.** Catalogues: WDS (`B/wds`), Multiple Star Catalog (`J/ApJS/235/6`), Salukvadze 1978 (`I/134`; `V/44` was not found on any reachable host), Abt and Corbally 2000 (`J/ApJ/541/841`), SIMBAD. Each component was matched to a Gaia DR3 source within 1.5 arcsec and the same tests applied, with the size limit as written in the rules (15 arcsec at the Carina distance, 30,000 AU elsewhere).

| System | Roman imagery | Outcome |
|---|---|---|
| WDS 10358-5814, in NGC 3293: the one system with exactly four catalogued components in the Carina image (28 WDS systems lie in the image) | Carina release image | Fails. Astrometry is consistent (chi2 18.0 for 9 dof) but largest/smallest separation is 6.36, the largest is 15.39 arcsec, one co-moving neighbour, P_false 0.011 |
| WDS 10374-5837 = HD 92206, six catalogued components; A, B, C, D tested for information | Carina release image | Fails: ratio 3.45 with a close pair, 18.43 arcsec, two co-moving neighbours |
| WDS 05182-6914 (LMC; Salukvadze 05189S6920) | programs 1006 and six others | Not testable: one component has no Gaia source within 1.5 arcsec |
| WDS 19429+4043 (Salukvadze 19396N4029) | program 1087 | Fails: ratio 84.6, chi2 9074 |
| WDS 09247+2641 (Abt and Corbally Trap 344 = HD 81162) | program 1020 | Not testable: two components share one Gaia source |
| WDS 19355+4626 (Trap 714 = HD 185116) | programs 1007, 1043, 1087 | Not testable: two components have no Gaia source within 1.5 arcsec |
| WDS 19238+3942, 18480+4352, 19208+3739 (15, 8 and 11 components) | program 1087 | No four-star subset passes |
| WDS 05353-0523 = theta1 Ori (42 components) | program 1083 | Not a quadruple; see the worked example below |

**Amendments, with what had been seen.**

| Time (UTC) | Change | Made |
|---|---|---|
| 2026-12-11T23:00Z | Control realisations raised from 20 to 200 | after the real Carina cut flow was seen; no cut changed |
| 2026-12-11T23:10Z | A Gaia source is assigned to only one catalogued component; subsets of systems with more than four components are tested for information and summarised by counts | after a first run listed one subset twice |
| 2026-12-11T23:22Z | Orion field of program 1083 added, every cut unchanged; separations stay at 15 arcsec (about 6,000 AU); the relaxed-parallax rule is not used there | after the Carina result and after theta1 Ori had been tested as a catalogued system; before the Orion blind search |
| 2026-12-12T00:12Z | Planned survey regions (no Roman image) examined as a fallback: catalogued systems in the regions of programs 1400, 1420, 1430, and a blind search in 14 single-pointing deep fields of program 1430 with 50 realisations of C2 and C3 per field and no relaxed-parallax stars | the catalogued-system part after about ten log lines (all failures) had been seen; the blind-search part before any Gaia data of those fields were downloaded |

Changes that touch no cut: the centroiding used for the release-image astrometry (the display stretch clips the cores of 91% of Gaia stars); one Gaia download repeated after the service cut it at 50,000 rows, before any result of that field was examined. Two bugs were fixed before any affected number was used (an epoch passed where an epoch difference was expected in two plotting routines; source identifiers losing precision in a CSV file).

## Worked example of the test: theta1 Ori (not a finding)
The Orion Trapezium lies inside ten calibrated exposures of program 1083; it and its components have been known for centuries, and nothing below is new. It is included because it shows what the test does on a famous non-hierarchical system.

- The WDS lists 42 components, 16 of which (at the top level) have their own Gaia DR3 source. Of 1,820 four-star subsets, 715 have four full astrometric solutions, 299 pass the geometric cuts, 89 also pass the kinematic cut and 1 passes every test: {A, B, C, E} (chi2 2.7 for 9 dof; separations 4.5 to 16.9 arcsec). One pass among 715 testable subsets is not evidence for that subset.
- The classical {A, B, C, D} fails (chi2 55.4) only because the Gaia DR3 parallax of D, 2.282 +/- 0.035 mas, differs from those of A, B, C and E (2.50 to 2.66 mas). Every component is itself a close multiple, RUWE is 1.46 to 1.50 for A, B and E, and the field is bright nebulosity, so the parallax of D may be an artefact.
- Radio interferometry gives the distance of the cluster independently: 388 +/- 5 pc (Kounkel et al. 2017, arXiv:1609.04041, VLBA) and 414 +/- 7 pc (Menten et al. 2007, arXiv:0709.0485). The test here did not use these. For scale, 388 pc is a parallax of 2.58 mas and 414 pc is 2.42 mas; the mean of A, B, C, E is 2.62 mas.
- Published dynamics that this entry does not add to. Component E was reported as escaping by Allen et al. (1974) and Olivares et al. (2013), with support from the radial velocity of Costero et al. (2008); Costero et al. (2025, arXiv:2511.03067) use the Gaia DR3 proper motions of E and A (the same values as here) and VLBA data and conclude that E is probably not escaping. Allen et al. (2017, arXiv:1701.03440) integrate ensembles mimicking the system and find dynamical lifetimes of 10 to 50 thousand years. Maiz Apellaniz et al. (2021, arXiv:2110.08022) propose from Gaia EDR3 that component F was ejected.
- All five stars have saturated cores in all ten Roman exposures. The figure of this entry (`orion_trapezium_ABCD.pdf`, drawn by `24_orion_figure_data.py` and `25_orion_figure.py`) shows the Roman image with the Gaia geometry, relative motions and parallaxes.

## By-product with no Roman image: T2-SURVEY-1 (not a candidate)
The fallback search of 14 planned deep fields of the Roman Galactic Plane Survey (program 1430; no Roman image exists) returned one quartet, in the field "NGC 5269 + NGC 5281": Gaia DR3 5864667964577792896, 5864667964577793280, 5864667960245204608 and 5864667960245862912, G 15.4 to 17.2, separations 5.35 to 14.00 arcsec at about 1,610 pc, chi2 16.0 for 9 dof, P_false 1.7e-4. It is not called a candidate. Scrambled catalogues of the same fields return a passing quartet in 4% (C2) and 6% (C3) of trials; Hunt and Reffert (2023) assign two of the stars to NGC 5281 and one to NGC 5269; its proper motion is that of the bulk of the field. Summed over everything searched (Carina, Orion and the 14 fields) the controls expect 0.12 (C2) to 0.68 (C3) passing quartets, so one is what chance gives. In the catalogued-system part of the fallback, none of 58 classical Trapezium-catalogue entries inside planned regions passes.

## Measured
- Stars: Gaia DR3 sources in the padded footprints, 226,251 (Carina) and 46,921 (Orion); eligible and inside the footprint, 37,639 and 8,029.
- Groups by stage, real and control: the table above; every control realisation is in `controls_per_realisation.csv`.
- Nearest misses (not candidates), with source identifiers, positions, pixel coordinates, parallaxes, proper motions, magnitudes and RUWE of every star: `track2_near_misses.md` (Carina, six) and `track2_near_misses_orion.md` (Orion, five). The nearest, NM-1 (centroid 158.98857, -58.25068; G 12.8 to 14.9; separations 4.41 to 11.07 arcsec; chi2 13.0), passes isolation and fails the chance-probability cut with 0.0024; NM-2 fails it with 0.0028. In Orion every co-moving quartet has at least one co-moving neighbour.
- Roman pixels: every star of NM-1, NM-2 and the two Carina catalogued systems has a saturated core in all eight filters of the calibrated images of program 1059 and is clipped in the release image.
- Catalogued systems: component-by-component Gaia matches and test values in `track1_tested_systems.md`, `track1_orion_trapezium.md`, `track1_other_fields.csv`.
- Queries: 829 logged records between 2026-12-11T22:18:22Z and 2026-12-12T00:31:16Z (`query_log.md`, summarised by service in `query_log_summary.csv`).

## Inferred
- The null bounds the number of four-star groups that satisfy every cut, at the recovery fractions above: none among stars brighter than about G 17.5 with separations of 0.7 to 15 arcsec in either field. At the adopted Carina distance of 2,350 pc that is 1,600 to 35,000 AU; in Orion (about 390 pc) it is about 270 to 6,000 AU.
- It bounds only what Gaia DR3 can test. A parallax error of 0.03 mas at Carina is about 170 pc along the line of sight, so "one distance" means agreement at that level and not membership of a system a fraction of a parsec across. Proper motions agree to within the 2 km/s floor. No radial velocities were used. Nothing here bears on whether any group is bound.
- Systems with a member fainter than Gaia's astrometric limit, closer than 0.7 arcsec, embedded in bright nebulosity, or wider than 15 arcsec are outside the search.

## Confidence
- That no quartet passes the written cuts in the two fields: computed, and reproducible from the attached scripts.
- That the real counts match the controls: computed from 200 realisations per control, with the two differences stated under the cut-flow table. The real number of survivors (0) is the most likely control outcome in every case (controls expect 0.04 to 0.37).
- The recovery fractions are upper bounds for the reason given above; how far Gaia's close-pair incompleteness lowers them was not measured.
- The cuts are one reasonable definition of a Trapezium-type group; a different limit on the separation ratio or on isolation would give different near misses. Two were written down in advance (a primary and a secondary tier) and both give zero.

## Left out
- **Other public Roman fields were not blind-searched.** Only the Carina release image and the Orion field were; other programs (for example 1053 and 1054 in the Galactic plane and bulge) were checked for catalogued Trapezium positions only.
- **Orion beyond 15 arcsec.** Quartets wider than about 6,000 AU in Orion were not searched.
- **Fallback coverage.** The wide-area regions of programs 1430 and 1400, the time-domain mosaics of 1430, the bulge fields of 1420 and program 1410 were not blind-searched; the catalogued-system test there covers only the two classical Trapezium catalogues; no injections were run for the fallback fields; roll angle, detector gaps and the as-flown schedule are not modelled.
- **Services.** The Strasbourg VizieR and SIMBAD services were unreachable on both days; the IDIA and CfA mirrors were used. The SIMBAD mirror returned HTTP 504 intermittently: identifiers of theta1 Ori B to E, the SIMBAD hierarchy of the Orion stars and the per-star identifier queries of T2-SURVEY-1 were not obtained.
- **Catalogues.** `V/44` (Salukvadze) was not found on any reachable host and the 1978 list `I/134` stands in for it, with positions derived from 1900 designations to 1 arcmin. Abt and Corbally (2000) has no row south of declination -29 degrees. El-Badry et al. (2021) resolves only on the CfA mirror and its distance coverage was not verified. The Carina membership catalogues do not cover T2-SURVEY-1.
- **Not testable.** Three catalogued quadruples inside Roman images could not be tested because a component has no separate Gaia DR3 source.
- **Photometry and velocities.** No radial velocities exist in Gaia DR3 for any listed star. Masses in the tables are main-sequence estimates from Gaia photometry only and are unreliable for the Orion stars.
- **Plates.** The Orion F062 and F158 plates and three diagnostic panels were produced by the same code as the plates that were inspected, but were not individually inspected. The pipeline's own WCS-fit figures for the Orion exposure are quoted as stored.
- **Reproduction.** `run_all.sh` lists every step in order and passes a syntax check; the steps were run one at a time, not through that file end to end. Bulky row dumps (all tested subsets of the large catalogued systems, the per-quartet tables, the raw query responses) are not attached; the scripts rebuild them.
- **Literature.** Allen et al. (1974), Costero et al. (2008) and Olivares et al. (2013) were not opened and are cited as described in Costero et al. (2025).

## Open questions
- Radial velocities of the four stars of NM-1, NM-2 and T2-SURVEY-1 would show whether any of them shares a space motion to better than the 2 km/s floor used here.
- Gaia DR4 astrometry would lower the faint limit and settle whether the DR3 parallax of theta1 Ori D is an artefact.
- Roman's own astrometry, once more epochs exist, reaches fainter and redder stars than Gaia in Carina; a search on Roman proper motions could test the embedded population this search cannot see.
- The same search on the other public Roman fields in the Galactic plane has not been done.

## Reproduce
`bash findings/code/roman-carina-orion-trapezium-quadruple-search-null/run_all.sh` from a directory holding the scripts lists and runs every step in order: release image and its WCS, Gaia download, search, controls, injections, catalogued systems, audit, plates, the Orion field, the fallback, and this entry (`30_skydex_draft.py`). Python 3.12 with numpy, scipy, pandas, astropy, asdf, roman_datamodels, requests, matplotlib and Pillow. The inputs are the public products named in `data_inputs`; the exact queries are in `query_log.md`.

## Corrections
- 2026-12-12: title reworded (it ended ": null result"); no change to the content.
