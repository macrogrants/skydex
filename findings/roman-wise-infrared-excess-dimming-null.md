---
id: roman-wise-infrared-excess-dimming-null
name: 'Roman and WISE search for infrared excess and irregular dimming: null result'
batch_count: 969148
short_description: No unexplained infrared excess in 969,148 stars with Roman images, no odd dimming in 1.46 million light
  curves
claim: A search for the two signatures a star partly enclosed by an energy-collecting structure is predicted to give, waste
  heat as a mid-infrared excess and irregular dimming, finds neither. (A) Of 969,148 Gaia stars in 150 square degrees with
  a Roman image, 1,139 have a WISE 12 or 22 micron excess; none survives every contamination test and stands above the count
  expected from noise and chance alignments (nine stars are unrefuted against 1 to 12 expected). The excess would have been
  found down to a fractional luminosity of 0.027 at 300 K for the median star, 0.01 for 127,033 stars and 0.001 for 14,259.
  (B) Among 1,462,535 Roman light curves in the LMC (21 h) and 372,157 in M13 (two dates), no dip is boxier than a sphere
  allows or asymmetric once pulsators are removed; injected flat-bottomed occulters 10 to 50 % deep and 0.5 to 10 h long are
  flagged at 0.28 to 0.76. The null bounds ordinary warm dust and non-spherical occulters at the same levels.
claim_type: null-result
status: candidate
kind: infrared-excess-and-dimming-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/kic7595932_f146.webp
    label: KIC 7595932 · Roman F146 · 2026-10-09 · diffuse object 2 to 4 arcsec west-south-west of the star, absent from the
      catalogue; excess refuted
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/kic7595932_resid.webp
    label: KIC 7595932 · Roman F146 · 2026-10-09 · star's azimuthal median profile removed · W3 centroid displaced from the
      star toward the diffuse object; excess refuted
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/kic10724544_resid.webp
    label: KIC 10724544 · Roman F146 · 2026-11-03 · star's azimuthal median profile removed · fuzzy object 1.5 to 3 arcsec
      west, W3 centroid displaced toward it; excess refuted
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/gaia2104787107531815936_f146.webp
    label: Gaia DR3 2104787107531815936 · Roman F146 · 2026-10-09 · edge-on galaxy through the star's position; excess refuted
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/kic12056198_f146.webp
    label: KIC 12056198 · Roman F146 · 2026-11-03 · nothing resolved within 6 arcsec; unrefuted, already published, not a
      candidate
  - src: findings/assets/roman-wise-infrared-excess-dimming-null/kic12056198_resid.webp
    label: KIC 12056198 · Roman F146 · 2026-11-03 · star's azimuthal median profile removed · no residual source; W3 centroid
      1.3 arcsec east of the star at the Roman epoch (1.2 arcsec in 2010)
  cutout_label: 'Roman WFI F146 single 28 s exposures, 16 arcsec across, north up, east left, asinh stretch; each panel is
    centred on the star named in its label. Orange circle (radius 1 arcsec): unWISE 12 micron centroid carried to the Roman
    epoch. Black squares are flagged pixels.'
  crosshair: false
  fov_arcsec: 16
  survey: auto
  blink_surveys: []
  scale_label: 4" (36 Roman pixels) = a quarter of the frame
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1087 (imaging), 1018 (LMC time series), 1055 (M13 time series)
- Gaia DR3 2103830253240315008 (unrefuted excess star, not a candidate)
- Gaia DR3 2099179495152800384 (unrefuted excess star, not a candidate)
- Gaia DR3 2126883511681523968 (unrefuted excess star, not a candidate)
- Gaia DR3 2132926599383791872 (unrefuted excess star, not a candidate)
- Gaia DR3 2143735211000727040 (unrefuted excess star, not a candidate)
- Gaia DR3 4674604888428477568 (unrefuted excess star, not a candidate)
- Gaia DR3 2128578889892819584 (unrefuted excess star, not a candidate)
- Gaia DR3 2104033426671297920 (unrefuted excess star, not a candidate)
- Gaia DR3 2106982278197451008 (unrefuted excess star, not a candidate)
- KIC 12056198 = Gaia DR3 2132926599383791872
- KIC 7595932 = Gaia DR3 2102613132527819776 (refuted)
- KIC 10724544 = Gaia DR3 2130951326746939520 (refuted)
- Gaia DR3 2104787107531815936 (refuted)
summary_rows:
- label: Excess search
  value: 969,148 stars, 150.1 deg2
  dim: Gaia DR3 with Roman image at |b| >= 11 deg; 826,399 with AllWISE; 575,695 (W3) and 584,554 (W4) pass quality
- label: Stars with an excess
  value: 1,139
  dim: 'controls: noise 24 (W3) and 7 (W4); injected blends 238 within 3 arcsec, 983 within 6 arcsec'
- label: Roman contamination rule
  value: 93 clean of 1,124
  dim: 24 also without a centroid or background flag; the rule flags 45 to 58 % by chance at this depth
- label: After a second look
  value: 9 unrefuted; no candidate
  dim: 'expected from noise and hidden alignments: 1 to 12; 12 of the 24 show a contaminant in the Roman pixels'
- label: Limit, 12 micron (300 K)
  value: f < 0.027 (median star)
  dim: f < 1e-3 for 14,259 stars, < 1e-2 for 127,033, < 0.1 for 551,940
- label: Limit, 22 micron (150 K)
  value: f < 0.098 (median star)
  dim: f < 1e-3 for 6,617 stars, < 1e-2 for 49,200, < 0.1 for 295,523
- label: Positive controls
  value: 9 of 19 known discs
  dim: 18 of 19 pass the thresholds; bright limits waived for 14; 5 of 7 Hephaistos candidates selected
- label: Dimming search
  value: 1,462,535 LMC light curves
  dim: 21.2 h at 1.95 min; plus 372,157 in M13 over two dates; 3.7e7 star-hours in all
- label: Non-spherical dips
  value: 0 after variables removed
  dim: '21 flagged of 2,373 clean dips: 20 RR Lyrae, 1 probable blended pulsator; inverted control 5, scrambled 0'
- label: Injected occulters
  value: 0.28 to 0.76 flagged
  dim: flat-bottomed, depth 10 to 50 %, 0.5 to 10 h; asymmetric 0.32 to 0.55 at 5 to 10 %; none below 2 to 5 %
