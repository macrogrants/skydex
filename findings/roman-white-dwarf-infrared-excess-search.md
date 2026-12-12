---
id: roman-white-dwarf-infrared-excess-search
name: WDJ170125.28+343530.59
batch_count: 393
short_description: Near-infrared excess at a known low-mass white dwarf; limits for 393 white dwarfs searched with Roman
claim: A search of 393 white dwarfs in the first Roman commissioning release, with rules written before any white dwarf photometry
  was read, finds an unresolved near-infrared excess at the low-mass white dwarf WDJ170125.28+343530.59 (+69% of the photosphere
  at 1.06 micron rising to +297% at 2.13 micron, A = 8.7; the colours and flux of an M4.5 to M5.5 dwarf at the white dwarf's
  distance). SDSS J134604.41+494957.3 shows +72% at 1.58 micron (A = 8.7) against its model but fails the registered model-free
  colour test and is not a candidate by the rules; one more object passes without an optical anchor and with a caveat, the
  known DA+M binary SDSS J165734.71+342652.3 is recovered, and per-object limits are given for the rest.
claim_type: new discovery
status: candidate
kind: white-dwarf-infrared-excess
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_f158.webp
  cutout_label: Roman WFI F158, 2026-10-29 05:42 UT, 44 s; 4.95 arcsec wide, detector orientation (not rotated to north)
  cutouts:
  - src: findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_f062.webp
    label: F062, 2026-10-29 02:06 UT
  - src: findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_f106.webp
    label: F106, 2026-10-29 03:09 UT
  - src: findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_f158.webp
    label: F158, 2026-10-29 05:42 UT
  - src: findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_f213.webp
    label: F213, 2026-10-29 00:15 UT
  fov_arcsec: 4.95
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 255.355331
  dec_deg: 34.591677
  epoch_mjd: 61342.238
identifiers:
- WDJ170125.28+343530.59
- Gaia DR3 1337970174853051392
- GALEX J170125.2+343530
- SDSS J170125.28+343530.5
- WDJ134604.42+494957.29
- Gaia DR3 1558812857726951424
- SDSS J134604.41+494957.3
- WDJ202016.44-295304.53
- Gaia DR3 6797484455494720000
- WDJ175546.66+644505.68
- Gaia DR3 1440769937907573376
- SDSS J165734.71+342652.3
- Gaia DR3 1338701002190172672
summary_rows:
- label: Searched
  value: 393 white dwarfs
  dim: of 3313 in the Roman footprints; 216 have a filter at 1.5 micron or redder, 165 of those also F062 or F087
- label: WDJ170125.28+343530.59
  value: excess +69% (F106) to +297% (F213)
  dim: A = 8.7 at F213, six infrared filters at A >= 5; centroid shift 1.2 +/- 2.2 mas
- label: SDSS J134604.41+494957.3
  value: excess +72% (F158), +78% (F184)
  dim: A = 8.7 and 10.1; colour-locus z = 2.4, below the registered 3
- label: Rule counts
  value: 2 tier 1, 2 tier 2, 3 single-band
  dim: 'by rule E3, before the colour-locus test, which one of the two tier-1 objects fails; deficit side (mirror): 2, 0,
    3; the two mirror tier-1 objects are cool white dwarfs with deficits that grow to the red'
- label: Known systems
  value: 2 of 3 recovered
  dim: DA+M SDSS J165734.71+342652.3 (tier 2, the most its sample allows); resolved WD+M6 pair recovered as a neighbour at
    0.64 arcsec; DA+K GALEX J100117.5+020955 missed (A = 3.5 in one filter)
- label: Companion limits
  value: M6 89%, L0 81%, L5 65%, T0 30%
  dim: fraction of the 211 objects with a filter at 1.5 micron or redder that recover an injected companion
- label: Dust limits
  value: median tau 0.032 (1500 K)
  dim: smallest recovered fractional luminosity of a blackbody; 30% of objects reach tau = 0.01
- label: Not searched
  value: 2920 of 3313
  dim: 2386 in the Kepler-field tile (program 1087, PSF photometry not usable), 372 crowded (LMC, bulge, Galactic plane),
    the rest by catalogue cuts or neighbours
