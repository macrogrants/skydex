---
id: gaia-dr4-magnetic-wd-3446528
name: CSO 1300 (Gaia DR4 1536515444813446528)
short_description: Uncataloged 17.57-min spinning ultra-massive (1.22 Msun) DC_VERYHOT magnetic WD (CSO 1300) across
  16.1 yr
subtitle: 17.570-min ultra-massive (~1.22 Msun) hot DC magnetic WD merger remnant · Gaia DR4 + ZTF DR23 + PS1 DR2
  + SDSS/BOSS
claim: 'Uncataloged 17.570073-minute (1,054.20 s) rotation period on the ultra-massive (~1.20-1.26 Msun, fiducial
  1.22 Msun), ultra-hot (Teff ~ 25,000-30,000 K) featureless DC_VERYHOT white dwarf CSO 1300 (Gaia DR4 1536515444813446528
  / WDJ121856.70+414800.29 / SDSS J121856.67+414800.0; G = 18.45, M_G = 12.29, BP-RP = -0.26, d = 171.2 pc, RUWE
  = 0.998). Independently recovered as the #1 un-windowed 1-300 c/d Lomb-Scargle peak in Gaia DR4 (14.6 sigma, FAP
  = 7.4e-20) and ZTF DR23 (13.9 sigma, FAP = 2.9e-33) and phase-locked across 16.07 years (480,921 cycles, combined
  FAP = 3.2e-79) with TAI-corrected Pan-STARRS1 DR2 (5.3 sigma). Four independent proofs (18,100x tidal amplitude
  deficit, 4.8 sigma red-peaking chromaticity zr/zg = 1.99 +/- 0.28, 16.1-yr Pdot timing excluding GR inspiral at
  3.6-8.7 sigma, and featureless 25-30 kK SDSS/BOSS spectra implying B > 100-500 MG) establish CSO 1300 as a rapidly
  spinning magnetic double-WD merger remnant (ZTF J1901+1458 / Q-branch class) — and invalidate its 2026 selection
  (Cooke, Suzuki & Prochaska 2026) as a constant ELT spectrophotometric flux standard due to its 5-7% peak-to-peak
  modulation.'
claim_type: new discovery
status: candidate
kind: variable-white-dwarf
moving: false
known_host: true
discoverer: Parker Tenney (@parker-spec)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 184.736078
  dec_deg: 41.799974
  epoch_mjd: 57919.2909
identifiers:
- Gaia DR4 1536515444813446528
- Gaia DR3 1536515444813446528
- CSO 1300
- WDJ121856.70+414800.29
- SDSS J121856.67+414800.0
- GALEX J121856.6+414800
images:
  cutout: findings/assets/gaia-dr4-magnetic-wd-3446528/cutout.webp
  cutout_label: PAN-STARRS1 COLOR (gri · N up, E left)
  fov_arcsec: 36.0
  blink_surveys:
  - ps1
  - dss2
  - unwise
  figure: findings/assets/gaia-dr4-magnetic-wd-3446528/summary_diagnostic.webp
summary_rows:
- label: spin period
  value: 17.570073 min
  dim: P = 0.0122014396 +/- 1.13e-9 d · 480,921 cycles (16.1 yr) · FAP = 3.2e-79
- label: amplitude
  value: 2.42% G · 3.42% zr · 1.72% zg
  dim: 5-7% peak-to-peak · 4.8σ red-peaking dichroism (zr/zg = 1.99 +/- 0.28)
- label: host WD
  value: ~1.22 Msun · 25-30 kK DC_VERYHOT
  dim: G = 18.45 · M_G = 12.29 · 171.2 pc · RUWE 1.00 · 0 neighbors in 30"
- label: binary veto
  value: Ellipsoidal 18,100x too small
  dim: A_ell,max = 0.00013% · 16.1-yr Pdot rules out 1P GR inspiral (3.6-8.7σ)
- label: instruments
  value: Gaia DR4 + ZTF DR23 + PS1 + SDSS/BOSS
  dim: Gaia 14.6σ (111) · ZTF 13.9σ (1,644) · PS1 TAI 5.3σ (71) · 2 spectra
- label: novelty
  value: 0 prior period reports
  dim: Clear across 38 WD papers, 19+ VizieR catalogs, VSX, DR4, Cooke+26 & Skydex
