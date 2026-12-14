---
id: roman-lmc-two-eclipse-template-search
name: 'Two-eclipse template search of Roman LMC fields (programs 1018+1006): frozen gates, scrambles, pixel vetting, limits'
short_description: 'Two-eclipse template search of 1,462,535 Roman LMC (1018 date B) sources: 0 UNKNOWN after frozen gates'
claim: 'A frozen two-eclipse template search (primary+secondary boxes at phase separation 0.5, frequencies 2.22-25/d, per-eclipse q=0.05/0.10/0.15, exact mean+D1+D2 refits with local frequency refinement) was run on all 1,462,535 lmcvar-searched Roman program-1018 date-B sources (F146, 648 exposures, 2026-11-29/30). After frozen gates (primary/secondary depth, coverage of both eclipses, split-half stability, aperture confirmation), per-candidate within-series scramble FAP (200 scrambles, p_emp<=0.01), capped pixel vetting (8) with the latent-predecessor check, and Gaia DR4 (eclipsing highlighted) / SIMBAD / Skydex dispositions, the UNKNOWN table contains 0 row(s). Rows are two-eclipse-template candidates with disposition UNKNOWN; no eclipsing-binary class and no unique period is claimed (periods are alias families). The population statement S1 requires the real E-pass rate (2.04e-04) to exceed the scrambled global control rate (0.00e+00); S1 = True. Program 1006 supplies colours and a diagnostic F146 epoch test for finalists (not a gate). Planted-box efficiency is tabulated in tables.txt.'
claim_type: null-result
status: candidate
kind: eclipsing-two-template-search-lmc
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-two-eclipse-template-search/fig_funnel.png
  figure_caption: 'Funnel counts from 1,462,535 searched sources through the frozen two-eclipse gates, scramble FAP, pixel vetting and the UNKNOWN headline. Other staged figures: coarse SR2 vs period, folded light curves at P_best for vetted objects (primary/secondary windows marked), the planted two-eclipse example, and the pixel in/out/difference contact sheet.'
coords:
  ra_deg: 80.314005
  dec_deg: -69.364271
  epoch_mjd: 61374.40000
identifiers:
- Roman program 1018 (LMC, F146), date B 648 exposures 2026-11-29/30, plus program 1006 colours/diagnostic for finalists
- Sibling lmcvar detrended date-B cache (read-only reuse, documented in RULES.md); aperture series from work/lmc/lc
summary_rows:
- label: Parent sources searched (two-eclipse template)
  value: '1,462,535'
  dim: 'lmcvar searched date-B stars; coarse SR2>=20 exact-measured: 40,343'
- label: E1+E2+E3+E6 / +E4 split / Epass (+E5 aperture)
  value: '365 / 340 / 298'
  dim: 'frozen primary+secondary depth, both-eclipse coverage, split-half and aperture gates'
- label: Scramble FAP pass (F1 of 200, p_emp<=0.01, cap 100)
  value: '100 of 100 run'
  dim: 'within-series permutations, full coarse screen per scramble; global control Epass: 0 of 2016 scrambled (rate statement S1=True)'
- label: UNKNOWN two-eclipse-template candidates (headline)
  value: 0
  dim: 'all frozen gates + pixel PASS + no Gaia DR4 vari + no SIMBAD variable (2arcsec) + no Skydex (5arcsec); S1 = True'
- label: Planted two-eclipse recovery (alias family)
  value: 'see tables.txt'
  dim: '3,600 injections: D1 0.15/0.30/0.60 mag x D2/D1 0.3/0.7 x P 0.06/0.15/0.35 d x q 0.05/0.12 on quiet hosts (catalogue level)'
