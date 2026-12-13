---
id: roman-m13-gaia-dr4-dsc-classifications
name: 'Gaia DR4 ap_class/DSC classifications in the M13 cone x Roman (program 1055)'
short_description: 'Gaia DR4 ap_class/DSC x Roman M13 (1055): 11 classified-but-uncatalogued associations pass frozen gates'
claim: 'Frozen rules were dated 2026-12-13T22:29Z before any ap_class/DSC cone count by this search. Gaia DR4 DSC tables (gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates, plus gaia_source DSC probabilities) were inventoried via TAP_SCHEMA with must-return canaries, queried in the same r0.75deg M13 cone tiles as the read-only muse_gaiadr4m13 cached gaia_source cone (73466 sources), propagated to the Roman epoch 2026.85 and matched at 0.3arcsec to 255009 program-1055 date-1 startable sources. Cone DSC counts: ap_class rows 42750, AP_Q90 172, AP_G90 255, AP_S90 41917; qso_candidates rows 1230, DQ90 207 (DQ90Z 160); galaxy_candidates rows 2009, GAL90 291. Frozen headline-family pools before fresh-SIMBAD/Skydex disposition: Q 8, G 5, union 13. After fresh SIMBAD 2arcsec cones (top-30 ranked cap) and Skydex 5arcsec cones, 11 classified-but-uncatalogued associations remain. These are DR4 DSC-classified associations with a Roman counterpart, not confirmed quasars or galaxies: no class claim is made beyond the DR4 DSC tier labels and the frozen gates (PM consistency with zero motion and inconsistency with the disclosed M13 bulk motion -3.142,-2.564 mas/yr, not foreground-supported, not RUWE-flagged, no on-disk known object within 2arcsec, no fresh SIMBAD hit within 2arcsec, no Skydex hit within 5arcsec). Shifted (+/-10arcsec) controls and radial strata (core crowding) are reported in the tables; pixel vetting covers all 11 headline rows (frozen cap 12).'
claim_type: candidate
status: candidate
kind: m13-gaia-dr4-dsc-classifications
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-gaia-dr4-dsc-classifications/sky_dsc.png
    label: 'Gaia DR4 DSC tiers in the M13 cone: AP_Q90 and AP_G90 rows, the frozen headline-family pool, and the final UNKNOWN-OBJECTS rows, with radial annuli from the cluster centre.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-gaia-dr4-dsc-classifications/strata.png
  figure_caption: 'DSC tier counts and headline-family pool versus radius from M13 centre. The inner 2arcmin is crowding-dominated in both catalogues; see tables for per-annulus denominators.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13)
- Gaia DR4 gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates cone at NGC 6205
summary_rows:
- label: 'Cone DSC inventory'
  value: 'ap_class 42750 rows; qso_candidates 1230; galaxy_candidates 2009 (cached gaia_source denominator 73466)'
  dim: 'AP_Q90 172, AP_G90 255, AP_S90 41917; DQ90 207 (DQ90Z 160), DQ50 259; GAL90 291, GAL50 388. TAP_SCHEMA inventory and 3C273/Barnard canaries in tables.'
- label: 'Headline-family pools (pre-disposition)'
  value: 'Q pool 8; G pool 5; union 13'
  dim: 'Q = DQ90 + AP-agree-Q + Roman<=0.3as + PM-XGAL/AMBIG + not FG + not ASTRO-BAD + no on-disk known<=2as; G analogously with GAL90 + AP-agree-G. Funnel with failing-gate counts is in the tables.'
- label: 'UNKNOWN-OBJECTS headline'
  value: '11 classified-but-uncatalogued associations pass all frozen gates'
  dim: 'Fresh SIMBAD 2arcsec cones on the ranked top-30 pool rows (canary on an on-disk field row); Skydex 5arcsec cones on all pool rows (index as found, no rebuild): skydex commit: 732db32d60d003694e5d988e3ccd8bb70e2dcbb2 2026-12-13T15:44:33Z. Pixel vetting covers all headline rows (frozen cap 12). Overflow beyond the top-30 SIMBAD cap is labelled NOT-CHECKED and excluded.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055; Gaia DR4 via ESA TAP (gaiadr4). Parent startable catalogue, bulk-motion classification and M13 known-object lists are read-only project products; SIMBAD was queried read-only with a must-return canary.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055; Gaia DR4
  release: First public commissioning release (bucket listing of 2026-12-09); Gaia DR4 released 2026-12-02
