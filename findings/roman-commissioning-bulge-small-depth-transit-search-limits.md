---
id: roman-commissioning-bulge-small-depth-transit-search-limits
name: 'Bulge small-depth transit search (program 1054 night 2): search and completeness limits'
short_description: 'Small-depth (0.5-5.5%) BLS transit search of 2282987 bulge star series; 0 unresolved pixel-pass candidate(s)'
claim: 'A Box Least Squares search for periodic transits with depths 0.5-5.5% was run on 2282987 searched star time series (from 3669710 usable; per-point fractional scatter at most 2.5%) in Roman bulge program 1054 night 2 (108 units, 35 exposures, about 5 h each), with cuts frozen on 2026-12-13 before the search and identical time-scrambled and inverted controls. 198 catalogue passers were found in the real data, against 110 scrambled and 97 inverted passers. Passers were vetted on Level-2 pixels and against on-disk catalogues, the Skydex index and SIMBAD; none passes pixel vetting, and no new planet is claimed. Catalogue-level box-transit injections through the identical pipeline give the recovery fractions in the tables, which bound the sensitivity. This depth regime is disjoint from the published bulge eclipsing-binary BLS census (PR 903: trigger depth at least 8%, claim depth at least 10%), and the bulge field was not covered by the published M13 exoplanet transit search.'
claim_type: null-result
status: candidate
kind: transit-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-bulge-small-depth-transit-search-limits/efficiency.webp
  figure_caption: 'Catalogue-level recovery fraction for injected box transits through the identical trigger+BLS+frozen cuts, vs period, depth and duration.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 night 2 (bulge), F146 high-cadence time series, 108 detector-field units
summary_rows:
- label: star time series searched (real)
  value: '2282987'
  dim: 'of 3669710 usable (sigma_frac<=0.025 searched); 108 units x 35 exposures; night 1 excluded (trailed)'
- label: catalogue passers (real / scrambled / inverted)
  value: '198 / 110 / 97'
  dim: 'deduplicated by position (<2 arcsec): 198; pixel-pass unresolved: 0'
- label: cuts frozen
  value: '2026-12-13 01:39 UTC'
  dim: 'before any BLS search; Amendment A1 01:41 UTC (block-spacing guard definition, from pilot aggregate counts only)'
- label: injection recovery (depth 5%)
  value: 'P=0.05d dur=0.004d: 0.01; P=0.05d dur=0.008d: 0.01; P=0.1d dur=0.004d: 0.00; P=0.1d dur=0.008d: 0.00; P=0.18d dur=0.004d: 0.00; P=0.18d dur=0.008d: 0.00'
  dim: 'catalogue-level box transits on real curves through identical detrending/trigger/BLS/cuts; full cells in tables'
reproduce:
  command: sh findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/run_all.sh
  files:
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/tables.txt
    label: 'Concatenated result tables: stage counts, passer checks, pixel vetting, injection cells, catalogue checks'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/run_all.sh
    label: 'Full chain: gated search (1 worker, load<27), collect, figures, pixel vetting, catalogue checks, injections'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/01_bulge.py
    label: 'Bulge night-2 small-depth transit search per unit (real/inverted/scrambled)'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/bls_lib.py
    label: 'Box trigger, distinct windows, BLS band, folded metrics and frozen cuts'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/02_inject.py
    label: 'Catalogue-level transit injections'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/03_collect.py
    label: 'Stage counts and deduplication of passers'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/04_pixelvet.py
    label: 'Pixel-level vetting on L2 cutouts'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/05_catalogue.py
    label: 'Skydex index, on-disk bycatch and PR903 passer checks'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/06_simbad.py
    label: 'SIMBAD checks with Algol control (pixel passers)'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/07_figures.py
    label: 'Folded-curve and screen-plane figures'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/08_inject_summary.py
    label: 'Injection recovery cells and strata'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/09_entry.py
    label: 'This entry generator'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/common.py
    label: 'Shared helpers'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/calcut.py
    label: 'L2 cutout range-request reader'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/vizier_copy.py
    label: 'Read-only TAP client'
  - path: findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/run_queue.py
    label: 'Load-gated job queue (max 1 worker, load<27)'
  data_inputs: Sister-search light-curve matrices for program 1054 night 2 (work/bulge/lc) in the public Roman bucket s3://stpubdata/roman/public/ (anonymous); L2 calibrated images by HTTP range request for vetting; Skydex index and on-disk bycatch tables; SIMBAD TAP attempts recorded in the tables
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Bulge small-depth transit search (program 1054 night 2): search and completeness limits