viewer_data:
  export_pill: 'Roman LMC two-eclipse template search: 0 UNKNOWN candidates; frozen gates, scramble FAP and planted limits'
  plot:
    mode: scatter
    x_label: P_best (days, log)
    y_label: coarse two-box SR2 (log)
    legend_pos: top-right
    series:
    - label: exact-measured sources (sample)
      color: '#2166ac'
      style: points
      points:
      - [0.05972, 20.1]
      - [0.25162, 127.6]
      - [0.23283, 61.0]
      - [0.08870, 20.9]
      - [0.31996, 30.4]
      - [0.11098, 29.0]
      - [0.41517, 21.2]
      - [0.26817, 249.4]
      - [0.13004, 20.5]
      - [0.05715, 27.9]
      - [0.06646, 20.8]
      - [0.04085, 39.3]
      - [0.19804, 47.7]
      - [0.04036, 49.2]
      - [0.29835, 20.9]
      - [0.33619, 212.1]
      - [0.36639, 40.6]
      - [0.17808, 39.0]
      - [0.39953, 121.3]
      - [0.45045, 99.4]
      - [0.04199, 20.2]
      - [0.07285, 71.4]
      - [0.06906, 21.1]
      - [0.04660, 23.9]
      - [0.04054, 25.6]
      - [0.10442, 45.2]
      - [0.10241, 23.9]
      - [0.08061, 95.4]
      - [0.24353, 22.6]
      - [0.05715, 23.1]
      - [0.05536, 23.0]
      - [0.33619, 185.6]
      - [0.04054, 104.7]
      - [0.06997, 29.1]
      - [0.04426, 22.2]
      - [0.12112, 25.9]
      - [0.13674, 28.4]
      - [0.33619, 198.1]
      - [0.07138, 70.8]
      - [0.05261, 30.3]
      - [0.07187, 25.6]
      - [0.05715, 54.0]
      - [0.22304, 44.1]
      - [0.07090, 20.8]
      - [0.05777, 22.5]
      - [0.04965, 74.3]
      - [0.25525, 23.9]
      - [0.08724, 26.9]
      - [0.45045, 24.2]
      - [0.15247, 91.4]
      - [0.06564, 45.7]
      - [0.20573, 48.4]
      - [0.15247, 822.3]
      - [0.14036, 20.5]
      - [0.11842, 197.6]
      - [0.24353, 24.5]
      - [0.28245, 107.7]
      - [0.21403, 21.5]
      - [0.22304, 20.9]
      - [0.06110, 21.0]
      - [0.05777, 23.8]
      - [0.26817, 23.3]
      - [0.28245, 151.5]
      - [0.31614, 31.3]
      - [0.05777, 20.1]
      - [0.06997, 30.7]
      - [0.20980, 31.0]
      - [0.21403, 30.0]
      - [0.14418, 31.5]
      - [0.29835, 22.1]
      - [0.47044, 326.1]
      - [0.18427, 42.1]
      - [0.29835, 47.3]
      - [0.34720, 596.2]
      - [0.18427, 84.6]
      - [0.45045, 588.4]
      - [0.04786, 37.7]
      - [0.04054, 23.6]
      - [0.33619, 20.9]
      - [0.05906, 123.3]
      - [0.09506, 22.9]
      - [0.07090, 34.8]
      - [0.21403, 35.1]
      - [0.32387, 91.6]
      - [0.13330, 33.6]
      - [0.19804, 59.3]
      - [0.33619, 165.1]
      - [0.06817, 20.8]
      - [0.09339, 21.7]
      - [0.17808, 47.2]
      - [0.04464, 23.6]
      - [0.08446, 29.0]
      - [0.07940, 1603.5]
      - [0.26817, 26.1]
      - [0.45045, 952.2]
      - [0.38502, 49.1]
      - [0.24925, 214.9]
      - [0.23283, 88.7]
      - [0.05906, 20.3]
      - [0.29835, 74.1]
      - [0.49228, 30.5]
      - [0.16687, 124.4]
      - [0.22304, 23.7]
      - [0.13004, 24.5]
      - [0.21403, 20.4]
      - [0.17230, 27.6]
      - [0.08724, 26.6]
      - [0.08583, 72.6]
      - [0.07823, 253.7]
      - [0.23283, 44.0]
      - [0.04085, 51.6]
      - [0.13004, 26.8]
      - [0.15699, 173.3]
      - [0.05715, 80.4]
      - [0.04540, 24.0]
      - [0.36388, 69.1]
      - [0.04182, 50.4]
      - [0.04965, 40.4]
      - [0.08313, 22.9]
      - [0.04215, 21.3]
      - [0.05109, 27.4]
      - [0.05060, 22.0]
      - [0.05906, 29.6]
      - [0.08061, 21.2]
      - [0.15935, 111.5]
      - [0.16328, 31.7]
      - [0.10870, 25.5]
      - [0.05478, 39.7]
      - [0.05159, 24.6]
      - [0.18753, 106.0]
      - [0.07940, 20.4]
      - [0.16178, 22.7]
      - [0.05841, 23.9]
      - [0.18427, 20.8]
      - [0.04390, 24.7]
      - [0.29018, 126.2]
      - [0.08313, 36.2]
      - [0.45045, 481.5]
      - [0.31614, 30.2]
      - [0.05906, 30.2]
      - [0.39953, 210.3]
      - [0.35895, 33.0]
      - [0.11583, 146.4]
      - [0.07090, 22.7]
      - [0.04117, 66.8]
      - [0.33619, 39.2]
      - [0.05422, 21.2]
      - [0.14418, 22.9]
      - [0.04701, 54.8]
      - [0.04786, 26.9]