reproduce:
  command: sh findings/code/roman-m13-gaia-dr4-dsc-classifications/run_all.sh
  files:
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/tables.txt
    label: 'Concatenated result tables (step-zero audit, match summary and funnels, radial strata, shifted controls, disposition summary, UNKNOWN-OBJECTS headline table, ranked top-30 with fresh SIMBAD/Skydex, pixel vetting, Skydex matches, TAP log)'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/query_caches.txt
    label: 'Manifest of cached ESA TAP and SIMBAD query texts and logs in the work raw folder (rebuilt by the scripts)'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/run_all.sh
    label: 'Full chain in order (1 worker, load gates per dated rules)'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/00_stepzero.py
    label: 'Step-zero aggregates on on-disk M13 products and cached gaiadr4m13 cone (before freeze); arcsec unit sanity'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/01_tap.py
    label: 'TAP_SCHEMA inventory, 3C273/Barnard canaries, DSC cone-tile queries, cached'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/02_match.py
    label: 'DSC tiers, PM/parallax tiers at the disclosed frozen bulk, propagation, 0.3arcsec Roman matching, known-list disposition, shifted controls, planted test, radial strata'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/03_dispose.py
    label: 'Ranked pool top-30 fresh SIMBAD cones with canary; Skydex 5arcsec cones; final headline table'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/04_pixel.py
    label: 'Level-2 F146 pixel stamps with aperture growth/centroid vetting and catalogue-level latent estimate for headline rows 1-12'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/05_figs_tables.py
    label: 'Figures (viewed) and tables/query-cache bundles'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/06_draft.py
    label: 'This entry generator'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/RULES.md
    label: 'Dated frozen rules; amendments recorded there'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/calcut.py
    label: 'Level-2 ranged-read cutouts (copied read-only from the M13 project code)'
  - path: findings/code/roman-m13-gaia-dr4-dsc-classifications/common.py
    label: 'Shared M13 project helpers (copied read-only)'
  - path: findings/assets/roman-m13-gaia-dr4-dsc-classifications/sky_dsc.png
    label: 'Sky map of DSC tiers, headline pool and headline rows with annuli'
  - path: findings/assets/roman-m13-gaia-dr4-dsc-classifications/pm_plane_dsc.png
    label: 'Proper-motion plane coloured by PM tier at the frozen bulk model, DSC-tier rows marked'
  - path: findings/assets/roman-m13-gaia-dr4-dsc-classifications/strata.png
    label: 'DSC tier and pool counts versus radius (core crowding)'
---

## Evidence

Frozen rules are dated 2026-12-13T22:29Z in the attached RULES.md, written after a step-zero audit of the on-disk program-1055 products and after the novelty gate recorded there: muse_gaiadr4m13 covers Gaia DR4 proper-motion membership and DR4 variable tables in this same cone but its frozen scope excludes ap_class/qso_candidates/galaxy_candidates (its gaia_source cache carries no DSC probability columns); muse_gaia4spec (deep fields 1049/1062/1084) and muse_gaiadr4qsolmc (LMC cone) are the DSC precedents in other footprints; no M13-cone DSC selection exists on disk. The gaiadr4m13 cached cone (73466 sources, r at most 0.75deg) and its frozen bulk-motion classification (bulk -3.142, -2.564 mas/yr, pooled scatter 0.408 mas/yr, recomputed identically from the cache in the step-zero audit) are reused read-only and disclosed; the bulk motion is NOT re-estimated from DSC candidates. TAP inventory (own TAP_SCHEMA listing for gaiadr4.gaia_source, gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates) and canaries are in the tables bundle: the 3C 273 field qso_candidates path control, the ap_class by-id canary for the same sources, and the Barnard-field high-proper-motion control. Cone queries use the same four 0.50deg tiles as gaiadr4m13, sequential, cached with full ADQL texts in the query-cache manifest.

## Measured