viewer_data:
  export_pill: Infrared excess at a low-mass white dwarf, Roman F062 to F213
  plot:
    mode: spectrum
    x_log: true
    x_label: Pivot wavelength (micron)
    y_label: Flux density (microJy)
    series:
    - label: Gaia BP, G, RP and Roman F062 to F213 (Roman on the white-dwarf ensemble scale)
      color: '#111111'
      style: points
      points:
      - - 0.511
        - 91.354
        - 3.06
      - - 0.6218
        - 85.524
        - 1.912
      - - 0.6291
        - 78.163
        - 1.908
      - - 0.7769
        - 63.908
        - 2.526
      - - 0.8696
        - 69.362
        - 1.478
      - - 1.0567
        - 90.695
        - 3.272
      - - 1.2901
        - 94.496
        - 3.217
      - - 1.4378
        - 95.489
        - 3.258
      - - 1.5749
        - 101.01
        - 4.044
      - - 1.8394
        - 88.776
        - 3.817
      - - 2.123
        - 78.278
        - 2.885
    - label: Hydrogen-atmosphere white dwarf model, 17748 K, log g 7.58 (published spectroscopic values, fixed)
      color: '#257de0'
      style: line
      points:
      - - 0.511
        - 88.229
      - - 0.6218
        - 76.471
      - - 0.6291
        - 72.601
      - - 0.7769
        - 53.834
      - - 0.8696
        - 45.103
      - - 1.0567
        - 34.255
      - - 1.2901
        - 25.241
      - - 1.4378
        - 23.741
      - - 1.5749
        - 18.031
      - - 1.8394
        - 13.52
      - - 2.123
        - 10.564
    - label: M5 dwarf of the mean sequence, flux scale free
      color: '#d1495b'
      style: line
      points:
      - - 0.511
        - 1.129
      - - 0.6218
        - 6.594
      - - 0.6291
        - 6.594
      - - 0.7769
        - 17.761
      - - 0.8696
        - 24.889
      - - 1.0567
        - 44.596
      - - 1.2901
        - 71.875
      - - 1.4378
        - 75.381
      - - 1.5749
        - 78.775
      - - 1.8394
        - 74.366
      - - 2.123
        - 68.248
    - label: Sum of the two
      color: '#8a8a8a'
      style: line
      points:
      - - 0.511
        - 89.357
      - - 0.6218
        - 83.065
      - - 0.6291
        - 79.195
      - - 0.7769
        - 71.595
      - - 0.8696
        - 69.992
      - - 1.0567
        - 78.851
      - - 1.2901
        - 97.116
      - - 1.4378
        - 99.122
      - - 1.5749
        - 96.806
      - - 1.8394
        - 87.886
      - - 2.123
        - 78.811