reproduce:
  command: sh findings/code/roman-lmc-two-eclipse-template-search/run_all.sh
  files:
  - path: findings/code/roman-lmc-two-eclipse-template-search/RULES.md
    label: 'Frozen two-eclipse gates, controls, injections, pixel/latent, 1006/date-A diagnostics, dispositions, dated amendments'
  - path: findings/code/roman-lmc-two-eclipse-template-search/HANDOFF.md
    label: 'Handover note: status, dedup, reuse, machine gates, what failed or was not checked'
  - path: findings/code/roman-lmc-two-eclipse-template-search/run_all.sh
    label: 'Commands in order with the <40 / never >=48 load gate (1 worker, kurn)'
  - path: findings/code/roman-lmc-two-eclipse-template-search/00_audit.py
    label: 'Sibling-cache audit, dedup globs, counts (no survivors printed)'
  - path: findings/code/roman-lmc-two-eclipse-template-search/common2.py
    label: 'Loaders for the lmcvar/lmc caches; aperture common-mode helpers'
  - path: findings/code/roman-lmc-two-eclipse-template-search/blslib2.py
    label: 'Coarse two-box screen + exact two-depth fits (adapted from muse_1043ebls/blslib.py)'
  - path: findings/code/roman-lmc-two-eclipse-template-search/01_bls.py
    label: 'Main two-eclipse search, exact gates E1/E2/E3/E6 and split E4'
  - path: findings/code/roman-lmc-two-eclipse-template-search/02_scramble.py
    label: 'E5 aperture confirmation, F1 scrambles (cap 100) and the global control'
  - path: findings/code/roman-lmc-two-eclipse-template-search/03_inject.py
    label: 'Planted two-eclipse boxes (3,600) and efficiency table'
  - path: findings/code/roman-lmc-two-eclipse-template-search/04_pixel.py
    label: 'Capped (8) in-primary/out L2 F146 stamps, aperture photometry, latent catalogue check'
  - path: findings/code/roman-lmc-two-eclipse-template-search/05_known.py
    label: 'Gaia DR4 vari (eclipsing highlighted) + SIMBAD + Skydex, canaries first'
  - path: findings/code/roman-lmc-two-eclipse-template-search/05b_diag.py
    label: 'lmcvar/bycatch overlap flags, date-A test, program-1006 colours and F146 epoch test (diagnostics)'
  - path: findings/code/roman-lmc-two-eclipse-template-search/06_figs_entry.py
    label: 'Figures, verdicts, tables bundle and this entry text'
  - path: findings/code/roman-lmc-two-eclipse-template-search/tables.txt
    label: 'Counts, verdicts, scrambles, pixel measurements/verdicts, alias families, planted efficiency, control, overlap/date-A/1006 diagnostics, Gaia/SIMBAD/Skydex extracts and query logs'
  - path: findings/assets/roman-lmc-two-eclipse-template-search/fig_folded.png
    label: 'Figure fig_folded.png'
  - path: findings/assets/roman-lmc-two-eclipse-template-search/fig_funnel.png
    label: 'Figure fig_funnel.png'
  - path: findings/assets/roman-lmc-two-eclipse-template-search/fig_pixel_contact.jpg
    label: 'Figure fig_pixel_contact.jpg'
  - path: findings/assets/roman-lmc-two-eclipse-template-search/fig_planted.png
    label: 'Figure fig_planted.png'
  - path: findings/assets/roman-lmc-two-eclipse-template-search/fig_sr_period.png
    label: 'Figure fig_sr_period.png'
  repo: null
  data_inputs: 'Roman program 1018 public products via the sibling lmcvar detrended cache (date-B F146 clusters) and work/lmc/lc aperture matrices (read-only reuse documented in RULES.md, rebuilt by the sibling scripts); program 1006 F146 L4 catalogues and lmcvar colours for finalist diagnostics; L2 _cal.asdf stamps streamed from the public bucket for vetted objects only (never retained); Gaia DR4 TAP (canary first); SIMBAD TAP Harvard mirror (Vega canary first); Skydex index via code/skydex/match.py.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006 (LMC fields, imaging), public products via STScI; Gaia DR4 (ESA); SIMBAD (CDS)'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release); Gaia DR4; SIMBAD
  release: programs 1018/1006 L2/L4 as listed 2026-12-14 (sibling caches); Gaia DR4 as served on the query dates in tables.txt
  usage_rules: Public NASA mission data via STScI; Gaia data via ESA/COSMOS - cite the mission and the archive