viewer_data:
  export_pill: No unexplained infrared excess or irregular dimming
  plot:
    mode: scatter
    x_log: true
    x_label: Fractional infrared luminosity f = L_IR / L_star (blackbody at 300 K for W3, 150 K for W4)
    y_label: log10 number of stars in which an excess of f or more would have been selected
    series:
    - label: 'W3 (12 micron), 300 K dust: 574762 stars'
      color: '#257de0'
      style: line
      points:
      - - 0.0001
        - 0.954
      - - 0.000112
        - 1.342
      - - 0.000126
        - 1.568
      - - 0.000141
        - 1.699
      - - 0.000158
        - 1.924
      - - 0.000178
        - 2.033
      - - 0.0002
        - 2.143
      - - 0.000224
        - 2.288
      - - 0.000251
        - 2.401
      - - 0.000282
        - 2.533
      - - 0.000316
        - 2.679
      - - 0.000355
        - 2.857
      - - 0.000398
        - 3.041
      - - 0.000447
        - 3.248
      - - 0.000501
        - 3.424
      - - 0.000562
        - 3.574
      - - 0.000631
        - 3.687
      - - 0.000708
        - 3.779
      - - 0.000794
        - 3.895
      - - 0.000891
        - 4.039
      - - 0.001
        - 4.154
      - - 0.001122
        - 4.244
      - - 0.001259
        - 4.319
      - - 0.001413
        - 4.381
      - - 0.001585
        - 4.433
      - - 0.001778
        - 4.479
      - - 0.001995
        - 4.525
      - - 0.002239
        - 4.569
      - - 0.002512
        - 4.612
      - - 0.002818
        - 4.655
      - - 0.003162
        - 4.697
      - - 0.003548
        - 4.738
      - - 0.003981
        - 4.779
      - - 0.004467
        - 4.82
      - - 0.005012
        - 4.862
      - - 0.005623
        - 4.903
      - - 0.00631
        - 4.944
      - - 0.007079
        - 4.983
      - - 0.007943
        - 5.023
      - - 0.008913
        - 5.064
      - - 0.01
        - 5.104
      - - 0.01122
        - 5.145
      - - 0.012589
        - 5.186
      - - 0.014125
        - 5.227
      - - 0.015849
        - 5.267
      - - 0.017783
        - 5.308
      - - 0.019953
        - 5.346
      - - 0.022387
        - 5.386
      - - 0.025119
        - 5.427
      - - 0.028184
        - 5.468
      - - 0.031623
        - 5.51
      - - 0.035481
        - 5.549
      - - 0.039811
        - 5.585
      - - 0.044668
        - 5.618
      - - 0.050119
        - 5.649
      - - 0.056234
        - 5.675
      - - 0.063096
        - 5.696
      - - 0.070795
        - 5.713
      - - 0.079433
        - 5.726
      - - 0.089125
        - 5.735
      - - 0.1
        - 5.742
      - - 0.112202
        - 5.747
      - - 0.125893
        - 5.75
      - - 0.141254
        - 5.753
      - - 0.158489
        - 5.755
      - - 0.177828
        - 5.756
      - - 0.199526
        - 5.757
      - - 0.223872
        - 5.758
      - - 0.251189
        - 5.758
      - - 0.281838
        - 5.759
      - - 0.316228
        - 5.759
      - - 0.354813
        - 5.759
      - - 0.398107
        - 5.759
      - - 0.446684
        - 5.759
      - - 0.501187
        - 5.759
      - - 0.562341
        - 5.759
      - - 0.630957
        - 5.759
      - - 0.707946
        - 5.759
      - - 0.794328
        - 5.759
      - - 0.891251
        - 5.759
      - - 1.0
        - 5.759
    - label: 'W4 (22 micron), 150 K dust: 583610 stars'
      color: '#8a63d2'
      style: line
      points:
      - - 0.0001
        - 1.602
      - - 0.000112
        - 1.708
      - - 0.000126
        - 1.869
      - - 0.000141
        - 1.978
      - - 0.000158
        - 2.061
      - - 0.000178
        - 2.17
      - - 0.0002
        - 2.299
      - - 0.000224
        - 2.446
      - - 0.000251
        - 2.585
      - - 0.000282
        - 2.724
      - - 0.000316
        - 2.83
      - - 0.000355
        - 2.929
      - - 0.000398
        - 3.08
      - - 0.000447
        - 3.232
      - - 0.000501
        - 3.352
      - - 0.000562
        - 3.448
      - - 0.000631
        - 3.541
      - - 0.000708
        - 3.624
      - - 0.000794
        - 3.695
      - - 0.000891
        - 3.766
      - - 0.001
        - 3.821
      - - 0.001122
        - 3.876
      - - 0.001259
        - 3.927
      - - 0.001413
        - 3.979
      - - 0.001585
        - 4.027
      - - 0.001778
        - 4.075
      - - 0.001995
        - 4.12
      - - 0.002239
        - 4.162
      - - 0.002512
        - 4.205
      - - 0.002818
        - 4.245
      - - 0.003162
        - 4.287
      - - 0.003548
        - 4.329
      - - 0.003981
        - 4.371
      - - 0.004467
        - 4.411
      - - 0.005012
        - 4.451
      - - 0.005623
        - 4.492
      - - 0.00631
        - 4.532
      - - 0.007079
        - 4.572
      - - 0.007943
        - 4.613
      - - 0.008913
        - 4.652
      - - 0.01
        - 4.692
      - - 0.01122
        - 4.732
      - - 0.012589
        - 4.772
      - - 0.014125
        - 4.81
      - - 0.015849
        - 4.85
      - - 0.017783
        - 4.889
      - - 0.019953
        - 4.928
      - - 0.022387
        - 4.967
      - - 0.025119
        - 5.006
      - - 0.028184
        - 5.045
      - - 0.031623
        - 5.084
      - - 0.035481
        - 5.123
      - - 0.039811
        - 5.162
      - - 0.044668
        - 5.201
      - - 0.050119
        - 5.24
      - - 0.056234
        - 5.279
      - - 0.063096
        - 5.318
      - - 0.070795
        - 5.356
      - - 0.079433
        - 5.394
      - - 0.089125
        - 5.433
      - - 0.1
        - 5.471
      - - 0.112202
        - 5.508
      - - 0.125893
        - 5.544
      - - 0.141254
        - 5.579
      - - 0.158489
        - 5.613
      - - 0.177828
        - 5.643
      - - 0.199526
        - 5.67
      - - 0.223872
        - 5.693
      - - 0.251189
        - 5.712
      - - 0.281838
        - 5.726
      - - 0.316228
        - 5.737
      - - 0.354813
        - 5.745
      - - 0.398107
        - 5.751
      - - 0.446684
        - 5.755
      - - 0.501187
        - 5.758
      - - 0.562341
        - 5.76
      - - 0.630957
        - 5.762
      - - 0.707946
        - 5.763
      - - 0.794328
        - 5.764
      - - 0.891251
        - 5.765
      - - 1.0
        - 5.765
    - label: 15 survivors of the written rule, refuted on the second look
      color: '#888888'
      style: points
      points:
      - - 0.00125
        - 4.313
      - - 0.00213
        - 4.551
      - - 0.00761
        - 5.009
      - - 0.02297
        - 5.396
      - - 0.04953
        - 5.646
      - - 0.06665
        - 5.705
      - - 0.06925
        - 5.71
      - - 0.06972
        - 5.711
      - - 0.08339
        - 5.73
      - - 0.09771
        - 5.741
      - - 0.1506
        - 5.754
      - - 0.20344
        - 5.757
    - label: KIC 7595932, KIC 10724544, Gaia DR3 2104787107531815936 (cutouts; contaminant resolved)
      color: '#f47230'
      style: points
      points:
      - - 0.00358
        - 4.741
      - - 0.00977
        - 5.096
      - - 0.10018
        - 5.742
    - label: 8 unrefuted excess stars (not candidates)
      color: '#2aa876'
      style: points
      points:
      - - 0.00152
        - 4.414
      - - 0.0028
        - 4.652
      - - 0.00867
        - 5.054
      - - 0.01192
        - 5.167
      - - 0.02268
        - 5.391
      - - 0.02425
        - 5.415
      - - 0.04238
        - 5.603
      - - 0.04773
        - 5.636
    - label: KIC 12056198 (cutouts; unrefuted, already published)
      color: '#d62728'
      style: points
      points:
      - - 0.04224
        - 5.603
    legend_pos: bottom-right
