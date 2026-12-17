---
id: roman-lmc-rr-lyrae-eight-filter-pl
name: RR Lyrae period-luminosity relations in all eight Roman WFI filters (LMC bar)
short_description: RR Lyrae brightness-period laws measured in all eight Roman filters, five of them for the first time
claim: 'Measurement: intensity-mean period-luminosity relations for 293 OGLE-confirmed LMC bar RR Lyrae in all eight Roman WFI filters (programs 1006/1008/1018), giving the first empirical slopes in F087, F106, F129, F158 and F184 (F146 -2.03 +/- 0.08, rms 0.10 mag) and an independent confirmation of the F213 RR Lyrae slopes of roman-lmc-leavitt.'
claim_type: measurement
kind: rr-lyrae-period-luminosity-relations
uat:
- RR Lyrae variable stars
- Large Magellanic Cloud
- Distance indicators
- Infrared photometry
moving: false
discoverer: Vishnu Balabhaskaran (@vishnu597)
discovered_date: '2026-12-17'
batch_count: 293
viewer: data-plot
images:
  figure: findings/assets/roman-lmc-rr-lyrae-eight-filter-pl/figure.webp
  figure_caption: PL relations of 293 OGLE-confirmed RR Lyrae in the eight Roman WFI filters (RRc fundamentalized), with fitted lines.
  survey: auto
  fov_arcsec: 36
coords:
  ra_deg: 80.3212
  dec_deg: -69.542
identifiers:
- Roman WFI programs 1006, 1008, 1018
- OGLE-IV LMC RR Lyrae
summary_rows:
- label: Stars (OGLE-confirmed)
  value: 293 (205 RRab, 88 RRc)
- label: F146 slope (1018, fundamentalized)
  value: -2.03 +/- 0.08
  dim: rms 0.10 mag; theory -1.94
- label: F213 slope (fundamentalized)
  value: -2.37 +/- 0.08
  dim: theory -2.23
- label: New-filter slopes F087/F106/F129/F158/F184
  value: -1.52 / -1.71 / -2.01 / -2.35 / -2.43
  dim: +/- 0.08-0.10
- label: RRab F213 vs roman-lmc-leavitt
  value: -2.47 +/- 0.18 vs -2.52 +/- 0.18
- label: Shuffled-period null
  value: slope 0.00 +/- 0.15-0.19, p < 0.002
