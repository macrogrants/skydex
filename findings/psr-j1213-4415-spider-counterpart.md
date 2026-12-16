---
id: psr-j1213-4415-spider-counterpart
name: Gaia DR4 6144679731792483072 (Candidate 5.82-hr Optical Spider Counterpart to PSR J1213-4415 / 4FGL J1213.9-4416)
short_description: Candidate 5.82-hr heated optical companion to 2.22 ms binary pulsar PSR J1213-4415 across 3 telescopes
claim: Candidate 5.8154-hour irradiated optical counterpart to the unpublished 2.22 ms MeerKAT TRAPUM binary millisecond pulsar PSR J1213-4415 inside the 68% core of unassociated gamma-ray source 4FGL J1213.9-4416. Across 105 barycentric epochs spanning 6.88 years (10,373 orbits; BMJD_TDB 56416.17-58929.60) from three independent telescopes, Gaia DR4 6144679731792483072 (G = 19.67, RUWE = 1.000, 1.36' from the Fermi centroid, matching PSR J1213-4415's -44 deg 15' declination) exhibits a coherent joint orbital period of P = 0.242309971 +/- 0.000000190 d (5.8154393 +/- 0.0000046 hr; Gaia DR4 weighted LS power = 0.9764, Baluev FAP = 1.90e-50, Delta G = 1.058 mag). Independent CTIO 4m DECam (NSC DR2, n = 22, Spearman rho = +0.953, p = 8.55e-12) and ANU SkyMapper DR4 (n = 11, rho = +0.918, p = 6.66e-5) photometry blindly phase-locks to Gaia's ephemeris and reveals an 8.5-sigma chromatic irradiation gradient (DECam Delta g = 1.39 +/- 0.05 mag vs. Delta r = 0.79 +/- 0.05 mag) with day-side maximum
  (g - r)_0 = -0.166 +/- 0.017 and night-side reddening (+0.244 mag in Gaia BP - RP, p = 3.23e-3; +0.31 mag in SkyMapper g - r). A 35.0-sigma proper motion (5.873 +/- 0.168 mas/yr) kinematically rules out RR Lyrae and HADS pulsators, and zero stars survive in 257 all-sky shifted off-plane Fermi controls or a 7.07 deg^2 local control field (P_chance < 6.82e-4 within 1.36'). Physical association with PSR J1213-4415 and black-widow vs. redback subtype await radio orbital timing confirmation.
claim_type: candidate detection
kind: spider-pulsar-binary
moving: false
known_host: false
discoverer: Jade Stokes (@jaderiverstokes)
discovered_date: '2026-12-15'
credit:
  observed_by: ESA Gaia (DR4), NOIRLab/CTIO 4m DECam (NSC DR2), ANU SkyMapper (DR4), Fermi-LAT (4FGL-DR4); unpublished radio MSP PSR J1213-4415 discovered by MeerKAT TRAPUM
  measured_by: Jade Stokes (@jaderiverstokes), with AI agent (Antigravity)
  found_by: Jade Stokes (@jaderiverstokes)
data:
  survey: ESA Gaia DR4, NOIRLab NSC DR2 (CTIO 4m DECam), ANU SkyMapper DR4, Fermi-LAT 4FGL-DR4
  release: Gaia DR4 (CDN77 EpochPhotometry & ARI TAP), NSC DR2, SkyMapper DR4, 4FGL-DR4 (gll_psc_v35.fit)
  usage_rules: All archival optical and gamma-ray datasets are public community releases; TRAPUM PSR J1213-4415 discovery metadata is cited from trapum.org/discoveries and Thongmeearkom et al. (2026, MNRAS 547, arXiv:2602.20811).
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 48
  survey: auto
  blink_surveys:
  - dss2
  - legacy
  - unwise
  figure: findings/assets/psr-j1213-4415-spider-counterpart/figure.webp
  figure_caption: (a) Localization inside 4FGL J1213.9-4416 (b = +18.1 deg) showing the Fermi 68% and 95% error ellipses, the -44 deg 15' declination strip matching TRAPUM PSR J1213-4415, Gaia DR4 6144679731792483072 at 1.36' inside the 68% core, and two faint radio/X-ray-quiet Gaia AGN. (b) 6.88-year (10,373-orbit) barycentric phase-folded light curve combining ESA Gaia DR4 G (72 epochs), CTIO 4m DECam g/r/i (22 total NSC DR2 epochs), and ANU SkyMapper DR4 g/r/i (11 total epochs) at P = 5.8154393 hr. (c) Implied peak-to-peak amplitude vs. effective wavelength showing the 8.5-sigma Wien-law irradiation gradient (DECam Delta g = 1.39 mag vs. Delta r = 0.79 mag), ruling out an achromatic W UMa contact binary.
coords:
  ra_deg: 183.49266
  dec_deg: -44.25691
  epoch_mjd: null
identifiers:
- Gaia DR4 6144679731792483072
- NSC DR2 166844_4396
- SkyMapper DR4 94126293
- 4FGL J1213.9-4416
- 3FGL J1213.9-4412
- PSR J1213-4415
summary_rows:
- label: Joint period (3-tel)
  value: 5.8154393 +/- 0.0000046 hr
  dim: 0.242309971 +/- 0.000000190 d · 105 epochs · 6.88 yr (10,373 orbits) · Gaia FAP 1.90e-50
- label: Blind ground phase lock
  value: DECam rho = +0.953 · SM rho = +0.918
  dim: CTIO 4m DECam p = 8.55e-12 (dphi = -0.010 +/- 0.006 cyc) · SkyMapper DR4 p = 6.66e-5
- label: Chromatic heating
  value: Delta g = 1.39 vs. Delta r = 0.79 mag
  dim: 8.5-sigma steeper in g than r (kills W UMa) · day-side (g-r)_0 = -0.166 · BP-RP +0.244 mag redder at min
- label: Fermi / TRAPUM match
  value: 1.36' from 4FGL centroid
  dim: Inside 68% core (r_norm_95 = 0.49) · Dec -44 deg 15'24.9" matches 2.22 ms binary PSR J1213-4415
- label: Astrometry & kinematics
  value: PM = 5.873 +/- 0.168 mas/yr (35.0-sigma)
  dim: RUWE = 1.000 · v_tan = 56-111 km/s at 2-4 kpc · rules out RR Lyrae (1,605 km/s) & HADS (669 km/s)
- label: Null controls
  value: 0 / 257 all-sky · 0 / 47 local (7.07 deg^2)
  dim: Empirical 95% UL density < 0.424 deg^-2 · single-source P_chance(<1.36') < 6.82e-4
viewer_data:
  plot:
    mode: phase
    title: 3-telescope 6.88-year phase-folded heating curve (P = 5.8154393 hr)
    x_label: Orbital phase (two cycles; day-side optical maximum at 0.0 and 1.0)
    y_label: Apparent magnitude (AB / Gaia G)
    invert_y: true
    x_min: 0.0
    x_max: 2.0
    series:
    - label: Gaia DR4 G 2-harmonic fit (Delta G = 1.058)
      color: '#111827'
      style: line
      points:
      - - 0.0
        - 19.138
      - - 0.0167
        - 19.14
      - - 0.0333
        - 19.145
      - - 0.05
        - 19.153
      - - 0.0667
        - 19.165
      - - 0.0833
        - 19.18
      - - 0.1
        - 19.197
      - - 0.1167
        - 19.218
      - - 0.1333
        - 19.242
      - - 0.15
        - 19.269
      - - 0.1667
        - 19.3
      - - 0.1833
        - 19.333
      - - 0.2
        - 19.371
      - - 0.2167
        - 19.411
      - - 0.2333
        - 19.455
      - - 0.25
        - 19.502
      - - 0.2667
        - 19.552
      - - 0.2833
        - 19.605
      - - 0.3
        - 19.659
      - - 0.3167
        - 19.715
      - - 0.3333
        - 19.771
      - - 0.35
        - 19.827
      - - 0.3667
        - 19.883
      - - 0.3833
        - 19.936
      - - 0.4
        - 19.987
      - - 0.4167
        - 20.034
      - - 0.4333
        - 20.077
      - - 0.45
        - 20.114
      - - 0.4667
        - 20.145
      - - 0.4833
        - 20.169
      - - 0.5
        - 20.186
      - - 0.5167
        - 20.195
      - - 0.5333
        - 20.195
      - - 0.55
        - 20.188
      - - 0.5667
        - 20.172
      - - 0.5833
        - 20.148
      - - 0.6
        - 20.116
      - - 0.6167
        - 20.078
      - - 0.6333
        - 20.033
      - - 0.65
        - 19.983
      - - 0.6667
        - 19.929
      - - 0.6833
        - 19.871
      - - 0.7
        - 19.81
      - - 0.7167
        - 19.748
      - - 0.7333
        - 19.686
      - - 0.75
        - 19.624
      - - 0.7667
        - 19.564
      - - 0.7833
        - 19.506
      - - 0.8
        - 19.451
      - - 0.8167
        - 19.399
      - - 0.8333
        - 19.352
      - - 0.85
        - 19.31
      - - 0.8667
        - 19.272
      - - 0.8833
        - 19.239
      - - 0.9
        - 19.211
      - - 0.9167
        - 19.188
      - - 0.9333
        - 19.169
      - - 0.95
        - 19.155
      - - 0.9667
        - 19.146
      - - 0.9833
        - 19.14
      - - 1.0
        - 19.138
      - - 1.0167
        - 19.14
      - - 1.0333
        - 19.145
      - - 1.05
        - 19.153
      - - 1.0667
        - 19.165
      - - 1.0833
        - 19.18
      - - 1.1
        - 19.197
      - - 1.1167
        - 19.218
      - - 1.1333
        - 19.242
      - - 1.15
        - 19.269
      - - 1.1667
        - 19.3
      - - 1.1833
        - 19.333
      - - 1.2
        - 19.371
      - - 1.2167
        - 19.411
      - - 1.2333
        - 19.455
      - - 1.25
        - 19.502
      - - 1.2667
        - 19.552
      - - 1.2833
        - 19.605
      - - 1.3
        - 19.659
      - - 1.3167
        - 19.715
      - - 1.3333
        - 19.771
      - - 1.35
        - 19.827
      - - 1.3667
        - 19.883
      - - 1.3833
        - 19.936
      - - 1.4
        - 19.987
      - - 1.4167
        - 20.034
      - - 1.4333
        - 20.077
      - - 1.45
        - 20.114
      - - 1.4667
        - 20.145
      - - 1.4833
        - 20.169
      - - 1.5
        - 20.186
      - - 1.5167
        - 20.195
      - - 1.5333
        - 20.195
      - - 1.55
        - 20.188
      - - 1.5667
        - 20.172
      - - 1.5833
        - 20.148
      - - 1.6
        - 20.116
      - - 1.6167
        - 20.078
      - - 1.6333
        - 20.033
      - - 1.65
        - 19.983
      - - 1.6667
        - 19.929
      - - 1.6833
        - 19.871
      - - 1.7
        - 19.81
      - - 1.7167
        - 19.748
      - - 1.7333
        - 19.686
      - - 1.75
        - 19.624
      - - 1.7667
        - 19.564
      - - 1.7833
        - 19.506
      - - 1.8
        - 19.451
      - - 1.8167
        - 19.399
      - - 1.8333
        - 19.352
      - - 1.85
        - 19.31
      - - 1.8667
        - 19.272
      - - 1.8833
        - 19.239
      - - 1.9
        - 19.211
      - - 1.9167
        - 19.188
      - - 1.9333
        - 19.169
      - - 1.95
        - 19.155
      - - 1.9667
        - 19.146
      - - 1.9833
        - 19.14
      - - 2.0
        - 19.138
    - label: ESA Gaia DR4 G (72 epochs, 2014-2020)
      color: '#4b5563'
      style: points
      points:
      - - 0.0421
        - 19.134
      - - 0.0841
        - 19.189
      - - 0.1164
        - 19.204
      - - 0.1216
        - 19.239
      - - 0.1338
        - 19.215
      - - 0.1392
        - 19.164
      - - 0.1451
        - 19.21
      - - 0.1482
        - 19.335
      - - 0.1483
        - 19.228
      - - 0.1541
        - 19.299
      - - 0.1602
        - 19.296
      - - 0.1808
        - 19.405
      - - 0.1855
        - 19.3
      - - 0.1863
        - 19.352
      - - 0.187
        - 19.364
      - - 0.2091
        - 19.41
      - - 0.2265
        - 19.421
      - - 0.26
        - 19.5
      - - 0.2622
        - 19.531
      - - 0.288
        - 19.627
      - - 0.2918
        - 19.607
      - - 0.323
        - 19.776
      - - 0.3476
        - 19.796
      - - 0.3496
        - 19.81
      - - 0.3764
        - 19.942
      - - 0.3858
        - 19.939
      - - 0.3892
        - 19.968
      - - 0.3978
        - 20.066
      - - 0.412
        - 20.007
      - - 0.4235
        - 20.038
      - - 0.4286
        - 20.07
      - - 0.4332
        - 20.062
      - - 0.4537
        - 20.181
      - - 0.4653
        - 20.208
      - - 0.4862
        - 20.172
      - - 0.4919
        - 20.138
      - - 0.4925
        - 20.079
      - - 0.4977
        - 20.182
      - - 0.5243
        - 20.117
      - - 0.5319
        - 20.195
      - - 0.5566
        - 20.152
      - - 0.5648
        - 20.206
      - - 0.5654
        - 20.194
      - - 0.5971
        - 20.13
      - - 0.6126
        - 20.08
      - - 0.6301
        - 20.094
      - - 0.6549
        - 19.943
      - - 0.6568
        - 20.01
      - - 0.6697
        - 19.962
      - - 0.6716
        - 19.623
      - - 0.6783
        - 19.911
      - - 0.6903
        - 19.839
      - - 0.6969
        - 19.813
      - - 0.729
        - 19.711
      - - 0.734
        - 19.694
      - - 0.7524
        - 19.577
      - - 0.7707
        - 19.46
      - - 0.7973
        - 19.475
      - - 0.8031
        - 19.279
      - - 0.8296
        - 19.381
      - - 0.8396
        - 19.296
      - - 0.8486
        - 19.319
      - - 0.8602
        - 19.243
      - - 0.862
        - 19.282
      - - 0.8737
        - 19.239
      - - 0.8801
        - 19.259
      - - 0.8809
        - 19.257
      - - 0.9245
        - 19.295
      - - 0.9437
        - 19.189
      - - 0.9621
        - 19.161
      - - 0.977
        - 19.157
      - - 0.9893
        - 19.068
      - - 1.0421
        - 19.134
      - - 1.0841
        - 19.189
      - - 1.1164
        - 19.204
      - - 1.1216
        - 19.239
      - - 1.1338
        - 19.215
      - - 1.1392
        - 19.164
      - - 1.1451
        - 19.21
      - - 1.1482
        - 19.335
      - - 1.1483
        - 19.228
      - - 1.1541
        - 19.299
      - - 1.1602
        - 19.296
      - - 1.1808
        - 19.405
      - - 1.1855
        - 19.3
      - - 1.1863
        - 19.352
      - - 1.187
        - 19.364
      - - 1.2091
        - 19.41
      - - 1.2265
        - 19.421
      - - 1.26
        - 19.5
      - - 1.2622
        - 19.531
      - - 1.288
        - 19.627
      - - 1.2918
        - 19.607
      - - 1.323
        - 19.776
      - - 1.3476
        - 19.796
      - - 1.3496
        - 19.81
      - - 1.3764
        - 19.942
      - - 1.3858
        - 19.939
      - - 1.3892
        - 19.968
      - - 1.3978
        - 20.066
      - - 1.412
        - 20.007
      - - 1.4235
        - 20.038
      - - 1.4286
        - 20.07
      - - 1.4332
        - 20.062
      - - 1.4537
        - 20.181
      - - 1.4653
        - 20.208
      - - 1.4862
        - 20.172
      - - 1.4919
        - 20.138
      - - 1.4925
        - 20.079
      - - 1.4977
        - 20.182
      - - 1.5243
        - 20.117
      - - 1.5319
        - 20.195
      - - 1.5566
        - 20.152
      - - 1.5648
        - 20.206
      - - 1.5654
        - 20.194
      - - 1.5971
        - 20.13
      - - 1.6126
        - 20.08
      - - 1.6301
        - 20.094
      - - 1.6549
        - 19.943
      - - 1.6568
        - 20.01
      - - 1.6697
        - 19.962
      - - 1.6716
        - 19.623
      - - 1.6783
        - 19.911
      - - 1.6903
        - 19.839
      - - 1.6969
        - 19.813
      - - 1.729
        - 19.711
      - - 1.734
        - 19.694
      - - 1.7524
        - 19.577
      - - 1.7707
        - 19.46
      - - 1.7973
        - 19.475
      - - 1.8031
        - 19.279
      - - 1.8296
        - 19.381
      - - 1.8396
        - 19.296
      - - 1.8486
        - 19.319
      - - 1.8602
        - 19.243
      - - 1.862
        - 19.282
      - - 1.8737
        - 19.239
      - - 1.8801
        - 19.259
      - - 1.8809
        - 19.257
      - - 1.9245
        - 19.295
      - - 1.9437
        - 19.189
      - - 1.9621
        - 19.161
      - - 1.977
        - 19.157
      - - 1.9893
        - 19.068
    - label: CTIO 4m DECam g (NSC DR2, 2013-2019)
      color: '#1d4ed8'
      style: points
      points:
      - - 0.0862
        - 19.238
      - - 0.4745
        - 20.553
      - - 0.8922
        - 19.359
      - - 0.9005
        - 19.319
      - - 1.0862
        - 19.238
      - - 1.4745
        - 20.553
      - - 1.8922
        - 19.359
      - - 1.9005
        - 19.319
    - label: CTIO 4m DECam r (NSC DR2, 2013-2019)
      color: '#dc2626'
      style: points
      points:
      - - 0.0937
        - 19.301
      - - 0.1409
        - 19.395
      - - 0.1471
        - 19.389
      - - 0.3258
        - 19.728
      - - 0.332
        - 19.769
      - - 0.3382
        - 19.769
      - - 1.0937
        - 19.301
      - - 1.1409
        - 19.395
      - - 1.1471
        - 19.389
      - - 1.3258
        - 19.728
      - - 1.332
        - 19.769
      - - 1.3382
        - 19.769
    - label: CTIO 4m DECam i (NSC DR2, 2013-2019)
      color: '#ea580c'
      style: points
      points:
      - - 0.2188
        - 19.324
      - - 0.2212
        - 19.471
      - - 0.2235
        - 19.352
      - - 0.306
        - 19.679
      - - 0.895
        - 19.342
      - - 0.8978
        - 19.35
      - - 1.2188
        - 19.324
      - - 1.2212
        - 19.471
      - - 1.2235
        - 19.352
      - - 1.306
        - 19.679
      - - 1.895
        - 19.342
      - - 1.8978
        - 19.35
    - label: ANU SkyMapper DR4 g/r/i (2015-2020)
      color: '#0d9488'
      style: points
      points:
      - - 0.0318
        - 18.798
      - - 0.1037
        - 19.315
      - - 0.1096
        - 19.176
      - - 0.1126
        - 19.48
      - - 0.1183
        - 19.348
      - - 0.1356
        - 19.365
      - - 0.3139
        - 19.686
      - - 0.6812
        - 20.174
      - - 0.687
        - 19.733
      - - 0.9492
        - 19.259
      - - 1.0318
        - 18.798
      - - 1.1037
        - 19.315
      - - 1.1096
        - 19.176
      - - 1.1126
        - 19.48
      - - 1.1183
        - 19.348
      - - 1.1356
        - 19.365
      - - 1.3139
        - 19.686
      - - 1.6812
        - 20.174
      - - 1.687
        - 19.733
      - - 1.9492
        - 19.259
reproduce:
  command: python3 findings/code/psr-j1213-4415-spider-counterpart/analyze.py
  files:
  - path: findings/code/psr-j1213-4415-spider-counterpart/analyze.py
    label: Standalone barycentric ephemeris, phase-lock, chromatic heating, 2P F-test, and control analysis script
  - path: findings/code/psr-j1213-4415-spider-counterpart/results.json
    label: Complete machine-readable output metrics generated by analyze.py
  - path: findings/code/psr-j1213-4415-spider-counterpart/gaia_ep.csv
    label: Exact ESA Gaia DR4 EpochPhotometry (72 G / 69 BP / 68 RP epochs) for source_id 6144679731792483072
  - path: findings/code/psr-j1213-4415-spider-counterpart/decam_nsc.csv
    label: Exact NOIRLab NSC DR2 CTIO 4m DECam photometry (22 epochs) for object 166844_4396
  - path: findings/code/psr-j1213-4415-spider-counterpart/skymapper.csv
    label: Exact ANU SkyMapper DR4 photometry (11 epochs) for object_id 94126293
  repo: null
  data_inputs: Public ESA Gaia DR4 (CDN77 EpochPhotometry Parquet + ARI Heidelberg TAP gaia_source/vari_rrlyrae), NOIRLab Astro Data Lab NSC DR2 (nsc_dr2.meas), ANU SkyMapper DR4 TAP, Fermi-LAT 4FGL-DR4 (gll_psc_v35.fit), HEASARC X-ray TAP (swiftlsxps, xmmssc, csc, erass1main), and public MeerKAT TRAPUM discoveries table (trapum.org/discoveries).
known_check:
  date: '2026-12-15'
  sources:
  - SIMBAD (Harvard TAP, 18" cone; verified on PSR J2339-0533)
  - NED (15" cone; verified on PSR J2339-0533)
  - AAVSO VSX via VizieR Harvard (B/vsx/vsx, all-sky)
  - ASAS-SN Variable Stars, CRTS South Variables, ATLAS Variables (VizieR)
  - Gaia DR3 & DR4 variability tables (vari_rrlyrae, vari_eclipsing_binary)
  - ATNF Pulsar Catalogue
  - MeerKAT TRAPUM public discoveries table (trapum.org/discoveries) & Thongmeearkom et al. (2026, arXiv:2602.20811)
  - arXiv, OpenAlex, Zenodo, and Skydex
  result: The MeerKAT TRAPUM discoveries table lists an unpublished UHF discovery PSR J1213-4415 (P_spin = 2.22 ms, DM = 60.5 pc cm^-3, binary = true, discovered 2024-12-16, project = FERMI; also flagged with a dagger without orbital parameters or coordinates in Thongmeearkom et al. 2026, MNRAS 547, arXiv:2602.20811). Zero published papers, zero orbital periods, zero optical counterparts, and zero prior variability entries exist for Gaia DR4 6144679731792483072 across SIMBAD, NED, VSX, ASAS-SN, CRTS, ATLAS, Gaia DR3/DR4 variability catalogs, ATNF, arXiv, OpenAlex, Zenodo, or Skydex. All external query paths were verified on positive control PSR J2339-0533; Dec = -44.26 deg lies south of Pan-STARRS1/ZTF and was checked with all-sky and Southern catalogs.
reported_to: not yet
---

## Evidence

Inside the 68% localization core of the bright, spectrally curved, steady unassociated gamma-ray source **4FGL J1213.9-4416** (`3FGL J1213.9-4412`; `Signif_Avg = 16.14`, `PLEC_SigCurv = 4.22`, `Variability_Index = 10.17`, `Flags = 0`, `l = 295.89 deg`, `b = +18.08 deg`), the MeerKAT TRAPUM survey lists an unpublished UHF millisecond pulsar discovery, **PSR J1213-4415** (`P_spin = 2.22 ms`, `DM = 60.5 pc cm^-3`, `binary = true`, observed `2024-11-24`, discovered `2024-12-16`, `SNR = 16.1`; also flagged without timing parameters or position in Thongmeearkom et al. 2026, MNRAS 547, `arXiv:2602.20811`, following two earlier L-band non-detections in Clark et al. 2023, `arXiv:2212.08528`). No optical counterpart, sub-arcminute localization, or orbital period has been published.

A frozen, all-sky off-plane (`|b| > 5 deg`) Gaia DR4 blind variability sweep across `257` unassociated pulsar-like 4FGL-DR4 ellipses, `257` matched `+1.0 deg` Galactic-longitude shifted null controls, and `14` blind known-spider benchmarks isolated **`Gaia DR4 6144679731792483072`** (`RA = 183.492660 deg`, `Dec = -44.256910 deg`, i.e., `12h 13m 58.24s, -44 deg 15' 24.9"`) as the lone non-benchmark survivor after removing `< 2.0"` Gaia along-scan visual blends and vetting against ground-based time series:

1. **Three-telescope 6.88-year barycentric phase lock (105 epochs, 10,373 orbits):**
   - **ESA Gaia DR4 (`72 G`, `69 BP`, `68 RP`, BMJD_TDB `56894.20–58858.08`):** Weighted Lomb-Scargle over `0.5–48 c/d` recovers a sharp, isolated peak at `P_Gaia = 0.242310121 ± 0.000000200 d` (`5.8154429 ± 0.0000048 hr`), `LS power = 0.9764`, Baluev `FAP = 1.90e-50`, with `G_max = 19.137`, `G_min = 20.195` (`Delta G = 1.058 mag`), 2-harmonic residual `rms = 0.055 mag`, and symmetric single-peaked waveform (`rise_frac = 0.474`, `R21 = 0.108`, `R31 = 0.022`).
   - **CTIO 4m DECam (`NSC DR2 166844_4396`, `n = 22` epochs in `g/r/i/z/Y`, 2013–2019, `class_star = 0.963`):** Evaluated strictly at Gaia's fixed ephemeris with zero free timing parameters, DECam photometry blindly phase-locks at **Spearman `rho = +0.9526` (`p = 8.55e-12`)**, Pearson `r = +0.9208` (`p = 1.26e-9`), with a fixed-shape phase offset of `Delta phi = -0.0100 ± 0.0060 cycles` (`-209 ± 126 s`).
   - **ANU SkyMapper DR4 (`94126293`, `n = 11` epochs in `g/r/i/z`, 2015–2020, `class_star = 0.933`):** Blindly phase-locks at **Spearman `rho = +0.9182` (`p = 6.66e-5`)**, Pearson `r = +0.8534` (`p = 8.35e-4`), with `Delta phi = -0.0225 ± 0.0085 cycles` (`-471 ± 178 s`).
   - **Joint 3-telescope ephemeris (`105` epochs, `BMJD_TDB 56416.17–58929.60`, `6.881 yr` = `10,372.8 orbits`):** `P_orb = 0.242309971 ± 0.000000190 d` (`5.8154393 ± 0.0000046 hr`), day-side optical maximum `T0_max = 57500.186179 BMJD_TDB`.
2. **Split-epoch coherence and `2P` ellipsoidal test:**
   - Splitting Gaia DR4 `G` into early (`n = 41`, median BMJD `57518.56`, semi-amplitude `0.524 mag`) and late (`n = 31`, median BMJD `58376.83`, semi-amplitude `0.550 mag`; median gap `3,542.1 orbits`) halves yields a small phase offset of `+0.0120 ± 0.0037 cycles` (`+252 ± 77 s`, fixed-period covariance error; consistent with period-uncertainty propagation plus minor orbital period wandering typical of spiders).
   - A weighted 6-harmonic F-test on Gaia `G` at `2P = 11.630879 hr` comparing even harmonics (`[2, 4, 6]`) against full harmonics (`[1..6]`) gives `F = 0.900`, `p = 0.5014` (`chi2 = 72.95` vs. `66.83` for 6 additional parameters), finding no statistically significant asymmetry between alternating cycles.
3. **Chromatic Wien-law day-side heating (`8.5-sigma`, excludes contact/W UMa binaries):**
   - Fitting per-band linear amplitude scaling relative to Gaia `G` (`Delta G = 1.058 mag`) on resolved DECam photometry (`FWHM ~ 1.1"`, cleanly separating a faint red neighbor `3.57"` away, `NSC DR2 166844_4397`, `g = 23.0, r = 21.25, i = 19.81`) yields **`d(g)/dG = 1.32 ± 0.05` (`Delta g = 1.39 ± 0.05 mag`)**, **`d(r)/dG = 0.75 ± 0.05` (`Delta r = 0.79 ± 0.05 mag`)**, and **`d(i)/dG = 0.70 ± 0.10` (`Delta i = 0.74 ± 0.10 mag`)**. The blue-to-red amplitude steepening (`Delta g > Delta r`) is significant at **`8.5-sigma`**, matching pulsar-wind day-side irradiation and ruling out an achromatic W UMa contact binary.
   - SkyMapper DR4 independently confirms `d(g)/dG = 1.19 ± 0.10` (`Delta g = 1.26 ± 0.10 mag`) and simultaneous `g - r` reddening from `+0.131` / `+0.140` near maximum (`phi = 0.10–0.11`) to `+0.441` approaching minimum (`phi = 0.68`, `+0.31 mag` redder).
   - Simultaneous DECam observations near maximum (`phi = 0.086–0.094`) measure `g = 19.238 ± 0.014`, `r = 19.301 ± 0.010` (`g - r = -0.063 ± 0.017`); applying Schlafly & Finkbeiner (2011) `E(B - V) = 0.0975 mag` gives **`(g - r)_0 = -0.166 ± 0.017`** (`T_day ~ 10,000–11,500 K`), fading to `g = 20.553 ± 0.023` at `phi = 0.475` (`Delta g_obs = 1.314 mag`). Simultaneous Gaia DR4 `BP - RP` (`n = 68`) reddens from `0.518` (brightest 35%) to `0.762` (faintest 35%, `+0.244 mag`, Spearman `rho = +0.352`, `p = 3.23e-3`).
4. **Empirical shifted-sky and local-field null controls:**
   - Across all `257` off-plane (`|b| > 5 deg`) shifted Fermi null ellipses, **`0 / 257`** isolated periodic variables survived the frozen Hunt-2 cuts (vs. `1` benchmark `PSR J2339-0533` and `4` initial target candidates, of which 3 were killed on ground/catalog vetting, leaving only `4FGL J1213.9-4416`).
   - Across a `7.07 deg^2` (`1.5 deg` radius) local control circle around `4FGL J1213.9-4416`, `47` other high-scatter Gaia DR4 stars were inspected; all `14` strongly periodic control stars had `< 0.5"` Gaia along-scan blends, leaving **`0 / 47` isolated periodic stars** (`95%` Poisson upper limit `< 0.424 deg^-2`, giving single-source **`P_chance(< 1.36') < 6.82e-4`** and **`< 2.67e-3`** across the full 95% Fermi ellipse).
5. **Exclusion of pulsators, white-dwarf binaries, and competing gamma-ray counterparts:**
   - **RRc / RRab Lyrae:** `0 / 4,977` Gaia DR4 `vari_rrlyrae` RRc stars in `P = 0.22–0.27 d` exceed `ptp_G = 0.661 mag` (vs. `1.058 mag`), and `0 / 20` RRab stars with `ptp_G >= 0.80` have symmetric `R21 < 0.15` (median `0.575`, min `0.171` vs. our `0.108`). Moreover, an RR Lyrae (`M_G ≈ +0.6`) at `G = 19.67` lies at `d ≈ 57.7 kpc`, where the `35.0-sigma` proper motion (`5.873 ± 0.168 mas/yr`) implies an unbound `v_tan ≈ 1,605 ± 46 km/s`.
   - **HADS / SX Phe:** Even at `M_G = +2.5` (`d ≈ 24.0 kpc`), `v_tan ≈ 669 ± 19 km/s` exceeds Galactic escape velocity, alongside the symmetric non-sawtooth waveform.
   - **sdB/WD + dM reflection binary:** Produces larger amplitudes in the red (`Delta i > Delta g`) because the hot primary dominates the blue, opposite to the observed `Delta g = 1.39 >> Delta i = 0.74 mag`, and does not power a `16.1-sigma` GeV gamma-ray source.
   - **Competing sources in `4FGL J1213.9-4416`:** Zero X-ray detections in Swift LSXPS (`3.6 ks` on `2FGL J1214.1-4410`, implying `F_X / F_gamma < 0.02`, typical of black widows), 5XMM-DR15, CSC 2.2, or eRASS1; zero continuum radio sources in SUMSS, RACS, AT20G, or PMN; only two faint radio/X-ray-quiet Gaia AGN (`prob_blazar = 0.022, 0.057`) at `1.41'` and `2.73'`.

## Measured

- **Optical counterpart (`Gaia DR4 6144679731792483072` / `NSC DR2 166844_4396` / `SkyMapper DR4 94126293`):**
  - `RA = 183.492660 deg`, `Dec = -44.256910 deg` (`12h 13m 58.24s, -44 deg 15' 24.9"`), offset `1.357'` (`r_norm_95 = 0.491`) from `4FGL J1213.9-4416`.
  - Astrometry: `parallax = +0.101 ± 0.246 mas`, `pmra = -5.680 ± 0.114 mas/yr`, `pmdec = +1.495 ± 0.123 mas/yr` (`pm_tot = 5.873 ± 0.168 mas/yr`, `35.0-sigma`), `RUWE = 1.000`, `astrometric_excess_noise = 0.0`, `ipd_frac_multi_peak = 0`, `prob_star = 0.999991`, `prob_agn = 4.8e-7`.
  - Mean Gaia DR4 photometry: `G = 19.671`, `BP = 19.930`, `RP = 19.225`, `BP - RP = 0.705`.
- **Timing and light-curve parameters (BMJD_TDB):**
  - Gaia-only (`72 G` epochs): `P_Gaia = 0.242310121 ± 0.000000200 d` (`5.8154429 ± 0.0000048 hr`), `LS power = 0.9764`, `Baluev FAP = 1.90e-50`, `G_max = 19.137`, `G_min = 20.195`, `ptp_2harm = 1.058 mag`, `rms = 0.055 mag`, `rise_frac = 0.474`, `R21 = 0.108`, `R31 = 0.022`.
  - Joint 3-telescope (`105` epochs, `56416.17–58929.60`, `6.881 yr`, `10,372.8 orbits`): `P_orb = 0.242309971 ± 0.000000190 d` (`5.8154393 ± 0.0000046 hr`), `T0_max = 57500.186179 BMJD_TDB`.
  - Split-half Gaia DR4: early (`n = 41`, semi-amp `0.524 mag`) vs. late (`n = 31`, semi-amp `0.550 mag`, median gap `3,542.1 orbits`), `Delta phi = +0.0120 ± 0.0037 cycles` (`+252 ± 77 s`).
  - `2P = 11.630879 hr` harmonic F-test: `F = 0.900`, `p = 0.5014`.
  - Independent blind ground locks: DECam (`n = 22`) Spearman `rho = +0.9526` (`p = 8.55e-12`), `Delta phi = -0.0100 ± 0.0060 cycles`; SkyMapper (`n = 11`) Spearman `rho = +0.9182` (`p = 6.66e-5`), `Delta phi = -0.0225 ± 0.0085 cycles`.
- **Chromatic amplitudes and colors:**
  - DECam implied peak-to-peak: `Delta g = 1.39 ± 0.05 mag` (`n = 4`), `Delta r = 0.79 ± 0.05 mag` (`n = 6`), `Delta i = 0.74 ± 0.10 mag` (`n = 6`); `g` vs. `r` gradient `8.5-sigma`.
  - SkyMapper implied peak-to-peak: `Delta g = 1.26 ± 0.10 mag` (`n = 3`), `Delta r = 0.75 ± 0.41 mag` (`n = 3`), `Delta i = 0.87 ± 0.17 mag` (`n = 4`).
  - Colors: DECam maximum `g - r = -0.063 ± 0.017`, dereddened `(g - r)_0 = -0.166 ± 0.017` (`E(B - V) = 0.0975`); DECam observed `g` range `19.238–20.553` (`1.314 mag`); SkyMapper `g - r = +0.131 / +0.140` (max) to `+0.441` (near min); Gaia `BP - RP = 0.518` (bright 35%) to `0.762` (faint 35%, `p = 3.23e-3`).
- **Gamma-ray & radio host (`4FGL J1213.9-4416` / `PSR J1213-4415`):**
  - `4FGL J1213.9-4416`: `RA = 183.49440 deg`, `Dec = -44.27950 deg`, `r95 = 2.77' x 2.61'` (`r68 = 1.71' x 1.61'`), `Signif_Avg = 16.14`, `Energy_Flux100 = (5.02 ± 0.71)e-12 erg cm^-2 s^-1`, `PLEC_SigCurv = 4.22`, `Variability_Index = 10.17`.
  - `PSR J1213-4415` (TRAPUM public discovery table): `P_spin = 2.22 ms`, `DM = 60.5 pc cm^-3`, `binary = true`, discovered `2024-12-16` at UHF.

## Inferred

Assuming a Galactic distance of `d = 2.0–4.0 kpc` (consistent with `DM = 60.5 pc cm^-3` at `b = +18.1 deg` and Gaia DR4 `parallax = +0.101 ± 0.246 mas`), the measured proper motion, optical maximum brightness, and gamma-ray flux imply:
- **Tangential velocity:** `v_tan = 55.7 km/s` (`2 kpc`), `83.5 km/s` (`3 kpc`), `111.4 km/s` (`4 kpc`) — typical of Galactic millisecond pulsars.
- **Galactic height:** `z = 0.62–1.24 kpc`.
- **Isotropic gamma-ray luminosity:** `L_gamma = 2.40e33` (`2 kpc`) to `9.62e33 erg/s` (`4 kpc`), squarely in the spider MSP range.
- **Absolute day-side optical magnitude:** `M_g(max) = +7.42` (`2 kpc`), `+6.54` (`3 kpc`), `+5.91` (`4 kpc`), with hot irradiated day-side color `(g - r)_0 = -0.166` (`T_day ~ 10,000–11,500 K`) and moderate amplitude (`Delta g ≈ 1.4 mag`, `Delta G ≈ 1.06 mag`), consistent with a spider pulsar companion (redback or moderately inclined black widow; optical photometry alone cannot measure companion mass `M_2` to separate subtypes).

## Confidence

The `5.8154393 hr` coherent modulation across three independent telescopes (6.88 yr, `p < 10^-50` in Gaia and `p = 8.55e-12` in DECam), the `8.5-sigma` chromatic irradiation gradient, the `35.0-sigma` proper-motion exclusion of pulsating variables, and the `0/257` all-sky and `0/47` local empirical control rates are directly computed from the attached archival tables. Association with the unpublished 2.22 ms TRAPUM binary pulsar `PSR J1213-4415` is strongly favored by the 68%-core localization, exact `-44 deg 15'` declination match, and irradiated spider signature, but remains a **candidate** until radio orbital timing directly tests `P_b = 0.242310 d` (or `2P = 0.484620 d`).

## Left out

- **Sparse red ground bands (`z`, `Y`):** Included in the full blind correlation tests (`n = 22` DECam, `n = 11` SkyMapper) and committed CSVs, but omitted from per-band chromatic slope fits because fewer than 3 epochs with phase spread were available (`DECam z: 3`, `Y: 3`, `SkyMapper z: 1`).
- **Nearby faint neighbor (`3.57"` away):** `NSC DR2 166844_4397` (`g = 23.0, r = 21.25, i = 19.81, z = 19.11`) is cleanly resolved by DECam/SkyMapper (`FWHM ~ 1.1"`) and Gaia `G` (`0.7"` window), though its red flux can slightly dilute Gaia's wider `RP` prism window; our primary chromatic heating proof therefore relies on resolved DECam `g/r/i` photometry.
- **Vetted and refuted Hunt-2 / Southern candidates (clean negative ledger):** Of the other 3 isolated Hunt-2 target survivors, `4FGL J2058.0+3338` (`Gaia DR4 1866274242008617216`) was a `1.996 hr` Gaia spin alias (flat in 1,256 ZTF `r` epochs), `4FGL J1709.4-0328` (`Gaia DR4 4367367598366827776`) was a textbook W UMa binary (`vari_eclipsing_binary`, flat color), and **`4FGL J1905.2-5120` (`Gaia DR4 6657621177672058752`)** — one of three Southern candidates held back in `psr-j1904-0708-black-widow-counterpart` — was refuted as a coherent `5.67 hr` spider by 24 CTIO 4m DECam (`NSC DR2 175511_790`) epochs showing a `3.6 mag` aperiodic high/low state (`g = 22.0 -> 19.2`, anti-correlated with Gaia's 5.673 hr ephemeris at `r = -0.605`), consistent with a magnetic CV/polar.

## Similar known objects

The same frozen Fermi-LAT x Gaia DR4 / X-ray / ZTF pipeline blindly recovered `16/16` known spider benchmarks in X-ray x Gaia DR4, `8/9` Northern benchmarks in ZTF, Southern benchmarks `PSR J2039-5617` (`2P = 5.4715 hr`) and `4FGL J0940.3-7610` (`2P = 6.4949 hr`), the isolated off-plane X-ray-free benchmark `PSR J2339-0533`, and independently rediscovered the published Southern redback `4FGL J1408.7-3747` (`2P = 7.3034 hr`).

## Open questions

1. **Radio orbital timing of `PSR J1213-4415`:** Checking MeerKAT TRAPUM UHF/L-band observations for binary Doppler acceleration at `P_b = 0.24230997 d` (`5.8154393 hr`, or `2P = 11.630879 hr`) with superior conjunction near `T0_max = 57500.18618 BMJD_TDB` will definitively confirm or refute the physical association and measure the mass function.
2. **Phase-resolved Southern optical spectroscopy (e.g., VLT/FORS2, Magellan, SOAR):** Measuring radial velocity semi-amplitude `K_2` and spectral type near maximum (`g ≈ 19.2`) and minimum (`g ≈ 20.6`) will distinguish a redback from a black widow and rule out any magnetic CV emission-line spectrum.
3. **Deep targeted X-ray observation (Chandra / XMM-Newton):** Archival Swift-XRT (`3.6 ks`) provides only an upper limit (`F_X/F_gamma < 0.02`); a deeper exposure can test for orbital intrabinary-shock X-ray modulation.

## Reproduce

All numbers in this entry and `results.json` are regenerated deterministically from the committed archival photometry CSVs (`gaia_ep.csv`, `decam_nsc.csv`, `skymapper.csv`) with:

```bash
python3 findings/code/psr-j1213-4415-spider-counterpart/analyze.py
```

Pass `--plot` to regenerate `findings/assets/psr-j1213-4415-spider-counterpart/figure.webp`.

## Corrections

- `2026-12-15`: Initial Skydex submission.