known_check:
  date: '2026-12-14'
  sources:
  - 'See tables.txt (gaia_checks.csv / simbad_checks.csv extracts, skydex_checks.txt, known_queries.log with canary outcomes and query dates, per vetted finalist)'
  result: 'Per-finalist Gaia DR4 vari, SIMBAD and Skydex dispositions are in the finalist table and tables.txt; a Gaia DR4 vari hit (vari_eclipsing_binary highlighted) or a SIMBAD variable type within 2 arcsec removes a row from UNKNOWN. Query failures are recorded as NOT CHECKED with the reason, never as no-match.'
reported_to: not yet
---

## Evidence
**Search.** All 1,462,535 lmcvar-searched date-B sources (F146, 648 exposures over 0.884 d, 2026-11-29/30) were searched with a frozen two-eclipse template: coarse grid f = 2.22-25/d (P = 0.040-0.450 d, step 1/(6*Tspan)), NB = 20 phase bins, per-eclipse q = 0.05/0.10/0.15, primary window plus the window half a cycle later, both required faintward; then exact mean+D1+D2 fits with local frequency refinement for every source with coarse SR2 >= 20. This is deliberately NOT the single-box BLS of the ebls series and NOT the sine/dip search of lmcvar: the secondary-depth gate E2 (D2 >= 0.05 mag at >=3 sigma, D2 <= 2.5*D1) is the template-distinct requirement. The funnel (fig_funnel.png) runs searched -> exact-measured -> E1 (dchi2 >= 50, D1 >= 0.15 mag, >=6 sigma) -> E2 (secondary) -> E3 (both eclipses, >=4 points and >=2 cycles each) -> E6 -> E4 (split-half stability) -> E5 (aperture02 depths) -> F1 scramble FAP -> pixel PASS -> UNKNOWN. Counts are in tables.txt.

**Controls.** Per-candidate F1 uses 200 within-series permutations refit with the full coarse grid (p_emp <= 0.01 required, cap 100 by dchi2). The global control scrambles a ~2,000-source searched subsample once each and applies the same E gates: 0 E-pass of 2016 against 298 real of 1,462,535; the population statement is on RATES (S1 = True). Per-gate real-vs-control counts are in tables.txt (control_counts.json via s1.json).

**Planted boxes.** 3,600 injections (D1 = 0.15/0.30/0.60 mag x D2/D1 = 0.3/0.7 x P = 0.06/0.15/0.35 d x q = 0.05/0.12, added to PSF and aperture magnitudes alike) on 100 quiet hosts through the identical pipeline quantify recovery at the frozen gates, with "recovered" requiring an alias-family frequency match; the efficiency table by cell is in tables.txt, with one planted example folded/unfolded in fig_planted.png. Injections are catalogue-level; no pixel-level injection efficiency is claimed.

**Pixel vetting.** Up to 8 finalists (UNKNOWN candidates first by dchi2, then near-misses labelled diagnostic) received primary-in-eclipse vs out-of-eclipse L2 F146 stamps: faintest primary-in point vs brightest out point, aperture r=4 px minus annulus, centroid, neighbour and catalogue-level latent-predecessor checks (same detector pixel +-3 px in the two preceding exposures; a predecessor brighter than AB 17.5 flags LATENT-RISK). Montages are in fig_pixel_contact.jpg; measurements and verdicts are in tables.txt. Stamps were streamed from the public bucket and never retained beyond the cutouts.

