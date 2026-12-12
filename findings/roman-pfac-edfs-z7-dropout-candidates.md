---
id: roman-pfac-edfs-z7-dropout-candidates
name: 10 photometric z = 7 to 8 galaxy candidates in two Roman commissioning fields
batch_count: 10
short_description: Ten resolved F087 dropouts with photometric redshifts 6.9 to 8.1 in Roman's PFAC and EDFS fields; no spectra yet
claim: 'In 0.40 deg2 of the Roman PFAC deep field and 0.73 deg2 of Euclid Deep Field South, a dropout selection written down before any candidate was viewed, forced photometry in the coadded pixels and
  exposure-level checks leave 10 sources (F158 25.15 to 25.48 AB in a 0.2 arcsec aperture) that are undetected in F087 (and F062 where observed), detected in F106 to F184, resolved, and fitted by galaxy
  templates at z = 6.9 to 8.1, with chi-square better by 28 to 76 than any z < 5 fit and by 8 to 31 than any dwarf template. They are photometric high-redshift candidates: none has a spectrum, and a Balmer-break
  galaxy at z = 1.45 to 1.72 is the surviving alternative.'
claim_type: new discovery
status: candidate
kind: high-redshift-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-pfac-edfs-z7-dropout-candidates/lead_f087.webp
    label: Roman WFI F087 (0.87 um) · 1 visit, 2026-10-14 · -6 ± 4 nJy (S/N -1.5) · not detected
  - src: findings/assets/roman-pfac-edfs-z7-dropout-candidates/lead_f106.webp
    label: Roman WFI F106 (1.06 um) · 6 visits, 2026-10-17 to 2026-12-01 · 124 ± 6 nJy (S/N 22.5)
  - src: findings/assets/roman-pfac-edfs-z7-dropout-candidates/lead_f129.webp
    label: Roman WFI F129 (1.29 um) · 2 visits, 2026-11-06 to 2026-12-01 · 189 ± 5 nJy (S/N 36.3)
  - src: findings/assets/roman-pfac-edfs-z7-dropout-candidates/lead_f158.webp
    label: Roman WFI F158 (1.57 um) · 6 visits, 2026-10-01 to 2026-12-01 · 234 ± 3 nJy (S/N 90.0)
  - src: findings/assets/roman-pfac-edfs-z7-dropout-candidates/lead_f184.webp
    label: Roman WFI F184 (1.84 um) · 6 visits, 2026-10-01 to 2026-12-01 · 254 ± 4 nJy (S/N 57.8)
  cutout_label: Roman J173735.1+732000 (z_phot 7.25) · one panel per filter, 4.5 arcsec across, north up, east left · the source is at the centre and absent in F087
  fov_arcsec: 4.5
  scale_label: 4.5 arcsec across
  figure: findings/assets/roman-pfac-edfs-z7-dropout-candidates/all_candidates.webp
  figure_caption: All 10 candidates in every Roman filter (4.5 arcsec, north up, east left; inverse-variance mean of up to 6 visits; each panel scaled from -2 to +8 sigma). PFAC has no F062 data.
coords:
  ra_deg: 264.396319
  dec_deg: 73.333342
  epoch_mjd: 61342.5
identifiers:
- Roman J173224.7+730123
- Roman J173439.6+731409
- Roman J173608.4+731153
- Roman J173631.3+730457
- Roman J173735.1+732000
- Roman J174106.8+730811
- Roman J035335.1-490931
- Roman J035605.1-485854
- Roman J035550.0-484946
- Roman J035741.2-493610
- Roman programs 1084 and 1088 (PFAC deep field) and 1062 (Euclid Deep Field South)
summary_rows:
- label: fields
  value: PFAC 0.40 deg2, EDFS 0.73 deg2
  dim: area with the drop filter and two or more redder filters; catalogue magnitude 25.5 or brighter
- label: candidates
  value: 6 in PFAC, 4 in EDFS
  dim: 8 on several detector positions and dates; 2 on one Roman visit, confirmed in Euclid Y, J, H
- label: photometric redshift
  value: 6.9 to 8.1
  dim: nine near 7, one near 8; flat prior, no spectrum