reproduce:
  command: bash findings/code/roman-wise-infrared-excess-dimming-null/run_all.sh && bash findings/code/roman-wise-infrared-excess-dimming-null/run_all_B.sh
  files:
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a_lib.py
    label: 'Shared helpers: footprint model, separations'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a01_footprint_model.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a02_pointings.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a03_area_cells.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a03b_area_zones.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a04_download.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a05_excess.py
    label: Photospheric locus, excess statistic, selection, controls
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a06_controls_fetch.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a07_roman_neighbours.py
    label: Roman catalogue neighbours and pixel stamps by range request
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a08_hephaistos_contam.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a08b_hephaistos_rule.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a09_controls_eval.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a10_wise_images.py
    label: unWISE centroid and background tests
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a10b_offset_control_sample.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a11_vet.py
    label: The written contamination rule
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a12_dustfit.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a13_known.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a13b_simbad_bulk.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a14_candlist.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a15_sensitivity.py
    label: Fractional-luminosity limits
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a16_main.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a17_survivors.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a18_offset_counterparts.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a19_rule_chance_rate.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a20_survivor_notes.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a21_pixel_check.py
    label: Pixel-level search for uncatalogued sources near the survivors
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a22_survivor_sheet.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a23_gaia_blend.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a24_growth.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a25_vizier_lit.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a26_survivors_final.py
    label: Second-look status of the survivors
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a27_kw2012_crosscheck.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a28_expected_background.py
    label: Expected number of unrefuted stars
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a30_skydex_draft.py
    label: Tables, plot series and cutouts for this entry
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a31_bundle.py
    label: Concatenates the minor tables into two files (file-count limit)
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a31_make_entry.py
    label: This entry
  - path: findings/code/roman-wise-infrared-excess-dimming-null/a_range.py
    label: 'Channel A: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b01_diplib.py
    label: 'Channel B: trapezoid fits and shape statistics'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b02_search.py
    label: 'Channel B: box trigger and search'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b02m_search_m13.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b03_run_all.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b04_select.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b05_reverse_figs.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b06_vet.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b06b_fixedpix.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b07_sage.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b08_enrich.py
    label: 'Channel B: script'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/b09_final.py
    label: 'Channel B: final tables'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/entry_body.md
    label: Body text of this entry before the table is filled in
  - path: findings/code/roman-wise-infrared-excess-dimming-null/run_all.sh
    label: Channel A commands in order
  - path: findings/code/roman-wise-infrared-excess-dimming-null/run_all_B.sh
    label: Channel B commands in order
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_area_by_zone.csv
    label: 'Channel A: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_control_counts_main.json
    label: Negative tail, displaced-match and injected-blend counts per offset
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_controls_excess.csv
    label: Positive and negative control stars through the same statistic
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_cutflow_main.csv
    label: Cut flow, real sample by zone
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_cuts_A_2026-12-11.md
    label: 'Channel A: cuts, controls and contamination rule as first written, with amendments A1 to A13 and what had been
      seen at each'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_excess_fractional_luminosity.csv
    label: 'Channel A: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_excess_stars_main.csv
    label: 'The 1,139 selected stars: Gaia and AllWISE photometry, predicted photosphere, ratios and Sigma'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_expected_background.json
    label: Expected number of unrefuted stars from noise and hidden chance alignments
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_hephaistos_rule.csv
    label: Contamination rule applied to the seven Hephaistos candidates (Legacy Surveys DR10 images)
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_known_simbad.csv
    label: SIMBAD objects within 3 arcsec of the 1,139 stars
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_kw2012_crosscheck.csv
    label: Cross-check against the 271 stars of Kennedy and Wyatt (2012)
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_minor_tables.txt
    label: Minor tables, concatenated; each follows a line with its original file name
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_offset_control_400_stars.csv
    label: Centroid offsets of 400 stars without an excess, matched in W3 S/N
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_offset_counterparts.csv
    label: Roman sources at displaced W3 centroids against mirrored positions
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_queries_summary.csv
    label: 'Channel A: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_roman_neighbours_of_survivors.csv
    label: 'Channel A: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_rule_chance_rate.csv
    label: Chance rate of the Roman rule from the annulus outside the beam
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_sensitivity.csv
    label: Smallest detectable ratio and fractional luminosity by stellar class and W1 magnitude
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_sensitivity_cumulative.csv
    label: Cumulative sensitivity curve (the plot)
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_survivors_final.csv
    label: The 24 survivors of the written rule with every second-look measurement and a status; the nine unrefuted stars
      are the rows whose status starts with 'not refuted'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_survivors_literature.csv
    label: VizieR checks of the 24 survivors against published excess lists, with the control result per catalogue
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_survivors_pixel_peaks.csv
    label: 'Channel A: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_vetting_verdicts.csv
    label: Verdict of the written rule for each of the 1,139 excess stars, with Roman depth and WISE image flags
  - path: findings/code/roman-wise-infrared-excess-dimming-null/A_wise_image_checks.csv
    label: unWISE centroid and background measurements for the 1,139 stars
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_anom_summary.csv
    label: 'Channel B: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_cuts_B_2026-12-11.md
    label: 'Channel B: tests, cuts and controls as first written, with the amendment and note'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_eff_depth_T14.csv
    label: 'Channel B, LMC: efficiency against depth and duration'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_final_cutflow.csv
    label: 'Channel B, LMC: cut flow'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_final_eff.csv
    label: 'Channel B: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_final_flagged_real.csv
    label: 'Channel B, LMC: the flagged real dips (20 RR Lyrae and one probable blended pulsator; 12 from the supplementary
      date)'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_final_summary.txt
    label: 'Channel B, LMC: sample, flag flow for real, inverted and scrambled series, injection efficiency tables'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_lmc_ogle_shape_control.csv
    label: 'Channel B: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_m13_eff_depth_T14.csv
    label: 'Channel B, M13: efficiency against depth and duration'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_m13_final_cutflow.csv
    label: 'Channel B: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_m13_final_eff.csv
    label: 'Channel B: supporting table or log'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_m13_final_summary.txt
    label: 'Channel B, M13: the same'
  - path: findings/code/roman-wise-infrared-excess-dimming-null/B_minor_tables.txt
    label: Minor tables, concatenated; each follows a line with its original file name
  repo: null
  data_inputs: 'Roman WFI L2 calibrated images, WCS files and L4 per-exposure catalogues from the public bucket (stpubdata:
    roman/public/<program>/), read 2026-12-11; Gaia DR3 gaia_source (ESA archive TAP); AllWISE source catalogue (IRSA TAP,
    allwise_p3as_psd); unWISE AllWISE-epoch coadd cutouts (unwise.me); Legacy Surveys DR10 viewer catalogue and cutouts for
    the Hephaistos controls; SIMBAD and VizieR through the CfA mirrors. Channel B uses the light-curve matrices of the LMC
    (program 1018) and M13 (program 1055) searches of the same project.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1087 ''CAR-916.4: Kepler mega
    tile'' (PI Christina Hedges), 1018 ''CAR 166: Crowded Field Time Series'' (PI Thomas Barclay) and 1055 ''CAR-912 Time
    series of a second crowded field'' (PI Thomas Barclay), with other imaging programs for a minority of stars; data processed
    and served by the Roman Science Operations Center at STScI (MAST). WISE and AllWISE (NASA, JPL-Caltech, IPAC/IRSA); unWISE
    coadds (D. Lang); Gaia DR3 (ESA, DPAC); 2MASS; Legacy Surveys DR10; SIMBAD and VizieR (CDS).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data (programs 1087, 1018, 1055 and others) with AllWISE and Gaia DR3
  release: First public Roman commissioning release, bucket listing of 2026-12-11; AllWISE (2013); Gaia DR3 (2022)
  usage_rules: Public, non-proprietary data served from the STScI public bucket, IRSA, the ESA Gaia archive and unwise.me.
    Cutouts are derived from the public Roman L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'Skydex index, commit ffa234d of 2026-12-11T23:59Z (460 findings): positional match of the 1,139 excess stars (15 arcsec)
    and of the 24 survivors (30 arcsec); keyword search for infrared-excess, dimming and technosignature entries'
  - 'SIMBAD (CfA mirror, TAP upload, 2026-12-11): all 1,139 excess stars within 3 arcsec at epoch 2000; control rows KIC 8462852
    and HD 23514 both returned; references of the seven survivors with an entry read by title'
  - 'VizieR (CfA mirror, 2026-12-11), 5 arcsec cones for the 24 survivors, each catalogue first confirmed on one of its own
    rows: Kennedy and Wyatt 2012 (J/MNRAS/426/91) and Cotten and Song 2016 (J/ApJS/225/15) for all 24; Theissen and West 2014
    (J/ApJ/794/146) for 22'
  - Kennedy and Wyatt 2012 full table (271 stars) cross-matched with the whole sample; abstract read (arXiv:1207.0521)
  - Suazo et al. 2024 (arXiv:2405.02927), Table 5 read from the PDF; Ren, Garrett and Siemion 2024 (arXiv:2405.14921), abstract;
    arXiv listing API for Dyson and WISE (titles of Project Hephaistos I, II and IV and of arXiv:2409.11447 seen, not read)
    and for 'infrared excess' with 'Roman Space Telescope' (no result)
  - 'Gaia DR3 (ESA archive, 2026-12-11): variability classes and blend indicators of the 24 survivors; all 24 returned'
  - 'Channel B flagged positions (2026-12-11): OGLE-III and OGLE-IV variable-star tables held locally, SIMBAD, Gaia DR3 variability,
    VSX, MACHO and EROS-2 variables, Spitzer SAGE (IRSA), the Transient Name Server through the Fink mirror (control AT 2026amvp
    recovered), Skydex index'
  result: 'Channel A: three of the 24 survivors are in Kennedy and Wyatt (2012): KIC 12056198 (unrefuted here, already published
    as an excess star), KIC 7595932 and KIC 10724544 (both refuted here by the Roman pixels). No survivor is in Cotten and
    Song (2016) or, where checked, Theissen and West (2014). SIMBAD has an object within 3 arcsec for 194 of the 1,139 excess
    stars; among the survivors one is a Gaia long-period variable listed as a Kepler false-positive host (KOI-8109.01), one
    is 2.4 arcsec from an SDSS quasar, and none has a reference about an infrared excess. Skydex: no entry within 30 arcsec
    of any survivor; one of the 1,139 lies 12.5 arcsec from a position in a moving-object table (unrelated). Related Skydex
    entries (hestia-anomalous-ir-excess-k-dwarfs, spherex-hephaistos, hz-hosts-300k-hephaistos-f, wise-warm-dust-sun-like-stars,
    corot-102631100-infrared-excess, bd-plus20-1726) have no position within 15 arcsec of an excess star. No published search
    combining Roman images with WISE excesses was found. Channel B: 20 of 21 flagged stars are catalogued RR Lyrae; the 21st
    has no counterpart within 1.5 arcsec. NOT CHECKED: Lawler and Gladman 2012, Ribas et al. 2012 and Patel et al. 2014 (control
    query failed or the service returned an error); Theissen and West 2014 for two survivors (HTTP 504 and a broken transfer);
    the Strasbourg VizieR and TAP services (unreachable on the day); IRSA AllWISE atlas cutouts (HTTP 503; unWISE coadds used
    instead); Spitzer, AKARI and NEOWISE time series for the nine stars; deeper optical imaging; ADS full text; the Transient
    Name Server for Channel A (not queried; the excess stars are not transients); OGLE, MACHO and EROS-2 microlensing tables
    for Channel B (database error); SIMBAD, Gaia and VSX for the 12 flagged positions of the supplementary LMC date.'