reproduce:
  command: sh findings/code/roman-white-dwarf-infrared-excess-search/run_all.sh
  files:
  - path: findings/code/roman-white-dwarf-infrared-excess-search/PREREG_2026-12-11.txt
    label: Rules written before any white dwarf photometry was read, nine dated amendments and the log of the unblinding
  - path: findings/code/roman-white-dwarf-infrared-excess-search/LITERATURE.md
    label: What was checked against what, and where each published value was read
  - path: findings/code/roman-white-dwarf-infrared-excess-search/run_all.sh
    label: Commands in the order they were run
  - path: findings/code/roman-white-dwarf-infrared-excess-search/01_geometry.py
    label: Detector layout of the Wide Field Instrument relative to the WFI01 reference point, measured from the 18 _wcs.asdf
      files of one exposure
  - path: findings/code/roman-white-dwarf-infrared-excess-search/02_fields.py
    label: Imaging visits of the release -> pointing table and cone list for the white-dwarf catalogue query.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/03_expindex.py
    label: Exposure list of every imaging visit from the bucket key listing (L4 per-exposure catalogues) -> work/wd/exposures.parquet
  - path: findings/code/roman-white-dwarf-infrared-excess-search/04_pointings.py
    label: 'Exact pointing of every imaging exposure: first 12 kB of the WFI01 (or lowest available detector) _wcs.asdf header
      via HTTP range request.'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/05_models.py
    label: Koester (2010) pure-hydrogen white-dwarf model spectra and filter curves from the Spanish Virtual Observatory (read-only).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/05b_starmodels.py
    label: Kurucz ODFNEW/NOVER model spectra of ordinary stars (SVO; Teff 3500..9000 K, log g 4.5 and 2.5, [M/H] 0 and -1)
      -> synthetic AB colours between
  - path: findings/code/roman-white-dwarf-infrared-excess-search/06_wdcat.py
    label: White-dwarf candidates of Gentile Fusillo et al. (2021, VizieR J/MNRAS/508/3877/maincat) around every imaging pointing
      of the release.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/07_modelgrid.py
    label: Synthetic AB magnitudes of Koester pure-hydrogen white-dwarf models (surface flux, arbitrary distance) in Roman,
      Gaia, 2MASS, VISTA, Pan-STARRS and WI
  - path: findings/code/roman-white-dwarf-infrared-excess-search/08_plan.py
    label: Which white dwarfs fall on which detector of which exposure (rule S1, geometric prediction; verified later against
      the catalogues).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/08b_plan_extra.py
    label: 'Rule S2 additions: SIMBAD WD* objects inside the footprints that have no row in the Gentile Fusillo catalogue
      (work/wd/simbad_extra.csv).'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/09_fetch.py
    label: Fetch the L4 per-exposure catalogues named by the plan, extract what the search needs, delete the raw file.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/10_known.py
    label: Lists of known objects for the controls and the known-object checks (read-only; SIMBAD and VizieR through the CfA
      mirrors).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/10b_known_match.py
    label: Known objects inside the footprints (control N1 and the 'simbad' additions of rule S2). No Roman photometry is
      read.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/10c_known_excess.py
    label: 'Published infrared-excess assessments (WISE-based) of sample white dwarfs: Madurga Favieres et al. 2024 table
      3 (FinalExcess) and Xu et al. 2020'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/11_refcats.py
    label: 'Reference photometry for the field-star calibration (rules C1, P4, amendments A6, A7): 2MASS point sources (IRSA
      TAP), Gaia DR3 (ESA TAP) and,'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/12_calib.py
    label: Calibration from ordinary field stars only (rules C0, C1, P4 with amendment A6). No white dwarf photometry is read
      here.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/13_phot.py
    label: Per-exposure and per-filter Roman photometry of every sample white dwarf (rules P1-P3), neighbours (V1, R), shape
      (V2), local source
  - path: findings/code/roman-white-dwarf-infrared-excess-search/14_excess.py
    label: Excess search (rules S4, P4, C2, C3, M1-M4, E1-E5, N2, N3) on the real photometry.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/15_inject.py
    label: 'Injection control (rule N4): add a companion or a hot dust blackbody to each white dwarf''s observed fluxes (Roman
      filters, per-visit'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/16_resolved.py
    label: 'Resolved neighbours of white dwarfs (rules R1, R2): catalogue sources 0.15-3.0 arcsec from a primary-sample white
      dwarf in non-crowded fields.'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/17_cutouts.py
    label: Roman cutouts of one object in every filter (one exposure per filter by default), from the L2 calibrated images
      by HTTP range requests.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/18_area.py
    label: Which programs have which filters over what area, and how many sample white dwarfs fall there.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/19_locus.py
    label: 'Rule M3: empirical cross-check that does not use any model. For each Roman filter, the colour G(AB) - m_f of every
      searchable white dwarf'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/20_dossier.py
    label: 'Dossier of one object after unblinding: Roman fluxes against the photosphere, archival infrared photometry (IRSA
      2MASS / AllWISE / CatWISE,'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/21_followup.py
    label: 'Follow-up table of the flagged objects (after unblinding): for each object the per-filter excess, the centroid
      of the matched source in'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/22_literature.py
    label: 'Literature and catalogue check of the flagged objects (read-only, positions only): SIMBAD bibliography of every
      SIMBAD object within 2 arcsec,'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/23_twocomp.py
    label: Two-component description of the flagged objects (written and run AFTER unblinding; a characterisation, not part
      of the decision rules).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/24_summary.py
    label: 'Numbers of the report in one file: sample, what was searched (per program and filter), calibration, controls,
      limits, crowded fields.'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/25_skydex_draft.py
    label: Tables, cutouts and plot series for the Skydex draft entry (run from the project root, after 21_followup.py, 23_twocomp.py
      and 24_summary.py).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/26_make_entry.py
    label: Write the Skydex draft entry from the result files (every number in the text is formatted from a file written by
      the pipeline).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdarch.py
    label: Archival infrared photometry at a position (read-only cone queries; every query logged by wdq.tap; a failed query
      is FAILED, never 'no match').
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdcut.py
    label: 'Pixel cutouts from remote L2 _cal.asdf images by HTTP range requests (lz4 ASDF blocks in 4 MiB chunks): only the
      header, the block'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdexcess.py
    label: 'Excess statistics of the white-dwarf infrared-excess search: predictions (M1, M2, M4), calibration constants (C2,
      C3), A and B (E1, E2),'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdlib.py
    label: Shared helpers of the white-dwarf infrared-excess search. Paths are relative to the project root.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdmodel.py
    label: Predicted photospheric fluxes of a white dwarf in Roman bands (rule M1) from the synthetic grid of 07_modelgrid.py.
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdq.py
    label: Read-only catalogue queries for the white-dwarf infrared-excess search (VizieR TAP, SIMBAD TAP, Gaia TAP).
  - path: findings/code/roman-white-dwarf-infrared-excess-search/wdsyn.py
    label: 'Synthetic photometry: photon-weighted mean flux density through a filter curve (Spanish Virtual Observatory curves),
      in AB.'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/objects_searched.csv
    label: 'Every searched or neighbour-vetoed white dwarf: parameters, status, tiers, vetoes, A and fractional excess per
      filter'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/objects_not_searched.csv
    label: Every other white dwarf of the sample with the reason it was not searched (status codes in the next file)
  - path: findings/code/roman-white-dwarf-infrared-excess-search/objects_not_searched_status_codes.txt
    label: Status codes of objects_not_searched.csv
  - path: findings/code/roman-white-dwarf-infrared-excess-search/filter_measurements.csv
    label: 'Per object and filter: Roman flux, predicted photosphere, excess, A, B, aperture ratio against stars'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/limits.csv
    label: 'Per object: latest recovered companion type and smallest recovered dust luminosity'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/limits_summary.csv
    label: Recovered fraction against companion type for four groups of objects
  - path: findings/code/roman-white-dwarf-infrared-excess-search/inject_summary.json
    label: Injection summary
  - path: findings/code/roman-white-dwarf-infrared-excess-search/inject_disc.csv
    label: Dust injections per object and temperature
  - path: findings/code/roman-white-dwarf-infrared-excess-search/candidates.csv
    label: Every object flagged on the excess or the deficit side
  - path: findings/code/roman-white-dwarf-infrared-excess-search/followup.csv
    label: 'Flagged objects by filter: excess, centroid shift, colour-locus z'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/followup_summary.json
    label: 'Flagged objects: archival infrared photometry, SIMBAD within 30 arcsec, fits'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/twocomp.csv
    label: White dwarf plus second source fits (made after unblinding)
  - path: findings/code/roman-white-dwarf-infrared-excess-search/calib_wd.csv
    label: White dwarf ensemble offsets and systematic floors per filter
  - path: findings/code/roman-white-dwarf-infrared-excess-search/calib_zp.csv
    label: Field-star zero points per program, filter and readout table
  - path: findings/code/roman-white-dwarf-infrared-excess-search/controls.json
    label: Excess and mirror counts, offset-position control, blend expectation, crowding
  - path: findings/code/roman-white-dwarf-infrared-excess-search/summary.json
    label: Counts and limits quoted in this entry
  - path: findings/code/roman-white-dwarf-infrared-excess-search/program_filter.csv
    label: Area, exposures and white dwarfs per program and filter
  - path: findings/code/roman-white-dwarf-infrared-excess-search/mirror_tail_blind.csv
    label: Deficit-side outliers inspected before unblinding (amendment A9)
  - path: findings/code/roman-white-dwarf-infrared-excess-search/known_in_sample.csv
    label: Sample objects found in SIMBAD and in the published lists
  - path: findings/code/roman-white-dwarf-infrared-excess-search/reported_objects.csv
    label: Positions of the objects named in this entry
  - path: findings/code/roman-white-dwarf-infrared-excess-search/locus.csv
    label: Model-free colour locus (rule M3) per object and filter
  - path: findings/code/roman-white-dwarf-infrared-excess-search/resolved_neighbours_R1.csv
    label: Resolved neighbours passing rule R1, with chance-alignment probability
  - path: findings/code/roman-white-dwarf-infrared-excess-search/minor_tables.txt
    label: 'Small tables concatenated: zero points by visit, ensemble trends, crowded programs, yields, Skydex match, literature
      query results'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/assets.json
    label: Which exposure each cutout comes from
  - path: findings/code/roman-white-dwarf-infrared-excess-search/plot_series.json
    label: Points of the plot
  - path: findings/code/roman-white-dwarf-infrared-excess-search/twocomp_3230.png
    label: 'WDJ170125.28+343530.59: data, white dwarf model and added dwarf'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/twocomp_1400.png
    label: 'SDSS J134604.41+494957.3: the same'
  - path: findings/code/roman-white-dwarf-infrared-excess-search/locus.png
    label: Colour locus of the searched white dwarfs
  repo: null
  data_inputs: Roman WFI L4 per-exposure source catalogues (_cat.parquet) and L2 images (_cal.asdf, range requests) of the
    first public commissioning release, public bucket listing of 2026-12-11; Gentile Fusillo et al. 2021 (VizieR J/MNRAS/508/3877,
    CfA mirror); Gaia DR3 (ESA TAP), 2MASS, AllWISE and CatWISE2020 (IRSA TAP), VHS (ESO TAP), SIMBAD (CfA mirror), Koester
    DA models and filter curves (SVO), all retrieved 2026-12-11 and 2026-12-12