- label: best z < 5 fit
  value: worse by 28 to 76 in chi-square
  dim: Balmer break at z = 1.45 to 1.72
- label: best dwarf fit
  value: worse by 8 to 31
  dim: and all ten are resolved (3.4 to 11.5 sigma against stars)
- label: blue limits (2 sigma)
  value: F087 fainter than 27.8 to 29.0
  dim: F062 fainter than 28.3 to 29.0 in EDFS; Euclid VIS empty for the three with a DR1 deep entry
- label: expected from luminosity functions
  value: PFAC 3.9 to 5.0, EDFS 11.9 to 15.1
  dim: with the measured completeness; found 6 and 4
viewer_data:
  export_pill: 10 dropout candidates · Roman F087 to F184
  plot:
    mode: scatter
    x_label: 'Filter pivot wavelength (micron): F062 0.62 (EDFS only), F087, F106, F129, F158, F184'
    y_label: Flux in a 0.2 arcsec aperture, corrected to total for a point source (nJy)
    legend_pos: top-left
    series:
    - label: Roman J173224.7+730123 (z_phot 7.25)
      style: line
      color: '#1f77b4'
      points:
      - - 0.87
        - -0.5
      - - 1.057
        - 108.7
      - - 1.29
        - 200.7
      - - 1.575
        - 259.2
      - - 1.839
        - 281.8
    - label: Roman J173439.6+731409 (z_phot 7.20)
      style: line
      color: '#ff7f0e'
      points:
      - - 0.87
        - -3.4
      - - 1.057
        - 144.2
      - - 1.29
        - 216.6
      - - 1.575
        - 251.0
      - - 1.839
        - 258.8
    - label: Roman J173608.4+731153 (z_phot 6.90)
      style: line
      color: '#2ca02c'
      points:
      - - 0.87
        - 9.6
      - - 1.057
        - 136.0
      - - 1.29
        - 230.6
      - - 1.575
        - 252.5
      - - 1.839
        - 263.7
    - label: Roman J173631.3+730457 (z_phot 7.20)
      style: line
      color: '#d62728'
      points:
      - - 0.87
        - -1.5
      - - 1.057
        - 136.0
      - - 1.29
        - 207.2
      - - 1.575
        - 239.7
      - - 1.839
        - 249.3
    - label: Roman J173735.1+732000 (z_phot 7.25)
      style: line
      color: '#9467bd'
      points:
      - - 0.87
        - -6.1
      - - 1.057
        - 123.6
      - - 1.29
        - 188.7
      - - 1.575
        - 234.1
      - - 1.839
        - 254.2
    - label: Roman J174106.8+730811 (z_phot 7.20)
      style: line
      color: '#8c564b'
      points:
      - - 0.87
        - -3.5
      - - 1.057
        - 154.8
      - - 1.29
        - 218.5
      - - 1.575
        - 266.6
      - - 1.839
        - 285.1
    - label: Roman J035335.1-490931 (z_phot 8.05)
      style: line
      color: '#e377c2'
      points:
      - - 0.629
        - 4.5
      - - 0.87
        - 1.3
      - - 1.057
        - 65.8
      - - 1.29
        - 256.6
      - - 1.575
        - 315.5
      - - 1.839
        - 342.1
    - label: Roman J035605.1-485854 (z_phot 7.05)
      style: line
      color: '#7f7f7f'
      points:
      - - 0.629
        - -0.6
      - - 0.87
        - 5.9
      - - 1.057
        - 176.8
      - - 1.29
        - 255.0
      - - 1.575
        - 287.1
      - - 1.839
        - 294.9
    - label: Roman J035550.0-484946 (z_phot 7.10)
      style: line
      color: '#bcbd22'
      points:
      - - 0.629
        - -9.2
      - - 0.87
        - -12.6
      - - 1.057
        - 190.5
      - - 1.29
        - 236.5
      - - 1.575
        - 248.6
      - - 1.839
        - 216.7
    - label: Roman J035741.2-493610 (z_phot 7.10)
      style: line
      color: '#17becf'
      points:
      - - 0.629
        - -14.4
      - - 0.87
        - -4.4
      - - 1.057
        - 240.6
      - - 1.29
        - 290.7
      - - 1.575
        - 301.9
      - - 1.839
        - 279.9