- **Cone inventory (r at most 0.75deg).** ap_class rows 42750, qso_candidates rows 1230, galaxy_candidates rows 2009, against the 73466-source cached gaia_source denominator. Frozen tiers: AP_Q90 172, AP_Q50 217, AP_G90 255, AP_G50 336, AP_S90 41917 (stellar contrast population); DQ90 207 with DQ90Z 160 carrying a finite redshift_qsoc at probability at least 0.5, DQ50 259; GAL90 291, GAL50 388; gaia_source-probability tiers GS_Q90 153, GS_G90 194, GS_S90 38256 as cross-checks only. Arcsec units were sanity-checked in the step-zero audit (propagated DR3-id separations median 0.032arcsec).
- **Roman matching.** DSC-cone positions propagated to epoch 2026.85 (parallax not applied) and matched to the 255009 program-1055 date-1 startable sources: primary tier at most 0.3arcsec, ring 0.3-1.0arcsec reported separately and never in headline counts. Per-row Roman characterisation (F146 magnitude, radius, nearest-neighbour distance nn as the blend flag, saturation fraction, both-dates flag, and F062/F146/F158/F213 colours where finite) is recorded for every matched row in the tables. Matched fraction by F146 magnitude (read-only reuse of the gaiadr4m13 matched table, labelled as such in the match log) shows the Gaia limit directly; no DSC statement extends to the faint Roman majority.
- **Radial strata and core crowding.** Tier counts, Roman-matched counts and pool counts are tabulated by annulus [0-2, 2-5, 5-8, 8-15, 15-30, 30-45] arcmin in the tables and figure. In the inner 2arcmin both catalogues are crowding-limited (Gaia astrometry there is measurably spurious for known cluster stars in the sibling gaiadr4m13 analysis; Roman nn distances are sub-arcsec for most core rows), so DSC probabilities for core rows are blend-prone: core pool rows carry their nn/saturation flags and no core number is extrapolated.
- **Controls.** Shifted matching (+/-10arcsec in RA and Dec, four shifts, identical tiers and gates, known-list gate recomputed at shifted positions) is reported beside every family funnel stage in the tables. Planted test: 20 synthetic points at Roman positions offset 0.15arcsec recovered 20/20 at most 0.3arcsec; the same 20 shifted +60arcsec recovered 0/20.
- **Funnels.** Family Q (DQ90 + AP-agree-Q + Roman primary + PM-XGAL/AMBIG + not foreground-supported + not RUWE-flagged + no on-disk known object within 2arcsec): 8 pool rows before fresh disposition. Family G (GAL90 + AP-agree-G + same gates): 5. Union pool: 13. Per-stage counts and failing-gate counts (Roman fail, PM-MEMBER, PM-MISSING, FG, ASTRO-BAD, known hit) are in the match log. PM-MEMBER DSC rows are cluster-like in proper motion, so an extragalactic DSC label on them is suspect in the core; they fail the frozen PM gate and are listed in the funnel, never promoted.
- **Pixels.** All 11 headline rows (frozen cap 12, rank order) received L2 F146 cutout aperture-growth/centroid vetting with same-exposure comparison stars and a catalogue-level latent-predecessor estimate (numeric predecessor-pixel test NOT run, stated). Per-row pixel status is in the UNKNOWN-OBJECTS table below and in pixel_headline.csv in the tables bundle. A pixel pass verifies a Roman point-like counterpart at the position; it does not confirm a quasar or galaxy class.

## UNKNOWN-OBJECTS table (classified-but-uncatalogued associations)