credit:
  observed_by: 'NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1009 ''CAR 141: WFI Spectrophotometric
    Response'' (PI Annalisa Calamida), 1023 ''CAR171 - Ghosts and Scattered light'' (PI Maxime Rizzo), 1020 ''CAR-168: Backgrounds''
    (PI Thomas Barclay) and the other programs listed in program_filter.csv; data processed and served by the Roman Science
    Operations Center at STScI (MAST). White dwarf catalogue: Gentile Fusillo et al. 2021 from Gaia EDR3 (ESA). Published
    spectroscopy: Brown et al. 2022 (ELM Survey IX), Kleinman et al. 2013, Kepler et al. 2019, Bedard et al. 2020 (SDSS spectra).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning imaging, 43 programs with catalogues read, filters F062 to F213
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
    Cite Roman/STScI, Gaia, Gentile Fusillo et al. 2021, 2MASS, WISE, VHS, SIMBAD and VizieR.
known_check:
  date: '2026-12-12'
  sources:
  - 'Skydex index, skydex commit: 99ff636902ebe00fa11e5a603a53ce9e84a06fd2 2026-12-12T03:09:22Z (findings: 499): keyword search
    of all findings for white dwarf, infrared excess, debris or dust disc; positional match within 30 arcsec of the 13 objects
    named here and within 5 arcsec of all 3313 sample objects (skydex_match_30arcsec.csv and skydex_match_sample_5arcsec.csv
    in minor_tables.txt)'
  - 'SIMBAD (CfA mirror, TAP), 2026-12-12: every object within 30 arcsec of 11 flagged objects; bibliography of the three
    new excess objects'
  - 'VizieR (CfA mirror), 2026-12-11: full tables J/ApJ/902/127, J/ApJS/197/38, J/A+A/688/A168, J/A+A/707/A268, J/MNRAS/417/1210,
    J/MNRAS/458/3808, J/A+A/699/A153, J/MNRAS/477/4641, J/A+A/570/A107, J/MNRAS/433/3398, J/MNRAS/424/1841, J/MNRAS/445/1331
    matched to the whole sample by position'
  - 'VizieR (CfA mirror), 2026-12-12: 5 arcsec cones in J/ApJ/933/94, J/ApJS/204/5, J/MNRAS/486/2169, J/ApJ/901/93, J/A+A/662/A40,
    J/MNRAS/417/1210 at the excess objects'
  - 'IRSA TAP (2MASS point source, AllWISE, CatWISE2020) and ESO TAP (VHS), 2026-12-12: 6 arcsec cones at 11 flagged objects'
  - 'Transient Name Server, checked through the Fink mirror (files written 2026-12-11T19:46Z; control AT 2026amvp returned):
    10 arcsec cones at five objects, no entry'
  result: 'No Skydex entry reports a search for infrared excess of white dwarfs in Roman data, and none lies within 30 arcsec
    of WDJ170125.28+343530.59, SDSS J134604.41+494957.3 or WDJ202016.44-295304.53. Both lead objects are known white dwarfs
    with published spectroscopic parameters (LITERATURE.md); neither is in the infrared-excess table of Girven et al. 2011
    (their tables carry no UKIDSS magnitudes for either) nor in any of the white dwarf plus main-sequence or infrared-excess
    lists matched. The Gaia source of @MarceColl''s resolved white dwarf + M6 entry (roman-wd-m6-binary-1440791069146031104)
    is in the sample and is recovered here as a resolved neighbour; that pair is their finding. The control SDSS J165734.71+342652.3
    lies 0.10 arcsec from a row of the transient-candidate table of roman-wfi-transients-hendrik. The 5 arcsec match of the
    whole sample finds 46 rows of 10 Skydex entries: besides those, pg1057-infrared-neighbor (PG 1057+719, Spitzer and JWST;
    searched here, no excess), wd-0618-134 and wd-1917-386 (other topics), and table rows of our own group''s entries on LMC
    variables, asteroids, proper motions and roman-wise-infrared-excess-dimming-null, which is a WISE-based search of all
    stars with Roman images and not a white dwarf search. NOT CHECKED: the all-catalogue VizieR positional search (failed
    for all three objects, response ended prematurely); VizieR J/A+A/709/A114 (download failed); the CDS main VizieR and SIMBAD
    sites (the CfA mirrors were used; their currency was not verified); UKIDSS and UHS (the two WFAU addresses tried returned
    HTTP 404), so no ground-based JHK photometry of the two lead objects was compared; NOIRLab Data Lab and the MAST Pan-STARRS
    TAP (one test query each returned a non-tabular answer; not used); Pan-STARRS, SDSS, DES, SkyMapper and GALEX photometry;
    SDSS spectra; Gaia non-single-star tables and RUWE; ADS and arXiv search for the individual objects; Euclid Q1 at IRSA
    (one test cone timed out; not used).'