reproduce:
  command: sh findings/code/roman-pfac-edfs-z7-dropout-candidates/run_all.sh
  files:
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/candidates_final.csv
    label: 'The 10 candidates: positions, fluxes and magnitudes per filter, redshift solutions, alternatives, size test, exposure-level checks, Euclid measurements'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/other_vetted_sources.csv
    label: 'Three further sources that passed the automatic rules: two point-like T-dwarf-like sources and one low-redshift red galaxy'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/dwarf_like.csv
    label: Every source passing rules B1 to B3 that a dwarf template fits better than any galaxy template
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/rejections_by_cause.csv
    label: Cut flow of both fields with the number rejected at each step and the cause
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/visual_inspection.csv
    label: Verdict and note for each of the 20 sources whose cutouts were inspected in every filter
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/controls_summary.csv
    label: Reversed and scrambled filter-order controls through the same chain
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/controls_reversed_inspected.csv
    label: 'Reversed-control passes: verdict from the cutouts and cross-match with dwarf lists'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cand_concentration.csv
    label: Curve-of-growth ratio of each source against stars measured with the same code
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/l2_summary.csv
    label: 'Exposure-level check per source: detector positions, detectors, dates, persistence look-back, data-quality flags'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cand_euclid.csv
    label: Euclid Q1 aperture measurements (VIS, Y, J, H) and DECam g, r, i, z at the EDFS sources
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cand_euclid_dr1.csv
    label: Euclid DR1 deep-survey catalogue at the EDFS sources
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cand_novelty.csv
    label: SIMBAD, NED and VizieR cones per source
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cand_skydex_tns.txt
    label: Skydex index and Transient Name Server (Fink mirror) cones with the control
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/completeness_real_1084.csv
    label: 'PFAC: completeness against redshift and continuum magnitude'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/completeness_real_1062.csv
    label: 'EDFS: the same'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/real_1084_survivors.csv
    label: 'PFAC: every source passing rules B1 to B3 with its photometry'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/real_1062_survivors.csv
    label: 'EDFS: the same'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/minor_tables.txt
    label: 'Minor tables concatenated: Control sources that pass with every red-labelled filter detected; Flux-scale check of the aperture photometry against Euclid Q1; Control queries of the novelty checks;
      Control query of the Euclid DR1 check; PFAC: catalogue-stage completeness factors by magnitude; EDFS: the same; PFAC: empty-aperture noise and 5 sigma depth per filter at the blank companion positions;
      EDFS: the same; PFAC: area and exposure per filter and class; EDFS: the same; Expected surface density of z = 6.5 to 10 galaxies by magnitude limit from the two luminosity-function families; PFAC:
      expected number with the measured completeness; EDFS: the same; PFAC: expected number if the aperture magnitude is 0.225 mag fainter than the total; EDFS: the same; Stage-B cut flow of every list,
      real and control; Pass-1 decisions of every list; Euclid VIS veto log; Catalogue-stage parameters; Pixel-sta'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/rules_and_amendments.md
    label: Selection rules written before any candidate was viewed, with seven dated amendments
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/expected_colours_summary.txt
    label: Expected Roman colours of high-redshift galaxies, quasars, low-redshift galaxies and dwarfs from the fetched templates
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/known_recovery_cosmos.csv
    label: Forced photometry at known z > 5.9 objects in the COSMOS field (program 1049; F062 and F158 only)
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/photoz_vetted.csv
    label: Template fits of the 13 vetted sources
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J035335.1m490931.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J035550.0m484946.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J035605.1m485854.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J035741.2m493610.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J173224.7p730123.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J173439.6p731409.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J173608.4p731153.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J173631.3p730457.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J173735.1p732000.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sed_J174106.8p730811.webp
    label: Fitted templates and chi-square against redshift for one candidate
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/01_fetch_l3cat.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/01b_merge_1088.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/02_fetch_ext.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/02b_ee.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/03_colours.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/04_master.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/05_preselect.py
    label: Catalogue stage A for the real, reversed and scrambled lists
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/05b_positions.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/05c_quadcov.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/06_forced.py
    label: Forced strip photometry in the coadds by range request
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/06b_stack.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/07_known.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/07b_known_list.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/07c_known_recovery.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/08_select.py
    label: Stage-B rules B1 to B5
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/08a_pass1.py
    label: Pass-1 decision
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/09_l2check.py
    label: 'Exposure-level checks: detector positions, data-quality flags, persistence'
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/10_sheets.py
    label: Cutouts in every filter
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/11_expected.py
    label: Expected numbers from the luminosity functions
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/12_euclid.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/12b_euclid_match.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/13_photoz.py
    label: Template fits and grades
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/14_area.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/15_completeness.py
    label: Injection completeness and depth
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/16_vet.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/17_novelty.py
    label: SIMBAD, NED and VizieR checks with controls
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/18_concentration.py
    label: Size test against stars
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/19_final_table.py
    label: Final tables
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/20_euclid_dr1.py
    label: Euclid DR1 deep catalogue check
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/21_controls.py
    label: Control summary
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/22_fluxscale.py
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/23_skydex_tns.sh
    label: Pipeline step
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/30_skydex_draft.py
    label: Cutouts, figure, plot series and this entry
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/31_stage.py
    label: Copies the entry into a checkout and enforces the size limits
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/cellwcs.py
    label: Sky-cell geometry
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/extphot.py
    label: Library
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/l3io.py
    label: Library
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/lflib.py
    label: Luminosity functions parsed from the fetched papers
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/photlib.py
    label: Range-request reader and aperture photometry
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/photoz.py
    label: Photometric-redshift library
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/run_all.sh
    label: Commands in order
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/run_fields.sh
    label: Pixel passes, selection and vetting in the order run
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/sedlib.py
    label: Templates, filter curves, intergalactic absorption
  - path: findings/code/roman-pfac-edfs-z7-dropout-candidates/when_free.sh
    label: Library
  repo: null
  data_inputs: Roman WFI L3 coadds, L4 catalogues and L2 exposures of programs 1084, 1088, 1062 and 1049 (STScI public bucket, stpubdata/roman/public); Euclid Q1 and DR1 MER catalogues (IRSA); SVO filter
    curves; EAZY, SpeX, ATMO 2020, BT-Settl and Selsing et al. templates; NED; SIMBAD; VizieR
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 ''CAR-917: PFAC Deep Field'' (PI Thomas Barclay), 1088 ''CAR-919: Dithered Grism Opportunity CAR'' (PI
    James Rhoads) and 1062 ''CAR-915: Early Demonstration of HLTDS observation strategy and performance'' (PI Rebekah Hounsell), data processed and served by the Roman Science Operations Center at STScI
    (MAST); ESA Euclid Q1 and DR1 catalogues, via IRSA'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1088 and 1062
  release: First public Roman commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data. Cutouts are derived from the public Roman L3 coadds.