**Program 1006 and date A (diagnostics, not gates).** For E-pass finalists (cap 20 by dchi2): 1006 median colours (sibling lmcvar colours), a 1006 F146 fixed-frequency epoch test with phase re-scanned (labelled CONFIRMS/CONTRADICTS/INCONCLUSIVE per finalist), and a date-A fixed-frequency test on the matched date-A star. Extrapolating a short-period ephemeris over 4-13 d is alias-prone, so these are reported verbatim diagnostics in tables.txt and cannot create or rescue a headline row.

**Dedup.** The ebls series (single-box BLS, other fields), lmcvar (sine LS + dip filter on this field), the lmc season by-catch and muse_lmcebsat (PR1346: a two-epoch measurement of KNOWN OGLE eclipsing binaries, no new candidates) overlaps are flagged per candidate in tables.txt (exact (det,sid) or 2 arcsec against the lmcebsat matched OGLE-ECL table and lmcvar EA/EW/eclipse_events and lmc bycatch_eclipses). No muse_lmcvarnative folder exists on this host (varnative = 1007/1061/Kepler only): row-level dedup against any LMC varnative list is NOT CHECKED (stated in RULES.md and below). A source appearing in both this search and a sibling catalogue is reported, not hidden.

## UNKNOWN-OBJECTS table
| det:sid | RA | Dec | F146 mag | P_best d | q | D1 mag | D2 mag | dchi2 | p_emp | n_in1/n_in2 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (none) | - | - | - | - | - | - | - | - | - | - | - |

Rows are two-eclipse-template candidates, disposition UNKNOWN: they pass every frozen gate above, were pixel-verified in primary-in/out stamps, and have no Gaia DR4 variable hit (eclipsing highlighted), no SIMBAD variable within 2 arcsec, and no Skydex hit within 5 arcsec in the catalogues actually queried. No eclipsing-binary class is asserted and P_best is a grid best fit within its alias family (tables.txt: alias_families.csv).

## Finalists (Epreaper rows, top 20 by dchi2)
| det:sid | RA | Dec | P_best d | D1/D2 | dchi2 | p_emp | pixel | verdict |
|---|---|---|---|---|---|---|---|---|
| wfi09:40581 | 80.31622 | -69.24197 | 0.0526 | 0.21/0.07 | 6010 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi01:27401 | 80.54573 | -69.51465 | 0.0986 | 0.18/0.07 | 5218 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi14:77328 | 79.81550 | -69.68100 | 0.2825 | 0.22/0.12 | 4951 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi03:92296 | 79.83464 | -69.46807 | 0.1005 | 0.23/0.12 | 4156 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi10:82831 | 80.37960 | -69.68642 | 0.0428 | 0.29/0.08 | 2799 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi14:70934 | 79.83552 | -69.67871 | 0.0412 | 0.21/0.14 | 1853 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi10:91093 | 80.39885 | -69.69109 | 0.1442 | 0.19/0.14 | 1511 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi14:89910 | 79.95972 | -69.67161 | 0.0435 | 0.17/0.14 | 1413 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi10:90072 | 80.35781 | -69.68633 | 0.1024 | 0.23/0.07 | 1346 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi06:91569 | 79.82777 | -69.25358 | 0.0506 | 0.17/0.06 | 1336 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi07:91030 | 81.04635 | -69.22636 | 0.1240 | 0.29/0.11 | 1279 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi06:94961 | 79.81791 | -69.23497 | 0.0537 | 0.21/0.15 | 1220 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi09:6636 | 80.34834 | -69.17872 | 0.0986 | 0.21/0.09 | 1209 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi15:91825 | 79.61718 | -69.64147 | 0.0571 | 0.21/0.17 | 1116 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi07:105774 | 81.02703 | -69.31786 | 0.0584 | 0.21/0.13 | 1012 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi18:98376 | 79.78905 | -69.86323 | 0.1087 | 0.37/0.15 | 947 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi07:47707 | 80.94668 | -69.28636 | 0.4321 | 0.17/0.09 | 917 | 0.005 | FAIL | PIXEL-FAIL |
| wfi09:93160 | 80.27850 | -69.13588 | 0.4321 | 0.21/0.16 | 907 | 0.005 | FAIL | PIXEL-FAIL |
| wfi14:74259 | 79.82811 | -69.66829 | 0.0526 | 0.17/0.20 | 897 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |
| wfi07:102923 | 81.09736 | -69.27779 | 0.0506 | 0.33/0.06 | 761 | nan | NOT-PIXEL-VETTED-CAP | APER-FAIL |

