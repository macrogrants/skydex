---
id: gaia-dr4-astrometric-eclipses
name: TYC 8843-1069-1
batch_count: 31
short_description: '31 uncatalogued eclipsing binaries, found where Gaia DR4 orbits said eclipses should be'
subtitle: Gaia DR4 astrometric orbits · P = 5.2–344 d · 371 TESS eclipses at the predicted conjunctions · 18 with both eclipses at Gaia's predicted spacing · 0.0012 chance matches expected
claim: '31 stars with Gaia DR4 astrometric binary orbits (P = 5.2–344 d, G = 8.6–13.3) are eclipsing binaries. Their TESS light curves
  show 371 eclipses in total, 0.5–36% deep, at the conjunction times the Gaia orbits predict. For 30 the eclipses repeat with a TESS period that matches
  Gaia''s, and for 18 both eclipses are seen with the phase spacing that Gaia''s eccentricity and periastron angle require. An eclipse signal unrelated to the
  orbit would pass these tests with probability at most 4e-04 per star (0.0012 expected in the sample). None of the 31 is listed as variable
  in VSX, GCVS, ASAS-SN, ZTF, ATLAS, WISE, Gaia DR3/DR4, the TESS eclipsing-binary and variability catalogues or the Zenodo data records checked, nor as a TESS object of interest.'
claim_type: new discovery
status: candidate
kind: eclipsing-binary
moving: false
discoverer: minimumnz (@minimumnz)
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutout_label: Live public cutout centred on the lead star TYC 8843-1069-1 (TIC 425906447, G = 10.65)
  fov_arcsec: 60
  survey: auto
  blink_surveys:
  - dss2
  - legacy
  - unwise
  scale_label: null
  figure: findings/assets/gaia-dr4-astrometric-eclipses/eclipses.webp
  figure_caption: 'The 30 new systems with the smallest chance probability: every TESS eclipse of the deeper conjunction, plotted against time from the Gaia DR4 predicted conjunction (days). Shaded: Gaia ±1σ prediction (Monte Carlo over the Gaia orbit errors).'
coords:
  ra_deg: 2.297024
  dec_deg: -64.271267
  epoch_mjd: 57388.0
identifiers:
- HD 131935
- TIC 203291303
- Gaia DR4 6326030499618733952
- TYC 1421-156-1
- TIC 335789471
- Gaia DR4 3886002988271816320
- TYC 9180-102-1
- TIC 300969635
- Gaia DR4 5270681477928794752
- AG+30 204
- TIC 283989706
- Gaia DR4 301070992633379968
- TYC 5587-564-1
- TIC 203290507
- Gaia DR4 6313189642619333120
- TIC 126446741
- Gaia DR4 5601641865244333824
- UCAC4 695-053469
- TIC 332277853
- Gaia DR4 1552518256736891008
- TYC 1043-1378-1
- TIC 98799629
- Gaia DR4 4311271374154685952
- TIC 73887228
- Gaia DR4 4321947455922807424
- BD+66 1046
- TIC 233206302
- Gaia DR4 1633506668333639808
- TYC 8843-1069-1
- TIC 425906447
- Gaia DR4 4901088512630285952
- TYC 8665-150-1
- TIC 329197166
- Gaia DR4 5896792739381331200
- HD 18947
- TIC 209429773
- Gaia DR4 5058968452417501696
- UCAC4 752-082363
- TIC 272225712
- Gaia DR4 2011791612348611456
- UCAC2 3405541
- TIC 467963921
- Gaia DR4 6438459789808462592
- UCAC4 199-004662
- TIC 259514589
- Gaia DR4 4784798390441381888
- UCAC4 109-003131
- TIC 32071990
- Gaia DR4 4667581581811017600
- TYC 9378-1379-1
- TIC 141479140
- Gaia DR4 4647964924278939008
- HD 105002
- TIC 398268018
- Gaia DR4 3493660130964683776
- TYC 8764-1253-1
- TIC 230967251
- Gaia DR4 6643256711086732928
- TIC 33101141
- Gaia DR4 2914446613864062592
- Gaia DR3 2209289670501342720
- TIC 271243558
- Gaia DR4 2209289670501342720
- TIC 152964861
- Gaia DR4 4750605021926003712
- TIC 345204300
- Gaia DR4 6418423973531600896
- TYC 8693-209-1
- TIC 35548009
- Gaia DR4 5879474263015283712
- UCAC4 098-024857
- TIC 372162276
- Gaia DR4 5242450550515102976
- UCAC2 856434
- TIC 180791959
- Gaia DR4 4685645320913952512
- UCAC4 793-008227
- TIC 417484318
- Gaia DR4 520802619011373952
- UCAC2 4944213
- TIC 345055780
- Gaia DR4 6631482285880657024
- TYC 3138-743-1
- TIC 137340550
- Gaia DR4 2101539184547131264
- TYC 7661-3711-1
- TIC 184546793
- Gaia DR4 5529643400008271232
summary_rows:
- label: sample
  value: 31 new eclipsing binaries
  dim: Gaia DR4 astrometric orbits (19 AstroSpectroSB1, 7 OrbitalAlternative, 5 Orbital); G 8.63–13.29; P 5.20–344.3 d (median 59.6); e 0.02–0.83