known_check:
  date: '2026-12-12'
  sources:
  - 'SIMBAD (Harvard mirror), 2026-12-12T03:26 UTC: cone of 30 arcsec around each of the 10; control at ULAS J1120+0641 returned the quasar; 0 objects'
  - 'NED (TAP), same time: cone of 30 arcsec; control returned 24 objects; the nearest NED object to any candidate is a WISE source 6.9 arcsec away; none within 5 arcsec'
  - 'VizieR (Harvard mirror), same time: cone of 2 arcsec in Milliquas v8, unWISE, CatWISE2020, AllWISE, Pan-STARRS1, DES DR2, VHS DR5 and Gaia DR3; control returned 2 rows; 0 rows for the 10'
  - 'NED and SIMBAD field queries for z > 5.9 objects (2026-12-12, controls returned ULAS J1120+0641): none in the PFAC field or in EDFS'
  - 'Euclid Q1 MER catalogue (IRSA), all of EDFS, and Euclid DR1 deep-survey catalogue (IRSA, 2026-12-12, control row returned): described under Evidence; the Euclid entries carry no redshift'
  - 'Skydex position index (commit a43b032, 516 findings, built 2026-12-12 04:09 UTC), cone of 30 arcsec: no entry within 30 arcsec of 8 candidates; one position of roman-commissioning-tde-search-null is
    29.5 arcsec from Roman J174106.8+730811; one position of roman-pfac-t-dwarf-candidates is 17.6 arcsec from Roman J173439.6+731409 (different objects, 18 arcsec or more away). By topic (index searched
    for dropout, redshift, Lyman, PFAC, EDFS): roman-pfac-t-dwarf-candidates (26 T-dwarf candidates in the same PFAC field; none within 18 arcsec of a candidate), roman-1061-abell3128-dropouts (another
    field) and roman-euclid-edfs-faint-proper-motion-candidates (EDFS; none within 30 arcsec) are the related entries'
  - 'Transient Name Server, checked through the Fink mirror (82360 objects of 2024 to 2026, latest discovery 2026-12-10, tables written 2026-12-12T03:49Z; control cone returned AT 2026amvp at 0.03 arcsec):
    0 objects within 10 arcsec of the 10 candidates'
  - 'NOT CHECKED: published high-redshift candidate lists that are not indexed by SIMBAD or NED (including any based on Euclid DR1); VizieR at CDS and SIMBAD at CDS returned ''Page unavailable'' (Harvard
    mirrors used; an all-catalogue VizieR cone returned nothing within its time limit, so the fixed list above was queried); the Transient Name Server itself (refuses scripted requests)'
  result: None of the 10 is in SIMBAD, NED or the listed VizieR catalogues, and none is in Skydex. Published candidate lists not indexed by those services were not searched.