reported_to: not yet
---

## Evidence
This is a null result with stated sensitivity. Nothing here is a detection, and nothing is called a candidate.

- **What was looked for.** Two measurable signatures that a star partly enclosed by an energy-collecting structure (a partial Dyson sphere, in the literature that motivates such searches) is predicted to give: (A) waste heat, seen as a mid-infrared excess over the stellar photosphere, and (B) dimming by an occulter that is not a sphere (too boxy for its depth, or with unequal ingress and egress). Neither is a physical test for such a structure. Circumstellar dust, a background galaxy inside the WISE beam, a pulsating star and an eclipsing binary on a sloping baseline give the same signatures, and the natural reading was the default throughout. The null therefore also bounds warm dust and non-spherical occulters at the stated levels.
- **Rules fixed first.** Channel A cuts, controls and the Roman contamination rule were written to `A_cuts_A_2026-12-11.md` at 2026-12-11T20:16Z, before any excess list existed. Channel B rules were written to `B_cuts_B_2026-12-11.md` at 20:10Z, before any dip was ranked by a shape statistic. Both files carry dated amendments; those made after looking are listed under "Amendments made after looking" below.
- **Channel A sample.** Roman WFI imaging footprints outside the LMC, the bulge, the Galactic plane, Orion, the SMC and the core of M13: 191.1 deg2, of which 150.1 deg2 at |b| >= 11 deg is the main sample (99.1 deg2 covered twice or more). Gaia DR3 stars with parallax over error above 5 in the main sample: 969,148. With an AllWISE source within 1.5 arcsec of the Gaia position at epoch 2010.5: 826,399. Passing the W3 quality cuts: 575,695; W4: 584,554. Median G 16.6, median W1 14.5. Almost all of the area is program 1087 (Kepler field, F146, 28 s single exposures); exposures used are dated 2026-09-15 to 2026-12-08.
- **Excess statistic.** Photosphere at 12 and 22 micron predicted from W1 through an empirical colour locus against BP-RP (dwarfs and giants separately), with a Ks-anchored prediction as a second opinion. Sigma = (observed - predicted flux) / error, in flux space, including the measured calibration scatter (0.023 in W3, 0.032 in W4) and rescaled to the empirical width where that exceeds 1. Selected: W3 if Sigma >= 5, S/N >= 5 and observed/predicted >= 1.3 with both anchors; W4 if Sigma >= 4 and ratio >= 2; AllWISE confusion, extended-source and fit-quality flags clean. A star without a 2MASS Ks magnitude is not tested with the Ks anchor.
- **Real against control (main sample).** Selected: 1,139 stars (1,029 in W3, 228 in W4, 118 in both).
  - Negative tail (same cuts on the other side of the photosphere; noise only): 24 in W3, 7 in W4.
  - Displaced match (every star moved by 3 or 5 arcmin in four directions and matched again): 32 per offset on average (25 to 38).
  - Injected blends (fluxes of AllWISE sources within 3 arcsec of the displaced position added to the star): 238 per offset, standard deviation 29. Within 6 arcsec, the W3 beam: 983, standard deviation 40.
  - The real count is close to the 6 arcsec blend count plus the noise count. Most of the 1,139 excesses are therefore expected to be chance blends inside the W3 beam, before any image is looked at.