reported_to: not yet
---

## Evidence
A search for unresolved near-infrared excess at white dwarfs in the first Roman WFI commissioning release. The sample, photometry cuts, statistics, thresholds, vetoes and controls were written to a dated file before any white dwarf photometry was read (`PREREG_2026-12-11.txt`); nine amendments are logged there, all made before the excess side was unblinded, with what had been seen at each point. Nothing here is called a disc or a companion: the claims are excesses of stated size at a white dwarf's position, with alternatives.

- **Sample.** 3257 rows of the Gaia EDR3 white dwarf catalogue of Gentile Fusillo et al. (2021) with P_WD >= 0.5 fall on a detector of a Roman imaging exposure (2881 with P_WD >= 0.75), plus 56 SIMBAD white dwarfs without a catalogue row. 393 are searched (361 primary, 24 secondary, 8 SIMBAD additions); 216 of them have a filter at 1.5 micron or redder, which the candidate rule requires. Not searched: 2386 in the single-filter Kepler-field tile (program 1087: 18 of 30 tested catalogues were more than 0.15 mag off with smeared PSFs), 372 crowded, 23 with a catalogue neighbour within 1 arcsec, the rest by catalogue cuts (`objects_not_searched.csv`).
- **Photometry and calibration.** PSF fluxes of the L4 per-exposure catalogues. Each catalogue gets its own zero point from field stars against Gaia, tied to 2MASS for the infrared filters; catalogues more than 0.15 mag from the filter reference, or whose stars' aperture-to-PSF flux ratio is more than 0.03 from nominal, are not used (10725 of 15471 matched white dwarf measurements survive). Against 2MASS-based predictions the Roman zero points are +0.045 (F106) to +0.158 mag (F213), Roman fainter; one catalogue's zero point is known to about 0.033 mag in the infrared filters and 0.006 mag in F062 and F087. The applied calibration is the white dwarf ensemble itself: the median of ln(observed/model) per filter is removed (F106 -0.078 +/- 0.005 (floor 0.020, n = 100); F158 -0.136 +/- 0.007 (floor 0.020, n = 101); F213 -0.184 +/- 0.011 (floor 0.020, n = 84)), and a systematic floor is set so that the ensemble scatter is 1.
- **Photosphere.** Koester pure-hydrogen models; where F062 or F087 exists the temperature is refitted to Gaia and those two filters. Objects without a catalogue temperature get a blackbody and can reach tier 2 at most.
- **Rule.** A = excess over total error (statistics, prediction, floor). Tier 1 (rule E3): A >= 4 in a filter at 1.5 micron or redder; A >= 3 in a second infrared filter, or in the same filter in two visits; the excess growing against an optical anchor (B >= 3); no veto. Tier 2: the same with no anchor to test the growth. A candidate must also lie more than 3 robust sigma red of the model-free colour locus of the sample (rule M3).
- **Result.** By E3: 2 tier 1, 2 tier 2, 3 single-band; one further tier-2 object is vetoed for a neighbour. Of the two tier-1 objects one passes M3 (WDJ170125.28+343530.59) and one does not (SDSS J134604.41+494957.3); both tier-2 objects pass it. On the deficit side the same rules give 2 tier 1, 0 tier 2, 3 single-band.
- **WDJ170125.28+343530.59** (program 1009, eight filters, 12 exposures each in 3 visits). The excess is +69% at F106 and grows to +297% at F213 (A = 5.3 to 8.7; six infrared filters at A >= 5). The source is point-like in every filter (aperture-to-PSF ratio within 0.01 of the stars), and its centroid in F213, where the excess carries 75% of the light, is 1.2 +/- 2.2 mas from its centroid in F087: the excess source is within about 10 mas of the white dwarf (3 sigma). The density of field sources bright enough to make such an excess gives a chance of 9.2e-05 for one within 0.15 arcsec. The colour-locus test, which uses no model, puts it 9.7 sigma red of the locus in F213. The registered optical fit gives 10136 K with a chi-square probability of 1e-09 (flagged by the rules, not a veto), far from the spectroscopic temperature quoted below: the red light already raises RP and F087, so the fitted photosphere is too cool and too red, and against a photosphere at the spectroscopic temperature the excess is larger (two-component fit under Inferred). CatWISE2020 has a source 0.78 arcsec away with W1 = 17.20 +/- 0.05, W2 = 17.42 +/- 0.17 (Vega).
- **SDSS J134604.41+494957.3** (program 1023, eight filters). Excess +37% (F129), +72% (F158, A = 8.7), +78% (F184, A = 10.1), +55% (F213, A = 2.0). Point-like; centroid shift 4.7 +/- 8.0 mas, which limits the separation only to about 69 mas. **It does not pass the registered colour-locus test** (z = 2.4 in F184 against the required 3): at its colour (BP-RP = -0.34) the locus has a robust scatter of 0.14 to 0.24 mag in F158, F184 and F213, and an excess of this size is inside it. By the rules as written it is not a candidate: it is an excess against the model only.
- **WDJ202016.44-295304.53** (tier 2; P_WD = 0.67, parallax 1.15 +/- 0.63 mas). The excess (+105% at F106 to +251% at F213, A = 4.7) is measured against a blackbody whose temperature comes from Gaia BP-RP after the catalogue's A_V = 0.31. A single 5843 K hydrogen atmosphere fits all ten bands with chi-square 32 for 8 degrees of freedom, against 19 for 7 with a second source: this may be a cooler star with a biased faint BP magnitude rather than an excess.
- **Controls.** Known systems: the DA+M binary SDSS J165734.71+342652.3 passes as tier 2 (A = 7.2 at F106), the most a SIMBAD-only object can reach; the resolved white dwarf + M6 pair of Gaia DR3 1440791069146031104 (Skydex entry by @MarceColl) is found as a neighbour at 0.64 arcsec and vetoed as the rules require; the DA+K system GALEX J100117.5+020955, with F062 and F158 only, shows +91% at A = 3.5 and is missed. Offset positions: 3.6% of 173364 positions 15 and 25 arcsec from the white dwarfs have a source above the veto threshold within 1 arcsec (39% in the crowded programs). Expected unresolved chance blends bright enough to pass, summed over the searched objects: 0.03. Published non-detections: 16 searched objects are in table 3 of Madurga Favieres et al. (2024) with the flag 'No Excess'; none is flagged here (largest tier 0). PG 1057+719 (WDJ110034.24+713802.92), whose reported WISE excess another Skydex entry (pg1057-infrared-neighbor) assigns to a red Spitzer source 4.84 arcsec away while finding the white dwarf itself photospheric in the near-infrared, is in the searched sample: -5% to +2% in F106 to F213, |A| below 0.8. Mirror: the two deficit-side tier-1 objects are cool white dwarfs (fitted 5427 and 5854 K) whose flux falls 60% and 37% below the model at F184; infrared flux deficits of cool white dwarfs can be real (noted in amendment A9 before unblinding), so the mirror count is an upper bound on false excesses, not a pure null.
- **Pixels.** Cutouts of every flagged object in every filter were made from the L2 images and looked at: single point sources for the three excess objects above (`findings/assets/roman-white-dwarf-infrared-excess-search/J1701p3435_filters.webp`, `J1346p4949_filters.webp`, `J2020m2953_filters.webp`; one exposure per filter, panels in the filter order of `assets.json`, each 4.95 arcsec wide, detector orientation). The same sheets exist for the control (`J1657p3426_filters.webp`), the vetoed object (`J1755p6445_filters.webp`) and the resolved neighbour (`J1740p7344_filters.webp`).