reported_to: not yet
---

## Evidence
- **What was searched.** Two fields of the first public Roman commissioning release that have a filter blueward of 1 micron and at least three redward: the PFAC deep field (program 1084 with F106 visits of program 1088; F087, F106, F129, F158, F184; 0.40 deg2 with F087 and two or more redder filters) and Euclid Deep Field South (program 1062; F062 to F184; 0.73 deg2, counting overlapping sky cells once). Only sources with a catalogue magnitude of 25.5 or brighter in their best red filter were searched; the 5 sigma depths at blank positions (0.2 arcsec aperture, corrected to total for a point source, the visits used) are PFAC F087 27.53, F106 27.65, F129 27.74, F158 28.06, F184 27.53 and EDFS F062 27.56, F087 27.31, F106 27.37, F129 27.12, F158 26.72, F184 26.42.
- **Rules first.** The selection (which filters must be empty, the size of the break, the allowed colour of the red continuum, constancy between visits) was written to a dated file before any candidate was viewed, from colours computed with fetched filter curves and templates. Seven later amendments, each with its time and what had been seen, restrict the catalogue stage (they were needed to make the pixel photometry affordable at about 1 MB/s per connection); the pixel-stage thresholds were never changed. What was decided after candidates had been seen (keeping two one-visit sources as tier 2, the size test, the property used to compare the controls, three corrections of the completeness) is listed in a dated note at the end of the same file, which is attached.
- **Own photometry, not catalogue gaps.** Candidate positions from the per-visit catalogues were measured in the coadded pixels of every filter with fixed 0.2 and 0.4 arcsec apertures; errors are the scatter of empty apertures along the same image rows. A missing catalogue entry was never used as a flux limit. Of 2059 (PFAC) and 1641 (EDFS) catalogue-level dropouts, 1940 and 1422 have flux in the drop filter or a bluer one in the pixels, or too small a break (80 EDFS sources were removed before that by a Euclid VIS detection).
- **Cut flow.** 119 + 139 sources were measured in every filter; 10 + 10 pass all pixel rules. Cutouts of these 20 were inspected in every filter: 4 lie on diffraction spikes of bright stars, 1 is a galaxy beside a spike with faint F087 flux, 2 are diffuse blobs present in F106 and F184 only, 2 are point sources with T-dwarf colours, 1 is a faint red source, and 10 are compact sources absent blueward of the break. The full table of rejections by cause is attached.
- **Exposure-level checks.** For each surviving source a sample of the member exposures of its coadds was located on the detectors. The 6 PFAC candidates fall on 7 to 18 distinct detector positions on 4 to 6 detectors, on 6 to 10 dates between 2026-10-01 and 2026-12-01, so they are not detector defects or transients. The 2 diffuse blobs are persistence: the same detector pixels were saturated in the preceding exposures (12 of 20 look-back exposures each); none of the 10 candidates has such a hit (807 look-back exposures checked). Two EDFS candidates were observed in one Roman visit at one detector position (tier 2); both are in the Euclid Q1 and DR1 catalogues in Y, J and H, so they are neither Roman artefacts nor transients.
- **Resolved, not point-like.** The ratio of the 0.4 to 0.2 arcsec aperture fluxes was compared with 36 (PFAC) and 52 (EDFS) unsaturated stars measured with the same code. All 10 candidates are more extended than stars, by 3.4 to 11.5 sigma; the two T-dwarf-like sources found by the same selection are point-like (-2.5 and -0.6 sigma). A resolved source is not a brown dwarf and is not dominated by a quasar.
- **Optical data.** Roman itself gives the deepest blue limits: F087 is empty at every position (2 sigma limits 27.8 to 29.0 AB), and so is F062 in EDFS (28.3 to 29.0). In EDFS the Euclid Q1 catalogue was used as a veto (VIS S/N < 3 within 0.3 arcsec). In the deeper Euclid DR1 deep-survey catalogue, three of the four EDFS candidates have an entry within 1 arcsec, each with VIS S/N between -0.1 and 0.2 in the smaller aperture and Y, J or H detected; the fourth (Roman J035605.1-485854) has no DR1 entry within 1 arcsec, and its Q1 entry has VIS S/N 3.8 in the larger (2 FWHM) aperture, which is 184 nJy; Roman's own 0.4 arcsec apertures at the position hold -1 ± 13 nJy in F062 and 21 ± 14 nJy in F087, so that flux is not within 0.4 arcsec of the source; neighbouring galaxies are visible in the Roman F062 and F087 cutouts (the veto used the Euclid PSF and 1 FWHM values, both below 3). The faint red source was dropped: Euclid DR1 detects it in VIS (S/N 9.0).
- **Controls.** (1) Filter order reversed, whole lists through the same chain: PFAC 5344 positions measured, 34 pass the pixel rules, 10 of them with every red-labelled filter detected (the property all 10 candidates share); EDFS 2058 measured, 51 pass, 0 with every red-labelled filter detected. Cutouts of these 10: 5 diffraction spike, 4 compact source fading into F184, 1 saturated star. The compact ones are real sources seen in three filters and missing in one shallow F184 visit, with breaks of 1.3 to 1.9 mag (limits); the 6 PFAC candidates have breaks of 2.1 to 3.0 mag (limits) against the F087 limit. So the chain does let through spikes (removed by inspection in both lists) and sources that fall short of a shallow single-visit limit by that much; none of the control sources reaches the break of the weakest PFAC candidate. (2) Filter labels scrambled at random (random samples of 1200 and 500): 15 and 24 pass, 6 and 1 with every red-labelled filter detected; 3 of the former are the real candidates themselves, re-found by permutations that leave F087 in place. (3) Blank apertures beside each source: robust S/N scatter 0.83 to 1.66; in the deep PFAC red stacks 10 to 14% of blank apertures exceed 5 sigma, so there the scatter above 1 is partly faint sources under the apertures and partly errors that are too small. (4) Known objects: the release has no field with both a blue filter and published z > 6.5 objects except COSMOS (program 1049, F062 and F158 only), which was therefore not searched; forced photometry there at 290 catalogued z > 5.9 positions detects 24 in F158 at S/N >= 5, of which 21 are undetected in F062. No known z > 6.5 object lies in the two searched fields (NED and SIMBAD field queries), so the full chain could not be tested on a known object.
- **Expected number.** With luminosity functions parsed from the fetched papers (Bouwens et al. 2021 Schechter fits; Harikane et al. 2022 and Bowler et al. 2020 double power laws), z = 6.5 to 10 galaxies brighter than 25.5 number 78 to 105 per deg2 (16 to 22 brighter than 25.0). Multiplied by the measured completeness (injections at blank positions through the pixel rules, times the fraction of ordinary catalogue sources that pass the catalogue-stage conditions; 0.21 in PFAC and 0.33 in EDFS at z = 7.5 and magnitude 25.0, near zero below z = 7.0) the expectation is 3.9 to 5.0 in PFAC, where 6 were found, and 11.9 to 15.1 in EDFS, where 4 were found. If the aperture magnitudes of resolved galaxies are 0.225 mag fainter than their totals (the median difference between the two apertures for the candidates), the expectations are 1.9 to 2.6 and 6.0 to 7.9. The EDFS yield is below the calculation; the completeness was measured with point-source injections and ordinary catalogue sources, and may be too high for resolved galaxies.