- **Positive controls, and their imperfect recovery.**
  - Known debris-disc and dusty stars, run through the same code: 18 of 19 pass the excess thresholds, but only 9 of 19 pass every cut, and that is with the bright limits (W1 >= 8, W2 >= 7) waived for the 14 that are brighter. The other nine fail on AllWISE extended-source, confusion or fit-quality flags, which bright nearby discs often carry. With the bright limits applied as in the search, only 2 of the 19 would be in the sample at all (V488 Per and TYC 8241-2652-1, both selected). The search is blind to the bright nearby discs by construction and loses about half of the rest to the quality cuts.
  - Published candidates of Project Hephaistos (Suazo et al. 2024): 5 of 7 are selected (A to E). F and G fall below the W3 and W4 significance cuts.
  - KIC 8462852, used as a star without an excess: not selected (observed/predicted 0.84 at 12 micron).
  - Published list in the same field: Kennedy and Wyatt (2012) give 271 Kepler stars with plausible WISE excesses, selected at lower significance (median 4.8) from the earlier WISE release. 243 are in the matched table here; 23 pass the stricter cuts here, 161 fall below the S/N or Sigma thresholds and 59 fail the quality cuts. For the 23 in common the flux ratios agree (for example 20.4 there and 20.7 here for KIC 12056198; 12.7 and 11.3 for KIC 8077083).
