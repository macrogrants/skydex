---
id: gaia-dr4-rotating-wd-8065408
name: GALEX J165601.7+464904 (Gaia DR4 1407625194248065408)
short_description: Uncataloged 35.355-min rapidly rotating cool spotted/magnetic DC white dwarf (122 pc) across
  16.4 yr
subtitle: 35.355-min rapidly rotating cool (~7,000 K) spotted/magnetic DC white dwarf · Gaia DR4 + ZTF DR23 + PS1
  DR2 + BOSS
claim: 'Uncataloged 35.354796-minute (2,121.29 s) rotation period on the cool (Teff ~ 6,821-7,390 K, M ~ 0.57-0.71
  Msun), 122.3 pc featureless DC white dwarf GALEX J165601.7+464904 (Gaia DR4 1407625194248065408 / WDJ165601.73+464904.51;
  G = 19.01, M_G = 13.57, BP-RP = +0.61, RUWE = 0.98, 0 Gaia neighbors within 30"). Independently recovered as the
  #1 un-windowed 1-300 c/d Lomb-Scargle peak in ZTF DR23 (3,738 epochs, 16.6 sigma, FAP = 6.5e-60) and Gaia DR4
  (13.9 sigma, FAP = 1.1e-14) and phase-locked across 16.37 years (243,472 cycles, combined FAP = 2.5e-107) with
  TAI-corrected Pan-STARRS1 DR2 (5.4 sigma). A strong 4.1 sigma second harmonic (ZTF A2 = 0.61 +/- 0.15%, A2/A1
  = 0.25; zg A2/A1 = 0.29), 3.0 sigma blue-stronger chromaticity (zg = 3.22% vs zr = 2.17%, ratio 1.49 +/- 0.19),
  an ellipsoidal tidal amplitude ceiling 1,870x below the observed signal, and the archival BOSS 6319-56452-0234
  featureless DC spectrum (also refuting erroneous SDSS/NED QSO z = 3.72 / 2.283 pipeline labels) establish this
  as a rapidly rotating cool spotted/magnetic DC WD.'
claim_type: new discovery
status: candidate
kind: variable-white-dwarf
moving: false
known_host: true
discoverer: Parker Tenney (@parker-spec)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 254.007206
  dec_deg: 46.817831
  epoch_mjd: 57980.2815
identifiers:
- Gaia DR4 1407625194248065408
- Gaia DR3 1407625194248065408
- GALEX J165601.7+464904
- WDJ165601.73+464904.51
- SDSS J165601.72+464904.4
images:
  cutout: findings/assets/gaia-dr4-rotating-wd-8065408/cutout.webp
  cutout_label: PAN-STARRS1 COLOR (gri · N up, E left)
  fov_arcsec: 36.0
  blink_surveys:
  - ps1
  - dss2
  - unwise
  figure: findings/assets/gaia-dr4-rotating-wd-8065408/summary_diagnostic.webp
summary_rows:
- label: spin period
  value: 35.354796 min
  dim: P = 0.0245519414 +/- 4.28e-9 d · 243,472 cycles (16.4 yr) · FAP = 2.5e-107
- label: waveform
  value: 3.22% zg · 2.17% zr · 4.1σ 2f
  dim: 3.0σ blue-stronger (zg/zr = 1.49 +/- 0.19) · non-sinusoidal A2/A1 = 0.25-0.29
- label: host WD
  value: ~7,000 K · 0.57-0.71 Msun DC
  dim: G = 19.01 · M_G = 13.57 · 122.3 pc · RUWE 0.98 · 0 neighbors in 30"
- label: binary veto
  value: Ellipsoidal 1,870x too small
  dim: A_ell,max = 0.00134% (2P) / 0.00537% (1P) · too cool for irradiation/ZZ Ceti
- label: instruments
  value: Gaia DR4 + ZTF DR23 + PS1 + BOSS
  dim: ZTF 16.6σ (3,738) · Gaia 13.9σ (76) · PS1 TAI 5.4σ (72) · BOSS DC spec
- label: novelty
  value: 0 prior period reports
  dim: Clear across 38 WD papers, 19+ VizieR catalogs, VSX, DR4, arXiv & Skydex
viewer_data:
  export_pill: Rotating DC WD · P_spin = 35.355 min · ~7,000 K 122 pc · Gaia DR4 + ZTF DR23 + PS1 DR2
  plot:
    mode: phase
    x_label: Rotation Phase (P_spin = 0.02455194 d, T0 = BJD_TDB 2457980.7815)
    y_label: Normalized Brightness (%)
    y_suffix: '%'
    x_min: -0.5
    x_max: 0.5
    y_min: 88.0
    y_max: 112.0
    y_ref: 100.0
    legend_pos: bottom-left
    series:
    - label: Gaia DR4 G
      color: '#1d4ed8'
      style: points
      points:
      - - -0.04757
        - 97.459
      - - -0.03326
        - 97.306
      - - -0.17974
        - 101.686
      - - -0.25993
        - 100.642
      - - 0.00671
        - 99.079
      - - 0.02114
        - 95.328
      - - 0.14068
        - 97.773
      - - -0.01953
        - 96.254
      - - -0.00404
        - 97.53
      - - -0.14055
        - 98.071
      - - 0.21488
        - 101.676
      - - -0.35889
        - 101.48
      - - -0.34471
        - 100.42
      - - 0.01708
        - 97.315
      - - -0.02059
        - 98.896
      - - 0.4906
        - 101.892
      - - -0.49388
        - 102.391
      - - -0.16055
        - 96.192
      - - -0.09737
        - 95.328
      - - -0.08294
        - 96.921
      - - -0.23886
        - 99.353
      - - -0.22333
        - 99.508
      - - -0.43677
        - 101.023
      - - 0.04665
        - 94.794
      - - 0.06095
        - 98.134
      - - -0.16382
        - 96.512
      - - 0.02239
        - 96.663
      - - 0.03657
        - 96.467
      - - 0.09433
        - 99.28
      - - 0.10855
        - 97.908
      - - -0.48276
        - 101.723
      - - 0.00789
        - 97.791
      - - -0.01948
        - 97.145
      - - -0.08745
        - 97.064
      - - -0.07392
        - 98.188
      - - 0.11621
        - 95.821
      - - -0.46355
        - 104.805
      - - -0.34533
        - 100.051
      - - -0.2371
        - 100.161
      - - 0.38279
        - 101.219
      - - 0.1099
        - 93.778
      - - -0.09454
        - 99.106
      - - 0.21301
        - 100.689
      - - 0.22617
        - 99.71
      - - -0.2983
        - 100.355
      - - -0.28391
        - 99.949
      - - -0.20216
        - 98.324
      - - -0.43994
        - 101.798
      - - -0.26498
        - 101.676
      - - 0.39438
        - 101.751
      - - -0.28697
        - 103.49
      - - -0.41133
        - 101.77
      - - -0.39715
        - 103.767
      - - -0.47832
        - 102.542
      - - -0.46414
        - 100.401
      - - -0.26441
        - 100.791
      - - 0.41429
        - 100.457
      - - 0.42949
        - 101.901
      - - 0.0491
        - 97.127
      - - 0.06349
        - 104.747
      - - -0.45041
        - 100.995
      - - -0.0548
        - 98.851
      - - -0.04038
        - 101.611
      - - -0.38519
        - 103.081
      - - -0.3708
        - 101.107
      - - 0.36652
        - 100.207
      - - 0.38201
        - 103.93
      - - -0.19665
        - 99.802
      - - -0.49139
        - 101.986
      - - -0.47717
        - 100.522
      - - -0.22784
        - 99.38
      - - -0.21362
        - 99.261
      - - -0.1458
        - 104.131
      - - -0.37595
        - 101.302
      - - 0.35966
        - 103.376
      - - -0.24014
        - 99.738
    - label: ZTF DR23 (clean)
      color: '#dc2626'
      style: points
      points:
      - - 0.18802
        - 97.468
      - - 0.28825
        - 105.254
      - - -0.32203
        - 109.961
      - - 0.21733
        - 98.288
      - - -0.14205
        - 105.124
      - - 0.49488
        - 103.595
      - - -0.1015
        - 106.994
      - - -0.41226
        - 108.104
      - - 0.19403
        - 91.618
      - - 0.00644
        - 89.17
      - - -0.21634
        - 104.016
      - - 0.24246
        - 100.661
      - - -0.17502
        - 103.882
      - - 0.30344
        - 106.689
      - - 0.24251
        - 106.243
      - - 0.41938
        - 113.674
      - - -0.46352
        - 99.161
      - - 0.13079
        - 101.153
      - - 0.47309
        - 102.259
      - - 0.2274
        - 105.633
      - - -0.21261
        - 98.442
      - - -0.24425
        - 92.619
      - - -0.31059
        - 101.836
      - - 0.35962
        - 112.829
      - - -0.46241
        - 99.848
      - - -0.33211
        - 103.676
      - - -0.49781
        - 104.462
      - - -0.49533
        - 109.522
      - - -0.34427
        - 104.824
      - - -0.01822
        - 104.872
      - - 0.20827
        - 109.365
      - - 0.48445
        - 106.248
      - - -0.35444
        - 90.444
      - - -0.29502
        - 110.174
      - - 0.06116
        - 106.891
      - - 0.28011
        - 105.92
      - - -0.45729
        - 107.305
      - - 0.16011
        - 105.41
      - - -0.31472
        - 107.108
      - - -0.26695
        - 103.257
      - - -0.42771
        - 110.846
      - - -0.06971
        - 98.089
      - - -0.43849
        - 107.305
      - - -0.30361
        - 95.495
      - - -0.14795
        - 100.028
      - - 0.49722
        - 104.486
      - - -0.43021
        - 100.605
      - - -0.25232
        - 99.573
      - - 0.0796
        - 102.523
      - - 0.36434
        - 107.8
      - - -0.43376
        - 104.117
      - - 0.31489
        - 106.93
      - - 0.43436
        - 99.719
      - - -0.13005
        - 108.738
      - - -0.09352
        - 104.16
      - - 0.1386
        - 101.508
      - - 0.45721
        - 97.99
      - - -0.48689
        - 92.559
      - - -0.41339
        - 104.983
      - - 0.4612
        - 108.223
      - - 0.48027
        - 102.089
      - - -0.36898
        - 109.799
      - - 0.3492
        - 101.63
      - - -0.38119
        - 111.594
      - - -0.29552
        - 107.31
      - - 0.22258
        - 100.559
      - - -0.30468
        - 102.825
      - - 0.18003
        - 107.513
      - - 0.31188
        - 107.201
      - - 0.27501
        - 114.762
      - - 0.06119
        - 96.166
      - - -0.11791
        - 93.622
      - - 0.15967
        - 100.374
      - - -0.16051
        - 100.485
      - - -0.38212
        - 104.94
      - - 0.03596
        - 103.638
      - - -0.22681
        - 102.099
      - - -0.0272
        - 92.619
      - - -0.15504
        - 103.3
      - - 0.48526
        - 103.538
      - - -0.26576
        - 105.269
      - - -0.06053
        - 106.768
      - - 0.05925
        - 95.135
      - - -0.11601
        - 95.161
      - - -0.46574
        - 93.821
      - - 0.46747
        - 104.94
      - - -0.2331
        - 106.409
      - - -0.40186
        - 92.024
      - - 0.49049
        - 102.438
      - - 0.363
        - 105.259
      - - 0.06486
        - 102.693
      - - 0.3988
        - 98.596
      - - 0.06104
        - 96.024
      - - 0.44705
        - 99.784
      - - 0.1734
        - 98.56
      - - 0.4869
        - 101.209
      - - 0.31148
        - 103.195
      - - 0.33362
        - 101.639
      - - -0.2576
        - 91.795
      - - 0.08279
        - 101.733
      - - -0.33352
        - 97.818
      - - -0.1137
        - 92.576
      - - -0.17841
        - 100.291
      - - 0.39675
        - 92.687
      - - 0.34939
        - 104.141
      - - 0.27147
        - 91.416
      - - -0.30473
        - 101.125
      - - 0.22897
        - 95.46
      - - -0.49241
        - 106.97
      - - 0.16957
        - 108.803
      - - 0.03022
        - 104.083
      - - 0.42819
        - 97.764
      - - -0.39664
        - 105.521
      - - -0.365
        - 112.305
      - - -0.29203
        - 98.642
      - - -0.08793
        - 92.987
      - - -0.12126
        - 93.899
      - - -0.21481
        - 102.362
      - - -0.41281
        - 103.681
      - - 0.49401
        - 99.499
      - - 0.29864
        - 97.99
      - - 0.23662
        - 92.397
      - - 0.27772
        - 100.097
      - - 0.20459
        - 104.689
      - - 0.22352
        - 92.551
      - - -0.40165
        - 103.481
      - - -0.41366
        - 100.753
      - - -0.12442
        - 96.904
      - - 0.21429
        - 106.719
      - - 0.44767
        - 96.841
      - - 0.31726
        - 102.655
      - - -0.47685
        - 99.197
      - - -0.06907
        - 96.868
      - - 0.01984
        - 93.313
      - - 0.44837
        - 111.476
      - - -0.3128
        - 100.088
      - - 0.23207
        - 96.051
      - - 0.23174
        - 93.769
      - - 0.41463
        - 96.993
      - - -0.44341
        - 102.424
      - - -0.4527
        - 106.463
      - - 0.47631
        - 97.935
      - - -0.30081
        - 97.89
      - - -0.06077
        - 91.888
      - - 0.13622
        - 95.662
      - - 0.06421
        - 101.864
      - - -0.34963
        - 94.254
      - - -0.27623
        - 96.378
      - - -0.35401
        - 94.82
      - - 0.30955
        - 109.219
      - - 0.48668
        - 107.275
      - - -0.31043
        - 103.829
      - - -0.25751
        - 94.419
      - - -0.37719
        - 98.008
      - - 0.41053
        - 99.885
      - - -0.08028
        - 100.791
      - - -0.10228
        - 110.897
      - - 0.19073
        - 104.126
      - - -0.39538
        - 110.79
      - - -0.27747
        - 107.453
      - - -0.06177
        - 98.288
      - - -0.32743
        - 98.215
      - - -0.39336
        - 104.083
      - - 0.15004
        - 95.389
      - - 0.43682
        - 101.116
      - - 0.4005
        - 98.026
      - - -0.05379
        - 95.152
      - - -0.04224
        - 101.386
      - - 0.27041
        - 98.587
      - - -0.28937
        - 97.683
      - - 0.14587
        - 94.063
      - - 0.13992
        - 95.953
      - - 0.15712
        - 103.743
      - - 0.37629
        - 97.243
      - - 0.25487
        - 103.348
      - - 0.483
        - 106.468
      - - -0.43659
        - 91.18
      - - -0.18684
        - 94.28
      - - -0.23771
        - 93.407
      - - -0.0804
        - 102.948
      - - 0.199
        - 99.307
      - - -0.44014
        - 104.174
      - - -0.47059
        - 104.616
      - - 0.45803
        - 106.13
      - - -0.05011
        - 99.784
      - - -0.47737
        - 93.64
      - - -0.46305
        - 113.021
      - - -0.4383
        - 102.778
      - - 0.23816
        - 99.71
      - - -0.37271
        - 108.138
      - - 0.12145
        - 88.957
      - - -0.04811
        - 96.556
      - - -0.28203
        - 99.729
      - - 0.10908
        - 101.097
      - - -0.09148
        - 102.523
      - - 0.46985
        - 93.175
      - - -0.32007
        - 95.284
      - - -0.20932
        - 97.297
      - - -0.15386
        - 92.363
      - - -0.11901
        - 93.933
      - - 0.47091
        - 97.342
      - - -0.34882
        - 101.733
      - - -0.33809
        - 94.063
      - - -0.15529
        - 106.606
      - - 0.1809
        - 95.486
      - - -0.382
        - 99.554
      - - -0.04726
        - 94.567
      - - 0.19503
        - 104.698
      - - 0.19934
        - 99.674
      - - -0.3098
        - 105.395
      - - -0.40776
        - 102.778
      - - 0.17563
        - 94.506
      - - 0.04504
        - 99.857
      - - -0.29571
        - 102.598
      - - -0.27921
        - 103.519
      - - -0.38516
        - 104.616
      - - -0.0227
        - 108.089
      - - -0.05036
        - 94.402
      - - 0.09817
        - 96.663
      - - -0.29295
        - 102.551
      - - 0.1113
        - 99.867
      - - 0.13366
        - 89.979
      - - 0.11631
        - 93.399
      - - 0.01994
        - 97.665
      - - 0.40678
        - 103.557
      - - 0.27432
        - 100.097
      - - 0.45139
        - 102.57
      - - 0.47103
        - 97.118
      - - -0.27916
        - 103.367
      - - -0.27705
        - 106.571
      - - -0.42146
        - 98.243
      - - -0.29512
        - 93.493
      - - -0.30503
        - 108.308
      - - -0.21617
        - 101.06
      - - 0.3894
        - 102.4
      - - -0.31337
        - 101.256
      - - -0.3534
        - 103.005
      - - 0.09884
        - 91.079
      - - 0.26703
        - 108.074
      - - -0.15753
        - 108.778
    - label: PS1 DR2 (TAI)
      color: '#d97706'
      style: points
      points:
      - - 0.10193
        - 92.791
      - - -0.36952
        - 97.808
      - - 0.25557
        - 95.305
      - - 0.26134
        - 93.972
      - - -0.35348
        - 100.0
      - - 0.21709
        - 95.288
      - - 0.4545
        - 103.2
      - - -0.30547
        - 100.0
      - - -0.0213
        - 94.797
      - - 0.4636
        - 95.227
      - - -0.30884
        - 101.082
      - - -0.12299
        - 93.705
      - - 0.1288
        - 94.489
      - - 0.38242
        - 101.179
      - - -0.35491
        - 100.488
      - - -0.49551
        - 102.172
      - - -0.0298
        - 93.682
      - - -0.31316
        - 100.836
      - - 0.24585
        - 95.43
      - - -0.27989
        - 100.14
      - - 0.33857
        - 102.255
      - - -0.21027
        - 98.903
      - - 0.27523
        - 87.36
      - - -0.29279
        - 92.311
      - - -0.01353
        - 102.463
      - - 0.34876
        - 102.303
      - - -0.41922
        - 100.0
      - - -0.02512
        - 95.028
      - - 0.44022
        - 99.077
      - - -0.12714
        - 98.12
      - - 0.3635
        - 100.472
      - - 0.48704
        - 101.606
      - - -0.07068
        - 101.153
      - - -0.30023
        - 104.049
      - - 0.07901
        - 101.707
      - - -0.20043
        - 106.728
      - - 0.28507
        - 112.374
      - - 0.37005
        - 105.368
      - - -0.1317
        - 98.936
      - - 0.47521
        - 93.698
      - - -0.47986
        - 95.494
      - - -0.02597
        - 95.913
      - - 0.42649
        - 102.236
      - - -0.11502
        - 95.722
      - - 0.34397
        - 102.743
      - - -0.2256
        - 96.638
      - - 0.19173
        - 94.727
      - - -0.28334
        - 95.337
      - - -0.22462
        - 100.466
      - - -0.0837
        - 100.0
      - - 0.48552
        - 99.681
      - - -0.06267
        - 104.629
      - - -0.21704
        - 100.739
      - - 0.19817
        - 101.118
      - - -0.31036
        - 98.752
      - - 0.10374
        - 95.751
      - - -0.46348
        - 100.565
      - - -0.02038
        - 100.167
      - - 0.48602
        - 101.195
      - - 0.13572
        - 94.993
      - - -0.46973
        - 97.298
      - - 0.37712
        - 101.947
      - - 0.35469
        - 103.237
      - - -0.21353
        - 103.332
      - - -0.02801
        - 100.836
      - - -0.04466
        - 96.818
      - - 0.47888
        - 103.258
      - - 0.03435
        - 99.599
      - - 0.33392
        - 99.86
      - - -0.17239
        - 102.502
      - - -0.18206
        - 99.085
reproduce:
  command: python3 findings/code/gaia-dr4-rotating-wd-8065408/reproduce.py
  files:
  - path: findings/code/gaia-dr4-rotating-wd-8065408/reproduce.py
    label: Standalone offline verifier (1-300 c/d LS, 16.4-yr PS1-TAI/Gaia/ZTF timing, 2f chromaticity, BOSS DC check)
  - path: findings/code/gaia-dr4-rotating-wd-8065408/gaia_dr4_epoch_phot.csv
    label: 76 Gaia DR4 G/BP/RP epoch photometry transits
  - path: findings/code/gaia-dr4-rotating-wd-8065408/ztf_clean_phot.csv
    label: 3,738 clean ZTF DR23 zg/zr/zi epochs
  - path: findings/code/gaia-dr4-rotating-wd-8065408/ps1_dr2_phot.csv
    label: 72 clean Pan-STARRS1 DR2 TAI-corrected detections
  - path: findings/code/gaia-dr4-rotating-wd-8065408/boss_spectrum.csv
    label: Archival SDSS BOSS 6319-56452-0234 featureless DC spectrum (4A binned)
credit:
  observed_by: ESA Gaia DR4, Palomar ZTF DR23, Pan-STARRS1 DR2, SDSS BOSS
  measured_by: Parker Tenney (@parker-spec)
  found_by: Parker Tenney (@parker-spec)
data:
  survey: Gaia DR4 + ZTF DR23 + Pan-STARRS1 DR2 + SDSS BOSS
  release: Gaia DR4 / ZTF DR23 / PS1 DR2 / SDSS DR18
  usage_rules: public archive
known_check:
  date: '2026-12-10'
  sources:
  - AAVSO VSX
  - SIMBAD (TAP + full bibcodes)
  - VizieR (19+ WD & variability catalogs incl. Kepler+19, Gentile Fusillo+21, Torres+23, Vincent+24, Jestin+26)
  - ESA Gaia DR4 variability, NSS & spurious_signal tables
  - 38 landmark 2021-2026 rotating/magnetic/binary WD papers
  - arXiv & Zenodo live sweep through Dec 2026
  - Live Skydex dedup (189 findings + 153 PRs)
  result: 0 prior period or variability reports across all checked catalogs, 38 WD papers, Dec 2026 preprints, and
    live Skydex; host confirmed as cool featureless DC WD (refuting SDSS/NED QSO z=3.72/2.283 pipeline errors).
reported_to: "not yet"
---

# gaia-dr4-rotating-wd-8065408 — GALEX J165601.7+464904 (Gaia DR4 1407625194248065408)

## Headline Discovery
**GALEX J165601.7+464904** (`Gaia DR4 1407625194248065408` / `WDJ165601.73+464904.51` / `SDSS J165601.72+464904.4`) is an isolated, nearby (`d = 122.3 ± 1.8 pc`), cool (`T_eff ≈ 6,821–7,390 K`, `M ≈ 0.57–0.71 M☉`) featureless `DC` white dwarf (`G = 19.01`, `M_G = 13.57`, `BP - RP = +0.61`). **We discover a strictly phase-coherent, previously unreported `P_spin = 35.3547957 ± 0.0000062 min` (`2,121.288 s`) non-sinusoidal photometric modulation (`2.5–3.2%` semi-amplitude; `~5–6%` peak-to-peak) locked across `16.37 years` (`243,472` cycles) in Pan-STARRS1 DR2, ESA Gaia DR4, and Palomar ZTF DR23.**

Its strong **`4.1σ` second harmonic (`A2/A1 = 0.25–0.29`)**, **`3.0σ` blue-stronger chromaticity (`zg / zr = 1.49 ± 0.19`)**, cool featureless `DC` BOSS spectrum, and `1,870×` ellipsoidal-tide amplitude deficit decisively rule out an ellipsoidal binary or stellar pulsation, identifying a rapidly rotating cool spotted/magnetic `DC` white dwarf.

## Multi-Survey Photometric Confirmation (16.37-Year Phase Lock)
Every number below is computed offline by `code/reproduce.py` directly from the bundled archival CSV tables:

- **Un-Windowed 1–300 c/d Lomb-Scargle Periodogram (Independent #1 Peak in Two Observatories):**
  - **ZTF DR23 (`N = 3,738` clean `catflags == 0` epochs, 2018–2025):** #1 global peak at `f = 40.729994 c/d` (`P = 35.35478 min`), LS power `= 0.0784`, **`FAP = 6.45 × 10⁻⁶⁰`**.
  - **ESA Gaia DR4 (`N = 76` epochs, 2014–2020):** #1 global peak at `f = 40.729971 c/d` (`P = 35.35480 min`), LS power `= 0.7290`, **`FAP = 1.15 × 10⁻¹⁴`**.
  - **Daily Alias Ladder Veto (`f + k · 1.0027379 c/d`, combined standardized LS):** `k = -2: 0.0162`, `k = -1: 0.0555`, **`k = 0 (true): 0.1264` (`FAP = 2.48 × 10⁻¹⁰⁷`)**, `k = +1: 0.0374`, `k = +2: 0.0207` — true peak exceeds the strongest sidereal alias by **`2.28×`** in power.
- **Joint 16.37-Year Timing Ephemeris (Pan-STARRS1 `TAI → TDB` Corrected + Gaia DR4 + ZTF DR23):**
  - **Pan-STARRS1 `obsTime` Timestamp Audit:** Converting MAST PS1 DR2 `obsTime` properly with `Time(mjd, format="mjd", scale="tai").tdb` removes a **`+34.0 s` (`+0.0160` cycle)** UTC-vs-TAI systematic offset.
  - **Linear Ephemeris (`BJD_TDB`, baseline `5,977.70 d = 16.37 yr`, `243,472` cycles):**
    - `f = 40.72997658 ± 0.00000711 c/d`
    - **`P_spin = 0.0245519414 ± 4.28 × 10⁻⁹ d` (`35.3547957 ± 0.0000062 min`)**
    - `T0_mid (minimum) = BJD_TDB 2457980.781455` (`T0_first = BJD_TDB 2454991.926311`)
  - **Quadratic `Pdot` Constraint:** `Pdot = (+3.07 ± 4.98) × 10⁻¹² s/s` (`3σ` allowed: `[-1.19, +1.80] × 10⁻¹¹ s/s`), consistent with constant rotation.
- **Per-Survey & Multi-Band `1f + 2f` Harmonic Fits (Phase relative to `T0_mid`):**
  | Dataset / Filter | Epochs (`N`) | Fundamental `A1` (`1f`) | `A1` SNR | 2nd Harmonic `A2` (`2f`) | `A2` SNR (`A2/A1`) | Min Phase `φ` |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | **Pan-STARRS1 DR2 (`grizy`, TAI)** | `72` | `2.33 ± 0.43%` *(1f-only: `2.19 ± 0.45%`)* | **`5.40σ`** *(`4.93σ`)* | `1.44 ± 0.48%` | `3.03σ` (`0.62`) | `+0.0275` |
  | **ESA Gaia DR4 (`G`)** | `76` | `2.83 ± 0.20%` | **`13.87σ`** | `0.51 ± 0.22%` | `2.29σ` (`0.18`) | `-0.0270` |
  | **Palomar ZTF DR23 (all clean)** | `3,738` | `2.51 ± 0.15%` | **`16.61σ`** | **`0.61 ± 0.15%`** | **`4.08σ` (`0.25`)** | `+0.0062` |
  | ZTF `zg` (`~4750 Å`) | `1,398` | **`3.22 ± 0.29%`** | **`11.23σ`** | **`0.94 ± 0.29%`** | **`3.26σ` (`0.29`)** | `+0.0054` |
  | ZTF `zr` (`~6370 Å`) | `1,860` | **`2.17 ± 0.20%`** | **`10.65σ`** | `0.56 ± 0.20%` | `2.76σ` (`0.26`) | `+0.0085` |
  | ZTF `zi` (`~7900 Å`) | `480` | `2.45 ± 0.38%` | **`6.42σ`** | `0.27 ± 0.39%` | `0.69σ` (`0.11`) | `-0.0016` |
- **Coherence & Subharmonic Checks:**
  - **Split-Half Recovery:** First half `A1 = 2.65 ± 0.14% (18.8σ, φ = -0.0071)`, second half `A1 = 2.60 ± 0.21% (12.5σ, φ = -0.0032)`.
  - **Odd-vs-Even & `2P` Subharmonic:** Odd `2.75 ± 0.16%` vs Even `2.43 ± 0.17%` (`Δ = 1.35σ`); ZTF `2P` subharmonic `A_0.5f = 0.19 ± 0.15% (1.29σ)`.
- **Honest Gaia DR4 `BP`/`RP` Faint-Star Audit (`G = 19.01`):** At `G = 19.01`, individual Gaia `BP` (`N = 56`, `MAD = 0.120 mag`, `max|Δm| = 3.30 mag`) and `RP` (`N = 51`, `MAD = 0.256 mag`, `max|Δm| = 2.70 mag`) epoch magnitudes contain severe faint-star photometric outliers: unclipped harmonic fits give only `1.48σ` (`BP`) and `1.94σ` (`RP`), and even after `3σ`-MAD clipping (`N = 53` `BP`, `N = 44` `RP`), `BP` is a marginal **`2.23σ`** (`4.72 ± 2.11%`, `φ = +0.031`) and `RP` is **`0.41σ`** (`2.34 ± 5.75%`). Accordingly, we do **not** claim high-significance Gaia `BP`/`RP` detections; all chromaticity conclusions rely strictly on the 3,738-epoch ZTF `zg/zr/zi` dataset (`11.2σ / 10.7σ / 6.4σ`).

## Archival BOSS Spectroscopy (`DC` White Dwarf, Refuting False QSO Redshifts)
Bundled in `code/boss_spectrum.csv` (4 Å inverse-variance binned `3650–9200 Å`) is the archival SDSS BOSS spectrum **`6319-56452-0234`** (`S/N_median = 14.5`, `S/N_g = 16.3`):
- **Featureless Cool `DC` Continuum:** Smooth continuum (`F_4500 = 11.55`, `F_7500 = 5.24`, `F_8500 = 3.92 × 10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹`) with **zero Balmer, He I, C2 Swan, M-dwarf TiO, CV emission, or quasar broad lines**: `Hα 6563 = +0.81 ± 1.12%` (`EW = -0.33 Å`), `Hβ 4861 = +1.71 ± 0.91%`, `Hγ 4340 = -0.36 ± 0.91%`, `He I 5876 = +0.51 ± 1.38%`, `C2 5165 = +0.29 ± 0.77%`, `TiO 7090 = +1.24 ± 0.91%`.
- **Refutation of Erroneous SDSS/NED QSO Redshifts:** Because automated extragalactic template fitters fail on featureless `DC` continua, SDSS DR18 `SpecObjAll` mislabeled `6319-56452-0234` as `class = QSO, z = 3.723` and NED carries a legacy `z = 2.283` entry. Both are decisively refuted by the featureless thermal continuum and ESA Gaia DR4 astrometry (**`ϖ = 8.179 ± 0.118 mas` [`69.3σ`] → `d = 122.3 ± 1.8 pc`**, proper motion `μ = 17.1 mas/yr`).
- **Published Host WD Literature:**
  - **Kepler et al. (2019, MNRAS, 486, 2169):** Visually verified BOSS `6319-56452-0234` as spectral type **`DC`**.
  - **Gentile Fusillo et al. (2019, MNRAS, 482, 4570; 2021, MNRAS, 508, 3877):** `SpType = DC`, `T_eff,H = 7,030 ± 407 K, log g_H = 8.08 ± 0.18, M_H = 0.641 ± 0.110 M☉`; `T_eff,He = 6,901 ± 405 K, log g_He = 8.01 ± 0.19, M_He = 0.583 ± 0.116 M☉`.
  - **Torres et al. (2023, A&A, 677, A159):** `T_eff = 7,390 K`, `log g = 8.22`, `M = 0.707 M☉`, `T_cool = 2.77 Gyr`.
  - **Vincent et al. (2024, A&A, 682, A5):** `SpType = DC` (`P_DC = 0.98`), `T_eff = 6,821 ± 246 K`, `log g = 7.993 ± 0.065`, `M = 0.570 ± 0.056 M☉` (`log H/He = -5`).

## Physical Proof: Rapidly Rotating Spotted/Magnetic Cool `DC` WD (Not an Ellipsoidal Binary)
1. **Ellipsoidal Tidal Amplitude Deficit (`467×–1,867×` Too Small):** For a `0.60 + 0.60 M☉` double-WD binary (`R_1 = 0.01245 R☉`, conservative `α_2 = 1.5, sin i = 1`), the maximum ellipsoidal semi-amplitude is only **`0.00134%`** at `P_orb = 2P = 70.710 min` (**`1,867×` smaller** than ZTF's `2.51%`, and `2,400×` smaller than `zg`'s `3.22%`!) and **`0.00537%`** at `1P = 35.355 min` (`467×` smaller). Even replacing the star with an inflated `0.25 M☉` ELM WD (`R = 0.020 R☉`) yields only `0.01885%` (`133×` too small) and is ruled out by the `0.57–0.71 M☉` photometric mass.
2. **Irradiation & Pulsation Veto:** A `~6,900 K` white dwarf cannot heat a dark/compact companion to drive `5–6%` peak-to-peak optical reflection, and it sits far redward of both the DA ZZ Ceti (`~11,000–12,500 K`) and DB V777 Her (`~22,000–29,000 K`) instability strips (with zero H/He spectral lines).
3. **Classic Rotating Magnetic/Spotted Waveform:** The combination of a **`4.08σ` second harmonic (`A2 = 0.61 ± 0.15%`, `A2/A1 = 0.25` in ZTF all; `A2/A1 = 0.29` in `zg` [`3.26σ`], corroborated by `PS1 A2 = 3.03σ` and `Gaia A2 = 2.29σ`)** and **`3.0σ` blue-stronger chromaticity (`zg = 3.22 ± 0.29%` vs `zr = 2.17 ± 0.20%`, ratio `zg / zr = 1.49 ± 0.19`)** is the textbook signature of an asymmetric cool magnetic/convective spot rotating across the visible hemisphere every `35.355 min` (`2,121 s`), making it an exceptional target for spectropolarimetry to test cool-WD magnetic field generation (crystallization/convective dynamo or post-merger spin-up).

## Astrometry, Contamination & Novelty Audit
- **Gaia DR4 Astrometry & Isolation:** `RA = 254.007206°`, `Dec = +46.817831°`, `G = 19.011`, `BP - RP = +0.608`, `M_G = 13.574`, `ϖ = 8.179 ± 0.118 mas` (`d = 122.3 pc`), `RUWE = 0.981`, `ipd_frac_multi_peak = 0.0`, **`0` Gaia DR4 neighbors within `30"`** (`max 4" blend = 0.0000 mag`). In `gaiadr4.spurious_signal`, Gaia's automated low-frequency search (`phot_g_freq = 13.74 c/d`, `FAP = 0.084`, `phot_g_scanangle_sig24 = 3.06`) missed the true `40.7300 c/d` spin frequency completely, and ground-based ZTF (`16.6σ`) + PS1 (`5.4σ`) independently rule out any Gaia scan-angle origin.
- **Exhaustive Novelty Verification (`0` Prior Period / Variability Reports):**
  | Source | Status | Detail |
  | --- | --- | --- |
  | Live Skydex (`189` findings + `153` PRs) | **CLEAR** | `0` ID or sky-cone matches (nearest live finding `> 12.9°` away) |
  | AAVSO VSX & ZTF variable catalogs (`Chen+20`, `Burdge+20`, `Ofek+20`) | **CLEAR** | `0` matches |
  | SIMBAD (`TAP` + full bibcodes) | **HOST_ONLY** | `GALEX J165601.7+464904 (WD*)` @ `0.3"`; `0` variability/period bibcodes |
  | ESA Gaia DR4 official tables | **CLEAR** | Absent from `vari_short_timescale`, `vari_eclipsing_binary`, `vari_compact_companion`, `vari_rotation_modulation`, and all `nss_*` tables (`vari_classifier_result` best class NULL) |
  | 38 landmark 2021–2026 WD papers & Dec 2026 preprints | **CLEAR** | Absent from `Jestin+2026` (`A&A 712, A243`), `Oliveira da Rosa+2024`, `Jewett+2024/2026`, `Xiang+2026`, `Kilic+2026`, and Zenodo Dec 2026 |
  | NED (`SDSS J165601.73+464904.4`) | **MISCLASSIFIED_HOST** | Erroneous legacy QSO `z = 2.283` (and SDSS `z = 3.723`), refuted by BOSS `DC` spectrum + `122.3 pc` Gaia parallax |

## Reproducibility
Run `python3 findings/code/gaia-dr4-rotating-wd-8065408/reproduce.py` to reproduce every number above offline directly from the bundled Gaia DR4, ZTF DR23, TAI-corrected Pan-STARRS1 DR2, and BOSS CSV tables (add `--make-figure` to regenerate `findings/assets/gaia-dr4-rotating-wd-8065408/summary_diagnostic.webp`).