viewer_data:
  export_pill: Magnetic WD · P_spin = 17.570 min · ~1.22 Msun DC_VERYHOT · Gaia DR4 + ZTF DR23 + PS1 DR2
  plot:
    mode: phase
    x_label: Rotation Phase (P_spin = 0.01220144 d, T0 = BJD_TDB 2457919.7909)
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
      - - 0.44949
        - 103.2
      - - -0.11238
        - 98.773
      - - -0.22216
        - 101.326
      - - -0.16878
        - 98.356
      - - -0.10286
        - 101.354
      - - 0.17785
        - 96.828
      - - 0.2459
        - 100.037
      - - 0.17579
        - 98.528
      - - -0.38608
        - 102.811
      - - 0.03101
        - 94.999
      - - 0.09201
        - 97.814
      - - 0.06181
        - 97.015
      - - 0.49814
        - 101.625
      - - -0.05471
        - 96.285
      - - 0.01039
        - 98.719
      - - -0.02644
        - 99.33
      - - 0.03932
        - 99.019
      - - -0.17502
        - 97.787
      - - 0.26353
        - 103.181
      - - 0.31446
        - 101.046
      - - -0.18394
        - 97.149
      - - -0.11826
        - 98.139
      - - -0.0705
        - 97.688
      - - 0.3673
        - 101.233
      - - 0.4347
        - 102.056
      - - -0.12897
        - 97.616
      - - -0.38688
        - 103.715
      - - -0.32161
        - 101.681
      - - 0.11546
        - 97.114
      - - -0.31735
        - 100.175
      - - -0.3646
        - 99.89
      - - -0.29942
        - 100.749
      - - 0.13511
        - 98.628
      - - 0.20267
        - 101.494
      - - -0.36026
        - 103.982
      - - -0.24023
        - 107.974
      - - -0.17521
        - 98.946
      - - 0.41128
        - 101.26
      - - 0.11772
        - 98.664
      - - -0.44382
        - 103.162
      - - 0.4023
        - 103.058
      - - 0.46585
        - 112.948
      - - -0.38809
        - 103.667
      - - -0.32225
        - 101.719
      - - 0.00743
        - 97.832
      - - 0.36998
        - 101.485
      - - 0.0993
        - 97.886
      - - -0.46429
        - 102.056
      - - 0.09896
        - 97.652
      - - 0.16415
        - 99.092
      - - -0.21273
        - 98.573
      - - -0.14705
        - 97.436
      - - 0.29092
        - 101.597
      - - 0.3543
        - 102.132
      - - -0.20544
        - 97.472
      - - -0.13812
        - 99.266
      - - 0.29575
        - 109.82
      - - 0.36364
        - 102.84
      - - -0.19855
        - 99.66
      - - -0.13525
        - 100.563
      - - 0.30476
        - 100.972
      - - -0.19192
        - 99.862
      - - 0.31124
        - 102.207
      - - -0.14866
        - 98.846
      - - 0.35466
        - 100.935
      - - 0.42026
        - 104.097
      - - -0.14194
        - 99.504
      - - -0.07634
        - 97.94
      - - 0.35933
        - 100.777
      - - 0.42722
        - 108.853
      - - -0.12555
        - 98.701
      - - -0.07143
        - 98.946
      - - 0.369
        - 101.578
      - - 0.43468
        - 104.588
      - - -0.12711
        - 97.346
      - - -0.06135
        - 98.003
      - - 0.31918
        - 102.245
      - - -0.16202
        - 96.712
      - - -0.09036
        - 97.796
      - - 0.05594
        - 96.552
      - - 0.12408
        - 97.625
      - - 0.44709
        - 102.537
      - - -0.03759
        - 98.628
      - - 0.11779
        - 97.976
      - - 0.18273
        - 98.583
      - - -0.03999
        - 98.846
      - - 0.39888
        - 117.122
      - - 0.10155
        - 97.985
      - - 0.16436
        - 100.0
      - - -0.39644
        - 102.802
      - - -0.33118
        - 102.716
      - - -0.18612
        - 99.706
      - - -0.12274
        - 99.55
      - - 0.31761
        - 102.216
      - - 0.18739
        - 98.946
      - - 0.25315
        - 99.954
      - - 0.35193
        - 100.573
      - - -0.47038
        - 101.372
      - - -0.40224
        - 102.254
      - - 0.17108
        - 100.619
      - - 0.23676
        - 99.376
      - - 0.39631
        - 102.376
      - - 0.46821
        - 101.438
      - - -0.06099
        - 100.295
      - - 0.00395
        - 95.905
      - - -0.47949
        - 100.194
      - - 0.29001
        - 100.443
      - - -0.2111
        - 98.546
      - - -0.14362
        - 99.33
      - - -0.17793
        - 100.721
      - - 0.44085
        - 101.354
    - label: ZTF DR23 (clean)
      color: '#dc2626'
      style: points
      points:
      - - 0.44065
        - 100.448
      - - -0.22775
        - 96.69
      - - -0.44485
        - 103.662
      - - -0.4419
        - 98.008
      - - 0.49191
        - 104.621
      - - 0.44431
        - 102.702
      - - 0.23353
        - 92.372
      - - 0.34115
        - 104.843
      - - 0.07383
        - 99.747
      - - 0.42838
        - 99.582
      - - 0.43834
        - 103.987
      - - 0.44114
        - 102.457
      - - 0.02004
        - 99.307
      - - 0.39286
        - 104.361
      - - 0.1392
        - 99.701
      - - 0.25074
        - 102.901
      - - 0.38805
        - 105.492
      - - -0.31162
        - 100.134
      - - -0.16125
        - 95.065
      - - 0.43884
        - 104.94
      - - -0.35811
        - 111.035
      - - 0.4263
        - 95.838
      - - -0.0664
        - 98.915
      - - -0.426
        - 104.198
      - - -0.1464
        - 99.124
      - - 0.03135
        - 100.911
      - - 0.1682
        - 98.098
      - - 0.21996
        - 101.051
      - - 0.08493
        - 100.986
      - - 0.2788
        - 101.939
      - - -0.03758
        - 98.496
      - - -0.29157
        - 98.026
      - - 0.13104
        - 98.723
      - - 0.19821
        - 101.312
      - - 0.23476
        - 100.475
      - - -0.20606
        - 102.731
      - - 0.4307
        - 100.124
      - - 0.15871
        - 100.374
      - - -0.16733
        - 97.963
      - - -0.3683
        - 108.828
      - - -0.43982
        - 113.151
      - - 0.34747
        - 101.845
      - - 0.26877
        - 102.296
      - - 0.21574
        - 100.577
      - - 0.08459
        - 100.051
      - - -0.25559
        - 96.859
      - - -0.42949
        - 102.523
      - - 0.36207
        - 103.748
      - - 0.29668
        - 100.291
      - - 0.14195
        - 99.719
      - - 0.44157
        - 105.492
      - - 0.43297
        - 103.643
      - - 0.48521
        - 104.988
      - - 0.19366
        - 101.228
      - - 0.11186
        - 98.197
      - - 0.12866
        - 96.77
      - - 0.34347
        - 101.62
      - - -0.15786
        - 101.686
      - - 0.15964
        - 97.243
      - - -0.18198
        - 101.695
      - - -0.47501
        - 103.233
      - - 0.29647
        - 100.911
      - - -0.22896
        - 106.615
      - - -0.21486
        - 98.017
      - - -0.15077
        - 100.143
      - - -0.15621
        - 94.811
      - - 0.36834
        - 104.352
      - - -0.10979
        - 96.913
      - - -0.25561
        - 100.865
      - - 0.43614
        - 99.591
      - - 0.14136
        - 98.587
      - - 0.37705
        - 108.498
      - - -0.33675
        - 100.374
      - - -0.02854
        - 99.664
      - - 0.22691
        - 97.423
      - - -0.12894
        - 94.367
      - - -0.01574
        - 99.298
      - - -0.37596
        - 105.745
      - - 0.43522
        - 103.92
      - - -0.23452
        - 98.614
      - - 0.29864
        - 101.686
      - - 0.16221
        - 105.687
      - - 0.05981
        - 104.179
      - - -0.12614
        - 85.582
      - - 0.37474
        - 102.93
      - - 0.43673
        - 100.088
      - - 0.33701
        - 99.435
      - - 0.30197
        - 101.256
      - - 0.4748
        - 101.948
      - - -0.20107
        - 102.249
      - - -0.41862
        - 105.463
      - - -0.48507
        - 101.386
      - - -0.48937
        - 98.36
      - - -0.02224
        - 98.887
      - - 0.36535
        - 98.017
      - - 0.24305
        - 97.854
      - - 0.32761
        - 100.069
      - - -0.08625
        - 109.421
      - - 0.28058
        - 104.612
      - - 0.18397
        - 96.254
      - - -0.01467
        - 98.732
      - - -0.30756
        - 103.138
      - - 0.30224
        - 99.71
      - - 0.45126
        - 99.922
      - - 0.30883
        - 96.529
      - - 0.47198
        - 100.791
      - - -0.20596
        - 100.291
      - - -0.37744
        - 99.015
      - - 0.12132
        - 101.237
      - - 0.18336
        - 97.836
      - - -0.30552
        - 100.902
      - - 0.09066
        - 98.787
      - - 0.48013
        - 102.409
      - - 0.3993
        - 101.107
      - - -0.15252
        - 98.605
      - - -0.20963
        - 96.343
      - - 0.0894
        - 99.453
      - - -0.14795
        - 100.217
      - - -0.01938
        - 95.152
      - - -0.38259
        - 98.887
      - - -0.46389
        - 102.911
      - - -0.44901
        - 111.98
      - - -0.05293
        - 108.808
      - - -0.26734
        - 107.265
      - - 0.18784
        - 102.089
      - - -0.11918
        - 106.586
      - - 0.48517
        - 108.118
      - - 0.31136
        - 110.24
      - - 0.08744
        - 101.34
      - - -0.03518
        - 101.246
      - - 0.0094
        - 101.836
      - - -0.07452
        - 102.24
      - - 0.01631
        - 98.134
      - - 0.36636
        - 102.277
      - - -0.00227
        - 100.54
      - - 0.48543
        - 100.698
      - - 0.05572
        - 95.126
      - - 0.37397
        - 104.265
      - - 0.26907
        - 103.567
      - - -0.14137
        - 103.224
      - - -0.20117
        - 99.27
      - - 0.22945
        - 100.198
      - - -0.39653
        - 101.051
      - - 0.20329
        - 92.491
      - - -0.17179
        - 105.444
      - - 0.20991
        - 104.064
      - - -0.27417
        - 99.161
      - - 0.43867
        - 102.806
      - - 0.22246
        - 98.66
      - - 0.24147
        - 98.161
      - - -0.46304
        - 96.077
      - - 0.25252
        - 103.214
      - - 0.10174
        - 102.778
      - - 0.40034
        - 109.179
      - - 0.14291
        - 100.088
      - - 0.23363
        - 106.851
      - - -0.25617
        - 100.651
      - - -0.11773
        - 102.146
      - - 0.06256
        - 96.059
      - - -0.20184
        - 102.343
      - - 0.2798
        - 97.728
      - - -0.31862
        - 104.891
      - - 0.29381
        - 100.032
      - - -0.21594
        - 101.704
      - - -0.40606
        - 99.362
      - - -0.43672
        - 104.083
      - - 0.27792
        - 99.389
      - - 0.25107
        - 100.198
      - - 0.33288
        - 100.42
      - - -0.00482
        - 95.768
      - - -0.2851
        - 100.023
      - - -0.06589
        - 94.28
      - - 0.20404
        - 107.632
      - - 0.29912
        - 103.348
      - - 0.43595
        - 102.996
      - - 0.09273
        - 94.202
      - - 0.01856
        - 99.024
      - - 0.36182
        - 102.353
      - - 0.06872
        - 91.837
      - - -0.42327
        - 100.958
      - - -0.00209
        - 99.729
      - - 0.08871
        - 102.438
      - - -0.31476
        - 108.228
      - - -0.40505
        - 99.977
      - - 0.34332
        - 101.079
      - - -0.26173
        - 97.872
      - - 0.05179
        - 90.97
      - - -0.28667
        - 106.606
      - - 0.1252
        - 104.141
      - - -0.17749
        - 100.051
      - - 0.29265
        - 99.802
      - - 0.36965
        - 98.542
      - - -0.08372
        - 94.986
      - - 0.47503
        - 107.79
      - - -0.15864
        - 96.618
      - - 0.47518
        - 106.126
      - - 0.10137
        - 101.172
      - - 0.16699
        - 101.433
      - - 0.08165
        - 101.219
      - - -0.27757
        - 102.579
      - - 0.15501
        - 107.572
      - - -0.47524
        - 102.381
      - - -0.04373
        - 97.926
      - - 0.40858
        - 105.677
      - - 0.47392
        - 101.256
      - - 0.06314
        - 101.723
      - - 0.10378
        - 101.573
      - - 0.11668
        - 98.887
      - - -0.45197
        - 99.508
      - - 0.23751
        - 92.721
      - - -0.40338
        - 102.174
      - - -0.1804
        - 112.29
      - - -0.08659
        - 97.234
      - - -0.19728
        - 94.454
      - - -0.29155
        - 99.289
      - - 0.43864
        - 94.995
      - - 0.12196
        - 96.877
      - - -0.00848
        - 97.163
      - - 0.35316
        - 107.078
      - - -0.19829
        - 97.27
      - - 0.25989
        - 101.892
      - - -0.1225
        - 95.689
      - - -0.28622
        - 105.453
      - - -0.45289
        - 100.263
      - - -0.47942
        - 104.689
      - - -0.32864
        - 100.438
      - - -0.36718
        - 102.353
      - - 0.2876
        - 96.868
      - - 0.14285
        - 97.029
      - - -0.17742
        - 98.915
      - - 0.44752
        - 105.124
      - - 0.36595
        - 105.288
      - - -0.337
        - 97.539
      - - -0.4017
        - 103.243
      - - 0.39111
        - 94.89
      - - 0.03663
        - 99.417
      - - 0.45315
        - 96.405
      - - -0.45998
        - 100.93
      - - -0.10431
        - 100.309
      - - -0.1758
        - 103.987
    - label: PS1 DR2 (TAI)
      color: '#d97706'
      style: points
      points:
      - - 0.17522
        - 99.921
      - - -0.07413
        - 85.333
      - - 0.46615
        - 100.0
      - - 0.34777
        - 103.235
      - - -0.23681
        - 98.235
      - - 0.17193
        - 101.143
      - - 0.24024
        - 110.281
      - - 0.17939
        - 109.758
      - - 0.06447
        - 96.351
      - - 0.04837
        - 108.529
      - - 0.22759
        - 100.079
      - - 0.03131
        - 100.776
      - - -0.03675
        - 97.148
      - - 0.28033
        - 101.216
      - - 0.15784
        - 101.054
      - - 0.1524
        - 96.996
      - - -0.00736
        - 91.933
      - - -0.08772
        - 91.636
      - - 0.42409
        - 101.336
      - - 0.46168
        - 106.061
      - - 0.33569
        - 104.004
      - - 0.17379
        - 102.102
      - - -0.27137
        - 99.387
      - - -0.29829
        - 101.432
      - - -0.29767
        - 104.593
      - - -0.39351
        - 109.035
      - - -0.01845
        - 94.021
      - - -0.32149
        - 100.431
      - - -0.31384
        - 95.392
      - - -0.39608
        - 104.791
      - - -0.3159
        - 106.604
      - - -0.33257
        - 109.122
      - - -0.37536
        - 91.297
      - - -0.14257
        - 97.936
      - - -0.14564
        - 100.072
      - - 0.42207
        - 97.893
      - - 0.43203
        - 106.316
      - - 0.05503
        - 100.363
      - - 0.01213
        - 96.424
      - - 0.01891
        - 98.824
      - - -0.05874
        - 99.452
      - - -0.4046
        - 100.206
      - - -0.46562
        - 99.928
      - - 0.11009
        - 94.767
      - - -0.02247
        - 94.466
      - - -0.07557
        - 97.108
      - - -0.20562
        - 96.915
      - - -0.30309
        - 98.901
      - - 0.02298
        - 99.571
      - - -0.28519
        - 92.834
      - - -0.39096
        - 103.264
      - - -0.49598
        - 100.021
      - - 0.39867
        - 99.979
      - - 0.18251
        - 108.66
      - - -0.45886
        - 100.73
      - - -0.20945
        - 96.3
      - - -0.328
        - 99.194
      - - -0.44425
        - 101.769
      - - 0.19331
        - 85.621
      - - 0.28068
        - 85.522
      - - 0.3678
        - 100.14
      - - 0.46525
        - 102.228
      - - -0.37207
        - 97.076
      - - -0.20938
        - 92.054
      - - -0.04686
        - 89.79