- **WISE image tests.** unWISE coadds of the 2010 data for all 1,139 stars. The 12 micron centroid is more than 2.0 arcsec from the 3.4 micron centroid (or the 22 micron centroid more than 4.0 arcsec) for 752; the local background structure exceeds 0.3 of the source peak for 182; either for 787.
  - Control: in 400 stars without an excess, matched in W3 S/N, the 12 micron centroid is displaced by more than 2.0 arcsec in 2.8 % and the background flag is set in 2.2 %, against 63 % and 14 % of the W3-excess stars.
  - Where the centroid is displaced by 3 to 10 arcsec (398 stars), a Roman source lies within 2 arcsec of the displaced position for 73 %, against 33 to 35 % at the mirrored and perpendicular positions.
- **Roman contamination rule, and its poor discrimination.** For each star the rule lists Roman L4 catalogue sources between the blind radius and the beam radius (6 arcsec for W3, 12 arcsec for W4-only) and asks whether an extended or red neighbour is bright enough (excess / near-infrared flux at most 3000), or a point-like one bright enough by Rayleigh-Jeans extrapolation, to supply the excess. Result for the 1,139: 893 contamination plausible, 138 contamination plausible through a neighbour too faint to classify, 93 clean, 15 undetermined (no usable pixels).
  - At this depth (5 sigma AB 24.9 at 6 arcsec) the rule discriminates poorly. Applied to the annulus just outside the beam it would flag 45 to 58 % of stars by chance (77 to 94 % if unclassified neighbours count), against 76 % (91 %) observed. "Contamination plausible" is not evidence of contamination for an individual star.
  - It also misses contaminants: it uses the catalogue, and the catalogue drops or merges sources in the halo of a bright star. Twelve of the 24 stars it passed have a contaminant visible in the pixels (below).
  - Run with Legacy Surveys DR10 images on the three Hephaistos candidates published as contaminated (A, B, G; Ren et al. 2024), it flags B and G and misses A, whose published contaminant is a radio source 4.9 arcsec away with no Legacy counterpart within 12 arcsec. It also flags C, D and F, for which no contamination is published, and passes E. None of the seven lies in a Roman footprint, so the rule was not tested on them with Roman pixels.
- **Survivors of the written rule: 24** (clean in Roman, no centroid or background flag). A second look, made after seeing them and therefore not part of the registered rule, gives:
  - 12 with a contaminant resolved in the Roman pixels (a galaxy under or beside the star, a fuzzy companion, a double core), found by differencing each stamp with its own 180-degree rotation, by the star's growth curve against field point sources, and by eye on contact sheets;
  - 3 whose WISE source is displaced toward a Roman point source or has active-galaxy colours; one is 2.4 arcsec from a catalogued SDSS quasar;
  - 9 that nothing refutes. They are listed in the next section. They are not candidates.
- **Channel B sample.** F146 time series at 1.95 min cadence in the LMC (program 1018) and 1.37 min in M13 (program 1055). Main sample: LMC, 2026-11-29/30, 648 exposures over 21.2 h, 1,462,535 light curves, 3.1e7 star-hours, F146 18.9 to 22.6 (5 to 95 %), median scatter per point 1.1 %. Supplementary: LMC 2026-11-17 (6.9 h, 1,431,275 light curves; a pointing-drift cut removes every dip and almost every injection on this date, so it carries no sensitivity) and M13 (196,327 light curves over 17.6 h and 175,830 over 16.7 h; 6.4e6 star-hours; F146 19.8 to 25.2; scatter 2.2 to 2.8 %). The bulge time series (35 points in 5 h) was declared not testable before the search.
- **Channel B, real against control (LMC main date).** Clean single dips after all cuts: 2,373 real, 18 in flux-inverted light curves, 25 in time-scrambled ones. Flagged as too boxy for any pair of spheres or as asymmetric: 21 real, 5 inverted, 0 scrambled. Too boxy and symmetric: 0, 0, 0. Of the 21 real flags, 17 pass the asymmetry test, every one with the fast edge at egress; the other four pass the boxiness test with a significantly asymmetric profile. All 21 have scatter more than twice the norm for their magnitude, and 20 are catalogued RR Lyrae stars (the slow decline and fast rise of the pulsation, read as a dip). After the continuous-variable step: 0 real, 3 inverted (stellar flares), 0 scrambled. M13: 18 clean dips, none flagged.
  - The 21st flagged star (ICRS 79.574, -69.663, F146 20.4) has depth 0.14, duration 10.3 h, out-of-dip periodicity near 14.7 h and no catalogue counterpart within 1.5 arcsec; an OGLE eclipsing binary lies 1.75 arcsec away. It is most likely an uncatalogued blended pulsator.
  - Shape control: 186 OGLE eclipsing binaries among the clean dips give 0 flags. After time reversal 16 of the 17 asymmetric flags are raised again, each on the mirrored side.
- **Channel B injections.** 25,200 synthetic dips (depth 1 to 50 %, duration 10 min to 10 h) through the whole chain on the LMC, 10,800 on M13. Fraction flagged on the LMC main date: flat-bottomed non-spherical occulter 0.28 to 0.64 at depth 10 to 20 % and 0.47 to 0.76 at depth 20 to 50 %, for durations of 0.5 to 10 h; asymmetric occulter 0.32 to 0.55 at depth 5 to 10 % (0.5 to 6.3 h) and 0.44 to 0.75 at 10 to 20 % (0.5 to 10 h). Essentially zero below 5 % depth (flat-bottomed) or 2 % (asymmetric). Sphere-shaped injections are wrongly flagged in 3 of 1,650 cases. M13 is less efficient: 0.26 to 0.57 for flat-bottomed occulters 20 to 50 % deep lasting up to 6.3 h, and 0.04 to 0.23 at 10 to 20 %.

## Nine excess stars that no test refuted (not candidates)
Expected number of such stars with no circumstellar excess at all: about 1 to 12. Noise alone accounts for 1.4 to 5.2 (the 24 negative-tail stars, times the chance of passing the Roman rule, 0.06 to 0.23, times 0.97 for the image flags). Chance alignments hidden inside the 0.5 arcsec blind radius add up to 6.6 (the 3 arcsec blend control scaled by area; an upper bound, since the second look exposes some of them). Nine are observed. For five of the nine the excess is within 15 % of the star's own detection threshold. No star in this table is claimed to have an intrinsic excess.