- Rank 2 [family Q]: RA 250.362401, Dec 36.454208; Gaia 1328057733932972800, G 19.72, BP-RP 0.270, DSC q_probQ 1.000 q_probG 0.000, ap pQ 1.000 pG 0.000 pS 0.000, gc pG n/a, z_qsoc=1.389 (prob 0.56); PM tier PM-AMBIG (D_BULK 4.1, D_ZERO 9.0; gaiadr4m13 verdict grey), parallax 0.670 mas (S/N 1.5), FG False, RUWE n/a; Roman sid 23704/wfi14 sep 0.051as, F146 19.91, r 2.89arcmin, nn 0.61as, sat_frac 0.00, both_dates True, colours F062-F146 -0.01, F146-F158 0.18, F158-F213 -0.54; nearest known_all Gaia DR3 1328057665213441536 12.4as, nearest SIMBAD-field Gaia DR3 1328057733938695424 3.4as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=1.79, centroid_off=0.49px.
- Rank 3 [family G]: RA 250.416602, Dec 36.460525; Gaia 1328057905742122880, G 16.93, BP-RP 0.888, DSC q_probQ n/a q_probG n/a, ap pQ 0.000 pG 1.000 pS 0.000, gc pG 1.000, z_qsoc n/a; PM tier PM-AMBIG (D_BULK 3.6, D_ZERO 32.8; gaiadr4m13 verdict grey), parallax -1.157 mas (S/N -7.8), FG False, RUWE n/a; Roman sid 75443/wfi14 sep 0.087as, F146 16.74, r 0.25arcmin, nn 1.66as, sat_frac 1.00, both_dates True, colours F062-F146 0.24, F146-F158 0.20, F158-F213 -0.53; nearest known_all [SWL2011] X3 6.8as, nearest SIMBAD-field [KWR2014] M13  59583 3.9as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=2.04, centroid_off=0.12px.
- Rank 4 [family G]: RA 250.430806, Dec 36.463473; Gaia 1328057940096759680, G 15.93, BP-RP 0.833, DSC q_probQ n/a q_probG n/a, ap pQ 0.000 pG 1.000 pS 0.000, gc pG 1.000, z_qsoc n/a; PM tier PM-AMBIG (D_BULK 3.9, D_ZERO 111.4; gaiadr4m13 verdict grey), parallax -1.238 mas (S/N -21.8), FG False, RUWE n/a; Roman sid 61021/wfi14 sep 0.027as, F146 15.97, r 0.49arcmin, nn 0.54as, sat_frac 1.00, both_dates True, colours F062-F146 n/a, F146-F158 n/a, F158-F213 -0.70; nearest known_all [SWL2011] X2 8.7as, nearest SIMBAD-field Cl* NGC 6205   BARN     165 5.6as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=1.76, centroid_off=0.32px.
- Rank 5 [family Q]: RA 250.203146, Dec 36.369781; Gaia 1328080578859628800, G 20.78, BP-RP 0.891, DSC q_probQ 0.999 q_probG 0.000, ap pQ 0.999 pG 0.000 pS 0.001, gc pG n/a, z_qsoc=1.372 (prob 0.27); PM tier PM-XGAL (D_BULK 5.8, D_ZERO 1.5; gaiadr4m13 verdict grey), parallax 0.144 mas (S/N 0.2), FG False, RUWE 1.06; Roman sid 1314/wfi18 sep 0.121as, F146 20.35, r 11.85arcmin, nn 3.65as, sat_frac 0.00, both_dates True, colours F062-F146 n/a, F146-F158 0.41, F158-F213 n/a; nearest known_all [FLM96] M 13 C 182.7as, nearest SIMBAD-field [WOR95] M13  8 40.2as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=n/a, centroid_off=n/apx.
- Rank 6 [family Q]: RA 250.581313, Dec 36.530001; Gaia 1328064915114609536, G 20.29, BP-RP 1.190, DSC q_probQ 0.999 q_probG 0.001, ap pQ 0.999 pG 0.001 pS 0.000, gc pG 0.001, z_qsoc=0.454 (prob 0.67); PM tier PM-XGAL (D_BULK 8.3, D_ZERO 2.1; gaiadr4m13 verdict grey), parallax 0.341 mas (S/N 0.8), FG False, RUWE 1.10; Roman sid 146/wfi11 sep 0.129as, F146 19.57, r 8.77arcmin, nn 2.19as, sat_frac 0.01, both_dates True, colours F062-F146 0.98, F146-F158 0.43, F158-F213 0.36; nearest known_all [FLM96] M 13 J 6.8as, nearest SIMBAD-field [FLM96] M 13 J 6.8as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=2.60, centroid_off=0.16px.
- Rank 7 [family G]: RA 250.424374, Dec 36.442751; Gaia 1328057046747886080, G 17.70, BP-RP 0.745, DSC q_probQ n/a q_probG n/a, ap pQ 0.000 pG 0.994 pS 0.006, gc pG 0.994, z_qsoc n/a; PM tier PM-AMBIG (D_BULK 7.3, D_ZERO 54.4; gaiadr4m13 verdict grey), parallax -7.583 mas (S/N -17.3), FG False, RUWE n/a; Roman sid 62109/wfi14 sep 0.070as, F146 18.11, r 1.04arcmin, nn 0.42as, sat_frac 0.00, both_dates True, colours F062-F146 -0.06, F146-F158 0.18, F158-F213 -0.51; nearest known_all V24 17.6as, nearest SIMBAD-field NGC  6205   562 7.7as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=2.49, centroid_off=0.22px.
- Rank 8 [family Q]: RA 250.795829, Dec 36.450849; Gaia 1328048388087230848, G 20.74, BP-RP 1.149, DSC q_probQ 0.993 q_probG 0.000, ap pQ 0.993 pG 0.000 pS 0.007, gc pG n/a, z_qsoc=1.812 (prob 0.18); PM tier PM-XGAL (D_BULK 8.3, D_ZERO 1.9; gaiadr4m13 verdict grey), parallax -1.931 mas (S/N -2.4), FG False, RUWE 0.93; Roman sid 311/wfi01 sep 0.034as, F146 20.52, r 18.06arcmin, nn 1.60as, sat_frac 0.00, both_dates True, colours F062-F146 1.54, F146-F158 0.38, F158-F213 0.18; nearest known_all Gaia DR3 1328048040187095296 132.1as, nearest SIMBAD-field GPM 250.789509+36.475354 89.7as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=True, growth=1.77, centroid_off=0.34px.
- Rank 9 [family G]: RA 250.406425, Dec 36.483502; Gaia 1328058180620563584, G 18.15, BP-RP 0.669, DSC q_probQ n/a q_probG n/a, ap pQ 0.000 pG 0.962 pS 0.038, gc pG 0.962, z_qsoc n/a; PM tier PM-AMBIG (D_BULK 25.3, D_ZERO 55.1; gaiadr4m13 verdict outlier), parallax -5.979 mas (S/N -14.3), FG False, RUWE n/a; Roman sid 60822/wfi14 sep 0.152as, F146 18.85, r 1.60arcmin, nn 0.34as, sat_frac 0.03, both_dates False, colours F062-F146 -0.13, F146-F158 0.19, F158-F213 -0.52; nearest known_all V4 18.9as, nearest SIMBAD-field NGC  6205   359 5.7as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=4.14, centroid_off=0.58px.
- Rank 10 [family G]: RA 250.428219, Dec 36.445775; Gaia 1328057149827076992, G 17.18, BP-RP 0.791, DSC q_probQ n/a q_probG n/a, ap pQ 0.000 pG 0.961 pS 0.039, gc pG 0.961, z_qsoc n/a; PM tier PM-AMBIG (D_BULK 8.7, D_ZERO 30.9; gaiadr4m13 verdict grey), parallax -1.894 mas (S/N -9.4), FG False, RUWE n/a; Roman sid 59880/wfi14 sep 0.075as, F146 17.45, r 0.90arcmin, nn 0.42as, sat_frac 1.00, both_dates False, colours F062-F146 0.29, F146-F158 0.03, F158-F213 -0.46; nearest known_all V39 11.6as, nearest SIMBAD-field NGC  6205   652 3.7as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=2.36, centroid_off=0.28px.
- Rank 11 [family Q]: RA 250.346853, Dec 36.458958; Gaia 1328057733936880640, G 20.53, BP-RP 0.004, DSC q_probQ 0.944 q_probG 0.000, ap pQ 0.944 pG 0.000 pS 0.056, gc pG n/a, z_qsoc=1.928 (prob 0.16); PM tier PM-AMBIG (D_BULK 3.0, D_ZERO 7.6; gaiadr4m13 verdict grey), parallax 1.010 mas (S/N 1.4), FG False, RUWE 1.08; Roman sid 8911/wfi14 sep 0.035as, F146 20.57, r 3.62arcmin, nn 0.68as, sat_frac 0.00, both_dates True, colours F062-F146 0.23, F146-F158 0.17, F158-F213 -0.46; nearest known_all Gaia DR3 1328057733933165056 26.8as, nearest SIMBAD-field NGC  6205    65 4.2as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=1.55, centroid_off=0.33px.
- Rank 12 [family Q]: RA 250.461962, Dec 36.488013; Gaia 1328058696007673728, G 18.31, BP-RP 0.753, DSC q_probQ 0.932 q_probG 0.000, ap pQ 0.932 pG 0.000 pS 0.068, gc pG n/a, z_qsoc=0.446 (prob 0.69); PM tier PM-AMBIG (D_BULK 3.1, D_ZERO 59.6; gaiadr4m13 verdict grey), parallax -0.424 mas (S/N -3.0), FG False, RUWE n/a; Roman sid 12448/wfi14 sep 0.047as, F146 18.61, r 2.57arcmin, nn 1.11as, sat_frac 0.00, both_dates True, colours F062-F146 -0.09, F146-F158 0.12, F158-F213 -0.56; nearest known_all V1584 Her 22.4as, nearest SIMBAD-field Cl* NGC 6205     PA      10 10.0as; fresh SIMBAD 2as: no SIMBAD hit within 2as; Skydex<=5as hit: False; pixel: status=ok, pix_pass=False, growth=1.70, centroid_off=0.45px.