reproduce:
  command: python3 findings/code/gaia-dr4-magnetic-wd-3446528/reproduce.py
  files:
  - path: findings/code/gaia-dr4-magnetic-wd-3446528/reproduce.py
    label: Standalone offline verifier (1-300 c/d LS, 16.1-yr PS1-TAI/Gaia/ZTF Pdot, dichroism, SDSS/BOSS DC check)
  - path: findings/code/gaia-dr4-magnetic-wd-3446528/gaia_dr4_epoch_phot.csv
    label: 111 Gaia DR4 G/BP/RP epoch photometry transits
  - path: findings/code/gaia-dr4-magnetic-wd-3446528/ztf_clean_phot.csv
    label: 1,568 clean ZTF DR23 zg/zr/zi epochs
  - path: findings/code/gaia-dr4-magnetic-wd-3446528/ps1_dr2_phot.csv
    label: 71 clean Pan-STARRS1 DR2 TAI-corrected detections
  - path: findings/code/gaia-dr4-magnetic-wd-3446528/sdss_boss_spectra.csv
    label: Archival BOSS 6633-56369-0268 & SDSS 1450-53120-0051 DC_VERYHOT spectra (4A binned)
credit:
  observed_by: ESA Gaia DR4, Palomar ZTF DR23, Pan-STARRS1 DR2, SDSS/BOSS
  measured_by: Parker Tenney (@parker-spec)
  found_by: Parker Tenney (@parker-spec)