| Gaia DR3 | RA, Dec (deg) | G | Star | W3 S/N | obs/phot | Sigma | f at 300 K (threshold) | T, two-band f | Most likely natural reading | What would decide |
|---|---|---|---|---|---|---|---|---|---|---|
| 2103830253240315008 | 285.29386, +41.10261 | 11.88 | giant, M_G -2.9, about 9 kpc; Gaia long-period variable | 57.7 | 1.40 | 10.0 | 0.0028 (0.0021) | T > 415 K | Dust in the wind of a mass-losing long-period variable; excess of this size is ordinary for the class | A mid-infrared spectrum (dust feature) would confirm; no further test needed to call it natural |
| 2099179495152800384 | 286.76686, +37.81533 | 13.05 | K giant, M_G 0.8, 2.8 kpc | 22.9 | 1.42 | 6.0 | 0.0015 (0.0013) | T > 189 K | Red giant with circumstellar dust, or a source inside the 0.75 arcsec blind radius | Mid-infrared image at 1 arcsec or better |
| 2126883511681523968 | 289.94391, +44.20518 | 14.94 | G dwarf, 1.0 kpc | 7.4 | 5.86 | 5.2 | 0.0087 (0.0083) | T > 158 K | Noise fluctuation (S/N 7.4, at the threshold) or a background galaxy; faint point source 2.7 arcsec away | A second 12 micron measurement |
| 2132926599383791872 | 288.27149, +50.50158 | 15.68 | K dwarf, 1.1 kpc; KIC 12056198 | 18.5 | 20.74 | 15.0 | 0.0422 (0.0141) | 184 K (177 to 191); 0.083 (0.075 to 0.092) | Published excess star (Kennedy and Wyatt 2012). Dust-obscured galaxy about 1 arcsec away, or an optically thick disc | Mid-infrared image at 1 arcsec or better, or a 5 to 25 micron spectrum |
| 2143735211000727040 | 282.39237, +48.57968 | 16.05 | G/K dwarf, 2.1 kpc | 6.9 | 13.81 | 5.6 | 0.0227 (0.0202) | T > 161 K | Noise fluctuation (S/N 6.9) or a compact background source under the star; W3 centroid 0.1 arcsec from the star | A second 12 micron measurement |
| 4674604888428477568 | 54.68197, -61.69056 | 16.11 | K/M dwarf, 0.66 kpc; Gaia solar-like variable | 14.5 | 6.25 | 10.2 | 0.0243 (0.0119) | 223 K (200 to 262); 0.032 (0.026 to 0.038) | Background source about 2 arcsec away with no F146 counterpart to AB 23.9 at 2 arcsec (W3 centroid 2.0 arcsec off; none of 95 control stars that far), or debris around an active dwarf | Mid-infrared image at 1 arcsec or better |
| 2128578889892819584 | 294.83907, +47.56597 | 16.14 | K/M dwarf, 0.48 kpc | 9.2 | 3.54 | 5.5 | 0.0119 (0.0108) | T > 154 K | Noise fluctuation or compact background source | A second 12 micron measurement |
| 2104033426671297920 | 284.70144, +41.29464 | 17.15 | K dwarf, 2.2 kpc | 6.1 | 18.09 | 5.0 | 0.0477 (0.0475) | T > 163 K | Noise fluctuation (S/N 6.1, exactly at the threshold); slight asymmetry in the Roman core | A second 12 micron measurement |
| 2106982278197451008 | 283.41011, +45.09371 | 18.15 | M dwarf, 0.96 kpc | 6.6 | 11.33 | 5.2 | 0.0424 (0.0404) | T > 172 K | Noise fluctuation (S/N 6.6, at the threshold) or a faint galaxy under the star (growth curve at the 76th percentile of field point sources) | A second 12 micron measurement |

Columns: obs/phot is the observed over predicted photospheric flux at 12 micron; f is the fractional luminosity for 300 K dust from the 12 micron excess, with the star's own detection threshold in brackets; T and the two-band f (16 to 84 %) are given where both bands are above 3 sigma. Positions are Gaia DR3 (epoch 2016).

- **KIC 12056198 is already published as an excess star** (Kennedy and Wyatt 2012, table row 267: ratios 20.4 at 12 micron and 262 at 22 micron). What is added here is the Roman image: no source within 6 arcsec outside 0.5 arcsec, to AB 25.0 at 3 arcsec and 22.5 at 1 arcsec. Against a disc: the 12 micron centroid is 1.2 arcsec from the 3.4 micron centroid (none of 51 control stars of similar S/N is that far), and there is also a 0.21 mag excess at 4.6 micron (5 sigma) that a single 184 K blackbody cannot supply, so the excess is spread over wavelength more like a power law. A dust-obscured galaxy about 1 arcsec away fits as well as a disc.
- Kennedy and Wyatt concluded for the same field that the number counts of such excesses match extragalactic counts and that higher-resolution imaging is the way to tell. The Roman images do that here for part of the sample: of the 23 published excess stars that pass the cuts here, 20 get "contamination plausible", 13 have a displaced centroid or structured background, and 2 of the 3 that passed the written rule (KIC 7595932, KIC 10724544) show the contaminating object in the pixels.

## Measured
- **Fractional-luminosity limits, Channel A.** For each star, the smallest excess that would have been selected, expressed as L_IR / L_star for a blackbody at 300 K (from W3) or 150 K (from W4); table by stellar class and magnitude in `A_sensitivity.csv`, cumulative curve in the plot.
  - 12 micron, 300 K, 574,762 stars: below 1e-3 for 14,259 stars, below 1e-2 for 127,033, below 0.1 for 551,940. Median 0.027; tenth percentile 0.0038.
  - 22 micron, 150 K, 583,610 stars: below 1e-3 for 6,617, below 1e-2 for 49,200, below 0.1 for 295,523. Median 0.098; tenth percentile 0.012.
  - By magnitude (12 micron, medians per class): 4e-4 to 1.3e-3 at W1 8 to 10; 0.02 to 0.07 at W1 14 to 15, where most of the stars are (GK dwarfs at 1.7 to 2.1 kpc).