- label: lead star
  value: TYC 8843-1069-1 · P = 29.56607 d · e = 0.617
  dim: '6 + 5 eclipses (26.8% and 17.2%) in 9 TESS sectors; TESS P = 29.56553 d vs Gaia 29.56607 ± 0.0015 d; spacing 0.186 vs 0.149 ± 0.013'
- label: eclipses
  value: 371 at predicted conjunctions
  dim: deepest eclipse per star 0.5–36% (median 10.5%); 30 stars with repeating eclipses, 18 with both eclipses
- label: false positives
  value: 0.0012 expected by chance
  dim: per star p_chance ≤ 4e-04 (median 1e-05) from phase, period and spacing tests; 328 stars analysed
- label: Gaia timing
  value: median |O−C| = 0.08σ
  dim: '371 eclipses used in the tests; 87% within 1σ of the Gaia-predicted time (68% expected), so Gaia DR4''s orbit errors are conservative for predicting eclipses'
- label: known check
  value: 0 of 31 previously reported
  dim: '131 further systems passing the same tests were already reported (TOI/CTOI, Gaia DR4 ECL class, published EB and variable-star lists, Zenodo records) and are excluded; 2026-12-13'
viewer_data:
  plot:
    mode: scatter
    title: Phase spacing of the two eclipses, TESS vs Gaia DR4 prediction
    x_label: Gaia DR4 predicted spacing (fraction of orbit, from e and ω)
    y_label: TESS measured spacing (fraction of orbit)
    x_min: 0
    x_max: 1
    y_min: 0
    y_max: 1
    series:
    - label: 18 new systems with both eclipses
      color: '#1d4ed8'
      style: points
      points:
      - - 0.4302
        - 0.5016
        - 0.0784
      - - 0.3619
        - 0.5409
        - 0.1161
      - - 0.4924
        - 0.4909
        - 0.0477
      - - 0.4657
        - 0.5315
        - 0.0583
      - - 0.89
        - 0.005
        - 0.0834
      - - 0.5202
        - 0.5779
        - 0.036
      - - 0.4526
        - 0.6708
        - 0.1027
      - - 0.4945
        - 0.5519
        - 0.025
      - - 0.1491
        - 0.1864
        - 0.0131
      - - 0.8167
        - 0.8055
        - 0.0065
      - - 0.4594
        - 0.4845
        - 0.0092
      - - 0.5546
        - 0.5307
        - 0.0166
      - - 0.6358
        - 0.6222
        - 0.0067
      - - 0.0905
        - 0.0946
        - 0.0048
      - - 0.2483
        - 0.1957
        - 0.0342
      - - 0.1043
        - 0.0459
        - 0.0246
      - - 0.9024
        - 0.8813
        - 0.0134
      - - 0.9117
        - 0.9007
        - 0.0082
    - label: lead star TYC 8843-1069-1
      color: '#dc2626'
      style: points
      points:
      - - 0.1491
        - 0.1864
        - 0.0131
    - label: '1:1'
      color: '#94a3b8'
      style: line
      points:
      - - 0
        - 0
      - - 1
        - 1
reproduce:
  command: python3 findings/code/gaia-dr4-astrometric-eclipses/analyze.py
  files:
  - path: findings/code/gaia-dr4-astrometric-eclipses/analyze.py
    label: Gaia DR4 orbits, TESS light curves, blind eclipse search, tests against the Gaia orbits, chance probabilities, prior-report checks, neighbours, catalogue, figure
  - path: findings/code/gaia-dr4-astrometric-eclipses/candidates.csv
    label: The 328 input stars (Gaia DR4 source_id, solution type, TIC) from the search stage
  - path: findings/code/gaia-dr4-astrometric-eclipses/catalog.csv
    label: 'Catalogue: 31 new, 67 candidates and 184 previously reported systems, with Gaia and TESS parameters'
  - path: findings/code/gaia-dr4-astrometric-eclipses/results.json
    label: Every number quoted on this page (per-star tests, Gaia orbits, prior-report checks)
  - path: findings/code/gaia-dr4-astrometric-eclipses/eclipses.csv
    label: 'Every timed eclipse: mid-time, depth, duration, conjunction, cycle, O−C against Gaia'
  - path: findings/code/gaia-dr4-astrometric-eclipses/plot_points.json
    label: Scatter-plot points and the figure's eclipse data
  - path: findings/code/gaia-dr4-astrometric-eclipses/search_stage/README.md
    label: 'Search stage: how the 328 inputs were chosen from 21,590 Gaia DR4 orbits (scripts and tables included; not re-run by analyze.py)'
  repo: null
  data_inputs: MAST HLSP (TESS-SPOC and QLP light curves), MAST TESSCut sector service, Gaia DR4 via ESA TAP, VizieR (CfA mirror), SIMBAD TAP, ExoFOP-TESS