## Measured
Magnitudes are AB in a 0.2 arcsec radius aperture divided by the point-source encircled energy (they underestimate the total flux of these resolved sources); limits are 2 sigma. For compact catalogue sources this scale gives Euclid/Roman flux ratios of 1.05 to 1.28 (Y, J, H against F106, F129, F158); for extended sources the Euclid total fluxes are 2.4 to 4.8 times larger. All fluxes, errors, S/N, visit counts and the F062 values for EDFS are in the attached table.

| Name | RA, Dec (deg) | Field | z_phot (16 to 84%) | F087 | F106 | F129 | F158 | F184 | chi2 worse: z < 5 / dwarf | Size excess (sigma) | Detector positions / dates |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Roman J173224.7+730123 | 263.10322, +73.02307 | PFAC | 7.25 (6.95 to 7.55) | >29.05 | 26.31 | 25.64 | 25.37 | 25.28 | 50 / 21 (L7.0) | 10.3 | 11 / 7 |
| Roman J173439.6+731409 | 263.66505, +73.23601 | PFAC | 7.20 (7.00 to 7.45) | >28.61 | 26.00 | 25.56 | 25.40 | 25.37 | 55 / 19 (T4.0) | 3.8 | 11 / 8 |
| Roman J173608.4+731153 | 264.03517, +73.19814 | PFAC | 6.90 (6.75 to 7.40) | >28.65 | 26.07 | 25.49 | 25.39 | 25.35 | 34 / 9 (T4.0) | 4.5 | 11 / 10 |
| Roman J173631.3+730457 | 264.13069, +73.08259 | PFAC | 7.20 (6.85 to 7.40) | >28.22 | 26.07 | 25.61 | 25.45 | 25.41 | 28 / 10 (T2.0) | 10.3 | 18 / 9 |
| Roman J173735.1+732000 | 264.39632, +73.33334 | PFAC | 7.25 (7.10 to 7.45) | >29.09 | 26.17 | 25.71 | 25.48 | 25.39 | 73 / 31 (L7.0) | 11.5 | 7 / 6 |
| Roman J174106.8+730811 | 265.27855, +73.13640 | PFAC | 7.20 (7.10 to 7.40) | >28.94 | 25.93 | 25.55 | 25.34 | 25.26 | 76 / 31 (T4.0) | 8.3 | 11 / 7 |
| Roman J035335.1-490931 | 58.39658, -49.15883 | EDFS | 8.05 (7.70 to 8.25) | >28.80 | 26.85 | 25.38 | 25.15 | 25.06 | 30 / 21 (L7.0) | 3.4 | 4 / 2 |
| Roman J035605.1-485854 | 59.02142, -48.98184 | EDFS | 7.05 (6.90 to 7.35) | >28.63 | 25.78 | 25.38 | 25.25 | 25.23 | 56 / 16 (T2.0) | 5.0 | 3 / 2 |
| Roman J035550.0-484946 | 58.95834, -48.82948 | EDFS | 7.10 (7.00 to 7.25) | >27.83 | 25.70 | 25.47 | 25.41 | 25.56 | 53 / 8 (T4.0) | 6.5 | 1 / 1 (tier 2) |
| Roman J035741.2-493610 | 59.42200, -49.60299 | EDFS | 7.10 (7.05 to 7.25) | >28.08 | 25.45 | 25.24 | 25.20 | 25.28 | 68 / 14 (T4.0) | 4.4 | 1 / 1 (tier 2) |