viewer_data:
  plot:
    mode: scatter
    x_label: log P (RRc fundamentalized, +0.127)
    y_label: F146 intensity-mean AB mag (program 1018)
    invert_y: true
    series:
    - label: RRab (205)
      color: '#1d4ed8'
      style: points
      points:
      - - -0.3779
        - 19.8867
      - - -0.3657
        - 19.9339
      - - -0.319
        - 19.68
      - - -0.3286
        - 19.6985
      - - -0.3423
        - 19.6352
      - - -0.3197
        - 19.7962
      - - -0.3889
        - 20.0097
      - - -0.2397
        - 19.4356
      - - -0.2603
        - 19.5178
      - - -0.3491
        - 19.7598
      - - -0.3831
        - 19.9532
      - - -0.2971
        - 19.5906
      - - -0.2426
        - 19.5156
      - - -0.1108
        - 18.9993
      - - -0.2992
        - 19.6861
      - - -0.4123
        - 19.9156
      - - -0.3379
        - 19.6505
      - - -0.2739
        - 19.4397
      - - -0.2613
        - 19.5247
      - - -0.2734
        - 19.5897
      - - -0.2391
        - 19.4302
      - - -0.214
        - 19.3801
      - - -0.277
        - 19.533
      - - -0.3845
        - 19.8411
      - - -0.2387
        - 19.5131
      - - -0.2868
        - 19.848
      - - -0.1981
        - 19.3688
      - - -0.2809
        - 19.5437
      - - -0.2362
        - 19.3531
      - - -0.2228
        - 19.3006
      - - -0.2149
        - 19.3182
      - - -0.221
        - 19.3785
      - - -0.1834
        - 19.3642
      - - -0.1955
        - 19.3001
      - - -0.2642
        - 19.6045
      - - -0.2692
        - 19.5431
      - - -0.2707
        - 19.5695
      - - -0.2402
        - 19.4842
      - - -0.2683
        - 19.2437
      - - -0.2427
        - 19.3158
      - - -0.2002
        - 19.3054
      - - -0.321
        - 19.8545
      - - -0.2443
        - 19.4764
      - - -0.158
        - 19.31
      - - -0.2617
        - 19.5541
      - - -0.3766
        - 19.7574
      - - -0.2163
        - 19.4484
      - - -0.1602
        - 19.1504
      - - -0.1688
        - 19.2388
      - - -0.2185
        - 19.4093
      - - -0.261
        - 19.4467
      - - -0.3093
        - 19.5531
      - - -0.26
        - 19.5615
      - - -0.2422
        - 19.4553
      - - -0.3834
        - 19.9617
      - - -0.2649
        - 19.5401
      - - -0.2622
        - 19.5145
      - - -0.3194
        - 19.7112
      - - -0.2448
        - 19.513
      - - -0.2309
        - 19.3302
      - - -0.2964
        - 19.4994
      - - -0.2553
        - 19.5458
      - - -0.1977
        - 19.2569
      - - -0.2393
        - 19.7083
      - - -0.2422
        - 19.3137
      - - -0.3067
        - 19.6042
      - - -0.2591
        - 19.3914
      - - -0.2362
        - 19.4998
      - - -0.2588
        - 19.4277
      - - -0.2391
        - 19.4809
      - - -0.2322
        - 19.5203
      - - -0.2351
        - 19.5306
      - - -0.2527
        - 19.7081
      - - -0.1523
        - 19.4259
      - - -0.2471
        - 19.5256
      - - -0.2358
        - 19.4802
      - - -0.1991
        - 19.5379
      - - -0.2447
        - 19.4292
      - - -0.3477
        - 19.4133
      - - -0.2475
        - 19.5142
      - - -0.2632
        - 19.5239
      - - -0.1743
        - 19.5436
      - - -0.2335
        - 19.4274
      - - -0.2757
        - 19.6401
      - - -0.2492
        - 19.7573
      - - -0.2386
        - 19.5162
      - - -0.2307
        - 19.7752
      - - -0.2895
        - 19.5588
      - - -0.2334
        - 19.3075
      - - -0.2412
        - 19.6067
      - - -0.2462
        - 19.406
      - - -0.1496
        - 19.1279
      - - -0.2345
        - 19.44
      - - -0.2178
        - 19.4307
      - - -0.2428
        - 19.6273
      - - -0.1599
        - 19.4435
      - - -0.2383
        - 19.5428
      - - -0.2315
        - 19.6496
      - - -0.2431
        - 19.4227
      - - -0.3082
        - 19.8081
      - - -0.2381
        - 19.474
      - - -0.2537
        - 19.5688
      - - -0.2174
        - 19.6984
      - - -0.2643
        - 19.6324
      - - -0.2001
        - 19.3844
      - - -0.2049
        - 19.3441
      - - -0.2173
        - 19.443
      - - -0.2118
        - 19.4703
      - - -0.2122
        - 19.4216
      - - -0.2153
        - 19.3556
      - - -0.2314
        - 19.2771
      - - -0.2305
        - 19.4849
      - - -0.2911
        - 19.7345
      - - -0.1904
        - 19.3598
      - - -0.2215
        - 19.4544
      - - -0.3136
        - 19.6208
      - - -0.3
        - 19.5291
      - - -0.1896
        - 19.5198
      - - -0.2141
        - 19.5465
      - - -0.2171
        - 19.4734
      - - -0.2949
        - 19.4003
      - - -0.1235
        - 19.1683
      - - -0.1487
        - 19.2205
      - - -0.155
        - 19.1972
      - - -0.2333
        - 19.3674
      - - -0.2241
        - 19.4073
      - - -0.1798
        - 19.3903
      - - -0.2165
        - 19.3709
      - - -0.2355
        - 19.3946
      - - -0.2212
        - 19.5258
      - - -0.2219
        - 19.5246
      - - -0.2102
        - 19.3949
      - - -0.2731
        - 19.5488
      - - -0.2262
        - 19.3334
      - - -0.1763
        - 19.305
      - - -0.1659
        - 19.2137
      - - -0.2864
        - 19.3548
      - - -0.1592
        - 19.0663
      - - -0.2094
        - 19.4624
      - - -0.1694
        - 19.3277
      - - -0.2202
        - 19.4549
      - - -0.1124
        - 19.252
      - - -0.2035
        - 19.3668
      - - -0.2056
        - 19.4744
      - - -0.2066
        - 19.3747
      - - -0.1486
        - 19.4207
      - - -0.1916
        - 19.3407
      - - -0.2991
        - 19.6928
      - - -0.2788
        - 19.5177
      - - -0.2303
        - 19.5256
      - - -0.2301
        - 19.6936
      - - -0.2088
        - 19.3971
      - - -0.1829
        - 19.3428
      - - -0.1734
        - 19.3947
      - - -0.2218
        - 19.6413
      - - -0.2586
        - 19.4454
      - - -0.1281
        - 19.3898
      - - -0.2118
        - 19.3761
      - - -0.2276
        - 19.4602
      - - -0.2672
        - 19.4502
      - - -0.1688
        - 19.2734
      - - -0.1655
        - 19.3178
      - - -0.2099
        - 19.4098
      - - -0.1783
        - 19.3412
      - - -0.0781
        - 19.2058
      - - -0.2123
        - 19.5398
      - - -0.2009
        - 19.4575
      - - -0.221
        - 19.4804
      - - -0.2149
        - 19.4671
      - - -0.2191
        - 19.4492
      - - -0.3153
        - 19.5104
      - - -0.2341
        - 19.5749
      - - -0.1128
        - 19.31
      - - -0.2031
        - 19.3419
      - - -0.2182
        - 19.51
      - - -0.1615
        - 19.3484
      - - -0.1635
        - 19.8816
      - - -0.209
        - 19.5275
      - - -0.2062
        - 19.4037
      - - -0.0833
        - 19.0988
      - - -0.2066
        - 19.4189
      - - -0.1915
        - 19.3511
      - - -0.1989
        - 19.5399
      - - -0.1861
        - 19.303
      - - -0.2165
        - 19.4925
      - - -0.1825
        - 19.4541
      - - -0.2509
        - 19.3538
      - - -0.1904
        - 19.313
      - - -0.1853
        - 19.3813
      - - -0.1959
        - 19.4377
      - - -0.1957
        - 19.4538
      - - -0.2008
        - 19.3853
      - - -0.1967
        - 19.4377
      - - -0.1763
        - 19.2654
      - - -0.0863
        - 19.0421
      - - -0.1233
        - 19.3196
      - - -0.1976
        - 19.372
      - - -0.1922
        - 19.4203
      - - -0.2544
        - 19.2979
      - - -0.1947
        - 19.2824
      - - -0.1897
        - 19.5714
      - - -0.1914
        - 19.476
      - - -0.1326
        - 19.3499
      - - -0.1898
        - 19.3765
      - - -0.1885
        - 19.4067
    - label: RRc (88)
      color: '#dc2626'
      style: points
      points:
      - - -0.3553
        - 19.595
      - - -0.3616
        - 19.5634
      - - -0.3599
        - 19.6501
      - - -0.3002
        - 19.5769
      - - -0.3606
        - 19.5883
      - - -0.3846
        - 19.6479
      - - -0.3656
        - 19.6682
      - - -0.4173
        - 19.7788
      - - -0.4165
        - 19.8679
      - - -0.3863
        - 19.6736
      - - -0.3763
        - 19.7783
      - - -0.3512
        - 19.7094
      - - -0.2826
        - 19.4838
      - - -0.4032
        - 19.7842
      - - -0.3357
        - 19.4592
      - - -0.3776
        - 19.7843
      - - -0.2708
        - 19.457
      - - -0.3801
        - 19.7973
      - - -0.4325
        - 19.8968
      - - -0.4046
        - 19.7796
      - - -0.3575
        - 19.9415
      - - -0.2771
        - 19.4519
      - - -0.391
        - 19.782
      - - -0.2907
        - 19.5766
      - - -0.3818
        - 19.7901
      - - -0.4242
        - 19.7543
      - - -0.3469
        - 19.6833
      - - -0.3761
        - 19.752
      - - -0.2551
        - 19.5246
      - - -0.2897
        - 19.6235
      - - -0.3761
        - 19.8352
      - - -0.3526
        - 19.6736
      - - -0.3094
        - 19.5445
      - - -0.3397
        - 19.5999
      - - -0.371
        - 19.7269
      - - -0.3202
        - 19.7046
      - - -0.2781
        - 19.4666
      - - -0.34
        - 19.7069
      - - -0.3799
        - 19.8846
      - - -0.4191
        - 19.916
      - - -0.3294
        - 19.8396
      - - -0.358
        - 19.6513
      - - -0.3484
        - 19.6559
      - - -0.4008
        - 19.6222
      - - -0.3385
        - 19.5813
      - - -0.3616
        - 19.6729
      - - -0.3865
        - 19.6076
      - - -0.2783
        - 19.3874
      - - -0.3562
        - 19.7134
      - - -0.4439
        - 20.1665
      - - -0.351
        - 19.6807
      - - -0.4104
        - 20.116
      - - -0.3998
        - 19.9087
      - - -0.3138
        - 19.5968
      - - -0.3664
        - 19.7518
      - - -0.3511
        - 19.7004
      - - -0.3113
        - 19.5318
      - - -0.326
        - 19.7736
      - - -0.3435
        - 19.6952
      - - -0.3381
        - 19.7016
      - - -0.3469
        - 19.7168
      - - -0.3804
        - 19.7091
      - - -0.3293
        - 19.6909
      - - -0.3527
        - 19.6785
      - - -0.3459
        - 19.7282
      - - -0.4246
        - 19.7359
      - - -0.3128
        - 19.4768
      - - -0.3455
        - 19.6195
      - - -0.343
        - 19.7337
      - - -0.3406
        - 19.625
      - - -0.4171
        - 19.6602
      - - -0.246
        - 19.3675
      - - -0.419
        - 19.8765
      - - -0.348
        - 19.5955
      - - -0.4751
        - 19.9953
      - - -0.332
        - 19.5477
      - - -0.2683
        - 19.4755
      - - -0.3592
        - 19.5559
      - - -0.4346
        - 19.7685
      - - -0.4336
        - 19.899
      - - -0.433
        - 20.1249
      - - -0.3713
        - 19.8489
      - - -0.4529
        - 19.8289
      - - -0.4186
        - 19.7558
      - - -0.3348
        - 19.7228
      - - -0.4458
        - 19.8202
      - - -0.424
        - 19.781
      - - -0.3594
        - 19.5405
