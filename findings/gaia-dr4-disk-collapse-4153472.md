---
id: gaia-dr4-disk-collapse-4153472
name: Gaia DR4 2010421002384153472
short_description: Synchronized 2017 mid-IR warm-disk collapse (ΔW2=+1.86m, W1-W2→+0.10) & optical dip cessation
  across 4 surveys
subtitle: Unpublished 2017 NEOWISE-R warm-dust collapse (ΔW1=+1.35m, ΔW2=+1.86m) + 2017.996 rebound & cessation
  of 6+ yr dipping
claim: 'Candidate unpublished synchronized 2017.0–2017.5 mid-IR warm-dust disk collapse in Gaia DR4 2010421002384153472
  (AllWISE J231432.72+583158.4; l=110.56°, b=-1.99°, d~2.4–4.2 kpc, A_G=2.66 mag, Teff=5304 K), where NEOWISE-R
  (455 exposures / 22 visits, centroid locked <0.25" exonerating the 6.74" NON_VARIABLE neighbor) drops by ΔW1=+1.35
  mag, ΔW2=+1.86 mag from 2014.04 to the 2019.5–2023.0 plateau (reaching +1.45/+1.96 mag in 2024.54; W1-W2: +0.58→+0.10
  med) back to the 2000.43 2MASS Ks=13.59 bare-photosphere baseline, coinciding with the cessation of 6+ years of
  optical dipping (Pan-STARRS1 DR2 2010–2012 to Δz=+1.15m; Gaia DR4 2014–2016 paired 2-FOV dips to ΔG=+1.46m / 74%
  blocked; clean 3×MAD reddening slope d(BP-RP)/dG=+0.372±0.072 [Theil-Sen +0.365], shallower than ISM +0.50 after
  excising blended BP/RP prism glitches), followed by a 2017.996 mid-IR rebound aligned with Gaia''s 2017.80 paired
  dip and a brief May–June 2020 residual dip in ZTF DR23 (ZTF20aazfbcj, Δzr=+0.36..+0.67m across 2 fields). While
  optically flagged as an unclassified DR2 variable (Mowlavi+2021), evaluated in Vioque+2020 (pPMS=0.433), and assigned
  Gaia DR4 prob_yso=0.614 (best_class=NULL), the 2017 mid-IR warm-dust collapse and multi-survey optical/IR synchronization
  are unreported in SIMBAD, VSX, Park+2021, SPICY, ATLAS/ZTF variable catalogs, or 2026 literature.'
claim_type: new discovery
status: candidate
kind: disk-collapse-dipper
moving: false
known_host: true
discoverer: Parker Tenney (@parker-spec)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 348.636351
  dec_deg: 58.532903
  epoch_mjd: 57953.073
identifiers:
- Gaia DR4 2010421002384153472
- Gaia DR3 2010421002384153472
- AllWISE J231432.72+583158.4
- 2MASS 23143272+5831585
- IVPHAS J231432.71+583158.6
- ZTF20aazfbcj
images:
  cutout: findings/assets/gaia-dr4-disk-collapse-4153472/cutout.webp
  cutout_label: PAN-STARRS1 COLOR (gri · N up, E left)
  fov_arcsec: 36.0
  blink_surveys:
  - ps1
  - dss2
  - unwise
  figure: findings/assets/gaia-dr4-disk-collapse-4153472/summary_diagnostic.webp
summary_rows:
- label: mid-IR collapse
  value: ΔW2 = +1.86 mag (82% drop)
  dim: 'ΔW1=+1.35m (to +1.45/+1.96m in 2024.5) · W1-W2: +0.58→+0.10 med · 2017.996 rebound'
- label: optical dips
  value: Paired ΔG = +1.46m (74%)
  dim: PS1 2010–12 (Δz=+1.15m) · Gaia 2014–16 paired (+1.75m single unpaired) · 2020 ZTF (+0.67m)
- label: color track
  value: d(BP-RP)/dG = +0.372 ± 0.072
  dim: Clean 3×MAD (N=65; Theil-Sen +0.365) · greyer than ISM +0.50 (BP/RP 100% blended disclosed)
- label: host & centroid
  value: G = 17.94 · d ~ 2.4–4.2 kpc
  dim: A_G=2.66m, Teff=5304K · NEOWISE lock <0.25" · 6.74" neighbor NON_VARIABLE
- label: novelty
  value: MIR collapse unpublished
  dim: 3 prior optical/PMS flags cited (Mowlavi+21, Vioque+20, DR4 Ovr) · SIMBAD/VSX/Park+21/arXiv CLEAR