data:
  survey: Gaia DR4 + ZTF DR23 + Pan-STARRS1 DR2 + SDSS/BOSS
  release: Gaia DR4 / ZTF DR23 / PS1 DR2 / SDSS DR18
  usage_rules: public archive
known_check:
  date: '2026-12-10'
  sources:
  - AAVSO VSX
  - SIMBAD (TAP + full bibcodes)
  - VizieR (19+ WD & variability catalogs incl. Kleinman+13, Cheng+19, Gentile Fusillo+21, Vincent+24, Jestin+26)
  - ESA Gaia DR4 variability, NSS & spurious_signal tables
  - 38 landmark 2021-2026 rotating/magnetic/binary WD papers (incl. Xiang+26 arXiv:2612.07689, Cooke+26 arXiv:2601.05343)
  - arXiv & Zenodo live sweep through Dec 2026
  - Live Skydex dedup (189 findings + 153 PRs)
  result: 0 prior period or variability reports across all checked catalogs, 38 WD papers, Dec 2026 preprints, and
    live Skydex; host WD catalogued as featureless DC_VERYHOT (Cooke+2026 ELT calibrator candidate).
reported_to: "not yet"
---

# gaia-dr4-magnetic-wd-3446528 — CSO 1300 (Gaia DR4 1536515444813446528)