reproduce:
  command: python3 findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl3.py && python3 findings/code/roman-lmc-rr-lyrae-eight-filter-pl/controls.py
  files:
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/README.md
    label: Pipeline order and inputs
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/l4index.py
    label: Index public L4 catalogs (programs 1006/1008)
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/extract.py
    label: Extract per-epoch PSF photometry for target stars
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/fourier.py
    label: Fourier light-curve model
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/rrl2.py
    label: Roman-only period search and multi-band template fits
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/fetch_crossmatch.sh
    label: OGLE-IV (CfA VizieR mirror) and Gaia DR3 (ESA TAP) queries
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/xmatch.py
    label: Cross-match with OGLE-IV and Gaia DR3
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/compare.py
    label: Roman vs OGLE/Gaia period comparison
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/refit_ogle.py
    label: Refit at OGLE-IV periods
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl.py
    label: Robust PL fit helper
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl3.py
    label: Clean sample and PL fits (all filters, Wesenheit)
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/controls.py
    label: Shuffled-period null, split halves, cut sensitivity
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/figs2.py
    label: Figures
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/rrlyrae_catalog.csv
    label: 'Per-star table: periods, types, 8-filter means, amplitude ratios (325 stars)'
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl_relations.csv
    label: All PL fits (slopes, zero points, bootstrap errors, rms, N)
  - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/controls.txt
    label: Control-test output
  repo: null
  data_inputs: Public Roman WFI L4 per-exposure PSF catalogs, s3://stpubdata/roman/public/ programs 1006, 1008, 1018 (anonymous HTTPS); 1018 F146 light curves from the public Hugging Face dataset vishnu597/roman-wfi-lmc-timeseries-variables; OGLE-IV J/AcA/66/131 via vizier.cfa.harvard.edu; Gaia DR3 vari_rrlyrae via gea.esac.esa.int TAP
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope WFI commissioning (programs 1006, 1008, 1018), STScI/MAST
  measured_by: Vishnu Balabhaskaran (@vishnu597), analysis carried out with Claude (Anthropic)
  found_by: Vishnu Balabhaskaran (@vishnu597)