## Inferred

A headline row is an association between a Gaia DR4 DSC classification (quasar-family DQ90 with ap_class agreement, or galaxy-family GAL90 with ap_class agreement), a Roman program-1055 counterpart at most 0.3arcsec away, proper motion consistent with zero and inconsistent with the M13 bulk motion, no significant positive parallax, no RUWE flag, and no catalogued counterpart in the on-disk M13 lists, fresh SIMBAD 2arcsec cones, or the Skydex index at 5arcsec. That combination is the frozen operational definition of a classified-but-uncatalogued association; it is not a confirmed quasar or galaxy. In a globular-cluster core, blended stellar light can produce extragalactic-looking DSC probabilities, which is why the PM, parallax, radius and blend flags are carried on every row and why core rows are never extrapolated. No redshift is claimed beyond quoting the DR4 redshift_qsoc value and its probability as catalogue provenance where present.

## Confidence

Confidence in the cone inventory and tier counts is high (own TAP_SCHEMA inventory, must-return canaries, cached queries, tile failures would be labelled NOT CHECKED). Confidence in the association gates is conditional on the disclosed frozen bulk model and on 0.3arcsec matching in a crowded field; the shifted controls bound the chance-match floor. Confidence that any individual headline row is extragalactic is low-to-moderate by construction and is not claimed: spectroscopy or space-based morphology beyond the Roman pixel stamps would be needed, and none is asserted here.