## Headline Discovery & ELT Flux-Calibrator Warning
**CSO 1300** (`Gaia DR4 1536515444813446528` / `WDJ121856.70+414800.29` / `SDSS J121856.67+414800.0` / `J1218+4148`) is an isolated, ultra-massive (`~1.20–1.26 M☉`, fiducial `~1.22 M☉`), ultra-hot (`T_eff ≈ 25,000–30,000 K`) featureless `DC_VERYHOT` white dwarf on the Q-branch cooling anomaly (`d = 171.2 pc`, `M_G = 12.29`, `BP - RP = -0.26`). **We discover a strictly coherent, previously unreported `P_spin = 17.5700730 ± 0.0000016 min` (`1,054.2044 s`) photometric spin modulation with `2.4–3.4%` semi-amplitude (`~5–7%` peak-to-peak!) phase-locked across `16.07 years` (`480,921` cycles) in Pan-STARRS1 DR2, ESA Gaia DR4, and Palomar ZTF DR23.**

Crucially, **Cooke, Suzuki & Prochaska (2026, MNRAS, 546, `staf2246`, arXiv:2601.05343)** recently highlighted `J1218+4148` (CSO 1300) as an anomalous ultra-blue featureless star lacking `He I 5876 Å` absorption when selecting candidate spectrophotometric flux-calibration standards for the **Extremely Large Telescope (ELT)** — completely unaware that CSO 1300 varies by **`5–7%` peak-to-peak every `17.570 minutes`**. Our discovery simultaneously identifies a rare near-Chandrasekhar magnetized double-WD merger remnant (`ZTF J1901+1458` / Q-branch class) and flags CSO 1300 as unsuitable as a constant flux-calibration standard without phase-resolved monitoring.