data:
  survey: NASA Roman Space Telescope WFI commissioning
  release: Public commissioning S3 archive (stpubdata.s3.amazonaws.com/roman/public/), early pipeline calibration (CRDS roman_0077.pmap)
  usage_rules: Public non-embargoed archival data; OGLE-IV and Gaia DR3 public catalogs
known_check:
  date: '2026-12-17'
  sources:
  - 'Skydex roman-lmc-leavitt (W. C. W. Fung, 2026-12-15): first Roman PL incl. 321 RR Lyrae in F062/F146/F213 from PID 1041, two random-phase epochs'
  - 'Skydex roman-lmc-rr-lyrae-search-limits (A. Cao et al., 2026-12-13): blind OGLE RR Lyrae period recovery in 1018'
  - 'Zenodo 10.5281/zenodo.25146633 (Cao et al.): F146 RR Lyrae periods only'
  - All 167 open Skydex PRs; Skydex findings code search
  - 'OpenAlex (stand-in for NASA ADS, unreachable): only theory, e.g. Marconi et al. 2026 A&A, arXiv:2610.34441'
  - arXiv:2612.19240 abstract (bulge catalog, no RR Lyrae)
  - Hugging Face datasets; NASA/news coverage of the Roman LMC images
  result: Roman RR Lyrae PL in F062/F146/F213 already reported (roman-lmc-leavitt). No earlier RR Lyrae PL found in F087, F106, F129, F158, F184, from full-light-curve means, with 8-band amplitude ratios, or compared with Marconi et al. 2026. NASA ADS and the full text of arXiv:2612.19240 could not be checked.