credit:
  observed_by: NASA TESS (FFI; TESS-SPOC and QLP pipelines); ESA Gaia
  measured_by: minimumnz with Claude (AI-assisted analysis)
  found_by: minimumnz with Claude (AI-assisted analysis)
data:
  survey: TESS FFI; Gaia DR4
  release: TESS-SPOC and QLP; Gaia DR4 nss_two_body_orbit (AstroSpectroSB1, Orbital, OrbitalAlternative)
  usage_rules: Public archives
known_check:
  date: '2026-12-13'
  sources:
  - 'VizieR (CfA mirror), any row within 10″, each catalogue sanity-checked by recovering one of its own rows: VSX, GCVS, ASAS-SN variables (II/366) and EBs (Rowan+2022), ZTF periodic variables (Chen+2020), ATLAS variables (class ''dubious'' ignored), WISE variables, Gaia DR3 EBs and classifier, TESS EB catalogues (Prša+2022, Kostov+2022, J/ApJ/912/123, J/ApJS/279/50 result tables, J/AJ/167/192, J/ApJS/276/17), IJspeert+2024 TESS OBAF EBs (J/A+A/691/A242, added 2026-12-13), Fetherolf+2023 TESS variables (J/ApJS/268/4, added 2026-12-13), IJspeert+2021 OBA EBs: none of the 31'
  - 'Gaia DR4 vari_eclipsing_binary and NSS eclipsing solutions: none (excluded at selection). Gaia DR4 vari_classifier_result: 13 input stars classed ECL are excluded; none of the 31 has an ECL/ELL class'
  - 'ExoFOP-TESS TOI and CTOI lists (sanity: TOI-700): none of the 31; 20 input stars that are TOIs/CTOIs are excluded'
  - 'SIMBAD (CfA TAP): all object types (none EB*/V*-type) and every reference title (none about eclipses, transits or TOIs; mission-name and target-list titles excluded). Stars with such a title are excluded'
  - 'arXiv LaTeX sources and ancillary tables of the most recent papers for ''eclipsing AND TESS'' (79 of 80 read), ''Gaia AND eclipsing AND binar'' (15), ''Gaia AND DR4 AND binar'' (8) and ''long-period AND eclipsing'' (80), searched for every TIC and Gaia ID: no match (TIC 4600 matches only as a bare number)'
  - 'Zenodo (added 2026-12-12, redone 2026-12-13): API sweep of records published since 2025-06 for Gaia/TESS binary, eclipsing-binary and variable-star catalogues (8 AND-queries, all versions, 2617 records); every CSV/TXT/JSON/TeX table and zip member was searched for all TIC and Gaia IDs (sanity: the two records first found by hand come back). The result tables of 17 records list input stars and are read by analyze.py (`ZENODO_PRIOR`, each with its expected row count): Zhou, doi:10.5281/zenodo.19057921 (2026-03-16): 3; Rahul Awasthi, doi:10.5281/zenodo.20481440 (2026-05-31): 12; Morawski, doi:10.5281/zenodo.23351697 (2026-10-14): 6; Zhou, doi:10.5281/zenodo.23609657 (2026-10-26): 8; Chopard-Vilhem, doi:10.5281/zenodo.23986126 (2026-11-08): 15; Chopard-Vilhem, doi:10.5281/zenodo.24025988 (2026-11-08): 4; Prizmic, doi:10.5281/zenodo.24094643 (2026-11-09): 1; Godala, doi:10.5281/zenodo.24445815 (2026-11-22): 3; Aggarwal, doi:10.5281/zenodo.24440416 (2026-11-22): 1; Banyal, doi:10.5281/zenodo.24547891 (2026-11-26): 18; Wallner, doi:10.5281/zenodo.24677051 (2026-11-30): 22; Coolican, doi:10.5281/zenodo.24842129 (2026-12-04): 1; Mukhanov, doi:10.5281/zenodo.24876885 (2026-12-05): 47; Mukhanov, doi:10.5281/zenodo.24874720 (2026-12-05): 19; Kadlec, doi:10.5281/zenodo.24881307 (2026-12-06): 13; Mukhanov, doi:10.5281/zenodo.24890386 (2026-12-06): 9; Mukhanov, doi:10.5281/zenodo.24923266 (2026-12-07): 27 input stars. Input target lists, prediction lists and rejected rows are not counted'
  - 'Skydex (re-checked 2026-12-13, main and open PRs): no finding mentions any of the 31 (TIC or Gaia ID); PR #73 (Gaia DR3 SBs with TESS eclipses) and the single-star Gaia DR4 EB pages do not include them'
  - 'Not available: an all-catalogue VizieR cone search (every mirror timed out or failed on 2026-12-13), so catalogues not listed above were not searched'
  - 'Previously reported and excluded (pass the same tests): TIC 31174359 (VizieR: TESS OBAF EBs); TIC 140980133 (Zenodo: Zhou, doi:10.5281/zenodo.19057921); TIC 408342294 (VizieR: TESS OBAF EBs); TIC 32498861 (ExoFOP: CTOI); TIC 13340785 (Gaia DR4: classifier ECL); TIC 76680431 (VizieR: TESS OBAF EBs, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 4600 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 393125801 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 233509785 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 326247759 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 95247597 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Godala, doi:10.5281/zenodo.24445815); TIC 461488837 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 343246669 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 257167339 (VizieR: TESS OBAF EBs); TIC 206621612 (Zenodo: Banyal, doi:10.5281/zenodo.24547891); TIC 166178400 (ExoFOP: TOI); TIC 114300563 (Zenodo: Godala, doi:10.5281/zenodo.24445815, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 341731287 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307); TIC 370134617 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 736771 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 295174363 (Gaia DR4: classifier ECL, Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 92234103 (Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 277763142 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 86903173 (Zenodo: Mukhanov, doi:10.5281/zenodo.24890386); TIC 170692379 (ExoFOP: CTOI, Zenodo: Zhou, doi:10.5281/zenodo.23609657); TIC 43485172 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 396859601 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 51099561 (ExoFOP: CTOI); TIC 263842517 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 127495746 (ExoFOP: CTOI, VizieR: TESS OBAF EBs, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 290294392 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 301063568 (SIMBAD ref: 2021A&A...652A.120I, VizieR: OBA EBs, VizieR: TESS OBAF EBs); TIC 220425369 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 451669009 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 230814141 (Gaia DR4: classifier ECL, VizieR: ATLAS variables); TIC 340141530 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 76136920 (Zenodo: Mukhanov, doi:10.5281/zenodo.24890386); TIC 111230893 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 17453591 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.24025988, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 66156694 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 390349461 (VizieR: TESS OBAF EBs); TIC 139285862 (Zenodo: Morawski, doi:10.5281/zenodo.23351697); TIC 324515186 (Zenodo: Morawski, doi:10.5281/zenodo.23351697, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 267694283 (ExoFOP: TOI, Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.24025988); TIC 356346086 (Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.24025988, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 393387739 (VizieR: TESS periodic variables, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Zhou, doi:10.5281/zenodo.23609657); TIC 4711250 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 130419584 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 306946204 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 31780848 (VizieR: TESS periodic variables, Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Coolican, doi:10.5281/zenodo.24842129); TIC 307361219 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Godala, doi:10.5281/zenodo.24445815, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 72422763 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 444186133 (VizieR: TESS OBAF EBs); TIC 341044871 (Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 320609712 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 39297342 (Gaia DR4: classifier ECL); TIC 343177892 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 451599528 (ExoFOP: TOI, SIMBAD ref: 2022MNRAS.512L..60H, SIMBAD ref: 2024AJ....167...89Z, VizieR: TESS periodic variables); TIC 33056176 (VizieR: TESS OBAF EBs); TIC 418644719 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 404715740 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 254289060 (Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 468401685 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 202154941 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 353169052 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Zhou, doi:10.5281/zenodo.19057921); TIC 449803725 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 92458804 (VizieR: TESS OBAF EBs); TIC 57611312 (Zenodo: Mukhanov, doi:10.5281/zenodo.24890386); TIC 380639192 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 114827043 (VizieR: TESS OBAF EBs); TIC 357128110 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 458419988 (ExoFOP: CTOI, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 465057234 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 342143688 (VizieR: TESS OBAF EBs, Zenodo: Zhou, doi:10.5281/zenodo.23609657); TIC 79566121 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 82620363 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 299271875 (VizieR: TESS OBAF EBs, Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.24025988); TIC 423070349 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 390045892 (ExoFOP: CTOI); TIC 41840228 (ExoFOP: CTOI, VizieR: TESS OBAF EBs); TIC 241503768 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 398402989 (Zenodo: Banyal, doi:10.5281/zenodo.24547891, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 463113182 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 364301959 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 362215415 (Zenodo: Mukhanov, doi:10.5281/zenodo.24890386); TIC 30836645 (ExoFOP: CTOI, SIMBAD ref: 2020MNRAS.498.1726M, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 147993277 (VizieR: TESS OBAF EBs, VizieR: TESS periodic variables); TIC 83786552 (VizieR: TESS OBAF EBs, Zenodo: Zhou, doi:10.5281/zenodo.23609657); TIC 427604606 (VizieR: TESS OBAF EBs, Zenodo: Kadlec, doi:10.5281/zenodo.24881307); TIC 192845785 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 444981336 (VizieR: TESS OBAF EBs, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 437791871 (Gaia DR4: classifier ECL, Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 424572719 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 331507968 (Zenodo: Morawski, doi:10.5281/zenodo.23351697, Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 325524439 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 367212363 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 97487520 (Zenodo: Prizmic, doi:10.5281/zenodo.24094643); TIC 150395683 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 404527630 (VizieR: TESS OBAF EBs); TIC 161290407 (Gaia DR4: classifier ECL); TIC 192973862 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 170312515 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 51863829 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 236284789 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885, Zenodo: Zhou, doi:10.5281/zenodo.19057921); TIC 265280531 (VizieR: TESS periodic variables); TIC 286129396 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 188579557 (VizieR: TESS periodic variables, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 260606926 (Gaia DR4: classifier ECL); TIC 144519028 (Zenodo: Kadlec, doi:10.5281/zenodo.24881307); TIC 200230834 (VizieR: TESS OBAF EBs); TIC 20227700 (VizieR: TESS OBAF EBs); TIC 142932503 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 106263869 (Gaia DR4: classifier ECL, VizieR: TESS OBAF EBs, Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 375496897 (Gaia DR4: classifier ECL); TIC 183258587 (VizieR: TESS OBAF EBs, Zenodo: Banyal, doi:10.5281/zenodo.24547891); TIC 415708801 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266, Zenodo: Rahul Awasthi, doi:10.5281/zenodo.20481440); TIC 382423586 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126, Zenodo: Kadlec, doi:10.5281/zenodo.24881307, Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 313891529 (ExoFOP: TOI, SIMBAD ref: 2022MNRAS.512L..60H); TIC 423315374 (Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 38571908 (Zenodo: Wallner, doi:10.5281/zenodo.24677051); TIC 147201651 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 370251176 (Zenodo: Chopard-Vilhem, doi:10.5281/zenodo.23986126); TIC 142935468 (Zenodo: Morawski, doi:10.5281/zenodo.23351697); TIC 146612375 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 280692653 (ExoFOP: CTOI); TIC 138473431 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 340422326 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 128003752 (Zenodo: Mukhanov, doi:10.5281/zenodo.24923266); TIC 158846592 (Zenodo: Mukhanov, doi:10.5281/zenodo.24874720, Zenodo: Mukhanov, doi:10.5281/zenodo.24876885); TIC 81150287 (VizieR: TESS OBAF EBs); TIC 422779278 (VizieR: TESS OBAF EBs)'
  result: The Gaia DR4 orbits are published; that these 31 stars eclipse, and the TESS eclipse ephemerides, are new.