## What was searched

- inverted: usable 3669710, searched (sigma<=0.025) 2282987, trigger 150363, repeat-prescreen (A2) 84030, catalogue pass 97
- real: usable 3669710, searched (sigma<=0.025) 2282987, trigger 136424, repeat-prescreen (A2) 70125, catalogue pass 198
- scrambled: usable 3669710, searched (sigma<=0.025) 2282987, trigger 125226, repeat-prescreen (A2) 60916, catalogue pass 110

## Method in brief

Cuts were frozen on 2026-12-13 at 01:39 UTC before any BLS search; Amendment A1 (01:41 UTC, from pilot aggregate counts only) fixed the cadence-alias guard definition. Detrending is copied read-only from the sister bulge pipeline (per-star median, per-exposure common mode; no pixel-phase decorrelation, which 35 exposures cannot support). The pipeline is a sliding-box trigger (S>=4, trigger depth 0.5-6%) on stars with per-point scatter at most 2.5%, a two-window repeat prescreen, then astropy BoxLeastSquares (periods 0.035-0.20 d, durations 0.002-0.012 d) with frozen folded SNR (>=8), depth (0.5-5.5%), event-count, drop-best-event, odd-even, aperture-confirmation, anti-sinusoid, shoulder-shape, centroid and cadence-alias cuts, applied identically to real, time-scrambled and inverted data and to the injections. Night 1 is excluded (trailed first exposures, 10 exposures only). Periods above about 0.20 d (fewer than two transits in a 5 h series), stars with scatter above 2.5%, and transits whose individual events never reach the trigger are outside this search and are stated limits.

## Completeness (injections)

Catalogue-level box transits injected into raw fluxes of sampled searched stars and run through identical detrending, trigger, BLS and cuts (pixel stage excluded, as stated). Recovery (period within 3%) by cell:

```
 P_inj  depth_inj  dur_inj   n  rec  pass_any  rec_frac  pass_any_frac  harm
  0.05      0.005    0.004 601    0         0  0.000000       0.000000   0.0
  0.05      0.005    0.008 603    0         0  0.000000       0.000000   0.0
  0.05      0.010    0.004 600    0         0  0.000000       0.000000   0.0
  0.05      0.010    0.008 603    0         0  0.000000       0.000000   0.0
  0.05      0.020    0.004 593    0         0  0.000000       0.000000   0.0
  0.05      0.020    0.008 596    0         0  0.000000       0.000000   0.0
  0.05      0.050    0.004 598    3         7  0.005017       0.011706   3.0
  0.05      0.050    0.008 601    7        12  0.011647       0.019967   1.0
  0.10      0.005    0.004 603    0         0  0.000000       0.000000   0.0
  0.10      0.005    0.008 595    0         0  0.000000       0.000000   0.0
  0.10      0.010    0.004 602    0         0  0.000000       0.000000   0.0
  0.10      0.010    0.008 598    0         0  0.000000       0.000000   0.0
  0.10      0.020    0.004 602    0         0  0.000000       0.000000   0.0
  0.10      0.020    0.008 600    0         0  0.000000       0.000000   0.0
  0.10      0.050    0.004 596    1         4  0.001678       0.006711   1.0
  0.10      0.050    0.008 601    2         6  0.003328       0.009983   1.0
  0.18      0.005    0.004 602    0         0  0.000000       0.000000   0.0
  0.18      0.005    0.008 598    0         0  0.000000       0.000000   0.0
  0.18      0.010    0.004 601    0         0  0.000000       0.000000   0.0
  0.18      0.010    0.008 605    0         0  0.000000       0.000000   0.0
  0.18      0.020    0.004 598    0         0  0.000000       0.000000   0.0
  0.18      0.020    0.008 605    0         0  0.000000       0.000000   0.0
  0.18      0.050    0.004 599    0         1  0.000000       0.001669   0.0
  0.18      0.050    0.008 600    0         0  0.000000       0.000000   0.0
```