## Multi-Survey Photometric Confirmation (16.07-Year Phase Lock)
Every metric below is reproduced offline by `code/reproduce.py` directly from the bundled archival CSV tables:

- **Un-Windowed 1–300 c/d Lomb-Scargle Periodogram (Independent #1 Peak in Two Observatories):**
  - **ZTF DR23 (`N = 1,644` clean `catflags == 0` epochs, 2018–2025):** #1 global peak at `f = 81.957516 c/d` (`P = 17.57008 min`), LS power `= 0.1045`, **`FAP = 2.88 × 10⁻³³`**.
  - **ESA Gaia DR4 (`N = 111` epochs, 2014–2020):** #1 global peak at `f = 81.957595 c/d` (`P = 17.57006 min`), LS power `= 0.6683`, **`FAP = 7.43 × 10⁻²⁰`**.
  - **Daily Alias Ladder Veto (`f + k · 1.0027379 c/d`, combined standardized LS):** `k = -2: 0.0039`, `k = -1: 0.0338`, **`k = 0 (true): 0.1946` (`FAP = 3.21 × 10⁻⁷⁹`)**, `k = +1: 0.0362`, `k = +2: 0.0115` — the true frequency exceeds all daily sidereal aliases by **`> 5.3×`** in power.
- **Joint 16.07-Year Timing Ephemeris (Pan-STARRS1 `TAI → TDB` Corrected + Gaia DR4 + ZTF DR23):**
  - **Pan-STARRS1 `obsTime` Timestamp Audit:** MAST PS1 DR2 `obsTime` timestamps are stored in **MJD (TAI)** rather than UTC. Converting properly via `Time(mjd, format="mjd", scale="tai").tdb` removes a **`+35.0 s` (`+0.0332` cycle)** systematic timing error that would otherwise bias `Pdot` measurements.
  - **Linear Ephemeris (`BJD_TDB`, baseline `5,867.93 d = 16.07 yr`, `480,921` cycles):**
    - `f = 81.95754213 ± 0.00000761 c/d`
    - **`P_spin = 0.0122014396 ± 1.13 × 10⁻⁹ d` (`17.5700730 ± 0.0000016 min`)**
    - `T0_mid (minimum) = BJD_TDB 2457919.790930` (`T0_first = BJD_TDB 2454985.820563`)
  - **Quadratic `Pdot` Timing Constraint:** `Pdot = (-0.93 ± 1.49) × 10⁻¹² s/s` (`3σ` allowed interval: **`[-5.38, +3.53] × 10⁻¹² s/s`**), completely consistent with constant spin (`Pdot = 0`).
- **Per-Survey & Multi-Band Harmonic Fits (Sinusoidal Semi-Amplitude `A1`, Phase relative to `T0_mid`):**
  | Dataset / Filter | Epochs (`N`) | Semi-Amplitude `A1` | Significance | Min-Flux Phase `φ` |
  | --- | ---: | ---: | ---: | ---: |
  | **Pan-STARRS1 DR2 (`grizy`, TAI-fixed)** | `71` | `3.34 ± 0.63%` | **`5.29σ`** | `-0.0393 ± 0.0290` |
  | **ESA Gaia DR4 (`G`)** | `111` | `2.42 ± 0.17%` | **`14.59σ`** | `+0.0035 ± 0.0105` |
  | **Palomar ZTF DR23 (all clean)** | `1,644` | `2.23 ± 0.16%` | **`13.92σ`** | `+0.0008 ± 0.0115` |
  | ZTF `zg` (`~4750 Å`) | `738` | `1.72 ± 0.19%` | **`9.03σ`** | `-0.0313 ± 0.0180` |
  | ZTF `zr` (`~6370 Å`) | `728` | `3.42 ± 0.30%` | **`11.42σ`** | `+0.0231 ± 0.0134` |
  | ZTF `zi` (`~7900 Å`) | `178` | `3.04 ± 0.68%` | **`4.48σ`** | `+0.0744 ± 0.0379` |
- **Coherence & Waveform Vetoes:**
  - **Split-Half Recovery:** First half `A1 = 2.32 ± 0.13% (17.5σ, φ = -0.0020)`, second half `A1 = 2.41 ± 0.22% (11.1σ, φ = +0.0067)`.
  - **Odd-vs-Even & Harmonics:** Odd `2.46 ± 0.17%` vs Even `2.25 ± 0.16%` (`Δ = 0.88σ`); ZTF `2f` harmonic `A2 = 0.17 ± 0.16% (1.06σ)`; ZTF `2P` subharmonic `A_0.5f = 0.31 ± 0.17% (1.82σ)`. Strictly mono-periodic sinusoid.

## Archival SDSS & BOSS Spectroscopy (`DC_VERYHOT` Continuum)
Bundled in `code/sdss_boss_spectra.csv` (4 Å inverse-variance binned `3650–9200 Å`) are both archival spectra of CSO 1300:
- **SDSS BOSS `6633-56369-0268` (`S/N_median = 18.5`, `S/N_g = 24.4`):** Steep hot blue continuum (`F_4500 = 30.40`, `F_7500 = 5.63`, `F_8500 = 3.68 × 10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹`) with **100% absence of atomic or molecular features**: `Hα 6563 = -0.16 ± 0.96%` (`EW = +0.11 Å`), `Hβ 4861 = -0.58 ± 0.62%` (`EW = +0.30 Å`), `Hγ 4340 = +1.42 ± 0.56%`, `He I 5876 = -1.26 ± 1.06%` (`EW = +0.44 Å`), `He I 4471 = -0.88 ± 0.64%`, `C2 Swan 5165 = -0.05 ± 0.56%`, and zero M-dwarf red upturn.
- **SDSS Legacy `1450-53120-0051` (`S/N_median = 11.5`):** Independently reproduces the identical featureless hot continuum (`F_4500 = 29.69`, `F_7500 = 5.26`, `F_8500 = 3.10 × 10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹`).
- **Published Physical Parameters of the Host WD:**
  - **Kleinman et al. (2013, ApJS, 204, 5):** Classified `1450-53120-0051` as `DC_VERYHOT`.
  - **Suzuki & Fukugita (2018, AJ, 156, 219):** Identified `J1218+4148` as a featureless "Blackbody star".
  - **Cheng, Cummings & Ménard (2019, ApJ, 886, 100):** Catalogued in the Q-branch ultra-massive WD cooling anomaly (`MWDDspT = DC_VERYHOT`, `M = 1.10–1.14 M☉`).
  - **Kepler et al. (2019, MNRAS, 486, 2169):** BOSS `6633-56369-0268` was briefly misflagged as `BLLAC` (refuted by Gaia parallax `ϖ = 5.841 ± 0.106 mas`, `55.2σ`, `d = 171.2 pc`, `μ = 34.4 mas/yr`, and SIMBAD `WD*` status).
  - **Gentile Fusillo et al. (2021, MNRAS, 508, 3877):** `T_eff,H = 24,808 ± 2,767 K, log g_H = 9.00 ± 0.14, M_H = 1.202 ± 0.057 M☉`; `T_eff,He = 30,296 ± 5,328 K, log g_He = 9.12 ± 0.12, M_He = 1.258 ± 0.057 M☉`.
  - **Torres et al. (2023, A&A, 677, A159) & Vincent et al. (2024, A&A, 682, A5):** `SpType = DC` (`P_DC = 0.98`), `T_eff = 29,142–29,717 K`, `log g = 9.07–9.10`, `M = 1.203–1.232 M☉`, `T_cool = 0.20 Gyr`.
  - **Cooke, Suzuki & Prochaska (2026, MNRAS, 546, `staf2246`, arXiv:2601.05343):** Highlighted `J1218+4148` as an anomalous ultra-blue featureless ELT flux-calibrator candidate, unaware of its `17.570-min` variability.

## Four-Fold Quantitative Proof: Magnetized Merger Remnant (Not an Ellipsoidal Binary)
Why an ultracompact ellipsoidal or gravitational-wave-inspiral double white dwarf binary is decisively excluded:
1. **Ellipsoidal Tidal Amplitude Deficit (`~18,100×` Too Small):** For an ultra-massive `M_1 = 1.22 M☉` white dwarf (`R_1 = 0.00527 R☉`), even adopting a conservative upper-bound tidal coefficient `α_2 = 1.5` and edge-on `sin i = 1`, the maximum ellipsoidal semi-amplitude `A_ell,max = α_2 (M_2/M_1) (R_1/a)³` is only **`0.00013%`** at `P_orb = 2P = 35.140 min` (`M_2 = 0.60 M☉`, `18,128×` smaller than Gaia's `2.42%`!), **`0.00020%`** even for an equal-mass `1.22 + 1.22 M☉` binary (`11,952×` smaller), and **`0.00053%`** at `1P = 17.570 min` (`4,532×` smaller).
2. **`4.8σ` Red-Peaking Chromaticity (Magnetic Dichroism):** The ZTF modulation doubles from blue to red — **`zr = 3.42 ± 0.30%` vs `zg = 1.72 ± 0.19%`**, ratio **`zr / zg = 1.99 ± 0.28` (`4.80σ`)** with a suggestive **`+0.055 ± 0.023` cycle phase lag** (`φ_r − φ_g`), and `zi = 3.04 ± 0.68% (4.48σ)`. Achromatic tidal ellipsoidal distortion cannot produce a `2×` red-peaking amplitude ratio; this behavior matches magnetic dichroism / cyclotron or bound-free continuum opacity variations across a rotating inhomogeneous magnetic photosphere.
3. **16.1-Year `Pdot` Timing Rules Out `1P` GR Orbital Decay (`3.6σ–8.7σ`):** Our empirically rescaled 16.07-yr timing bound `Pdot = (-0.93 ± 1.49) × 10⁻¹² s/s` (`3σ`: `[-5.38, +3.53] × 10⁻¹² s/s`) excludes a `17.570-min` binary's general-relativistic inspiral at **`3.61σ` (`Δχ² = 13.01`)** for a fiducial `M_chirp = 0.365 M☉` (`Pdot_GR = -6.28 × 10⁻¹² s/s`) and at **`8.68σ` (`Δχ² = 75.31`; `2.34`-cycle phase drift)** for a realistic `1.22 + 0.60 M☉` binary (`Pdot_GR = -2.02 × 10⁻¹¹ s/s`).
4. **Featureless `25–30 kK` `DC_VERYHOT` Spectrum Implies Extreme Magnetism (`B ≳ 100–500 MG`):** At `25,000–30,000 K`, non-magnetic H or He white dwarfs display strong Balmer (`Hα/Hβ/Hγ`) or `He I 4471/5876 Å` absorption lines. Complete suppression of all optical lines in both SDSS and BOSS spectra is the hallmark of extreme surface magnetic fields (`B ≳ 100–500 MG`) smearing Zeeman components into a continuum — placing CSO 1300 directly alongside the rapidly spinning near-Chandrasekhar double-WD merger remnants (e.g., `ZTF J1901+1458`, Caiazzo et al. 2021; Q-branch merger remnants).

## Astrometry, Contamination & Novelty Audit
- **Gaia DR4 Astrometry & Isolation:** `RA = 184.736078°`, `Dec = +41.799974°`, `G = 18.455`, `BP - RP = -0.259`, `M_G = 12.287`, `ϖ = 5.841 ± 0.106 mas` (`d = 171.2 pc`), `RUWE = 0.998`, `ipd_frac_multi_peak = 0.0`, **`0` Gaia DR4 neighbors within `30"`** (`max 4" blend = 0.0000 mag`). In `gaiadr4.spurious_signal`, scan-angle significance is negligible (`phot_g_scanangle_sig24 = 1.79`), and Gaia's official low-frequency search (`phot_g_freq = 13.98 c/d`) missed the true `81.9575 c/d` spin frequency.
- **Exhaustive Novelty Verification (`0` Prior Period / Variability Reports):**
  | Source | Status | Detail |
  | --- | --- | --- |
  | Live Skydex (`189` findings + `153` PRs) | **CLEAR** | `0` ID or sky-cone matches (nearest live finding `> 21°` away) |
  | AAVSO VSX & ZTF variable catalogs (`Chen+20`, `Burdge+20`, `Ofek+20`) | **CLEAR** | `0` matches |
  | SIMBAD (`TAP` + full bibcodes) | **HOST_ONLY** | `CSO 1300 (WD*)` @ `0.6"`; `0` variability/period bibcodes |
  | ESA Gaia DR4 official tables | **CLEAR** | `vari_classifier_result = WD (0.999)`; absent from `vari_short_timescale`, `vari_eclipsing_binary`, `vari_compact_companion`, and all `nss_*` orbit tables |
  | 38 landmark 2021–2026 WD papers & Dec 2026 preprints | **CLEAR** | Absent from `Jestin+2026` (`A&A 712, A243`), `Oliveira da Rosa+2024`, `Jewett+2024/2026`, `Xiang+2026` (`arXiv:2612.07689` lists 4 other near-Chandra WDs), `Kilic+2026`, and Zenodo Dec 2026 |
  | Cooke, Suzuki & Prochaska (2026, `MNRAS 546, staf2246`) | **HOST_ONLY** | Highlighted `J1218+4148` as featureless ELT flux-calibrator candidate with `0` knowledge of its `17.570-min` variability |

## Reproducibility
Run `python3 findings/code/gaia-dr4-magnetic-wd-3446528/reproduce.py` to reproduce every number above offline directly from the bundled Gaia DR4, ZTF DR23, TAI-corrected Pan-STARRS1 DR2, and SDSS/BOSS CSV tables (add `--make-figure` to regenerate `findings/assets/gaia-dr4-magnetic-wd-3446528/summary_diagnostic.webp`).