## Inferred
- **Redshift.** Fits of the 12 EAZY "tweak_fsps_QSF_12_v3" templates with Inoue et al. (2014) intergalactic absorption, flat prior in redshift, no luminosity prior, 8% error floor: best redshifts 6.90 to 8.05; nine near z = 7 and one (Roman J035335.1-490931, F106 fainter than F129 by 1.5 mag) near z = 8. P(z >= 6.5) is 0.996 or higher for each under these assumptions.
- **Best low-redshift alternative.** The best z < 5 fit of each source is at z = 1.45 to 1.72 (a Balmer break), worse in chi-square by 28 to 76.
- **Dwarf alternative.** The best of the SpeX M, L and T standards and ATMO 2020 models (types L7 to T4 here) is worse by 8 to 31; the weakest cases are Roman J035550.0-484946 (7.9) and Roman J173608.4+731153 (8.6). Independently, all ten are resolved.
- **Quasar.** A quasar composite (Selsing et al. 2016) at z = 7.10 to 8.40 fits about as well as the galaxy templates (chi-square 0.3 to 9.1); the photometry alone does not separate the two, the sizes favour galaxies.
- **Luminosity.** If at the photometric redshift, M_UV = -21.5 to -22.0 from the 0.2 arcsec F158 flux and -21.6 to -22.2 from the 0.4 arcsec flux (flat LCDM, H0 = 70, Omega_m = 0.3).