viewer_data:
  export_pill: 2017 NEOWISE-R disk collapse (ΔW2=+1.86m) + optical dip cessation · PS1 + Gaia DR4 + NEOWISE-R +
    ZTF
  plot:
    mode: timeseries
    x_label: Observation Year
    y_label: Relative Brightness (% of Bright Baseline)
    y_suffix: '%'
    x_min: 2010.2
    x_max: 2026.0
    y_min: 0.0
    y_max: 122.0
    y_ref: 100.0
    legend_pos: bottom-left
    series:
    - label: NEOWISE-R W2 (4.6 μm, % of 2014 flux)
      color: '#dc2626'
      style: line
      points:
      - - 2014.037
        - 100.0
      - - 2014.554
        - 94.15
      - - 2015.0314
        - 80.2
      - - 2015.5449
        - 69.57
      - - 2016.0176
        - 87.66
      - - 2016.5419
        - 82.45
      - - 2017.001
        - 55.87
      - - 2017.5457
        - 22.56
      - - 2017.9956
        - 36.73
      - - 2018.5439
        - 24.66
      - - 2018.9838
        - 23.47
      - - 2019.5407
        - 19.02
      - - 2019.9805
        - 19.24
      - - 2020.5461
        - 18.15
      - - 2020.985
        - 23.18
      - - 2021.5432
        - 19.79
      - - 2021.9832
        - 19.77
      - - 2022.5405
        - 18.43
      - - 2022.9797
        - 17.96
      - - 2023.5451
        - 19.79
      - - 2023.9848
        - 20.86
      - - 2024.5422
        - 16.49
    - label: Gaia DR4 G (optical)
      color: '#1d4ed8'
      style: points
      points:
      - - 2014.64496
        - 40.25
      - - 2014.64517
        - 39.92
      - - 2014.86003
        - 86.99
      - - 2014.86023
        - 84.3
      - - 2014.90179
        - 57.26
      - - 2014.90199
        - 58.49
      - - 2015.00454
        - 45.76
      - - 2015.08028
        - 54.26
      - - 2015.08048
        - 55.75
      - - 2015.15896
        - 39.5
      - - 2015.15917
        - 38.62
      - - 2015.28301
        - 33.7
      - - 2015.28349
        - 43.87
      - - 2015.34511
        - 79.98
      - - 2015.34531
        - 77.67
      - - 2015.346
        - 76.54
      - - 2015.55263
        - 93.6
      - - 2015.73572
        - 34.38
      - - 2015.73593
        - 35.62
      - - 2015.7727
        - 26.05
      - - 2015.7729
        - 30.81
      - - 2015.88889
        - 78.07
      - - 2015.88909
        - 77.25
      - - 2015.93632
        - 64.19
      - - 2016.03458
        - 34.31
      - - 2016.11872
        - 72.27
      - - 2016.19195
        - 43.02
      - - 2016.19215
        - 39.59
      - - 2016.38905
        - 70.69
      - - 2016.38925
        - 71.64
      - - 2016.4951
        - 73.77
      - - 2016.4953
        - 72.17
      - - 2016.59107
        - 44.69
      - - 2016.76868
        - 85.91
      - - 2016.76889
        - 88.81
      - - 2016.8036
        - 95.16
      - - 2016.80381
        - 93.96
      - - 2016.97133
        - 19.88
      - - 2017.06482
        - 95.78
      - - 2017.06502
        - 96.73
      - - 2017.15821
        - 100.65
      - - 2017.22646
        - 99.27
      - - 2017.22667
        - 100.02
      - - 2017.35873
        - 98.2
      - - 2017.35921
        - 99.02
      - - 2017.52776
        - 99.37
      - - 2017.62899
        - 99.69
      - - 2017.68355
        - 99.99
      - - 2017.80043
        - 71.2
      - - 2017.80064
        - 70.41
      - - 2017.83535
        - 94.12
      - - 2017.83555
        - 94.79
      - - 2017.94608
        - 88.47
      - - 2017.94629
        - 84.8
      - - 2018.00699
        - 96.63
      - - 2018.09542
        - 98.84
      - - 2018.19941
        - 100.86
      - - 2018.19989
        - 100.39
      - - 2018.26287
        - 98.83
      - - 2018.26308
        - 98.71
      - - 2018.26356
        - 98.12
      - - 2018.26376
        - 98.43
      - - 2018.39425
        - 102.46
      - - 2018.39446
        - 106.85
      - - 2018.47296
        - 99.0
      - - 2018.47316
        - 97.12
      - - 2018.56006
        - 104.65
      - - 2018.71309
        - 100.27
      - - 2018.7133
        - 98.92
      - - 2018.83066
        - 98.69
      - - 2018.83086
        - 99.78
      - - 2018.86831
        - 101.92
      - - 2018.97515
        - 103.08
      - - 2019.04337
        - 98.69
      - - 2019.12683
        - 98.88
      - - 2019.12704
        - 100.26
      - - 2019.24177
        - 99.08
      - - 2019.24197
        - 98.53
      - - 2019.24246
        - 99.12
      - - 2019.30271
        - 103.44
      - - 2019.30291
        - 104.07
      - - 2019.30339
        - 102.19
      - - 2019.3036
        - 103.08
      - - 2019.42861
        - 103.04
      - - 2019.51346
        - 101.04
      - - 2019.51367
        - 102.68
      - - 2019.54856
        - 101.9
      - - 2019.54877
        - 101.32
      - - 2019.63653
        - 104.21
      - - 2019.63701
        - 105.68
      - - 2019.75563
        - 102.12
      - - 2019.75583
        - 101.11
      - - 2019.81544
        - 99.27
      - - 2019.81592
        - 99.88
      - - 2019.81613
        - 99.59
      - - 2020.01563
        - 98.53
    - label: Pan-STARRS1 DR2 (optical, clean)
      color: '#7c3aed'
      style: points
      points:
      - - 2010.4888
        - 90.66
      - - 2010.48884
        - 90.96
      - - 2010.56555
        - 96.56
      - - 2010.56559
        - 95.25
      - - 2010.67465
        - 100.88
      - - 2010.67468
        - 99.13
      - - 2010.73213
        - 79.14
      - - 2010.73216
        - 77.99
      - - 2010.87685
        - 97.56
      - - 2010.87687
        - 100.0
      - - 2010.9561
        - 50.83
      - - 2010.95613
        - 49.91
      - - 2011.54011
        - 84.7
      - - 2011.54012
        - 88.73
      - - 2011.54283
        - 74.57
      - - 2011.54285
        - 75.48
      - - 2011.78067
        - 31.39
      - - 2011.78069
        - 31.41
      - - 2012.59148
        - 66.41
      - - 2012.5915
        - 65.81
      - - 2012.59981
        - 92.73
      - - 2012.74438
        - 111.88
      - - 2012.75811
        - 99.72
      - - 2012.75813
        - 100.29
      - - 2012.84535
        - 50.65
      - - 2012.84539
        - 56.26
      - - 2012.84805
        - 52.72
      - - 2012.84807
        - 44.4
      - - 2013.66699
        - 87.95
      - - 2013.66701
        - 87.32
      - - 2013.71649
        - 89.38
      - - 2013.76282
        - 96.39
      - - 2013.76284
        - 103.75
      - - 2013.80118
        - 105.91
      - - 2013.89374
        - 84.61
      - - 2014.90127
        - 85.74
      - - 2014.90403
        - 82.58
      - - 2014.90674
        - 113.45
      - - 2014.90677
        - 87.25
    - label: ZTF DR23 zr (optical, incl. 2020 dip)
      color: '#0d9488'
      style: points
      points:
      - - 2018.27245
        - 98.46
      - - 2018.37094
        - 99.49
      - - 2018.37911
        - 98.18
      - - 2018.41458
        - 109.67
      - - 2018.42828
        - 100.26
      - - 2018.44181
        - 93.93
      - - 2018.45852
        - 108.72
      - - 2018.4722
        - 99.58
      - - 2018.48852
        - 104.03
      - - 2018.50214
        - 108.84
      - - 2018.5241
        - 104.36
      - - 2018.54882
        - 105.11
      - - 2018.56256
        - 105.36
      - - 2018.57322
        - 103.66
      - - 2018.57883
        - 102.93
      - - 2018.58979
        - 100.0
      - - 2018.59521
        - 102.33
      - - 2018.6172
        - 102.92
      - - 2018.6306
        - 103.65
      - - 2018.64185
        - 98.28
      - - 2018.64698
        - 99.61
      - - 2018.65014
        - 109.65
      - - 2018.65792
        - 101.33
      - - 2018.66339
        - 99.77
      - - 2018.67165
        - 96.92
      - - 2018.67993
        - 101.13
      - - 2018.69107
        - 104.74
      - - 2018.7046
        - 97.58
      - - 2018.71538
        - 91.59
      - - 2018.72609
        - 98.56
      - - 2018.73992
        - 104.28
      - - 2018.8495
        - 97.98
      - - 2018.86589
        - 106.16
      - - 2018.88217
        - 97.19
      - - 2018.88733
        - 97.4
      - - 2018.90956
        - 101.82
      - - 2018.95625
        - 97.71
      - - 2018.97772
        - 99.93
      - - 2018.97775
        - 98.34
      - - 2018.97778
        - 102.1
      - - 2018.9778
        - 102.12
      - - 2018.97783
        - 101.45
      - - 2018.97785
        - 98.67
      - - 2018.97795
        - 98.34
      - - 2018.97798
        - 102.54
      - - 2018.978
        - 99.68
      - - 2018.97803
        - 99.66
      - - 2018.97805
        - 104.98
      - - 2018.97808
        - 99.33
      - - 2018.97811
        - 98.94
      - - 2018.98894
        - 99.42
      - - 2018.98897
        - 105.5
      - - 2018.989
        - 99.74
      - - 2018.98903
        - 99.01
      - - 2018.98905
        - 93.15
      - - 2018.98908
        - 95.93
      - - 2019.07356
        - 98.73
      - - 2019.42224
        - 104.11
      - - 2019.43867
        - 101.56
      - - 2019.46324
        - 100.83
      - - 2019.49058
        - 96.9
      - - 2019.50699
        - 102.99
      - - 2019.52856
        - 100.35
      - - 2019.54535
        - 99.97
      - - 2019.57258
        - 103.17
      - - 2019.60809
        - 99.66
      - - 2019.62192
        - 96.52
      - - 2019.63003
        - 99.51
      - - 2019.63563
        - 103.92
      - - 2019.64394
        - 95.03
      - - 2019.6821
        - 98.27
      - - 2019.6957
        - 103.62
      - - 2019.70068
        - 105.37
      - - 2019.70358
        - 99.1
      - - 2019.70943
        - 103.2
      - - 2019.71453
        - 99.72
      - - 2019.71984
        - 102.48
      - - 2019.72322
        - 104.05
      - - 2019.73122
        - 102.18
      - - 2019.75013
        - 99.34
      - - 2019.75557
        - 97.85
      - - 2019.76091
        - 101.3
      - - 2019.76413
        - 99.62
      - - 2019.76922
        - 96.42
      - - 2019.77201
        - 100.54
      - - 2019.77748
        - 97.54
      - - 2019.78277
        - 100.28
      - - 2019.78568
        - 108.05
      - - 2019.79372
        - 102.77
      - - 2019.79662
        - 97.57
      - - 2019.79663
        - 95.3
      - - 2019.79665
        - 99.19
      - - 2019.79666
        - 96.82
      - - 2019.79667
        - 96.67
      - - 2019.79669
        - 96.78
      - - 2019.79671
        - 99.16
      - - 2019.79672
        - 94.91
      - - 2019.79673
        - 100.57
      - - 2019.79675
        - 97.16
      - - 2019.79676
        - 100.14
      - - 2019.79678
        - 97.52
      - - 2019.79679
        - 102.51
      - - 2019.79681
        - 97.51
      - - 2019.8074
        - 97.93
      - - 2019.82383
        - 100.91
      - - 2019.83479
        - 101.84
      - - 2019.84044
        - 99.16
      - - 2019.84594
        - 102.16
      - - 2019.85416
        - 98.37
      - - 2019.87604
        - 102.24
      - - 2019.91695
        - 98.52
      - - 2020.00168
        - 95.48
      - - 2020.07012
        - 98.0
      - - 2020.35581
        - 71.57
      - - 2020.35581
        - 73.45
      - - 2020.41054
        - 105.48
      - - 2020.44863
        - 55.12
      - - 2020.45714
        - 82.23
      - - 2020.45714
        - 82.13
      - - 2020.49
        - 99.47
      - - 2020.52004
        - 100.77
      - - 2020.53627
        - 103.3
      - - 2020.54732
        - 99.99
      - - 2020.55839
        - 98.68
      - - 2020.56645
        - 98.58
      - - 2020.5827
        - 96.72
      - - 2020.591
        - 104.76
      - - 2020.59926
        - 104.26
      - - 2020.61314
        - 93.17
      - - 2020.62939
        - 98.69
      - - 2020.64285
        - 103.06
      - - 2020.65688
        - 94.75
      - - 2020.67322
        - 107.45
      - - 2020.70326
        - 97.59
      - - 2020.72791
        - 98.8
      - - 2020.74966
        - 105.2
      - - 2020.77137
        - 97.18
      - - 2020.80691
        - 99.92
      - - 2020.84255
        - 101.88
      - - 2020.9
        - 98.41
      - - 2020.94107
        - 100.39
      - - 2020.98732
        - 106.51
      - - 2021.02291
        - 100.13
      - - 2021.09146
        - 97.78
      - - 2021.44538
        - 100.62
      - - 2021.49735
        - 103.91
      - - 2021.52205
        - 98.21
      - - 2021.54115
        - 96.24
      - - 2021.57951
        - 103.11
      - - 2021.62576
        - 101.48
      - - 2021.66945
        - 100.5
      - - 2021.6971
        - 102.77
      - - 2021.72696
        - 106.19
      - - 2021.82819
        - 105.93
      - - 2021.86093
        - 104.8
      - - 2022.34894
        - 97.56
      - - 2022.4665
        - 98.78
      - - 2022.5103
        - 101.63
      - - 2022.54332
        - 104.11
      - - 2022.59786
        - 100.53
      - - 2022.63613
        - 96.18
      - - 2022.6743
        - 92.89
      - - 2022.73732
        - 97.15
      - - 2022.76709
        - 98.96
      - - 2022.80269
        - 103.37
      - - 2022.83041
        - 101.73
      - - 2022.88488
        - 94.48
      - - 2022.93684
        - 93.46
      - - 2023.0164
        - 100.53
      - - 2023.44682
        - 97.89
      - - 2023.48788
        - 95.51
      - - 2023.53146
        - 96.95
      - - 2023.55617
        - 101.95
      - - 2023.58919
        - 101.77
      - - 2023.62446
        - 94.13
      - - 2023.6546
        - 97.78
      - - 2023.66298
        - 106.8
      - - 2023.70952
        - 93.78
      - - 2023.74171
        - 96.56
      - - 2023.78038
        - 99.43
      - - 2023.81313
        - 100.64
      - - 2023.85402
        - 99.3
      - - 2023.93901
        - 104.3
      - - 2024.41588
        - 95.23
      - - 2024.47603
        - 101.52
      - - 2024.53363
        - 97.54
      - - 2024.58017
        - 92.8
      - - 2024.62132
        - 97.14
      - - 2024.65393
        - 96.13
      - - 2024.6841
        - 96.96
      - - 2024.73299
        - 99.49
      - - 2024.78261
        - 99.28
      - - 2024.83149
        - 94.04
      - - 2024.87244
        - 93.76
      - - 2024.92742
        - 91.55
      - - 2024.96582
        - 105.82
      - - 2025.00929
        - 97.97
      - - 2025.03946
        - 98.86
      - - 2025.42601
        - 101.06
      - - 2025.47285
        - 100.02
      - - 2025.5026
        - 98.14
      - - 2025.62301
        - 98.01
      - - 2025.66427
        - 95.89
      - - 2025.69403
        - 104.65
      - - 2025.75444
        - 102.44