reported_to: not yet
---

## Evidence
- **Predicted, then found.** Gaia DR4 gives each star an astrometric orbit (period, eccentricity e, periastron angle ω and time, inclination). For an edge-on orbit that fixes when the two stars line up: true anomaly 90° − ω and 270° − ω. The TESS light curves of 328 such stars were searched for eclipses blindly (everywhere, not only near the predictions); each eclipse was timed with a trapezoid fit and compared with the Gaia prediction, whose error comes from 400 Monte-Carlo draws of the Gaia orbit.
- **Three tests, each with a chance probability.** (1) *Phase*: the first eclipse lies within 3σ of the predicted time (chance 6σ/P). (2) *Period*: the eclipses repeat with a TESS period within 3σ of Gaia's (chance for an unrelated eclipsing binary, log-uniform periods 0.3–1000 d). (3) *Spacing*: with both eclipses seen, their phase separation matches what e and ω predict (chance 6σ). The product is p_chance. A system is accepted if p_chance < 10⁻³, no comparable dip appears away from the predicted conjunctions, the TESS period and spacing agree with Gaia within 3σ, and its deepest eclipse is ≥ 0.5% with consistent depths.
- **31 new systems pass**, with 371 eclipses between them (median 4 per star). The largest p_chance is 4e-04 and the sum is 0.0012, so the sample should contain no chance match. 30 have repeating eclipses (TESS period within 2.8σ of Gaia's, median 0.53σ); 18 show both eclipses, spaced as predicted (median 1.56σ).
- **Lead star: TYC 8843-1069-1 (TIC 425906447).** Observed in 9 TESS sectors. 6 eclipses 26.8% deep and 5 eclipses 17.2% deep. TESS period 29.565534 ± 0.000009 d against Gaia's 29.56607 ± 0.0015 d (0.36σ); the eclipses are 0.186 of an orbit apart, Gaia predicts 0.149 ± 0.013 (e = 0.617 ± 0.025).
- **On the target, mostly provably.** For 22 of the 31, the deepest eclipse is deeper than the summed light of every Gaia source within 42″ (2 TESS pixels) could produce, so it must be on the target. For the rest the eclipses still keep time with the target's own astrometric orbit, which a neighbour could not do.
- **Shape and artefact control.** Dips must have data on both sides with matching flux levels (rejects ramps, steps and partial events at gaps), and the same search on the inverted light curve counts spurious bumps. Every accepted system was inspected eclipse by eclipse; six weak conjunctions were set aside by eye and do not count in any test (listed in `EYEBALL_UNUSED` in analyze.py).

## Measured
All 31 new systems, by Gaia period. Depth × n is the median depth and number of eclipses at each conjunction (A at ν = 90° − ω, B at 270° − ω; for astrometric orbits ω is ambiguous by 180°, so A is not necessarily the primary eclipse). Spacing is the B − A phase separation, TESS / Gaia ± 1σ. "Not used" marks conjunctions that are too shallow (< 0.5%), inconsistent or eyeball-vetoed: they are listed but take no part in the tests.

| name (SIMBAD) | TIC | G | P Gaia (d) | P TESS (d) | e | A: depth × n | B: depth × n | spacing TESS / Gaia | p_chance |
|---|---|---|---|---|---|---|---|---|---|
| HD 131935 | 203291303 | 8.89 | 5.2004 | 5.2003 | 0.12 | 4.0% × 2 | 27.4% × 5 | 0.502 / 0.430 ± 0.078 | 6e-05 |
| TYC 1421-156-1 | 335789471 | 10.74 | 6.3337 | 6.3318 | 0.46 | 1.5% × 4 | 14.6% × 8 | 0.541 / 0.362 ± 0.116 | 6e-05 |
| TYC 9180-102-1 | 300969635 | 11.66 | 7.4201 | 7.4207 | 0.05 | 23.9% × 110 | 3.9% × 87 | 0.491 / 0.492 ± 0.048 | 2e-05 |
| AG+30 204 | 283989706 | 10.30 | 7.6917 | 7.6925 | 0.10 | 0.9% × 2 | 8.8% × 8 | 0.531 / 0.466 ± 0.058 | 4e-05 |
| TYC 5587-564-1 | 203290507 | 11.08 | 8.6524 | 8.6522 | 0.02 | – | 1.6% × 2 | – | 1e-04 |
|  | 126446741 | 13.29 | 20.3618 | 20.3646 | 0.78 | 3.6% × 1 | 4.4% × 3 | 0.005 / 0.890 ± 0.083 | 4e-05 |
| UCAC4 695-053469 | 332277853 | 12.36 | 24.8757 | 24.8757 | 0.19 | 9.1% × 3 | 2.0% × 2 | 0.578 / 0.520 ± 0.036 | 2e-05 |
| TYC 1043-1378-1 | 98799629 | 11.95 | 26.0539 | 26.0602 | 0.41 | 11.2% × 2 | 1.2% × 2 | 0.671 / 0.453 ± 0.103 | 2e-04 |
|  | 73887228 | 12.36 | 26.3505 | 26.3480 | 0.32 | 3.4% × 1 | 8.1% × 3 | 0.552 / 0.494 ± 0.025 | 6e-06 |
| BD+66 1046 | 233206302 | 9.41 | 28.2978 | 28.2970 | 0.03 | 0.8% × 19 | 0.1% × 5 (not used) | – | 2e-06 |
| TYC 8843-1069-1 | 425906447 | 10.65 | 29.5661 | 29.5655 | 0.62 | 26.8% × 6 | 17.2% × 5 | 0.186 / 0.149 ± 0.013 | 9e-08 |
| TYC 8665-150-1 | 329197166 | 10.59 | 30.1056 | 30.1085 | 0.62 | 19.3% × 4 | 2.4% × 3 | 0.805 / 0.817 ± 0.006 | 1e-07 |
| HD 18947 | 209429773 | 8.63 | 42.5378 | 42.5382 | 0.11 | 0.5% × 2 | 0.3% × 1 (not used) | – | 6e-07 |
| UCAC4 752-082363 | 272225712 | 12.23 | 49.0249 | 49.0307 | 0.47 | 35.6% × 3 | 14.8% × 4 | 0.484 / 0.459 ± 0.009 | 1e-07 |
| UCAC2 3405541 | 467963921 | 11.35 | 49.7178 | 49.7160 | 0.49 | 1.2% × 3 | – | – | 1e-06 |
| UCAC4 199-004662 | 259514589 | 12.21 | 59.6467 | 59.6913 | 0.35 | 24.4% × 1 | 23.1% × 2 | 0.531 / 0.555 ± 0.017 | 1e-06 |
| UCAC4 109-003131 | 32071990 | 12.42 | 60.1409 | 60.1131 | 0.59 | – | 10.5% × 14 | – | 1e-05 |
| TYC 9378-1379-1 | 141479140 | 11.20 | 61.0929 | 61.0938 | 0.46 | 4.0% × 14 | 2.2% × 12 | 0.622 / 0.636 ± 0.007 | 1e-07 |
| HD 105002 | 398268018 | 9.77 | 67.9046 |  | 0.79 | 23.2% × 1 | 2.7% × 1 | 0.095 / 0.090 ± 0.005 | 4e-04 |
| TYC 8764-1253-1 | 230967251 | 11.70 | 69.3296 | 69.2754 | 0.52 | 16.3% × 1 | 34.5% × 2 | 0.196 / 0.248 ± 0.034 | 1e-05 |
|  | 33101141 | 12.52 | 73.3054 | 73.3405 | 0.38 | 4.4% × 2 | – | – | 5e-05 |
| Gaia DR3 2209289670501342720 | 271243558 | 12.47 | 83.0466 | 83.0854 | 0.68 | 2.2% × 2 | 19.5% × 3 | 0.046 / 0.104 ± 0.025 | 6e-06 |
|  | 152964861 | 11.48 | 87.7789 | 87.7830 | 0.73 | – | 10.0% × 2 | – | 4e-06 |
|  | 345204300 | 12.70 | 117.2546 | 117.2802 | 0.72 | – | 8.7% × 2 | – | 7e-06 |
| TYC 8693-209-1 | 35548009 | 10.52 | 152.0895 | 152.2206 | 0.83 | 29.4% × 2 | 3.7% × 1 | 0.881 / 0.902 ± 0.013 | 2e-06 |
| UCAC4 098-024857 | 372162276 | 12.71 | 180.2546 | 180.2434 | 0.62 | 2.0% × 2 | – | – | 4e-05 |
| UCAC2 856434 | 180791959 | 12.00 | 186.1632 | 186.0425 | 0.72 | 11.8% × 3 | 0.8% × 1 | 0.901 / 0.912 ± 0.008 | 5e-07 |
| UCAC4 793-008227 | 417484318 | 11.92 | 189.5887 | 189.6408 | 0.52 | – | 3.1% × 2 | – | 2e-05 |
| UCAC2 4944213 | 345055780 | 12.21 | 271.1720 | 271.4623 | 0.80 | 12.7% × 3 | – | – | 1e-04 |
| TYC 3138-743-1 | 137340550 | 10.89 | 277.4769 | 277.4120 | 0.51 | – | 1.9% × 2 | – | 1e-05 |
| TYC 7661-3711-1 | 184546793 | 10.31 | 344.2821 | 344.4219 | 0.57 | 23.8% × 2 | – | – | 8e-06 |

## Inferred
- **These are eclipsing binaries with known orbits.** Each now has both an astrometric orbit and an eclipse ephemeris; radial velocities of both stars would give their masses and radii. 5 are not in SIMBAD under their Gaia DR3 identifier.
- **Long periods.** The median period is 60 d and 8 exceed 100 d. At such periods a 27-day TESS sector holds at most one or two eclipses, which makes them easy to miss in sector-by-sector periodic searches.
- **Gaia DR4 orbits predict eclipses well.** The median offset of an eclipse from its Gaia-predicted time is 0.08σ (a Gaussian would give 0.67σ), so the quoted orbit errors are conservative for this purpose. The two-eclipse spacing agrees within 1σ for 17% of systems (68% expected), so the errors on e and ω are, if anything, slightly underestimated.

## Confidence
- **High (computed):** the eclipses are tied to the Gaia orbits (sum of p_chance 0.0012).
- **Judgment calls:** the 0.3–1000 d log-uniform period prior in the period test; the 0.5% depth floor; six eyeball vetoes of weak conjunctions (none removes a star from the sample, but they reduce some p_chance).
- **Selection, not evidence:** the edge-on geometry (Gaia inclinations within 6° of 90°) was a search criterion, so it is not offered as an independent test.
- **"New" rests on the catalogues, lists and papers in the known check.** Coverage of ground-based surveys is uneven for long-period, shallow eclipses; a star could be in a survey not checked.

## Left out
- **67 candidates** have eclipses near the predicted conjunctions but fail at least one acceptance rule (p_chance ≥ 10⁻³, a comparable dip away from the conjunctions, period or spacing off by > 3σ, or depth < 0.5%). They are in `catalog.csv` as `candidate`, not counted.
- **184 previously reported systems** pass or nearly pass but already appear as TOIs/CTOIs, in the Gaia DR4 classifier (ECL), in a published EB list or in a Zenodo catalogue. 131 of them pass all tests and are listed in the known check; none is counted.
- **46 stars** show no accepted eclipse at the predicted times that passes the shape and significance checks of this analysis.
- **Not modelled:** radii, masses and inclinations from the eclipses; eclipse-timing variations; apsidal motion.

## Open questions
- **The rest of the list.** Only the 1,500 most eclipse-probable of 21,590 selected Gaia DR4 astrometric orbits were scanned in TESS; the rest should yield more.
- **Spectroscopy.** Radial velocities would turn many of these into double-lined eclipsing binaries with masses and radii, several at periods of months.
- **Next eclipses.** The TESS ephemerides in `results.json` predict future eclipses for ground-based follow-up.

## Reproduce
`python3 findings/code/gaia-dr4-astrometric-eclipses/analyze.py` (numpy, scipy, astropy, astroquery, requests, pandas, matplotlib). It downloads everything from MAST, the ESA Gaia TAP, VizieR, SIMBAD and ExoFOP (about 1.3 GB of light curves; set `ECL_CACHE` to keep them) and writes `results.json`, `eclipses.csv`, `catalog.csv`, `plot_points.json` and `eclipses.png` (the figure above is that PNG as WebP). The search stage that chose the 328 inputs is documented in `search_stage/README.md`.

## Corrections
- 2026-12-13: After first posting, @4Jackle4 pointed out (follow-up `earlier-listing-long-period-search`) that 16 stars of this sample, 11 of them counted as new including the lead star TYC 8516-623-1, are in their Zenodo catalogue doi:10.5281/zenodo.24677051 (posted 2026-11-30, now on Skydex as `gaia-dr3-long-period-orbit-eclipses`). Our checks had covered VizieR, SIMBAD, Gaia, ExoFOP and arXiv but not Zenodo. A sweep of the Zenodo API then found more records, all posted before this entry (2026-12-11), that list stars counted as new here: Zhou, doi:10.5281/zenodo.19057921 (2026-03-16): 3; Rahul Awasthi, doi:10.5281/zenodo.20481440 (2026-05-31): 6; Morawski, doi:10.5281/zenodo.23351697 (2026-10-14): 4; Zhou, doi:10.5281/zenodo.23609657 (2026-10-26): 3; Chopard-Vilhem, doi:10.5281/zenodo.23986126 (2026-11-08): 11; Chopard-Vilhem, doi:10.5281/zenodo.24025988 (2026-11-08): 3; Prizmic, doi:10.5281/zenodo.24094643 (2026-11-09): 1; Godala, doi:10.5281/zenodo.24445815 (2026-11-22): 3; Banyal, doi:10.5281/zenodo.24547891 (2026-11-26): 7; Wallner, doi:10.5281/zenodo.24677051 (2026-11-30): 11; Coolican, doi:10.5281/zenodo.24842129 (2026-12-04): 1; Mukhanov, doi:10.5281/zenodo.24874720 (2026-12-05): 14; Mukhanov, doi:10.5281/zenodo.24876885 (2026-12-05): 38; Kadlec, doi:10.5281/zenodo.24881307 (2026-12-06): 9; Mukhanov, doi:10.5281/zenodo.24890386 (2026-12-06): 4; Mukhanov, doi:10.5281/zenodo.24923266 (2026-12-07): 22. The largest is a search of Gaia DR4 edge-on orbits in TESS posted 2026-12-05 to 12-07 (Mukhanov), on the same idea as this entry. Two VizieR catalogues were also missing from the check: IJspeert+2024 TESS OBAF EBs (J/A+A/691/A242): 21; Fetherolf+2023 TESS variables (J/ApJS/268/4): 5. `analyze.py` now reads all of them (`ZENODO_PRIOR`, `VIZIER_CATS`), and the 108 stars concerned are listed as previously reported (a star can be in several lists). The count is now 31 (was 139) and the lead star is TYC 8843-1069-1. Eclipse counts, timing and chance probabilities of every star are unchanged (fresh run); the summary numbers were recomputed. Most of these lists report the same eclipses, which confirms them; the Zhou and Fetherolf entries are variability or pulsation classifications.