## Confidence
These are photometric high-redshift candidates with z_phot between 6.9 and 8.1; none has a spectrum. That each source is real, static, resolved and empty blueward of the break is measured. The redshift rests on one break and a flat continuum in four red filters; the surviving alternative for each is a z = 1.45 to 1.72 galaxy with a strong Balmer break, disfavoured by the chi-square differences above but not excluded without a spectrum or deeper optical data. The PFAC field has no optical filter other than one F087 visit. Tier 2 (Roman J035550.0-484946, Roman J035741.2-493610) rests on one Roman visit plus the Euclid detections. The grades are a rule written beforehand; the probabilities assume the template set and a flat prior and are not calibrated.

## Left out
- Not searched: program 1020 (catalogue stage only), program 1089, COSMOS (no filter between F062 and F158), the F106 and F129 dropout classes in PFAC (z > 8), and everything fainter than catalogue magnitude 25.5. The F106 and F129 classes were searched in EDFS and gave no candidate.
- Sources that pass the break rules but fail the red-colour or constancy rule (34 in PFAC, 55 in EDFS) were not inspected; those that a dwarf template fits best are in the attached dwarf table. The two T-dwarf-like point sources (Roman J035610.5-490531, Roman J035426.2-490144) are in the ultracool-dwarf search of the same project and are not claimed here.
- At most the 6 longest visits per filter were used in the photometry; the exposure-level check sampled up to 8 member exposures of up to 3 coadds per filter.

## Open questions
- A spectrum (the Skydex entry roman-pfac-t-dwarf-candidates reports Roman grism and prism data in the PFAC field; they were not examined here) or deep optical imaging of the PFAC field would decide between z = 7 and the Balmer-break alternative.
- Why EDFS yields fewer candidates than the calculation: the completeness for resolved galaxies should be measured with extended injections.
- The EDFS candidate without a Euclid DR1 deep entry within 1 arcsec should be checked in the Euclid images.

## Reproduce
Code and tables are attached; `run_all.sh` lists the commands in order and `run_fields.sh` the pixel passes as run. Inputs: Roman L3 per-visit coadds, L4 catalogues and L2 exposures of programs 1084, 1088, 1062 and 1049 (public bucket stpubdata/roman/public); Euclid Q1 and DR1 MER catalogues (IRSA); filter curves (SVO Filter Profile Service); EAZY templates; SpeX Prism Library standards; ATMO 2020 and BT-Settl models; luminosity functions from the arXiv HTML of the cited papers.

## Corrections
None.