## Catalogue passers and vetting

        det   sid         ra        dec  bls_period    depth       snr  bycatch_A_nearest_as  bycatch_A_match2  bycatch_B_nearest_as  bycatch_B_match2  bycatch_C_nearest_as  bycatch_C_match2  pr903_passers_nearest_as  pr903_passers_match2
f5_n2_wfi04 12612 268.620489 -28.866456    0.064106 0.036951 16.115480            126.498652                 0            342.210684                 0            195.578431                 0                605.122040                     0
f5_n2_wfi04 15060 268.579429 -28.763246    0.092474 0.034316 14.200855            101.240231                 0            527.317865                 0            112.503039                 0                607.989478                     0
f4_n2_wfi04  8918 268.347498 -29.207211    0.053897 0.034011 13.343060             94.203093                 0            122.853936                 0            158.949145                 0                320.843734                     0
f0_n2_wfi04  1161 266.669898 -29.322244    0.048035 0.043067 13.244849             97.335254                 0            212.756480                 0            128.152225                 0                162.408407                     0
f0_n2_wfi16 45078 266.082509 -29.088398    0.034985 0.045082 12.942865             62.512199                 0            727.635912                 0            341.928025                 0               1102.845873                     0
f3_n2_wfi10 15160 267.957148 -29.371220    0.037396 0.054272 11.969197            122.274091                 0            260.724862                 0            126.439953                 0                393.773890                     0
f1_n2_wfi17 16549 267.230303 -29.836237    0.036624 0.035948 11.713783             28.934359                 0            477.204569                 0            218.352517                 0                236.314326                     0
f3_n2_wfi07 12154 268.284471 -29.695378    0.049024 0.050081 11.687480             29.027954                 0            560.726743                 0            143.459162                 0                649.178021                     0
f5_n2_wfi04  6385 268.625909 -28.771616    0.036548 0.048333 11.590230             72.862847                 0            532.913878                 0             94.685737                 0                734.836683                     0
f5_n2_wfi17 15115 268.130061 -28.417417    0.048843 0.042601 11.507956             17.579319                 0            346.634970                 0            226.509780                 0                549.202897                     0
f2_n2_wfi12  5518 267.791888 -29.400930    0.050931 0.046335 11.462295            174.756351                 0            177.282041                 0            232.781268                 0                233.185613                     0
f3_n2_wfi16 16183 267.547691 -29.303873    0.037140 0.043145 11.443420             48.110493                 0            411.322091                 0            172.615497                 0                905.000615                     0
f4_n2_wfi04 17512 268.399249 -29.201059    0.061914 0.047601 11.266455             85.553475                 0             76.576840                 0            188.783015                 0                480.319343                     0
f4_n2_wfi17 15310 267.903067 -28.868398    0.037950 0.022790 11.085527            158.360891                 0            246.420664                 0            151.811454                 0                246.420664                     0
f3_n2_wfi04 10462 268.210887 -29.499609    0.039358 0.035739 11.080253             25.425102                 0            210.343823                 0            331.731245                 0                347.869911                     0
f2_n2_wfi04 15291 267.857920 -29.896503    0.052424 0.044178 11.028477             65.205469                 0             65.205469                 0            138.484048                 0                331.885959                     0
f3_n2_wfi09  8332 268.457350 -29.425359    0.063842 0.031777 10.991608             66.769700                 0            299.190300                 0             65.162628                 0                481.253788                     0
f1_n2_wfi18  7554 267.264062 -29.718736    0.048446 0.053271 10.950604             28.551417                 0            239.036559                 0            135.339544                 0                147.518960                     0
f3_n2_wfi05  4817 268.249041 -29.458114    0.035274 0.047904 10.815998             18.054780                 0            216.783001                 0            466.762875                 0                182.548595                     0
f3_n2_wfi13 15394 267.777557 -29.325068    0.037525 0.045847 10.794189             90.593121                 0            216.772562                 0            406.354747                 0                485.066286                     0
f2_n2_wfi15 10281 267.699547 -29.461994    0.044123 0.044493 10.783399            157.269082                 0            222.376493                 0            126.395266                 0                428.194931                     0
f3_n2_wfi05  4418 268.275490 -29.439752    0.064219 0.025972 10.732160             75.105981                 0            142.289996                 0            437.066646                 0                105.396261                     0
f5_n2_wfi05 15502 268.677217 -28.722363    0.044471 0.028123 10.633364             65.730609                 0            304.913974                 0            333.420014                 0                765.360999                     0
f4_n2_wfi11  4631 268.243678 -28.820448    0.052487 0.047204 10.628157            106.987437                 0            100.520018                 0            229.880748                 0                424.167149                     0
f1_n2_wfi10  9303 267.379252 -30.104995    0.176629 0.038466 10.622738            224.656287                 0            546.155894                 0            223.285776                 0                321.803368                     0
f3_n2_wfi02 10091 268.133978 -29.357886    0.080944 0.040364 10.612419            102.469248                 0            234.851824                 0             44.414836                 0                413.792111                     0
f3_n2_wfi10 14121 267.875898 -29.375229    0.035103 0.038337 10.542963             85.076597                 0            229.967145                 0            203.304256                 0                273.849915                     0
f3_n2_wfi06 25903 268.337251 -29.319953    0.042783 0.037991 10.488626             71.787385                 0            280.987919                 0            147.083382                 0                265.974064                     0
f1_n2_wfi04  9368 267.689449 -30.188342    0.037869 0.032575 10.486545             41.842786                 0            160.897863                 0             46.361341                 0                273.250005                     0
f0_n2_wfi04 10739 266.757199 -29.364432    0.063351 0.034921 10.373308             90.075956                 0            133.486624                 0            176.668711                 0                392.335619                     0