## Measured
WDJ170125.28+343530.59 = Gaia DR3 1337970174853051392, RA 255.355328, Dec +34.591739 (ICRS, Gaia epoch 2016.0; the coordinates in the header are moved to the Roman epoch with the Gaia proper motion), G = 18.94, parallax 1.35 +/- 0.16 mas, proper motion 20.6 mas/yr. Roman epoch 2026-10-29.

| filter | AB mag | excess over photosphere | A | B | locus z |
|---|---|---|---|---|---|
| F062 | 19.21 | -9% |  |  | -1.6 |
| F087 | 19.39 | +7% |  |  | 2.4 |
| F106 | 19.09 | +69% | 5.3 | 13.0 | 5.3 |
| F129 | 19.09 | +122% | 6.5 | 13.7 | 6.6 |
| F146 | 19.09 | +141% | 7.2 | 15.6 | 7.9 |
| F158 | 19.04 | +214% | 7.7 | 13.7 | 6.4 |
| F184 | 19.19 | +259% | 8.2 | 13.7 | 8.9 |
| F213 | 19.37 | +297% | 8.7 | 14.1 | 9.7 |

SDSS J134604.41+494957.3 = WDJ134604.42+494957.29 = Gaia DR3 1558812857726951424, RA 206.518291, Dec +49.832595, G = 19.17, parallax 0.83 +/- 0.20 mas. Roman epoch 2026-11-08 and 09.