reported_to: not yet
---

## Plain-language summary
RR Lyrae stars pulse about once a day, and slower ones are brighter, so their periods give distances. Using public commissioning images of the Large Magellanic Cloud, we measured this period-brightness law in all eight of NASA Roman's filters, five of them for the first time with real data.

## Introduction
Theory predicts RR Lyrae period-luminosity (PL) relations in the Roman filters (Marconi et al. 2026), and roman-lmc-leavitt (Fung, 2026-12-15) gave the first Roman relations in F062, F146 and F213 from two random-phase epochs. Here we add the other five filters and use intensity means from full light curves.

## Methods
We fitted 4-harmonic Fourier light curves to about 860 F146 epochs per star (program 1018) plus programs 1006/1008, matched stars to OGLE-IV within 1" and adopted OGLE periods and types; other filters use each star's F146 template scaled to about 50 program-1006 epochs per filter. PL fits use 3-sigma clipping and 500 bootstrap resamples on 293 OGLE-confirmed stars, RRc fundamentalized. Controls: shuffled periods, split halves by detector and RA, cut-sensitivity scans and an OGLE period check (272 of 319 Roman-only periods within 1%).

## Results
| Filter | F062 | F087 | F106 | F129 | F146 | F158 | F184 | F213 |
|---|---|---|---|---|---|---|---|---|
| Slope | -0.88 | -1.52 | -1.71 | -2.01 | -2.03 | -2.35 | -2.43 | -2.37 |
| +/- | 0.14 | 0.10 | 0.10 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 |
| rms (mag) | 0.19 | 0.12 | 0.12 | 0.10 | 0.10 | 0.09 | 0.10 | 0.09 |

From F106 to F213 the slopes agree with the Marconi et al. 2026 predictions within about 2.5 sigma; the optical slopes are shallower. Wesenheit W = F146 - 0.760 (F087 - F146) gives -2.40 +/- 0.07 (rms 0.09). RRab amplitude ratios relative to F146 run from 1.79 (F062) to 0.66 (F213). Our RRab F213 slope, -2.47 +/- 0.18, independently confirms the -2.52 +/- 0.18 of roman-lmc-leavitt from different programs and photometry.

## Discussion
The quality cuts were set after inspecting the data; varying them moves slopes by about 0.1, comparable to the statistical errors, and the two detector halves differ by 2 sigma in F146, possibly from early calibration or crowding. About 40% of the OGLE RR Lyrae in the field pass the cuts, favouring uncrowded stars, and zero points use early calibration. The decisive test is a repeat with reprocessed Roman calibration and more epochs per filter.