reproduce:
  command: python3 findings/code/gaia-dr4-disk-collapse-4153472/reproduce.py
  files:
  - path: findings/code/gaia-dr4-disk-collapse-4153472/reproduce.py
    label: Standalone offline verifier (NEOWISE collapse/centroid, PS1/Gaia/ZTF photometry, 3xMAD reddening)
  - path: findings/code/gaia-dr4-disk-collapse-4153472/neowise_visits.csv
    label: 22 NEOWISE-R visit-level medians and centroid offsets (2014.04-2024.54)
  - path: findings/code/gaia-dr4-disk-collapse-4153472/neowise_exposures.csv
    label: 455 raw IRSA NEOWISE-R single-exposure measurements within 3.5 arcsec
  - path: findings/code/gaia-dr4-disk-collapse-4153472/gaia_dr4_epoch_phot.csv
    label: 96 Gaia DR4 G/BP/RP epoch photometry transits
  - path: findings/code/gaia-dr4-disk-collapse-4153472/ps1_dr2_phot.csv
    label: 39 clean Pan-STARRS1 DR2 single-epoch detections (2010-2014)
  - path: findings/code/gaia-dr4-disk-collapse-4153472/ztf_clean_phot.csv
    label: 3,459 clean SNAD ZTF DR23 epochs across 9 oids (incl. May-Jun 2020 ZTF20aazfbcj dip)
  - path: findings/code/gaia-dr4-disk-collapse-4153472/archival_context.json
    label: Archival 2MASS, AllWISE, CatWISE2020, Gaia DR4, neighbor & prior-catalog metadata