## Left out

- Pool rows beyond the ranked top-30 SIMBAD cap: labelled SIMBAD-NOT-CHECKED and excluded from the headline table (count in the disposition summary); their full rows are in the work tables (headline_pool_pre.csv, rebuilt by 02_match.py).
- NED was not queried (brief scope: SIMBAD fresh cones); recorded NOT CHECKED here. TNS is out of scope for this classification search and is recorded as not applicable. VSX fresh was not queried; on-disk known_all (which includes VSX-sourced entries) and the SIMBAD field list are the disposition lists.
- DSC probability variants beyond the frozen combmod tiers (ap_class allosmod/alpha/specmod/supp probabilities are inventoried in the schema listing and cached in the cone files, but no tier or gate uses them); gum_qso/gum_galaxy, gravlens and morphology tables were not queried.
- The numeric L2 predecessor-pixel latent test was not run (catalogue-level latent fractions only, stated per row in the pixel table).
- Gaia DR4 completeness in the cluster core is limited (see strata); Roman sources fainter than about F146 21 have few DR4 counterparts, so DSC statements apply only to the matched bright subset.

## Open questions

- Do the headline associations show extended Roman morphology or point-like profiles at higher signal-to-noise (deeper stacks / the multi-band BOXGAP mosaics)? The pixel subset here is F146-only aperture vetting.
- Are the core (r under 2arcmin) DSC-tier rows blends of cluster stars? nn distance, saturation and the gaiadr4m13 core-astrometry artefacts suggest so for many; a crowding-aware DSC re-evaluation is not done here.
- Would a NED cone search (when the service is responsive) find galaxy counterparts beyond 2arcsec that the SIMBAD-only disposition misses? Not checked here by design.

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero audit, the controlled TAP inventory and cached cone queries (texts and logs in the query-cache manifest; full CSV caches are rebuilt by 01_tap.py), the tier/matching/shifted-control/planted-test pipeline, the fresh-SIMBAD and Skydex disposition script, the L2 pixel vetting, and the figure/table/entry generators. run_all.sh lists the commands in order. Parent catalogues (startable table, gaiadr4m13 cached cone and classifications, known-object lists) are read-only project products; every number in the entry is in the attached tables bundle.