- **What is excluded.** Among the stars above, none has an excess above its own limit that survives the contamination tests and stands above the count expected from noise and hidden chance alignments. The 1,115 selected stars that did not pass the written rule are not shown to be contaminated one by one; the statement about them is statistical (blend controls) and, for 787, a displaced centroid or structured background.
- **Roman image depth near the stars.** Blind radius 0.5 arcsec for 1,029 of 1,124 stars with usable pixels (0.75 to 2.25 arcsec for the brightest 95). Median 5 sigma limit AB 23.2 at 1 arcsec, 24.2 at 2, 24.7 at 3, 24.9 at 6 arcsec.
- **Channel B limits.** No dip flagged as non-spherical survives among 1,462,535 LMC light curves (3.1e7 star-hours) or the M13 set (6.4e6 star-hours), for depths of 5 to 50 % (flat-bottomed) or 2 to 50 % (asymmetric) and durations of about 15 min to 10 h, at the efficiencies in `B_lmc_eff_depth_T14.csv` and `B_m13_eff_depth_T14.csv`.
- **Counts only, not vetted.** Low-latitude zone (5 <= |b| < 11 deg, 40.9 deg2): 4,003 selected against a negative tail of 3,045 (W3) and 1,051 (W4); the noise model fails there. Orion: 414. SMC: 1.

## Inferred
- Fractional luminosities assume a single blackbody at the stated temperature, band-centre wavelengths without colour correction (about 10 % in flux below 200 K), stellar luminosity from the Gaia G magnitude with a bolometric correction and no extinction correction, and the Gaia parallax. A different dust temperature moves the limits: hotter than 300 K is constrained better by W3 than stated, colder than 150 K is not constrained.
- In the language of the motivating idea, the 300 K limit is the fraction of the star's output re-radiated near 300 K. That reading adds nothing to the measurement.
- The expected number of unrefuted stars (1 to 12) is inferred from the controls, not measured star by star.
- The natural classes in the table are the most likely readings, not established.

## Confidence
The counts, limits and efficiencies are computed. The statement that most excesses are blends rests on three independent controls (injected blends, the centroid control sample, Roman counterparts at displaced centroids) and agrees with Kennedy and Wyatt (2012). The status given to each of the 24 survivors comes from tests and thresholds chosen after seeing them, including visual inspection; it is a judgment supported by the listed measurements, not a registered result.

**Amendments made after looking.**
- A5 to A7 (20:42Z): written after aggregate control counts from a code test on a quarter of the sky; no star, image or coordinate had been seen. They add the 6 arcsec blend control and report the displaced-match control with and without the Ks cut.
- A9 (21:42Z): the main sample was restricted to |b| >= 11 deg after the negative-tail counts by latitude were seen (at 5 to 8 deg the negative tail equals the positive one). No individual star had been looked at.
- A10, A11 (22:00Z, 22:04Z): two errors in the code of the Roman rule, found on an interim run over 147 stars that showed 14 provisional survivors: the blind radius was taken from any bad annulus instead of the central one, and the point-source locus was computed from all field sources, which are mostly galaxies. No threshold was changed.
- A12, A13 (23:14Z, 23:38Z): the second look at the 24 survivors (AllWISE position, W1-W2 colour, point-like Roman neighbours, pixel differencing, growth curves, Gaia blend indicators, contact sheets, the 400-star centroid control). Post hoc in full.
- Channel B: one amendment after five detectors had been unblinded (the continuous-variable step), and a later descriptive note on the supplementary date.

## Left out
- Stars brighter than W1 8 or W2 7 (saturation) are not in the sample, and the quality cuts remove stars with AllWISE extended-source, confusion or fit-quality flags; 9 of the 18 known discs that pass the thresholds fail them.
- Stars at 5 <= |b| < 11 deg, Orion and the SMC: counted, not vetted. The LMC, the bulge, the plane and the M13 core were excluded from Channel A before the search.
- Roman fluxes are not used in the photosphere fit: every star bright enough for W3 saturates in a 28 s F146 exposure.
- CatWISE and unWISE catalogue photometry were not used; 22 micron was used only from AllWISE.
- The pixel-level second look was run on the 24 survivors only, not on the other 69 stars the rule called clean but which carry a centroid or background flag.
- Channel B: the 2026-11-17 LMC series and the bulge series carry no sensitivity. Chromatic depth could not be tested (one filter). Duration against stellar density could not be tested (single dips).

## Open questions
- Checks not run:
  - Spitzer, AKARI and NEOWISE time-series data for the nine stars;
  - deeper optical imaging (Pan-STARRS, Legacy Surveys) at their positions;
  - the lists of Lawler and Gladman (2012), Ribas et al. (2012) and Patel et al. (2014), whose control queries failed;
  - two of 24 positions against Theissen and West (2014);
  - the catalogue cross-match (SIMBAD, Gaia, VSX) for the 12 flagged positions of the supplementary LMC date;
  - OGLE, MACHO and EROS-2 microlensing tables for the Channel B positions (database error).
- What would decide the nine: mid-infrared imaging at 1 arcsec or better, or a mid-infrared spectrum, of any of them; for those near the detection threshold, simply a second 12 micron measurement.
- A reference-star subtraction of the Roman point-spread function would shrink the 0.5 arcsec blind radius, which is where the remaining chance alignments hide.
- The Roman rule would discriminate better with a second filter (colour of each neighbour); 1,023 of the 1,139 stars have F146 only.

## Reproduce
`bash findings/code/roman-wise-infrared-excess-dimming-null/run_all.sh` (Channel A) and `bash findings/code/roman-wise-infrared-excess-dimming-null/run_all_B.sh` (Channel B), from a directory with Python 3.12, numpy, scipy, pandas, astropy, asdf, gwcs, pyarrow, lz4, requests, matplotlib and Pillow; at most four single-threaded processes. Channel B reads light-curve matrices made by the LMC and M13 searches of the same project (their code is attached to those entries, not here). Inputs are public and listed under `data_inputs`. File names in the text carry the prefix `A_` or `B_` in the attachment folder. The full tables of control selections and the per-star Roman stamps are too large to attach and are rebuilt by the scripts.

## Corrections
- 2026-12-11, before posting: the median limits first reported from binned medians (0.025 and 0.09) are replaced by the star-by-star medians (0.027 and 0.098).