| filter | AB mag | excess over photosphere | A | B | locus z |
|---|---|---|---|---|---|
| F062 | 19.49 | -4% |  |  | -2.1 |
| F087 | 20.09 | +1% |  |  | -0.8 |
| F106 | 20.29 | +14% | 2.9 | 3.2 | 0.1 |
| F129 | 20.50 | +37% | 6.5 | 7.6 | 0.7 |
| F146 | 20.58 | +35% | 5.7 | 6.6 | 0.9 |
| F158 | 20.67 | +72% | 8.7 | 9.8 | 1.9 |
| F184 | 20.96 | +78% | 10.1 | 11.6 | 2.4 |
| F213 | 21.44 | +55% | 2.0 | 1.9 | 0.7 |

WDJ202016.44-295304.53 = Gaia DR3 6797484455494720000, RA 305.068498, Dec -29.884629, G = 20.30. VHS: J = 19.03 +/- 0.13 (Vega).

| filter | AB mag | excess over photosphere | A | B | locus z |
|---|---|---|---|---|---|
| F062 | 20.35 | +12% |  |  | 2.1 |
| F087 | 20.20 | +63% |  |  | 4.5 |
| F106 | 20.13 | +105% | 4.0 | 4.7 | 5.4 |
| F129 | 20.21 | +143% | 4.2 | 5.1 | 4.9 |
| F158 | 20.29 | +196% | 4.4 | 5.8 | 4.8 |
| F184 | 20.50 | +227% | 4.7 | 5.8 | 5.0 |
| F213 | 20.72 | +251% | 4.7 | 5.6 | 5.4 |

"A" is the excess divided by its total error, "B" the excess relative to the optical anchor, "locus z" the offset from the model-free colour locus. Excess is relative to the predicted photosphere after the ensemble calibration. Magnitudes are on the corrected Roman scale. All searched objects are in `objects_searched.csv` and `filter_measurements.csv`.