## Measured
- Searched 1,462,535; coarse grid 122 frequencies per detector (f step from the 0.884 d span); exact-measured (SR2>=20): 40,343.
- E1: 591; E1+E2+E3+E6: 365; +E4 split: 340; Epass after E5 aperture: 298.
- F1 scramble pass: 100 of 100 run (cap 100); global control (scrambled subsample): Epass 0 of 2016.
- Pixel cap 8 vetted primary-in/out; visual verdicts, aperture ratios, centroids, neighbours and latent checks in tables.txt.
- Planted: efficiency by cell in tables.txt (3,600 injections, 100 quiet hosts, catalogue level).

## Inferred
- An UNKNOWN row is a Roman point source with a gated periodic two-box dip (both eclipses), pixel-verified, without a variable counterpart in the catalogues queried — nothing more. Periods are reported as alias families; with a single 0.884 d night the >=2-cycle coverage requirement restricts the headline to P < 0.45 d by construction.
- If the headline table is empty, the result is a sensitivity statement at the frozen (D1, D2/D1, q, P) grid: the planted table says which two-eclipse templates would have been recovered, and the control says how many false E-passes the same gates produce on scrambled data.

## Confidence
High that the stated gates were applied as frozen (single pipeline for real, scramble, control and injected data; canary-first catalogue queries). The main judgement risks are the frozen computing triggers (SR2>=20 for exact measurement; F1 cap of 100), the single-night headline (date B only), the simpler aperture detrend, phase-extrapolation diagnostics, and catalogue incompleteness (below).

## Left out
- Row-level dedup against any LMC varnative list: no such folder exists on this host (NOT CHECKED; observable + Skydex + lmcvar/bycatch/lmcebsat-OGLE-ECL dedup only, each flagged per candidate).
- Periods outside (0.040, 0.450) d, per-eclipse q outside {0.05, 0.10, 0.15}, depths below the frozen floors, and eccentric secondaries not at phase 0.5 (outside the frozen template; the planted table quantifies the inside).
- Gaia DR4 vari coverage is incomplete for faint/red sources: a non-hit means "no DR4 variable", not "not variable". SIMBAD parsing is by returned type strings; any query failure is NOT CHECKED with its reason in tables.txt. Pixel cap 8, F1 cap 100, 1006/date-A diagnostic cap 20: further E-passers are listed with their cap verdicts.
- Latent predecessors in other programs/filters on the same pixel within 72 min are not checked (1018 lc cache only, preceding two exposures). No spectroscopy.

## Open questions
- Do any UNKNOWN rows repeat in the lmcebsat or lmcvarnative lists once those lists are on a shared host? (Different observables; a repeat would be reported, not hidden.)
- A linked two-night (date A + date B) two-eclipse search would reach longer periods but needs a frozen alias treatment for the 12.3 d gap; that is a different frozen search, not an amendment to this one.

## Reproduce
Code and rules are staged under findings/code/roman-lmc-two-eclipse-template-search/ (run_all.sh lists the commands in order, with the <40 / never >=48 load gate, 1 worker, on kurn; RULES.md is the dated frozen rule set; HANDOFF.md is the running handover). Inputs: the sibling lmcvar detrended F146 cache and work/lmc/lc aperture matrices for program 1018 (read-only reuse, rebuilt by the sibling scripts named there), program-1006 F146 catalogues/colours for finalist diagnostics, L2 _cal.asdf stamps streamed for vetted objects only, Gaia DR4 TAP, SIMBAD TAP, and the Skydex index. Python 3.12 with numpy, pandas, matplotlib, Pillow, asdf, requests and astropy. Raw L2/L4 files are not staged.

## Corrections
None yet.