(198 deduplicated passers in total; full table in tables.txt; top 30 by folded SNR shown.)

## Boundary with published searches

The eclipsing-binary BLS census PR 903 searched the same bulge night-2 series at depths >=10% (trigger >=8%, injections >=10%); this search claims only 0.5-5.5% depths (trigger at most 6%), disjoint by construction, and a position match to a PR903 passer is flagged known regardless. The M13 exoplanet transit search (PR 567/568) covered M13 target populations at periods >=2.4 h and did not search the bulge. The occulters search (PR 714) covered single 1-3 exposure dips without a periodic fold. Single-transit events and periods >0.20 d in a 5 h series are not searched here.

## Files

- findings/assets/roman-commissioning-bulge-small-depth-transit-search-limits/efficiency.webp — injection recovery figure
- findings/assets/roman-commissioning-bulge-small-depth-transit-search-limits/screen_plane.webp — screen plane: folded depth vs SNR for real/scrambled/inverted rows (claim band 0.5-5.5%, SNR 8)
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/01_bulge.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/02_inject.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/03_collect.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/04_pixelvet.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/05_catalogue.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/06_simbad.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/07_figures.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/08_inject_summary.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/09_entry.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/bls_lib.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/common.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/calcut.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/vizier_copy.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/run_queue.py
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/run_all.sh
- findings/code/roman-commissioning-bulge-small-depth-transit-search-limits/tables.txt — concatenated result tables