credit:
  observed_by: 2MASS, WISE/AllWISE, NEOWISE-R, Pan-STARRS1 DR2, ESA Gaia DR4, ZTF DR23
  measured_by: Parker Tenney (@parker-spec)
  found_by: Parker Tenney (@parker-spec)
data:
  survey: NEOWISE-R + Gaia DR4 + Pan-STARRS1 DR2 + ZTF DR23 + AllWISE + 2MASS
  release: NEOWISE-R Final / Gaia DR4 / PS1 DR2 / ZTF DR23
  usage_rules: public archive
known_check:
  date: '2026-12-10'
  sources:
  - SIMBAD (<=15")
  - AAVSO VSX
  - Heinze+2018 ATLAS Variables (J/AJ/156/241)
  - Chen+2020 ZTF Variables (J/ApJS/249/18 table2 + table3)
  - ASAS-SN Variables (II/366)
  - Mowlavi+2021 Gaia DR2 LAV (J/A+A/648/A44/tabled1)
  - Vioque+2020 IPHAS+Gaia+AllWISE PMS ML (J/A+A/638/A21/sample)
  - ESA Gaia DR4 vari_classifier_result / vari_yso / vari_rotation_modulation
  - Gaia DR3 I/358 & Gavras+2023 (J/A+A/674/A22)
  - Kuhn+2021 SPICY, Marton+2019/2023, Park+2021 NEOWISE YSO Variables
  - arXiv, Zenodo, OpenAlex (through Dec 2026) & Skydex internal dedup
  result: 3 prior optical/PMS catalog mentions transparently cited (Mowlavi+2021 unclassified DR2 LAV, Vioque+2020
    pPMS=0.433, Gaia DR4 Ovr prob_yso=0.6139 with best_class=NULL); 0 matches in SIMBAD, VSX, ATLAS, Chen+2020 ZTF,
    ASAS-SN, SPICY, Marton+2019/2023, Park+2021 NEOWISE YSOs, Gaia DR3 I/358, arXiv, Zenodo, OpenAlex, or Skydex.
    The 2017 mid-IR disk collapse is unpublished.
reported_to: "not yet"
---

# gaia-dr4-disk-collapse-4153472 — Gaia DR4 2010421002384153472

## Core Discovery: Unpublished Synchronized 2017 Mid-IR Warm-Disk Collapse
We report an **unpublished, synchronized 2017 mid-infrared warm-dust disk collapse** in the Galactic-plane star **Gaia DR4 2010421002384153472** (`AllWISE J231432.72+583158.4`, `2MASS 23143272+5831585`, `RA = 348.636351°`, `Dec = +58.532903°`, `l = 110.56°`, `b = -1.99°`), directly coupled to the abrupt cessation of more than six years of deep optical dipping across four independent time-domain surveys (`2000–2025`):

1. **Transient Warm-Dust Excess & Dramatic 2017.0–2017.5 Collapse (`NEOWISE-R` + `AllWISE` + `2MASS`):**
   - **Pre-Excess Bare Photosphere (`2MASS`, `2000-06-07` / `2000.43`):** `J = 15.182 ± 0.056`, `H = 14.216 ± 0.060`, `K_s = 13.587 ± 0.040` (`ph_qual = AAA`, `cc_flg = 000`, `bl_flg = 111`, `sep = 0.09"`). This closely matches the post-2018 NEOWISE bare-photosphere plateau (`W1 = 13.69`, `W2 = 13.60`), demonstrating that the strong `2010–2016` mid-IR excess was **transient** rather than a permanent disk!
   - **Active Warm-Excess Era (`2010` AllWISE through `2016.54` NEOWISE-R):** AllWISE (`2010`, `sep = 0.04"`) measured `W1 = 12.462 ± 0.023 (SNR = 46.8)`, `W2 = 11.952 ± 0.022 (SNR = 50.4)`, `W1 - W2 = +0.510`. Across the first 6 NEOWISE-R visits (`2014.04–2016.54`), the target remained bright and red at `W1 = 12.391–12.746` (median `12.501`), `W2 = 11.814–12.208` (median `11.990`), `W1 - W2 = +0.486 to +0.578` (median `+0.536`, peak `+0.578` at `2014.55`, `w1snr = 36.9–44.1`, `w2snr = 23.7–31.5`).
   - **2017.0–2017.5 Collapse:** Between `2017.001` (`W1 = 12.902, W2 = 12.446, W1 - W2 = +0.456`, `N_clean = 18/19`) and `2017.546` (`W1 = 13.589, W2 = 13.431, W1 - W2 = +0.159`, `N_clean = 34/35`, `w2snr = 10.8`), the warm dust emission collapsed precipitously within `~6` months.
   - **2017.996 Mid-IR Rebound Aligned with Gaia's 2017.80 Dip:** Visit 9 (`2017.996`, `MJD 58117.4`, `N_clean = 18/20`) exhibits a statistically significant temporary re-brightening to `W1 = 13.281, W2 = 12.902, W1 - W2 = +0.380` (`w2snr = 15.1`, vector offset `0.071"`), temporally aligned with Gaia DR4's paired secondary optical dip at `2017.80` (`MJD 58046.11/58046.18`, `ΔG = +0.369/+0.381 mag`, `70–71%` flux) and shallow dip at `2017.95` (`ΔG = +0.13/+0.18 mag`).
   - **Post-Collapse Bare-Photosphere Floor (`2019.54–2024.54`, 11 visits):** `W1 = 13.634–13.840` (median `13.694`), `W2 = 13.401–13.771` (median `13.604`), `W1 - W2 = +0.004 to +0.233` (median `+0.102`; final `2024.54` visit `+0.069`). From the `2014.04` bright peak (`W1 = 12.391, W2 = 11.814`) to the `2019.5–2023.0` plateau (`v19: W1 = 13.743, W2 = 13.678`), the collapse amplitude is **`ΔW1 = +1.352 mag`, `ΔW2 = +1.864 mag` (`82.0%` loss at `4.6 μm`)**, reaching **`ΔW1 = +1.449 mag`, `ΔW2 = +1.957 mag` (`83.5%` loss)** at visit 22 (`2024.542`), with a bright-era-to-faint-era median drop of `ΔW1 = +1.193 mag`, `ΔW2 = +1.613 mag` (`W1 - W2: +0.536 → +0.102`).
   - **AllWISE `W4` (`22 μm`) Detection:** AllWISE (`2010`) also records `W3 = 12.211 ± 0.383 (SNR = 2.8)` and a `9.6σ` `22 μm` detection at **`W4 = 7.313 ± 0.113`** (`w4rchi2 = 1.15`, `ph_qual = AACB`, `cc_flags = 0h00`, `ext_flg = 0`, `nb = 1`, `na = 0`). Given WISE's `12"` W4 beam at `l = 110.56°, b = -1.99°`, this `22 μm` flux could reflect either a cold outer dust reservoir or structured Galactic-plane H II / diffuse nebulosity and requires high-resolution mid-IR imaging to separate.

2. **NEOWISE-R `6.4"` PSF Blend & Sub-Quarter-Arcsecond Centroid-Lock Proof:**
   - Across all `455` IRSA `neowiser_p1bs_psd` exposures within `3.5"` (`418` clean `cc_flags = 0000` frames across `22` visits `2014.037–2024.542`), the profile-fit metrics stay textbook point-source clean: `nb = 1.0`, `w1rchi2 = 1.13–1.77`, `w2rchi2 = 0.58–1.10`.
   - Visit-median centroid offsets relative to Gaia DR4 stay tightly locked within **`med_dRA ∈ [-0.050", +0.108"]`** and **`med_dDec ∈ [-0.184", +0.057"]`** across the entire 10.5-year baseline, with a maximum vector centroid shift of **`0.213"` (`< 0.25"`)** across all 22 visits (median per-exposure radial separation `0.062"–0.114"` bright era; `0.123"` at `2017.996` rebound; `0.155"–0.301"` across the `13` post-rebound faint visits `2018.5–2024.5`, peaking at `2018.9838` [`vec_sep = 0.213"`], and `0.155"–0.264"` across the `11` `2019.5–2024.5` plateau visits) and **zero pull toward any neighbor**.
   - **Exoneration of the `6.74"` SE Neighbor (`Gaia DR4 2010421002384152192`):** The nearest Gaia DR4 source (`sep = 6.74"`, `ΔRA cos(Dec) = +5.81"`, `ΔDec = -3.42"`, `G = 18.583`, `BP-RP = 1.774`, `RUWE = 0.982`) is officially `NON_VARIABLE` (`phot_variable_score = 0.000159`), completely flat across **`3,421` clean SNAD ZTF DR23 epochs** (`zr` median `18.55`, `MAD = 0.041 mag`), `2.0–3.8 mag` fainter in CatWISE2020 (`J231433.48+583154.5 @ 7.12"`, `W1 = 15.742, W2 = 15.741`), and `1.84 mag` fainter in 2MASS (`23143358+5831540 @ 8.01"`, `K_s = 15.423`). Meanwhile, CatWISE2020's elevated `rchi2` on the target (`12.0` in W1, `31.3` in W2 at `W1 = 12.673, W2 = 12.206`) is directly explained by coadding the bright (`2010–2016`) and faint (`2017–2018`) eras across the collapse.

## Multi-Survey Optical Light Curve, Blending Audit & Post-Collapse Residual Dip
- **Pan-STARRS1 DR2 Pre-Gaia Dips (`2010.49–2014.91`, `39` clean `sep <= 1.0"`, `psfQfPerfect >= 0.85` detections bundled in `code/ps1_dr2_phot.csv`):**
  - `2010.956` (`MJD 55546.216, 55546.228`): paired `z = 17.592, 17.612` (`Δz = +0.43/+0.45 mag` from median `17.163`; `+0.63/+0.65 mag` from 2010.49 bright baseline `16.962`; `qfP = 0.922/0.921`, `sep <= 0.03"`).
  - `2011.781` (`MJD 55847.391, 55847.398`): paired `z = 18.115, 18.115` (`Δz = +0.953 mag` from median; `+1.153 mag` from 2010.49 baseline; `SNR = 39.5/44.3`, `qfP = 0.999/0.998`, `sep <= 0.04"`).
  - `2012.845–2012.848` (`MJD 56236.266–56237.257`): 4 consecutive clean `g` exposures `20.262–20.519` (`Δg = +0.62 to +0.88 mag` vs `2013.763` bright `g = 19.60–19.68`, `qfP >= 0.993`, `sep <= 0.08"`).
  - *Artifact hygiene:* Raw PS1 DR2 includes a single offset ghost at `2012.591` (`z = 19.041`, `sep = 2.88"`, `qfP = 0.232`), which is cleanly excluded by our `sep <= 1.0", qfP >= 0.85` filter.
- **Gaia DR4 Optical Dips (`2014.65–2020.02`, `96` epochs in `code/gaia_dr4_epoch_phot.csv`):**
  - **Rock-solid paired 2-FOV dips (`2014.6–2016.6`):** `16` paired transits (`>= 0.5 mag` deep) across `8` independent scan pairs reaching **`ΔG = +1.18 to +1.46 mag` (`66–74%` flux loss)** — topped by `MJD 57305.477/57305.551` (`ΔG = +1.460/+1.278 mag`, `73.9%/69.2%` blocked), `MJD 57126.619/57126.795` (`ΔG = +1.181/+0.894 mag`), and `MJD 57291.973/57292.047` (`ΔG = +1.159/+1.121 mag`) — followed by abrupt return to `~100%` baseline in early `2017` and the paired `2017.80` secondary dip (`MJD 58046.108/58046.182`, `ΔG = +0.369/+0.381 mag`, `71.2%/70.4%` flux).
  - **Explicit caveat on the single deepest transit:** The deepest individual epoch (`MJD 57743.279` / `2016.971`, `ΔG = +1.754 mag` / `80.1%` flux loss) is a **single unpaired transit** with achromatic color (`Δ(BP-RP) = -0.094 mag`), and should not be conflated with the multi-FOV paired dips (`66–74%` flux loss).
- **Gaia DR4 BP/RP Blending Disclosure & Corrected Clean Reddening Slope:**
  - While Gaia DR4 G-band astrometry and photometry are unblended (`unreliable_g_photometry = false`, `blended = 0`, `RUWE = 1.012`, `ipd_frac_multi_peak = 0.0`, `0` neighbors `<= 4"`), `gaiadr4.all_source_photometry` flags **`phot_bp_n_blended_transits = 95` and `phot_rp_n_blended_transits = 95` (`100%` of BP/RP prism windows blended)**, `phot_bp_n_contaminated_transits = 3`, `phot_rp_n_contaminated_transits = 5`, `phot_proc_flag = 4`, and `phot_bp_neg = 1`.
  - Consequently, naive unclipped OLS on all `N = 86` simultaneous BP/RP epochs is severely corrupted (`d(BP-RP)/dG = +0.725 ± 0.185`) by **9 prism-blend glitches** — `8` RP-brightening glitches (`Δ(RP-G) < -0.25 mag`, led by `MJD 57365.240 RP = 12.740 -> Δ(BP-RP) = +4.605` and `MJD 58530.576 RP = 14.551 -> Δ(BP-RP) = +1.866`) plus `1` BP-brightening glitch (`MJD 58572.807 BP = 17.898 -> Δ(BP-RP) = -1.130`).
  - Excising those `9` prism-blend glitches leaves `N = 77` unglitched simultaneous epochs with a non-parametric **Theil-Sen median slope of `d(BP-RP)/dG = +0.365`** (`dRP/dG = +0.964 ± 0.012`). Applying iterative **`3×MAD` sigma-clipping** on both `Δ(BP-RP)` and `ΔRP` residuals (which also excises faint-BP noise outliers and the unpaired achromatic `MJD 57743` point, leaving **`N = 65`**) yields **`d(BP-RP)/dG = +0.372 ± 0.072`** (`dRP/dG = +0.939 ± 0.019`; color-only `3×MAD` clipped `N = 69`: `+0.372 ± 0.079`). Thus the true reddening slope is **shallower/greyer than standard ISM `R_V = 3.1` (`d(BP-RP)/dG = +0.50`, `dRP/dG = +0.72`)**, consistent with evolved large-grain (`> μm`) or optically thick circumstellar dust clumps rather than steep ISM-like extinction.
- **ZTF DR23 Post-Collapse Quiescence & May–June 2020 Residual Dip (`3,459` clean epochs across `9` SNAD oids, `2018.27–2025.80`):**
  - Post-collapse ZTF DR23 photometry is predominantly quiescent (`N_zr = 2,007`, median `zr = 17.928`, `MAD = 0.040 mag`, `0` dips `>= 0.50 mag` outside May–June 2020), **except for one real residual occultation in May–June 2020 (`ZTF20aazfbcj`, `MJD 58979–59016`)** confirmed independently across **two overlapping ZTF fields (`oid 804214100031084` and `oid 832204400023961`)**:
    - `MJD 58979.459 / 58979.460` (`2020-05-10`): BOTH fields detect `zr = 18.299 / 18.262` (`Δzr = +0.363 / +0.335 mag` vs oid median; `+0.388 / +0.360 mag` vs bright p25 baseline).
    - `MJD 59013.361` (`2020-06-13`): `oid 804214100031084` deepens to `zr = 18.582` (`Δzr = +0.647 mag` vs median / `+0.672 mag` vs p25; `55.1%` flux).
    - `MJD 59016.471 / 59016.471` (`2020-06-16`): BOTH fields confirm the recovery tail `zr = 18.139 / 18.149` (`Δzr = +0.212 / +0.214 mag` vs median; `+0.237 / +0.239 mag` vs p25).
  - This residual clump passage proves that inner-disk clearing in 2017 dramatically depleted—without 100% eliminating—residual orbiting dust clumps.

## Host Properties, Distance Uncertainty & Galactic-Plane Extinction
- **Distance Uncertainty (`d ~ 2.4–4.2 kpc`):** Gaia DR4 measures `ϖ = 0.2355 ± 0.0697 mas` (`3.38σ`; raw `1/ϖ = 4.25 kpc`, or `3.46 kpc` after applying `tentative_parallax_bias = -0.0533 mas`), compared to Gaia DR3 `ϖ = 0.4255 ± 0.1272 mas` (`2.35 kpc`) and Gaia DR4 `distance_gspphot = 3.33 kpc`.
- **Extinction-Corrected CMD Position:** Lying directly in the Galactic plane (`l = 110.56°, b = -1.99°`), the star suffers heavy foreground extinction (`Gaia DR4 ap_xp`: **`A_G = 2.659 mag`**, **`E(BP-RP) = 1.395 mag`**, `T_eff = 5304 K`, `log g = 3.60`, `[M/H] = -0.54`, `classprob_dsc_combmod_star = 1.000`). Correcting the raw CMD position (`M_G = 4.80`, `BP-RP = 2.32` at `4.25 kpc`) yields intrinsic **`(BP-RP)_0 = 0.925`** and **`M_G,0 = +2.67` at `3.33 kpc`** (`+2.14 to +3.42` across `d = 2.4–4.2 kpc`) — placing the host as a reddened late-G/early-K pre-MS star or subgiant rather than an unreddened low-mass dwarf.
- **Physical Interpretation (*TYC 8241 2652 1* / Rapid Inner-Disk Clearing Analog):** The combination of (i) a `2000.43` 2MASS `K_s = 13.59` bare-photosphere epoch, (ii) a `>= 6.5`-year transient warm-dust excess (`2010–2016.5`, `W1 - W2 ~ +0.54`) paired with grey/large-grain optical occultations, (iii) an abrupt `~6`-month `2017.0–2017.5` `1.86-mag` `4.6 μm` collapse synchronized with optical dip cessation, (iv) a `2017.996` mid-IR rebound paired with Gaia's `2017.80` dip, and (v) a solitary `2020.4` residual ZTF clump passage strongly favors rapid clearing of a transient inner warm-dust veil or post-collision planetary debris cloud (analogous to TYC 8241 2652 1, Melis et al. 2012) or an extreme UXor/dipper inner-disk structural transition.

## Prior Catalog Attribution & Novelty Audit
We transparently cite **all three prior catalog mentions** of this star (none of which report or analyze its 2017 mid-IR disk collapse):

| Source / Catalog | Status | Detail |
| --- | --- | --- |
| **Mowlavi et al. (2021, A&A, 648, A44)** `J/A+A/648/A44/tabled1` | **PRIOR OPTICAL FLAG** | `Gaia DR2 2010421002384153472` (`sep = 0.017"`): unclassified Gaia DR2 LAV candidate (`G = 18.235`, `AmpG = 0.1540`, `datasetB = 0`, `datasetC = 0`). |
| **Vioque et al. (2020, A&A, 638, A21)** `J/A+A/638/A21/sample` | **PRIOR ML EVALUATION** | `IVPHAS J231432.71+583158.6` (`sep = 0.009"`): evaluated in full IPHAS+Gaia+AllWISE PMS ML sample (`pPMS = 0.433 ± 0.031`, `pOther = 0.557`; below high-confidence PMS cut). |
| **ESA Gaia DR4 `vari_classifier_result` (2026)** | **PRIOR UNASSIGNED SCORE** | `phot_variable_flag = VARIABLE` (`score = 0.9994`), Ovr #1 class `prob_yso = 0.6139` (`prob_s = 0.2534`), `classifier_best_class_name = NULL`; `0` rows in `vari_yso` or `vari_rotation_modulation`. |
| **ALeRCE / ZTF Alerts & NED** | **CONTEXT NOTE** | `ZTF20aazfbcj` (`ndet = 5`, `stellar`) triggered by May–Jun 2020 dip; NED automated `WISEA J231432.72+583158.4 (Extragalactic)` refuted by Gaia DR4 `pm = 4.58 mas/yr`, `plx = 0.236 mas`, `pStar = 1.000`. |
| **SIMBAD (`<= 15"`) & AAVSO VSX** | **CLEAR** | `0` matches (`25.8"` SIMBAD EB* `ZTF J231430.76+583219.2` is unrelated). |
| **Heinze+2018 ATLAS (`J/AJ/156/241`) & Chen+2020 ZTF (`table2` + `table3`)** | **CLEAR** | `0` matches in both periodic and irregular/suspected variable tables. |
| **ASAS-SN (`II/366`), Gaia DR3 `I/358`, Gavras+2023** | **CLEAR** | `0` matches. |
| **YSO & NEOWISE Disk Catalogs (SPICY, Marton+2019/2023, Park+2021, Prisinzano+2022, Zari+2018, Fratta+2021)** | **CLEAR** | `0` matches across all mid-IR YSO / NEOWISE variable / H-alpha excess / open-cluster catalogs. |
| **arXiv, Zenodo (incl. Dec 2026), OpenAlex & Live Skydex** | **CLEAR** | `0` literature publications across all Gaia / AllWISE / 2MASS / ZTF / IVPHAS aliases; `0` matches in Skydex. |

## Reproducibility
Run `python reproduce.py` inside `findings/code/gaia-dr4-disk-collapse-4153472/` to recompute and verify every single NEOWISE-R collapse/centroid, Pan-STARRS1 DR2, Gaia DR4 clean sigma-clipped reddening, ZTF DR23 May–June 2020 dip, and extinction-corrected host metric offline directly from the bundled archival tables (`zero` network calls, exit code `0`).