Other flagged objects (`followup.csv`, `candidates.csv`):
- WDJ175546.66+644505.68 (Gaia DR3 1440769937907573376, G = 19.16): +131% at F146 and +258% at F184 (A = 8.3, 10.6), tier 2 before vetoes, **vetoed** (V1 neighbour f184:1.35@0.36": a catalogue source 0.36 arcsec from the predicted position with 1.35 times the white dwarf's mean F184 flux). That source appears in one exposure of program 1096, whose catalogues are excluded from the photometry by amendment A9; it is the white dwarf itself with a displaced centroid. The veto is kept because the rule was written that way. The exposures used (16 per filter) show one point source, and a faint extended source 1.04 arcsec away.
- Single-band (one infrared filter, or no filter passing the red-filter test): WDJ043550.76-614918.80 (+253% at F146, its only filter), WDJ205531.49-192739.11 (+46% at F106, its only filter), WDJ214937.02-432320.29 (A = 3.6 to 4.4 in five filters against a 4249 K blackbody, reaching 4 only bluer than 1.5 micron; BP-RP = 1.44). All three have P_WD below 0.60.
- Resolved neighbours passing rule R1 with a chance probability below 0.01: the known pair above, and WDJ174057.69+734408.17 (G = 20.22) with a neighbour at 0.49 arcsec, position angle 59 deg, in 3 exposures (one each in F106, F129, F158; flagged extended in one of them), flux ratio 0.16, 0.40 and 0.40, chance probability 1.3e-03; common proper motion not tested, so: resolved neighbour, association untested.
- Deficit side: WDJ035423.05-490232.83 (Gaia DR3 4830012228424129792, parallax 8.77 mas) is 21%, 44% and 60% below the model at F129, F158, F184; WDJ162126.95+553036.63 (Gaia DR3 1429485340833664256, parallax 6.84 mas) is 31%, 37% and 24% below at F158, F184, F213.

Limits (`limits.csv`, `limits_summary.csv`). A companion of each type of the Pecaut and Mamajek mean dwarf sequence (Version 2022.04.16) is added at the white dwarf's distance and run through the same code. Of the 211 searched objects with a filter at 1.5 micron or redder: M6 is recovered in 89%, L0 in 81%, L5 in 65%, L8 in 41%, T0 in 30%, T5 in 3%; with an optical anchor as well (160 objects) M6 98%, L0 91%, L5 76%, T0 39%. A blackbody of 1000, 1500, 2000 K is recovered down to a median fractional luminosity of 0.079, 0.032, 0.025; 30% of the objects reach 0.01 at 1500 K. The 177 searched objects with only bluer filters cannot pass the rule at all.

## Inferred
- Both lead objects are spectroscopically known low-mass hydrogen-atmosphere white dwarfs (values as read from the VizieR tables, `LITERATURE.md`): WDJ170125.28+343530.59 has Teff = 17748 +/- 480 K, log g = 7.576 +/- 0.089, 0.412 +/- 0.035 solar masses in Brown et al. (2022), with no radial-velocity measurements listed (Nrv = 0), no orbital solution, and a spectroscopic distance of 0.494 +/- 0.076 kpc, shorter than the parallax distance; SDSS J134604.41+494957.3 has Teff = 32281 +/- 414 K, log g = 7.40 +/- 0.09, 0.40 +/- 0.03 solar masses in Bedard et al. (2020).
- With the white dwarf fixed at the published temperature and a second source added (made after unblinding; `twocomp.csv`): for WDJ170125.28+343530.59 the white dwarf alone gives chi-square 2418 for 10 degrees of freedom; adding a dwarf of the mean sequence gives 28 for 9, best type M5 (M4.5 to M5.5), at the flux such a dwarf has at 716 pc. The Gaia parallax puts the white dwarf between 664 and 838 pc (1 sigma). A blackbody instead of the dwarf needs 2800 K and a radius of 0.26 solar radii (chi-square 53): the size and temperature of a small star, not of dust.
- For SDSS J134604.41+494957.3: white dwarf alone 319 for 10; with a dwarf 4.3 for 9, types K7 to M6.5 allowed when the flux scale is free; with the distance fixed at the catalogue value the best type is M6V. Blackbody: 3000 K, 0.16 solar radii.
- Alternatives for both: (a) a cool star bound to the white dwarf (both white dwarfs have published masses near 0.4 solar masses, and the first is in the table of a survey of low-mass white dwarf binaries, Brown et al. 2022); (b) an unrelated red star on the line of sight, within about 10 mas for the first object and about 69 mas for the second; (c) for the second object, an error of the photospheric model or of the Roman calibration at the blue end of the sample, which the failed locus test does not exclude. Dust alone does not fit the first object.

## Confidence
- That WDJ170125.28+343530.59 has excess flux from 1.06 to 2.13 micron: high. Eight filters, 96 exposures, three visits, A above 5 in six filters, confirmed by the model-free locus, point-like; CatWISE2020 and AllWISE list a source at the position. That the source of the excess is physically bound: not shown; the centroid limit and the matching distance make a chance alignment improbable but no orbit or common motion is measured.
- SDSS J134604.41+494957.3: moderate. The excess is large against the model but the registered model-free test is not passed, and the F213 point alone is at A = 2.0.
- WDJ202016.44-295304.53: low; see the single-photosphere fit above.
- The limits are computed, from injections through the same code; they assume mean-sequence colours and the catalogue distance.
- False-excess rate: the mirror gives 2 tier-1 objects, both astrophysical deficits, and they account for every infrared measurement at A <= -4 among the searched objects (4 measurements; 24 at A >= +4, all from the objects named in this entry and listed in `candidates.csv`). Between 3 and 4 sigma there are 24 measurements on the excess side and 5 on the deficit side (`controls.json`).

## Left out
- Program 1087 ('CAR-916.4: Kepler mega tile', 2386 white dwarfs, F146 only): excluded as a whole, amendment A8; 2222 of its 4009 planned catalogues were downloaded before that. Program 1006 (LMC) was never downloaded.
- Program 1028 has its F146 exposures on the LMC; 84% of its 131 sample objects are crowded.
- Crowded fields: in the LMC programs 1008, 1018, 1029, 1032, 1041 and 1047 between 98.6% and 100% of the sample objects fail the crowding rule (193 of 193 in program 1008; half of the offset positions or more have a field source above the veto threshold within 1 arcsec), as do all 53 objects of the bulge program 1054 and all objects of the Galactic-plane programs 1019, 1053 and 1059: these fields are not usable for this search with catalogue photometry. 16 objects of crowded programs pass the crowding rule but have no star-based zero point and were not searched.
- 2456 measurements were dropped for a catalogue zero point more than 0.15 mag off (most of them program 1087) and 4627 for the stellar aperture ratio (overlapping sets); 52 white dwarfs of uncrowded programs lost all photometry this way.
- Seven of the 23 neighbour vetoes rest only on catalogues that the photometry cuts exclude (found after unblinding; the rule was not changed). One of them is WDJ175546.66+644505.68.
- The first version of the match step picked sources without a PSF position in some catalogues; this was found and fixed before unblinding (amendment A9).
- The two cool white dwarfs with infrared deficits are outside the purpose of this search and are listed only.

## Open questions
- A spectrum redder than 0.7 micron, or radial velocities, of WDJ170125.28+343530.59 would show whether an M dwarf is there and bound. Brown et al. (2022) list no velocity data for it.
- UKIDSS, UHS or other ground-based JHK photometry of both lead objects was not reachable from here and would test the Roman fluxes independently.
- Is the excess of SDSS J134604.41+494957.3 real? A second, independent infrared measurement decides it.
- The Roman zero points differ between visits by up to 0.5 mag in some programs and the PSF photometry fails in smeared exposures; both were handled per catalogue with field stars, but the pipeline's own calibration will change.
- The white dwarf ensemble sits 2 to 6% below the field-star scale in the six infrared filters after the 2MASS tie (ensemble offset minus field-star zero point); the cause (model, colour term or count-rate non-linearity) was not separated. It is absorbed by the ensemble calibration.

## Reproduce
`sh findings/code/roman-white-dwarf-infrared-excess-search/run_all.sh` from a directory holding the scripts under `code/wd/`, with outputs under `work/wd/`. The scripts download about 4 GB of L4 catalogues. The rules are in `PREREG_2026-12-11.txt`, the result tables are listed above, and `summary.json` holds the counts quoted here. Python 3.12 with numpy, pandas, pyarrow, scipy, astropy, asdf, requests, matplotlib, extinction, Pillow.

## Corrections
None yet.
