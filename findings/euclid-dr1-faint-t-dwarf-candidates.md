---
id: euclid-dr1-faint-t-dwarf-candidates
name: 57 faint T-dwarf candidates in Euclid DR1 beyond its spectroscopic reach
batch_count: 57
short_description: 57 T-dwarf candidates at J_E 21.5-22.4 from Euclid DR1 colours; 5 red in WISE, 9 of 14 NISP spectra T-like
claim: 'A colour search of all 888,152,165 sources in the Euclid DR1 Wide-survey catalogue (about 1,900 deg2) finds 57 new point sources at J_E = 21.50 to 22.40 AB, fainter than the T dwarfs that Euclid''s
  own spectra have classified so far, with the colours of T6 and later dwarfs: I_E − J_E 4.5 to 5.4, J_E − H_E −0.30 to −0.58, no DES i detection. None is in SIMBAD. The same rules keep 34 of 57 known T5
  to T6.5 dwarfs and 5 of 7 known T7 to T9 dwarfs, and they picked out blind two known brown dwarfs that were not used to set them: the T9 dwarf CWISEP J151620.00+721747.9 from Backyard Worlds, found again
  from its 0.8 arcsec/yr motion, and a T3 dwarf classified from its Euclid spectrum in arXiv:2611.35138. 5 of the new candidates (no. 3, 8, 10, 21, 29) have a CatWISE2020 counterpart within 1.5 arcsec with
  W1 − W2 = 1.5 to 2.7, the methane colour of T dwarfs, which none of 354 control positions has. 14 candidates have a low signal-to-noise Euclid NISP spectrum: 9 show the water and methane bands of T dwarfs,
  4 are inconclusive and 1 did not and was removed. A separate search for Y dwarfs recovers both known Y dwarfs in the footprint and finds no new one. These are photometric candidates; apart from the known
  object, none has a significant measured motion.'
claim_type: new discovery
status: candidate
kind: brown-dwarf-candidates
moving: false
discoverer: '@ncvedi'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/lead.webp
    label: No. 4 · Euclid DR1 J050617.000-303753.41 · J_E 21.51 · I_E − J_E 4.97, J_E − H_E −0.46 · panels VIS, Y, J (top), H, DES z, DES i (bottom) · N up, E left, 6 arcsec per panel
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_01.webp
    label: Candidates no. 1 to 8 (one per row) (no. 7 is the known brown dwarf CWISEP J151620.00+721747.9) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per
      cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_02.webp
    label: Candidates no. 9 to 16 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_03.webp
    label: Candidates no. 17 to 24 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_04.webp
    label: Candidates no. 25 to 32 (one per row) (no. 26 is a known T3 dwarf from arXiv:2611.35138) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_05.webp
    label: Candidates no. 33 to 40 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_06.webp
    label: Candidates no. 41 to 48 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_07.webp
    label: Candidates no. 49 to 56 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  - src: findings/assets/euclid-dr1-faint-t-dwarf-candidates/sheet_08.webp
    label: Candidates no. 57 to 59 (one per row) · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell
  cutout_label: Euclid DR1 MER mosaics (VIS, NISP Y, J, H) and the DES z and i mosaics resampled to the Euclid tile grid · grey scale inverted · ticks mark the catalogue position
  crosshair: false
  fov_arcsec: 6
  scale_label: 6 arcsec per cell
coords:
  ra_deg: 76.570836
  dec_deg: -30.631504
identifiers:
- Euclid DR1 J050617.000-303753.41 (No. 4, shown first)
- Euclid DR1 J182301.222+701632.75 (No. 1, brightest, NISP spectrum T-like)
- Euclid DR1 J151619.074+721755.08 = CWISEP J151620.00+721747.9 (No. 7, known T9, recovered; not counted)
- Euclid DR1 J020256.085-440320.50 = E30733689 of arXiv:2611.35138 (No. 26, known T3, recovered; not counted)
- WISEA J030237.52-581740.3 and WISE J035000.32-565830.2 (known Y dwarfs, recovered by the Y channel; not counted)
summary_rows:
- label: searched
  value: 888,152,165 sources
  dim: Euclid DR1 MER Wide-survey catalogue, about 1,900 deg2
- label: new candidates
  value: '57'
  dim: J_E 21.50 to 22.40; plus 2 known brown dwarfs recovered blind
- label: known T dwarfs kept by the same rules
  value: 34 of 57 T5 to T6.5
  dim: 5 of 7 T7 to T9; 17 of 40 T0 to T4.5
- label: red WISE counterpart
  value: 5 of 57
  dim: W1 − W2 ≥ 1.5 within 1.5 arcsec; 0 of 354 control positions
- label: NISP spectra
  value: 9 of 14 T-like
  dim: 4 inconclusive, 1 not T-like and removed
- label: Y dwarfs
  value: none new
  dim: 2 of 2 known Y dwarfs in the footprint recovered
- label: distances
  value: 58 to 190 pc
  dim: photometric, from J_E; the WISE-detected ones are probably nearer
viewer_data:
  export_pill: 57 faint T-dwarf candidates · Euclid DR1 colours
  plot:
    mode: scatter
    x_label: J_E − H_E (AB)
    y_label: Y_E − J_E (AB)
    legend_pos: top-left
    series:
    - label: Stage-A point sources with I_E − J_E ≥ 2.5 (600 drawn at random)
      style: points
      color: '#cbd5e1'
      points:
      - - -0.003
        - 0.297
      - - -0.118
        - -0.048
      - - -0.015
        - 0.179
      - - -0.046
        - 0.209
      - - -0.215
        - 0.482
      - - -0.01
        - 0.095
      - - -0.119
        - -0.075
      - - -0.364
        - -0.07
      - - -0.057
        - 0.109
      - - -0.184
        - 0.002
      - - -0.015
        - 0.168
      - - -0.105
        - -0.015
      - - -0.05
        - 0.105
      - - -0.017
        - 0.121
      - - -0.081
        - -0.066
      - - -0.05
        - 0.131
      - - -0.014
        - 0.192
      - - -0.027
        - 0.09
      - - -0.057
        - -0.07
      - - -0.012
        - 0.158
      - - -0.068
        - 0.089
      - - -0.126
        - -0.009
      - - -0.045
        - 0.093
      - - -0.454
        - 0.954
      - - -0.014
        - 0.175
      - - -0.023
        - 0.056
      - - -0.232
        - 1.031
      - - -0.204
        - -0.087
      - - -1.321
        - 0.417
      - - -0.1
        - 0.205
      - - -0.063
        - 0.244
      - - -0.429
        - -0.169
      - - -0.031
        - 0.225
      - - -0.06
        - 0.131
      - - -0.013
        - 0.14
      - - -0.023
        - 0.191
      - - -0.221
        - 0.351
      - - -0.074
        - -0.065
      - - -1.087
        - 0.159
      - - -0.044
        - 0.232
      - - -0.052
        - 0.248
      - - -0.026
        - 0.176
      - - -0.043
        - 0.007
      - - -0.031
        - 0.178
      - - -0.085
        - 0.08
      - - -0.025
        - 0.191
      - - -0.599
        - 0.701
      - - -0.164
        - 0.525
      - - -0.175
        - -0.118
      - - -0.024
        - 0.239
      - - -0.015
        - 0.17
      - - -0.01
        - 0.14
      - - -0.007
        - 0.057
      - - -0.15
        - 0.067
      - - -0.004
        - 0.274
      - - -1.586
        - 0.158
      - - -0.11
        - 0.04
      - - -0.066
        - 0.178
      - - -0.022
        - 0.329
      - - -0.676
        - 0.243
      - - -0.585
        - 0.888
      - - -0.07
        - 0.234
      - - -0.019
        - 0.11
      - - -0.052
        - 0.154
      - - -0.059
        - 0.198
      - - -0.008
        - 0.132
      - - -0.153
        - 0.475
      - - -0.027
        - 0.218
      - - -0.872
        - 0.853
      - - -0.166
        - -1.361
      - - -0.05
        - 0.158
      - - -0.121
        - -0.085
      - - -0.016
        - 0.084
      - - -0.056
        - 0.166
      - - -0.056
        - 0.268
      - - -0.046
        - 0.153
      - - -0.022
        - 0.165
      - - -0.156
        - 0.391
      - - -0.071
        - -0.005
      - - -0.157
        - 0.883
      - - -1.316
        - 0.696
      - - -0.176
        - -0.122
      - - -0.268
        - 0.443
      - - -0.097
        - -0.09
      - - -0.178
        - -0.026
      - - -0.024
        - -0.294
      - - -0.018
        - 0.206
      - - -0.003
        - 0.138
      - - -0.013
        - 0.172
      - - -0.154
        - 0.065
      - - -0.012
        - 0.28
      - - -0.002
        - 0.195
      - - -1.529
        - 0.25
      - - -0.077
        - 0.191
      - - -0.096
        - 0.972
      - - -0.005
        - 0.122
      - - -0.179
        - -0.052
      - - -0.003
        - -0.049
      - - -0.002
        - 0.238
      - - -0.154
        - -0.039
      - - -0.058
        - 0.116
      - - -0.132
        - 0.193
      - - -0.004
        - 0.194
      - - -0.058
        - -0.113
      - - -0.004
        - 0.165
      - - -0.062
        - 0.294
      - - -0.03
        - 0.092
      - - -0.005
        - 0.165
      - - -0.076
        - 0.187
      - - -0.769
        - 0.493
      - - -0.017
        - 0.21
      - - -0.096
        - 0.026
      - - -0.05
        - 0.147
      - - -0.008
        - 0.144
      - - -0.004
        - 0.194
      - - -0.064
        - 0.047
      - - -0.012
        - 0.112
      - - -0.347
        - 1.019
      - - -0.233
        - -0.028
      - - -0.028
        - 0.173
      - - -0.004
        - 0.193
      - - -0.024
        - 0.093
      - - -0.046
        - 0.136
      - - -0.055
        - -0.039
      - - -0.017
        - 0.508
      - - -0.035
        - -0.018
      - - -0.021
        - -0.052
      - - -0.129
        - -0.003
      - - -0.546
        - 1.162
      - - -0.267
        - -0.091
      - - -0.091
        - 0.073
      - - -0.011
        - 0.16
      - - -0.001
        - 0.286
      - - -0.312
        - 0.186
      - - -0.037
        - 0.082
      - - -0.109
        - -0.056
      - - -0.253
        - 0.215
      - - -0.035
        - 0.174
      - - -0.269
        - 0.293
      - - -0.007
        - 0.134
      - - -0.033
        - 0.146
      - - -0.114
        - -0.069
      - - -0.773
        - 0.337
      - - -0.048
        - -0.107
      - - -1.075
        - 0.68
      - - -0.225
        - -0.138
      - - -0.033
        - 0.188
      - - -0.045
        - 0.141
      - - -0.009
        - 0.086
      - - -0.017
        - -0.053
      - - -0.035
        - 0.165
      - - -0.006
        - 0.18
      - - -0.002
        - 0.302
      - - -0.004
        - 0.089
      - - -0.003
        - 0.172
      - - -0.156
        - -0.023
      - - -0.059
        - 0.932
      - - -0.027
        - 0.158
      - - -0.117
        - -0.135
      - - -0.107
        - 0.024
      - - -0.0
        - 0.053
      - - -0.146
        - 0.06
      - - -0.013
        - 0.115
      - - -0.025
        - 0.141
      - - -0.071
        - -0.066
      - - -0.023
        - 0.206
      - - -0.071
        - -0.069
      - - -0.008
        - 0.089
      - - -0.161
        - 0.085
      - - -0.004
        - 0.125
      - - -0.023
        - 0.086
      - - -0.417
        - 0.322
      - - -0.109
        - 0.254
      - - -0.142
        - -0.06
      - - -0.175
        - 0.588
      - - -0.091
        - -0.089
      - - -0.031
        - 0.231
      - - -0.006
        - 0.043
      - - -0.176
        - -0.112
      - - -0.187
        - -0.036
      - - -0.024
        - 0.187
      - - -0.052
        - 0.19
      - - -0.14
        - 0.758
      - - -0.015
        - 0.147
      - - -0.029
        - 0.113
      - - -0.086
        - 0.135
      - - -0.029
        - 0.178
      - - -0.011
        - 0.164
      - - -0.085
        - -0.03
      - - -0.031
        - 0.116
      - - -0.001
        - 0.29
      - - -0.006
        - 0.31
      - - -0.002
        - 0.085
      - - -0.051
        - -0.108
      - - -0.057
        - 0.22
      - - -0.034
        - 0.249
      - - -0.07
        - 0.011
      - - -0.046
        - 0.181
      - - -0.059
        - -0.132
      - - -0.048
        - 0.162
      - - -0.016
        - 0.28
      - - -0.014
        - 0.739
      - - -0.013
        - 0.273
      - - -0.196
        - -0.057
      - - -0.013
        - 0.162
      - - -0.071
        - -0.019
      - - -0.038
        - 0.125
      - - -0.012
        - 0.221
      - - -0.908
        - 0.431
      - - -0.105
        - 0.018
      - - -0.046
        - 0.163
      - - -0.075
        - 0.301
      - - -0.009
        - 0.132
      - - -0.152
        - -0.022
      - - -0.301
        - -0.156
      - - -0.103
        - 0.093
      - - -0.036
        - 0.179
      - - -0.044
        - 0.073
      - - -0.04
        - 0.224
      - - -0.767
        - 0.572
      - - -0.047
        - 0.384
      - - -0.003
        - 0.209
      - - -0.003
        - 0.155
      - - -0.892
        - 0.422
      - - -0.059
        - 0.103
      - - -0.071
        - 0.054
      - - -0.088
        - 0.216
      - - -0.044
        - 0.214
      - - -0.245
        - 0.084
      - - -0.023
        - 0.216
      - - -0.024
        - 0.226
      - - -0.004
        - 0.143
      - - -0.016
        - 0.075
      - - -0.004
        - 0.086
      - - -0.005
        - 0.113
      - - -0.031
        - 0.213
      - - -0.048
        - 1.033
      - - -0.026
        - 0.057
      - - -0.033
        - 0.01
      - - -0.053
        - 0.17
      - - -0.021
        - 0.13
      - - -0.002
        - 0.03
      - - -0.143
        - -0.042
      - - -0.024
        - 0.272
      - - -0.137
        - 0.271
      - - -0.383
        - 0.697
      - - -0.003
        - 0.24
      - - -0.007
        - 0.299
      - - -0.186
        - -0.174
      - - -0.0
        - 0.157
      - - -0.184
        - -0.154
      - - -0.021
        - 0.14
      - - -0.095
        - -0.065
      - - -0.03
        - 0.201
      - - -0.054
        - 0.14
      - - -0.114
        - 0.109
      - - -0.007
        - 0.161
      - - -0.055
        - 0.134
      - - -0.085
        - 0.173
      - - -0.037
        - -0.115
      - - -0.132
        - 0.297
      - - -0.024
        - 0.139
      - - -0.005
        - 0.237
      - - -0.003
        - 0.111
      - - -0.389
        - -0.188
      - - -0.108
        - -0.037
      - - -0.004
        - 0.134
      - - -0.033
        - 0.17
      - - -0.652
        - -0.007
      - - -0.026
        - 0.097
      - - -0.048
        - 0.293
      - - -0.036
        - 0.138
      - - -0.007
        - 0.134
      - - -0.2
        - 0.17
      - - -0.001
        - 0.144
      - - -0.15
        - 0.034
      - - -0.025
        - 0.134
      - - -0.008
        - 0.13
      - - -0.943
        - -0.048
      - - -0.014
        - 0.216
      - - -0.009
        - 0.098
      - - -0.095
        - 0.194
      - - -0.784
        - 0.946
      - - -0.007
        - 0.27
      - - -0.063
        - -0.22
      - - -1.255
        - 0.637
      - - -0.008
        - 0.149
      - - -0.013
        - 0.095
      - - -0.042
        - 0.22
      - - -0.55
        - 0.978
      - - -0.249
        - -0.04
      - - -0.057
        - 0.249
      - - -0.117
        - 0.008
      - - -0.668
        - 0.067
      - - -0.03
        - 0.148
      - - -0.106
        - 0.149
      - - -0.02
        - 0.208
      - - -0.089
        - 0.054
      - - -0.026
        - 0.204
      - - -1.867
        - 0.86
      - - -0.085
        - 0.186
      - - -0.018
        - 0.147
      - - -0.14
        - -0.033
      - - -0.6
        - 0.888
      - - -0.085
        - 0.18
      - - -0.393
        - 0.378
      - - -0.07
        - 0.261
      - - -0.012
        - 0.128
      - - -0.014
        - 0.235
      - - -0.133
        - 0.67
      - - -0.149
        - -0.127
      - - -0.268
        - 0.374
      - - -0.076
        - -0.218
      - - -0.127
        - -0.059
      - - -0.352
        - 0.066
      - - -0.016
        - 0.131
      - - -0.014
        - 0.179
      - - -0.01
        - 0.25
      - - -0.117
        - -0.142
      - - -0.045
        - 0.257
      - - -0.023
        - 0.107
      - - -0.072
        - 0.282
      - - -0.016
        - 0.111
      - - -0.195
        - -0.1
      - - -0.009
        - 0.181
      - - -0.038
        - 0.102
      - - -0.143
        - -0.3
      - - -0.072
        - 0.195
      - - -0.035
        - 0.352
      - - -0.018
        - 0.402
      - - -0.05
        - 0.142
      - - -0.077
        - 0.255
      - - -0.011
        - -0.051
      - - -0.006
        - 0.102
      - - -0.225
        - 0.092
      - - -0.013
        - 0.163
      - - -0.064
        - 0.246
      - - -0.091
        - 0.032
      - - -0.04
        - 0.067
      - - -0.029
        - 0.174
      - - -0.003
        - 0.125
      - - -0.008
        - 0.154
      - - -0.007
        - 0.239
      - - -0.034
        - 0.131
      - - -0.016
        - 0.153
      - - -0.044
        - 0.182
      - - -0.18
        - -0.015
      - - -1.706
        - 0.198
      - - -0.073
        - 0.252
      - - -0.071
        - -0.017
      - - -0.011
        - 0.267
      - - -0.007
        - 0.15
      - - -0.079
        - 0.064
      - - -0.014
        - 0.152
      - - -0.015
        - 0.162
      - - -0.104
        - 0.061
      - - -0.094
        - 0.476
      - - -0.048
        - 0.15
      - - -0.057
        - -0.047
      - - -0.172
        - 0.474
      - - -0.076
        - -0.01
      - - -0.103
        - 0.82
      - - -0.001
        - 0.0
      - - -0.086
        - 0.1
      - - -0.292
        - 0.066
      - - -0.007
        - 0.106
      - - -0.107
        - -0.148
      - - -0.142
        - 0.002
      - - -0.031
        - 0.286
      - - -0.121
        - -0.009
      - - -0.027
        - 0.14
      - - -0.458
        - 0.157
      - - -0.02
        - 0.111
      - - -0.022
        - 0.099
      - - -0.067
        - 0.204
      - - -0.094
        - 0.135
      - - -0.051
        - 0.042
      - - -0.004
        - 0.283
      - - -0.01
        - 0.035
      - - -0.241
        - -0.115
      - - -0.183
        - 0.083
      - - -0.006
        - 0.115
      - - -0.433
        - 0.591
      - - -0.018
        - 0.258
      - - -0.0
        - 0.304
      - - -0.399
        - 0.92
      - - -0.024
        - 0.167
      - - -0.014
        - 0.182
      - - -0.179
        - 0.036
      - - -0.049
        - 0.2
      - - -0.012
        - 0.663
      - - -0.014
        - 0.221
      - - -0.046
        - 0.319
      - - -0.212
        - 0.04
      - - -0.119
        - -0.068
      - - -0.031
        - 0.114
      - - -0.116
        - -0.185
      - - -0.009
        - 0.174
      - - -0.01
        - 0.154
      - - -0.052
        - 0.06
      - - -0.147
        - -0.048
      - - -0.193
        - -0.074
      - - -0.043
        - 0.207
      - - -0.043
        - 0.049
      - - -0.002
        - 0.167
      - - -0.04
        - 0.111
      - - -0.078
        - 0.07
      - - -0.004
        - 0.228
      - - -0.012
        - 0.241
      - - -0.037
        - 0.182
      - - -0.001
        - 0.145
      - - -0.068
        - 0.067
      - - -0.049
        - 0.013
      - - -0.192
        - 0.236
      - - -0.195
        - -0.06
      - - -0.179
        - -0.008
      - - -0.018
        - 0.245
      - - -0.12
        - 0.29
      - - -0.003
        - 0.106
      - - -0.728
        - 0.401
      - - -0.189
        - 0.998
      - - -0.092
        - 0.225
      - - -0.061
        - 0.061
      - - -0.025
        - 0.241
      - - -0.068
        - 0.026
      - - -0.007
        - 0.2
      - - -0.049
        - 0.099
      - - -0.078
        - 0.228
      - - -0.025
        - -0.011
      - - -0.002
        - 0.209
      - - -0.006
        - 0.094
      - - -0.02
        - 0.252
      - - -0.016
        - 0.066
      - - -0.087
        - -0.366
      - - -0.013
        - 0.12
      - - -0.0
        - 0.08
      - - -0.002
        - 0.307
      - - -0.073
        - 0.147
      - - -0.12
        - -0.031
      - - -0.01
        - 0.645
      - - -0.018
        - 0.348
      - - -0.171
        - -0.157
      - - -0.079
        - 0.123
      - - -0.011
        - 0.081
      - - -0.254
        - 0.569
      - - -0.471
        - 0.818
      - - -0.066
        - 0.149
      - - -0.035
        - 0.199
      - - -0.025
        - 0.049
      - - -0.102
        - -0.052
      - - -0.016
        - 0.143
      - - -0.01
        - 0.125
      - - -0.027
        - 0.152
      - - -0.061
        - 0.157
      - - -1.063
        - 1.154
      - - -0.001
        - 0.257
      - - -0.013
        - 0.057
      - - -0.295
        - 0.211
      - - -0.012
        - 0.068
      - - -0.001
        - 0.147
      - - -0.254
        - -0.031
      - - -0.234
        - -0.051
      - - -0.114
        - 0.044
      - - -0.029
        - 0.151
      - - -0.01
        - 0.208
      - - -0.067
        - 0.182
      - - -0.031
        - 0.177
      - - -0.029
        - 0.101
      - - -0.035
        - 0.154
      - - -0.076
        - 0.004
      - - -0.02
        - 0.162
      - - -0.923
        - 0.584
      - - -0.12
        - 0.432
      - - -0.094
        - 0.262
      - - -0.029
        - 0.218
      - - -0.038
        - 0.002
      - - -0.021
        - 0.037
      - - -0.02
        - 0.207
      - - -0.02
        - 0.204
      - - -0.013
        - 0.068
      - - -0.291
        - 1.109
      - - -0.042
        - 0.122
      - - -0.018
        - 0.172
      - - -0.026
        - 0.168
      - - -0.252
        - 0.002
      - - -0.27
        - -0.038
      - - -0.042
        - 0.103
      - - -0.164
        - -0.027
      - - -0.026
        - 0.149
      - - -0.04
        - 0.202
      - - -0.151
        - -0.107
      - - -0.003
        - 0.263
      - - -0.046
        - 0.099
      - - -0.002
        - 0.23
      - - -0.022
        - -0.034
      - - -0.12
        - 0.482
      - - -0.241
        - -0.043
      - - -0.151
        - 0.034
      - - -0.023
        - -0.024
      - - -0.177
        - -0.041
      - - -0.239
        - -0.118
      - - -0.03
        - 0.168
      - - -0.004
        - 0.189
      - - -0.058
        - -0.025
      - - -0.005
        - 0.155
      - - -0.024
        - 0.167
      - - -0.005
        - 0.144
      - - -0.015
        - 0.145
      - - -0.059
        - 0.095
      - - -0.042
        - 0.146
      - - -0.02
        - 0.189
      - - -0.084
        - 0.135
      - - -0.192
        - 0.005
      - - -0.003
        - 0.246
      - - -0.046
        - 0.239
      - - -0.521
        - 0.945
      - - -0.005
        - 0.249
      - - -0.186
        - -0.178
      - - -0.065
        - -0.169
      - - -0.061
        - 0.155
      - - -0.001
        - 0.086
      - - -0.014
        - -0.014
      - - -0.192
        - -0.055
      - - -0.325
        - 0.425
      - - -0.001
        - 0.144
      - - -0.043
        - 0.456
      - - -0.023
        - 0.194
      - - -0.004
        - 0.185
      - - -0.04
        - 0.163
      - - -0.015
        - 0.091
      - - -0.02
        - 0.12
      - - -0.167
        - 0.013
      - - -0.008
        - 0.54
      - - -0.166
        - -0.151
      - - -0.15
        - -0.007
      - - -0.084
        - -0.061
      - - -0.068
        - 0.189
      - - -0.087
        - 0.0
      - - -0.068
        - -0.006
      - - -0.045
        - 0.252
      - - -0.003
        - 0.153
      - - -0.085
        - -0.092
      - - -0.108
        - 0.007
      - - -0.02
        - 0.159
      - - -0.037
        - 0.324
      - - -0.052
        - 0.231
      - - -0.04
        - 0.009
      - - -0.015
        - 0.177
      - - -0.0
        - 0.141
      - - -0.033
        - 0.153
      - - -0.049
        - 0.132
      - - -0.026
        - 0.029
      - - -0.03
        - 0.151
      - - -0.219
        - 0.05
      - - -0.001
        - 0.189
      - - -0.159
        - 0.227
      - - -0.015
        - 0.104
      - - -0.042
        - 0.121
      - - -0.161
        - -0.065
      - - -0.002
        - 0.199
      - - -0.015
        - 0.188
      - - -0.048
        - 0.205
      - - -0.038
        - 0.089
      - - -0.044
        - 0.077
      - - -0.011
        - 0.243
      - - -0.016
        - 0.099
      - - -0.021
        - 0.117
      - - -0.009
        - 0.196
      - - -0.373
        - 1.186
      - - -0.097
        - 0.232
      - - -0.099
        - -0.028
      - - -0.307
        - 0.473
      - - -0.059
        - -0.093
      - - -0.005
        - 0.246
      - - -0.001
        - 0.105
      - - -0.066
        - 0.048
      - - -0.004
        - 0.216
      - - -0.238
        - -0.097
      - - -0.12
        - 0.055
      - - -0.461
        - 0.622
      - - -0.174
        - -0.025
      - - -0.139
        - -0.199
      - - -0.008
        - 0.171
      - - -0.032
        - 0.161
      - - -0.802
        - 0.768
      - - -0.18
        - 0.072
      - - -0.014
        - 0.099
      - - -0.137
        - -0.052
      - - -0.291
        - -0.091
      - - -0.106
        - -0.063
      - - -0.12
        - -0.122
      - - -0.326
        - 0.345
      - - -0.249
        - 0.211
      - - -0.012
        - 0.188
      - - -0.021
        - 0.069
      - - -0.02
        - -0.087
      - - -0.119
        - -0.021
      - - -0.109
        - -0.111
      - - -0.003
        - 0.157
      - - -0.031
        - 0.358
    - label: Synthetic Euclid colours of T6 to T9.5 dwarfs (Leggett et al. 2025)
      style: points
      color: '#f59e0b'
      points:
      - - -0.62
        - 0.66
      - - -0.56
        - 0.46
      - - -0.58
        - 0.49
      - - -0.52
        - 0.61
      - - -0.5
        - 0.32
      - - -0.29
        - 0.33
      - - 0.46
        - 0.5
      - - -0.63
        - 0.38
      - - -0.51
        - 0.47
      - - -0.42
        - 2.04
      - - 0.04
        - 0.58
      - - -0.6
        - 0.43
      - - -0.59
        - 0.44
      - - -0.51
        - 0.25
    - label: Synthetic Euclid colours of Y0 to Y2 dwarfs (Leggett et al. 2025)
      style: points
      color: '#ef4444'
      points:
      - - -0.45
        - 0.12
      - - -0.58
        - 0.08
      - - -0.07
        - 0.14
      - - -0.62
        - 0.24
      - - -0.28
        - -0.34
      - - -0.65
        - -0.02
      - - -0.58
        - 0.21
      - - -0.19
        - -0.24
      - - -0.28
        - 0.05
      - - -0.42
        - 0.02
      - - -0.56
        - -0.2
      - - 0.15
        - -0.1
      - - -0.65
        - 0.27
      - - 0.27
        - -0.71
    - label: Known T5 to T9 dwarfs with Euclid spectra (controls, 66)
      style: points
      color: '#64748b'
      points:
      - - -0.309
        - 0.457
      - - -0.462
        - 0.301
      - - -0.456
        - 0.453
      - - -0.401
        - 0.313
      - - -0.466
        - 0.348
      - - -0.615
        - 0.424
      - - -0.176
        - 0.337
      - - -0.226
        - 0.421
      - - -0.331
        - 0.381
      - - -0.249
        - 0.36
      - - -0.463
        - 0.388
      - - -0.19
        - 0.4
      - - -0.268
        - 0.374
      - - -0.179
        - 0.306
      - - -0.108
        - 0.346
      - - -0.297
        - 0.521
      - - -0.615
        - 0.608
      - - -0.523
        - 0.239
      - - -0.118
        - 0.485
      - - -0.426
        - 0.418
      - - -0.455
        - 0.53
      - - -0.351
        - 0.447
      - - -0.271
        - 0.37
      - - -0.662
        - 0.375
      - - -0.327
        - 0.512
      - - -0.367
        - 0.366
      - - -0.429
        - 0.325
      - - -0.374
        - 0.432
      - - -0.429
        - 0.38
      - - -0.211
        - 0.404
      - - -0.166
        - 0.504
      - - -0.535
        - 0.375
      - - -0.074
        - 0.375
      - - -0.234
        - 0.333
      - - -0.409
        - 0.366
      - - -0.193
        - -0.132
      - - -0.337
        - 0.356
      - - -0.356
        - 0.519
      - - -0.378
        - 0.481
      - - -0.312
        - 0.385
      - - -0.499
        - 0.316
      - - -0.358
        - 0.387
      - - -0.305
        - 0.208
      - - -0.301
        - 0.288
      - - -0.221
        - 0.352
      - - -0.435
        - 0.471
      - - -0.382
        - 0.325
      - - -0.355
        - 0.359
      - - -0.184
        - 0.412
      - - -0.412
        - 0.45
      - - -0.13
        - 0.292
      - - -0.376
        - 0.403
      - - -0.172
        - 0.361
      - - -0.26
        - 0.433
      - - -0.297
        - 0.359
      - - -0.496
        - 0.451
      - - -0.479
        - 0.429
      - - -0.224
        - 0.505
      - - -0.464
        - 0.356
      - - -0.332
        - 0.358
      - - -0.501
        - 0.513
      - - -0.351
        - 0.353
      - - -0.48
        - 0.5
      - - -0.603
        - 0.481
      - - -0.393
        - 0.378
      - - -0.372
        - 0.391
    - label: New candidates (52)
      style: points
      color: '#dc2626'
      points:
      - - -0.432
        - 0.425
      - - -0.301
        - 0.352
      - - -0.456
        - 0.444
      - - -0.355
        - 0.262
      - - -0.414
        - 0.505
      - - -0.441
        - 0.386
      - - -0.488
        - 0.447
      - - -0.336
        - 0.354
      - - -0.478
        - 0.429
      - - -0.315
        - 0.424
      - - -0.332
        - 0.434
      - - -0.404
        - 0.382
      - - -0.483
        - 0.455
      - - -0.369
        - 0.421
      - - -0.429
        - 0.547
      - - -0.334
        - 0.458
      - - -0.363
        - 0.497
      - - -0.485
        - 0.601
      - - -0.422
        - 0.511
      - - -0.506
        - 0.47
      - - -0.448
        - 0.548
      - - -0.303
        - 0.374
      - - -0.426
        - 0.327
      - - -0.53
        - 0.474
      - - -0.413
        - 0.308
      - - -0.318
        - 0.345
      - - -0.467
        - 0.644
      - - -0.513
        - 0.542
      - - -0.396
        - 0.373
      - - -0.471
        - 0.57
      - - -0.307
        - 0.418
      - - -0.445
        - 0.374
      - - -0.327
        - 0.464
      - - -0.459
        - 0.464
      - - -0.367
        - 0.487
      - - -0.365
        - 0.304
      - - -0.393
        - 0.425
      - - -0.359
        - 0.478
      - - -0.49
        - 0.391
      - - -0.481
        - 0.398
      - - -0.458
        - 0.523
      - - -0.307
        - 0.473
      - - -0.349
        - 0.486
      - - -0.44
        - 0.448
      - - -0.543
        - 0.472
      - - -0.407
        - 0.431
      - - -0.344
        - 0.438
      - - -0.479
        - 0.557
      - - -0.482
        - 0.413
      - - -0.355
        - 0.398
      - - -0.448
        - 0.349
      - - -0.315
        - 0.394
    - label: New candidates with a red WISE counterpart (5)
      style: points
      color: '#7c3aed'
      points:
      - - -0.433
        - 0.359
      - - -0.447
        - 0.402
      - - -0.523
        - 0.64
      - - -0.433
        - 0.431
      - - -0.467
        - 0.356
    - label: Known brown dwarfs recovered blind (no. 7, CWISEP J151620.00+721747.9, T9; no. 26, T3 in arXiv:2611.35138)
      style: points
      color: '#2563eb'
      points:
      - - -0.579
        - 0.437
      - - -0.478
        - 0.428
reproduce:
  command: sh findings/code/euclid-dr1-faint-t-dwarf-candidates/run_all.sh
  files:
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/catalog.csv
    label: 'The catalogue: the 59 candidates with position, Euclid photometry and colours, VIS and DES forced signal-to-noise, visual grade, colour type, distance range, NISP spectral ratios and what each
      catalogue check returned'
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/visual_vetting.csv
    label: All 109 tier-1 objects with the visual grade (A, B or reject), DES and VIS forced signal-to-noise and the outcome
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/nisp_spectral_indices.csv
    label: Water and methane flux ratios of the NISP spectra (candidates, the removed object and two known T7 controls)
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/nisp_spectra.webp
    label: The NISP spectra, smoothed, with the water (blue) and methane (red) windows
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/known_lists_matches.csv
    label: Every match from known_lists.py (arXiv paper positions, Backyard Worlds table, UltracoolSheet)
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/vizier_bd_lists.csv
    label: Every row returned by the 60-arcsec brown-dwarf catalogue cones
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/catwise_candidates.csv
    label: CatWISE2020 best match within 10 arcsec of every candidate (offset with and without the catalogued motion, W1, W2, motion)
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/catwise_control_positions.csv
    label: The same for 354 control positions 1 to 2 arcmin from the candidates
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/controls_stageB.csv
    label: The 106 known T dwarfs (Zhang et al., arXiv:2611.34388) found in stage A, with their outcome at every rule
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/y_channel_wise_matches.csv
    label: 'Y-dwarf channel: NIR-only blue sources with a CatWISE2020 or AllWISE source, offsets after motion propagation, WISE colours'
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/stage_logs.json
    label: Counts after every rule, control recovery, compactness calibration
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/PREREGISTRATION.md
    label: The rules as written before any stage-A output was looked at
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/analysis_log.md
    label: Timestamped log with the three deviations from the rules and what had been seen when each was made
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/run_all.sh
    label: Order of the steps
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/irsa.py
    label: IRSA TAP helper with timeouts
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/scan_hats.py
    label: 'Stage A: streams the HATS Parquet copy of the MER catalogue from the IRSA S3 bucket'
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/stage_b.py
    label: Pre-registered stage B and the controls
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/explore_mm.py
    label: Compactness of NIR-only sources
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/wise_red.py
    label: Red AllWISE sources in the footprint (AllWISE Parquet on S3)
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/stage_b2.py
    label: 'Amended stage B: VIS channel, NIR-only late-T channel and Y channel'
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/catwise_check.py
    label: CatWISE2020 cones with proper-motion propagation to the Euclid epoch
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/cutouts.py
    label: Cutouts from the MER mosaics by HTTP range reads
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/vetgrid.py
    label: Visual-check sheets
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/final_select.py
    label: Tier 1, visual verdicts, DES i and spectra
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/get_designations.py
    label: Official Euclid designations
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/spectra.py
    label: NISP spectra and band ratios
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/novelty.py
    label: SIMBAD and VizieR checks (cached per object)
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/make_assets.py
    label: Cutout sheets for this page
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/vizier_bd_lists.py
    label: Brown-dwarf catalogue cones of 60 arcsec in VizieR
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/known_lists.py
    label: Prior-discovery check against the positions in 17 arXiv papers, the Backyard Worlds table of arXiv:2604.01323 and The UltracoolSheet
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/make_entry.py
    label: Builds this page and the catalogue
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/leggett2025_euclid_synth.csv
    label: Synthetic Euclid colours by spectral type, from Leggett et al. 2025 (arXiv:2509.05514), Table 3
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/zhang2611_34388_Tdwarfs.csv
    label: Known T dwarfs with Euclid spectra (arXiv:2611.34388) used as controls
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/zhang_MJ_calib.csv
    label: Absolute J_E by type used for the distances
  - path: findings/code/euclid-dr1-faint-t-dwarf-candidates/hats_partition_info.csv
    label: The 768 HATS partitions read in stage A
  repo: null
  data_inputs: Euclid DR1 MER Wide-survey catalogue (HATS Parquet copy in the IRSA bucket nasa-irsa-euclid-dr1 on AWS), Euclid DR1 MER mosaics (VIS, NISP Y, J, H and the resampled DES z and i) and SIR combined
    spectra from the same bucket, with the object-to-spectrum table through IRSA TAP; AllWISE (IRSA Parquet on AWS) and CatWISE2020 (IRSA TAP); Leggett et al. 2025 synthetic Euclid colours; the T dwarfs
    of Zhang et al. (arXiv:2611.34388); SIMBAD and VizieR (Harvard mirrors)
credit:
  observed_by: ESA Euclid (VIS and NISP), Data Release 1, served by NASA/IPAC IRSA; Dark Energy Survey images as resampled in the Euclid MER products; NASA WISE (AllWISE, CatWISE2020)
  measured_by: '@ncvedi (with AI coding agent assistance)'
  found_by: '@ncvedi'
data:
  survey: Euclid Wide Survey
  release: Euclid DR1 (MER catalogue and mosaics, SIR combined spectra), IRSA copy as of 2026-12-13
  usage_rules: Public data. Cutouts are made from the public Euclid DR1 MER mosaics served by IRSA.
known_check:
  date: '2026-12-13'
  sources:
  - 'SIMBAD (Harvard mirror; the CDS service was down), 2026-12-13, cone of 5 arcsec at every candidate (control: WISE J035000.32-565830.2 returned): 0 with an object. Repeated with 60 arcsec for moving
    objects: 9 objects in all, 1 brown dwarf: WISE J151620.55+721745.5 (BD?, = CWISEP J151620.00+721747.9, Meisner et al. 2020) at 11.7 arcsec from No. 7, which is that object (its CatWISE motion carries
    it onto the Euclid position); No. 7 is counted as a recovery'
  - 'VizieR all-catalogue cone (Harvard mirror), 3 arcsec, counting tables that return data rows (control: the known Y1 dwarf returned rows from 24 or more tables, including brown-dwarf compilations): 0
    candidates NOT CHECKED, 45 with no row anywhere. Rows found: Legacy Surveys DR8 photometric-redshift table (VII/292) for 11 candidates besides no. 20, a detection there and not a classification (5 of
    them PSF-like within 0.7 arcsec, as expected for z-band detections of T dwarfs); AllWISE for no. 8, 20 and 21, and the AllWISE AGN candidate lists of Assef et al. 2018 (J/ApJS/234/23) for no. 8 and
    21 (see Evidence); for no. 20, Gaia DR3, Pan-STARRS, TIC and AllWISE rows that belong to a G = 20.3 star 1.95 arcsec away; and a simulated eROSITA background-event table (J/A+A/665/A78) for no. 12,
    not a detection. No brown-dwarf or ultracool-dwarf table returned a row for any candidate'
  - 'Euclid and other ultracool-dwarf papers on arXiv up to 2026-12-13, found by arXiv API and web search; every RA/Dec and designation in the HTML of 17 papers was extracted and matched within 10 arcsec:
    arXiv:2611.35138 (Euclid DR1 spectroscopic search of L, T and Y dwarfs; its Table 3 of about 650 new discoveries is in the HTML), 2611.34388 (141 Euclid DR1 T dwarfs), 2512.17494 (Euclid Q1 late-T,
    Backyard Worlds team), 2503.22497 and 2503.22559 and 2503.22442 (Euclid Q1 ultracool dwarfs), 2611.17519 (Euclid DR1 red L dwarfs), 2612.17138 and 2611.36036 (Euclid DR1 white-dwarf companions), 2611.21896
    and 2611.15740 (Euclid DR1 ultracool legacy papers), 2506.13945, 2403.15288, 2510.16098 (USMILE), 2604.08387 (LSST DP1), 2511.01167 (JWST RUBIES), 2509.05514. Result: 1 match, No. 26 = E30733689 of
    arXiv:2611.35138 (T3:, 0.01 arcsec), counted as a recovery. No photometric T or Y dwarf search of Euclid DR1 Wide was found'
  - 'Backyard Worlds: Planet 9, "Thousands of Motion-Confirmed L and T Dwarf Candidates" (Schneider et al., arXiv:2604.01323): its full machine-readable table (3,086 objects, from the arXiv source) matched
    within 60 arcsec at the catalogue epoch and 5 arcsec after carrying each motion to 2024.5: 0 matches'
  - 'The UltracoolSheet (v2.0 "Main - In Progress", Zenodo record 15802304, 3,957 objects; control: WISE J035000.32-565830.2 found), matched within 60 arcsec and 5 arcsec after motion: 1 match, No. 7 =
    WISEA J151620.39+721745.4 (T9.0)'
  - 'Backyard Worlds discussion boards (Zooniverse Talk): not searchable from this environment; web searches for the designations of the WISE-detected candidates returned nothing relevant. Backyard Worlds
    discoveries are published in the papers and compilations above'
  - 'Skydex findings and attached tables (upstream commit 92287f086a8b3c223c87f37490599a1404c811a8 2026-12-13T16:52:02+00:00), 201,027 positions, cone of 3 arcsec: 1 match. No. 39 (Euclid DR1 J034053.210-472107.97)
    is RUC J034053.2-472108.0 in the stage-A list of roman-wfi-t-dwarf-candidates (0.13 arcsec), where it was not vetted and is not among that entry''s 145; its Roman colours (F106 − F129 = 0.46, F129 −
    F158 = −0.44) are independently those of a T dwarf. Open and closed Skydex pull requests searched on GitHub the same day: no other Euclid brown-dwarf entry'
  - 'VizieR cones of 60 arcsec (to catch moving objects) on 13 brown-dwarf and ultracool-dwarf catalogues: DES Y3 (Carnero Rosell et al. 2019), the 20 pc censuses (Kirkpatrick et al. 2021, 2024), Spitzer
    follow-up of Backyard Worlds and Y dwarfs (Meisner et al. 2020a,b; Martin et al. 2018), late-T and Y parallaxes (Kirkpatrick et al. 2019), UKIDSS (Skrzypek et al. 2016; Burningham et al. 2013), Pan-STARRS
    (Best et al. 2018), UKIRT parallaxes and volume-limited L/T sample (Best et al. 2020, 2021), Euclid Q1 deep fields (Zerjal et al. 2026); control: the known Y1 dwarf returned rows from 12 tables. Result:
    No. 7: J/ApJ/899/123/table4; No. 7: J/ApJ/899/123/table5; No. 7: J/ApJ/899/123/table6 (all rows are CWISEP J151620.00+721747.9 itself at its earlier positions)'
  - 'NOT CHECKED: Zooniverse Talk threads directly; literature not indexed by arXiv, SIMBAD or VizieR'
  result: '57 of the 59 objects are in no catalogue or paper searched. Two are known and are reported as blind recoveries: No. 7 is the Backyard Worlds T9 dwarf CWISEP J151620.00+721747.9 and No. 26 is
    a T3 dwarf in the Euclid DR1 spectroscopic catalogue of arXiv:2611.35138. One new candidate (No. 39) was also picked out, unvetted, by the stage A of a Roman T-dwarf search.'
reported_to: not yet
---

## Evidence
- **Why this search.** Y dwarfs and the coolest T dwarfs are the faintest stars in the near-infrared and almost absent in the optical. Euclid's VIS camera reaches I_E ≈ 26.5 to 27 for point sources while T dwarfs have I_E − J_E ≈ 4.5 to 5.5, so a T dwarf at J_E ≈ 21.5 to 22 is still seen by VIS but only faintly, and its Euclid slitless spectrum, if it has one, is too noisy for the published spectroscopic searches (arXiv:2611.34388, 141 T dwarfs; arXiv:2611.35138, more than 760 ultracool dwarfs). This search uses the catalogue colours to go below those lists.
- **What was searched.** All 888,152,165 rows of the Euclid DR1 MER Wide-survey catalogue, read column by column from the HATS Parquet copy that IRSA publishes on AWS (768 partitions, 0 failures). Template-fit Y_E, J_E, H_E fluxes, the VIS PSF flux, 2-FWHM aperture fluxes, `spurious_prob`, `mumax_minus_mag` and the flags were used.
- **Rules fixed first.** The rules were written to a dated file before any stage-A output was looked at (`PREREGISTRATION.md`). Stage A (loose): J S/N ≥ 8, 16 ≤ J_E ≤ 25, H S/N ≥ 3, J_E − H_E ≤ 0, Y_E − J_E ≤ 1.2, and either no VIS detection or I_E − J_E ≥ 2.5: 15,053,807 sources. Stage B: S/N ≥ 10 in J and ≥ 5 in Y and H; J_E − H_E ≤ −0.15 in the template fit and ≤ 0 in the aperture fluxes; −0.6 ≤ Y_E − J_E ≤ 1.0; VIS S/N < 3 or I_E − J_E ≥ 3.5; `spurious_prob` < 0.2; a compactness window set from the known T dwarfs; no J or H flag. As written it gives 4,877 sources and keeps 49 of 57 known T5 to T6.5 dwarfs and 6 of 7 known T7 to T9, but 0 of the 2 known Y dwarfs.
- **Three deviations, each logged with what had been seen** (`analysis_log.md`). (1) `mumax_minus_mag` is measured in the detection image, VIS for VIS-detected sources and the NIR stack for the rest, so the window calibrated on the T dwarfs (all VIS-detected) rejects every NIR-only source, including both Y dwarfs; NIR-only sources got their own window from the point-source locus. (2) Counted in aggregate, the NIR-only blue sources number about 10^5 and are dominated by noise-blue galaxies and detector artefacts; they were split into a Y channel that requires a red WISE counterpart and a faint late-T channel that was not vetted (see Left out). (3) The VIS-detected stage-B list (4,001) was narrowed, from the colours of the known T dwarfs and before any cutout was viewed, to a tier beyond the spectroscopic lists: J_E 21.5 to 23.5, I_E − J_E ≥ 4.5 (or VIS S/N < 3), J_E − H_E ≤ −0.3 and 2 sigma below 0, 0 ≤ Y_E − J_E ≤ 0.9. This gives 109 objects, none in the list of arXiv:2611.34388.
- **Controls.** 106 of the 140 T dwarfs of arXiv:2611.34388 with a DR1 Wide object identifier pass stage A. Under stage B plus the tier-1 colour rules (ignoring the magnitude range, since the controls are brighter) the selection keeps 34 of 57 T5 to T6.5, 5 of 7 T7 to T9 and 17 of 40 T0 to T4.5 dwarfs. The two known Y dwarfs are not VIS-detected and are found by the Y channel instead.
- **Visual check.** Every one of the 109 was examined in VIS, Y, J, H and the DES z and i images resampled to the Euclid grid (`visual_vetting.csv`): 48 were rejected (ghosts and persistence-like blobs, satellite trails, masked pixels, blends, crowded fields, VIS-bright galaxies); every object fainter than J_E = 22.4 was among them. 61 remained (55 clean, 6 acceptable).
- **Optical non-detection.** A T dwarf at these magnitudes has i ≈ J + 6 and z ≈ J + 2 to 2.5, so it should be invisible in DES i and at most marginal in DES z. Forced aperture photometry at each position: one survivor had DES i at 3.6 sigma with an offset and was removed; for the rest the largest DES i signal-to-noise is 2.3. 22 of the 44 with DES coverage are detected at more than 3 sigma in DES z, as expected for T dwarfs at J_E ≈ 21.5.
- **Spectra.** 14 of the 60 have a Euclid NISP red-grism combined spectrum (signal-to-noise 3 to 9 per element at J). Water ratio F(1.37–1.44 µm)/F(1.24–1.30 µm) and methane ratio F(1.64–1.70)/F(1.55–1.60) were measured with two known T7 dwarfs as controls (water ≈ 0.0, methane 0.11 to 0.16). 9 show a T-dwarf spectrum by eye and by the ratios: a J peak, deep water absorption at 1.4 µm and an H peak near 1.58 µm (`nisp_spectra.webp`). 4 are too noisy to say. 1 (Euclid DR1 J054337.453-584229.12) has a red, rising continuum and was removed. That leaves 59 objects, two of which turned out to be known (below): **57 new candidates**.
- **Mid-infrared counterparts.** At J_E ≈ 21.5 a T6 dwarf is far below the WISE limit, but a T8 or T9 dwarf, which is much brighter at 4.6 µm, can reach W2 ≈ 16 to 17. Every candidate was matched to CatWISE2020 within 10 arcsec, taking the smaller of the offsets with and without the catalogued motion carried to 2024.5. 11 have a CatWISE source within 1.5 arcsec, and 6 of these have W1 − W2 ≥ 1.5 mag (Vega), the colour that methane absorption at 3.3 µm gives T dwarfs and that galaxies and stars almost never have. The same procedure at 354 control positions 1 to 2 arcmin from the candidates gives 11 CatWISE sources within 1.5 arcsec and 0 with W1 − W2 ≥ 1.5. The red counterparts are therefore the candidates themselves: No. 3 (W1 − W2 = 2.40, W2 = 17.36, 1.1 arcsec), No. 7 (W1 − W2 = 2.66, W2 = 16.28, 0.4 arcsec), No. 8 (W1 − W2 = 2.65, W2 = 16.37, 0.8 arcsec), No. 10 (W1 − W2 = 1.53, W2 = 17.59, 0.3 arcsec), No. 21 (W1 − W2 = 1.51, W2 = 16.40, 0.5 arcsec), No. 29 (W1 − W2 = 2.27, W2 = 17.18, 0.9 arcsec). Two of them (no. 8 and 21) appear in the AllWISE AGN candidate lists of Assef et al. (2018), which select on WISE colours alone, so a T dwarf can enter them; their blue J_E − H_E and I_E − J_E ≈ 4.9 argue against a quasar.
- **Two known brown dwarfs recovered blind.** No. 7 has a red CatWISE counterpart only once the catalogued motion of (−0.45, +0.68) arcsec/yr is applied: its 2015 position is 7.6 arcsec away and lands 0.4 arcsec from the Euclid position in 2024. A SIMBAD search with a 60 arcsec radius (needed for moving objects, which a small cone at the Euclid position misses) finds WISE J151620.55+721745.5 = CWISEP J151620.00+721747.9, a brown dwarf candidate from the Backyard Worlds project with Spitzer follow-up by Meisner et al. (2020). The UltracoolSheet lists it as a T9.0 dwarf (the nearest-colour type here was also T9). No. 26 is E30733689 in Table 3 of arXiv:2611.35138, the Euclid DR1 spectroscopic search, classified T3: from its NISP spectrum; its NISP spectrum looked T-like here too, so this is an independent spectroscopic check of one candidate. Neither was used to tune anything and neither is counted as new. No other candidate has a brown dwarf within 60 arcsec in SIMBAD or is in any of the lists in the known-object check.
- **Y-dwarf channel.** NIR-only sources with J_E − H_E ≤ 0 and an AllWISE source with W2 S/N ≥ 5 and W1 − W2 ≥ 1.5 (or W1 undetected) within 6 arcsec: 142. A wider 15-arcsec search showed no excess over a control shifted by 1 arcmin (688 pairs against 676), so the 183 Euclid sources of the better pairs were matched to CatWISE2020 with the catalogued motion carried to the Euclid epoch: 18 match. Both known Y dwarfs are among them (WISEA J030237.52−581740.3 at 0.51 arcsec, J_E − W2 = 3.3 AB; WISE J035000.32−565830.2 at 0.16 arcsec after a 0.60 arcsec/yr motion). The best unknown pairs have no VIS coverage and are detected by DES, so they are not brown dwarfs; the rest have W1 − W2 < 1.8 or offsets too large. **No new Y-dwarf candidate.** This channel reaches only W2 ≈ 15.9, which means Y0 dwarfs within about 15 to 20 pc; about two are expected in 4.6% of the sky and two are known.

## Measured
- The 59 objects (57 new and the known no. 7 and 26) have J_E = 21.50 to 22.40 (41 in 21.50 to 21.75, 13 in 21.75 to 22.00, 5 fainter), I_E − J_E = 4.51 to 5.43 (VIS S/N 5 to 15), Y_E − J_E = +0.26 to +0.64, J_E − H_E = −0.30 to −0.58 (median uncertainty 0.04). Galactic latitude 21 to 69 degrees (north or south).
- The count falls sharply beyond J_E ≈ 21.75 because the VIS-detected channel ends where T dwarfs fade below the VIS detection limit. Brighter than J_E = 21.5, the same colour rules give 52 and 56 objects per 0.25 mag at J_E 21.00 to 21.50, against 41 kept here at 21.50 to 21.75 after the visual check, so the candidate numbers continue the brighter population rather than appearing from nothing.
- NISP spectral ratios for the 14 spectra, CatWISE matches, and every measured value for every candidate, are in `catalog.csv`.

| No. | Designation | RA (deg) | Dec (deg) | J_E | I_E − J_E | Y_E − J_E | J_E − H_E | DES z S/N | Colour type | Distance (pc) | NISP spectrum | WISE W1 − W2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | J182301.222+701632.75 | 275.75509 | +70.27576 | 21.50 | 5.20 | +0.42 | −0.43 | n/a | T6 | 58 to 126 | T-like |  |
| 2 | J025141.855-361813.52 | 42.92440 | -36.30376 | 21.51 | 4.77 | +0.35 | −0.30 | 8.0 | T9 | 58 to 126 | none |  |
| 3 | J125533.266+732340.18 | 193.88861 | +73.39449 | 21.51 | 4.75 | +0.36 | −0.43 | n/a | T8 | 58 to 126 | none | 2.40 |
| 4 | J050617.000-303753.41 | 76.57084 | -30.63150 | 21.51 | 4.97 | +0.44 | −0.46 | 7.0 | T6 | 58 to 126 | none |  |
| 5 | J130831.581+744213.83 | 197.13159 | +74.70384 | 21.51 | 4.76 | +0.26 | −0.35 | n/a | T9 | 58 to 126 | none |  |
| 6 | J132412.845+661629.67 | 201.05352 | +66.27491 | 21.51 | 5.00 | +0.50 | −0.41 | n/a | T6 | 58 to 127 | none |  |
| 7 | J151619.074+721755.08 | 229.07948 | +72.29863 | 21.52 | 4.69 | +0.44 | −0.58 | n/a | T9 | 58 to 127 | none | 2.66 (known: CWISEP J151620.00+721747.9, T9) |
| 8 | J053349.354-385017.54 | 83.45564 | -38.83821 | 21.53 | 4.93 | +0.40 | −0.45 | 2.8 | T6 | 58 to 128 | none | 2.65 |
| 9 | J015246.228-444910.76 | 28.19262 | -44.81965 | 21.53 | 4.88 | +0.39 | −0.44 | 0.1 | T8 | 58 to 128 | none |  |
| 10 | J035430.801-432636.53 | 58.62834 | -43.44348 | 21.54 | 4.65 | +0.64 | −0.52 | 2.7 | T9 | 59 to 128 | none | 1.53 |
| 11 | J060511.675-414837.28 | 91.29865 | -41.81036 | 21.54 | 4.80 | +0.45 | −0.49 | 4.2 | T6 | 59 to 128 | none |  |
| 12 | J045441.713-445719.50 | 73.67380 | -44.95542 | 21.55 | 4.84 | +0.35 | −0.34 | 4.1 | T9 | 59 to 129 | none | 0.54 |
| 13 | J035756.319-522944.02 | 59.48467 | -52.49556 | 21.57 | 5.05 | +0.43 | −0.48 | 4.4 | T6 | 59 to 130 | none | 1.05 |
| 14 | J054113.955-545906.03 | 85.30815 | -54.98501 | 21.57 | 4.60 | +0.42 | −0.31 | 10.3 | T9 | 59 to 130 | none |  |
| 15 | J041940.091-640300.08 | 64.91705 | -64.05002 | 21.59 | 4.63 | +0.43 | −0.33 | 5.3 | T9 | 60 to 131 | none |  |
| 16 | J110159.779+734618.41 | 165.49908 | +73.77178 | 21.60 | 4.65 | +0.38 | −0.40 | n/a | T8 | 60 to 132 | T-like |  |
| 17 | J044456.804-501637.41 | 71.23669 | -50.27706 | 21.60 | 4.91 | +0.45 | −0.48 | 0.4 | T6 | 60 to 132 | none |  |
| 18 | J125601.694+735107.53 | 194.00706 | +73.85209 | 21.60 | 4.83 | +0.42 | −0.37 | n/a | T9 | 60 to 132 | T-like |  |
| 19 | J054432.866-565323.28 | 86.13694 | -56.88980 | 21.60 | 4.91 | +0.55 | −0.43 | 2.4 | T9 | 60 to 132 | none |  |
| 20 | J043137.871-305840.69 | 67.90780 | -30.97797 | 21.61 | 4.97 | +0.46 | −0.33 | 0.2 | T9 | 60 to 132 | none | -0.13 |
| 21 | J023155.166-584749.12 | 37.97986 | -58.79698 | 21.61 | 4.95 | +0.43 | −0.43 | 2.0 | T6 | 61 to 132 | none | 1.51 |
| 22 | J091423.237+650340.88 | 138.59682 | +65.06136 | 21.62 | 4.89 | +0.50 | −0.36 | n/a | T6 | 61 to 133 | none |  |
| 23 | J030543.871-453906.37 | 46.43280 | -45.65177 | 21.62 | 4.74 | +0.60 | −0.49 | 2.6 | T9 | 61 to 133 | none |  |
| 24 | J030231.781-421644.92 | 45.63242 | -42.27915 | 21.62 | 4.71 | +0.51 | −0.42 | 6.8 | T6 | 61 to 133 | none |  |
| 25 | J042633.448-444454.31 | 66.63937 | -44.74842 | 21.62 | 4.88 | +0.47 | −0.51 | 5.5 | T6 | 61 to 133 | T-like |  |
| 26 | J020256.085-440320.50 | 30.73369 | -44.05569 | 21.63 | 4.85 | +0.43 | −0.48 | 7.0 | T6 | 61 to 134 | T-like |  (known: T3 in arXiv:2611.35138) |
| 27 | J030005.637-392034.07 | 45.02349 | -39.34280 | 21.64 | 4.82 | +0.55 | −0.45 | 7.5 | T9 | 61 to 134 | none |  |
| 28 | J182918.715+704937.85 | 277.32798 | +70.82718 | 21.65 | 4.85 | +0.37 | −0.30 | n/a | T9 | 62 to 135 | T-like |  |
| 29 | J043620.046-211526.67 | 69.08353 | -21.25741 | 21.65 | 4.68 | +0.36 | −0.47 | -0.3 | T8 | 62 to 135 | none | 2.27 |
| 30 | J035256.599-631434.90 | 58.23583 | -63.24303 | 21.66 | 5.14 | +0.33 | −0.43 | -0.1 | T8 | 62 to 136 | none | 1.49 |
| 31 | J132914.203+731538.00 | 202.30918 | +73.26056 | 21.66 | 5.05 | +0.47 | −0.53 | n/a | T6 | 62 to 136 | none |  |
| 32 | J055420.002-360844.82 | 88.58335 | -36.14578 | 21.67 | 5.43 | +0.31 | −0.41 | 5.9 | T8 | 62 to 136 | T-like |  |
| 33 | J085438.505+661811.61 | 133.66044 | +66.30322 | 21.68 | 4.51 | +0.34 | −0.32 | n/a | T9 | 62 to 137 | none |  |
| 34 | J042920.321-370334.50 | 67.33467 | -37.05958 | 21.68 | 4.84 | +0.64 | −0.47 | 4.7 | T9 | 63 to 137 | none |  |
| 35 | J030013.452-482613.64 | 45.05605 | -48.43712 | 21.69 | 4.81 | +0.54 | −0.51 | -0.7 | T9 | 63 to 137 | none |  |
| 36 | J044851.027-441626.45 | 72.21262 | -44.27401 | 21.69 | 4.90 | +0.37 | −0.40 | 0.1 | T9 | 63 to 137 | none |  |
| 37 | J053551.338-582835.25 | 83.96391 | -58.47646 | 21.70 | 4.63 | +0.57 | −0.47 | 1.0 | T9 | 63 to 138 | none |  |
| 38 | J132554.325+745940.12 | 201.47636 | +74.99448 | 21.72 | 4.87 | +0.42 | −0.31 | n/a | T9 | 64 to 139 | none |  |
| 39 | J034053.210-472107.97 | 55.22171 | -47.35221 | 21.72 | 4.68 | +0.37 | −0.44 | 2.4 | T8 | 64 to 139 | inconclusive |  |
| 40 | J023753.262-520746.35 | 39.47193 | -52.12954 | 21.72 | 4.96 | +0.46 | −0.33 | 6.5 | T9 | 64 to 140 | T-like |  |
| 41 | J040503.670-323723.57 | 61.26529 | -32.62321 | 21.75 | 4.82 | +0.46 | −0.46 | 3.7 | T6 | 64 to 141 | none |  |
| 42 | J025420.241-493406.54 | 43.58434 | -49.56848 | 21.78 | 4.66 | +0.49 | −0.37 | -0.3 | T6 | 65 to 143 | none |  |
| 43 | J022026.963-365104.43 | 35.11235 | -36.85123 | 21.79 | 4.91 | +0.30 | −0.37 | 5.8 | T9 | 66 to 144 | none |  |
| 44 | J015812.212-444312.98 | 29.55088 | -44.72027 | 21.80 | 4.74 | +0.42 | −0.39 | 4.3 | T6 | 66 to 145 | none |  |
| 45 | J033106.868-583706.81 | 52.77862 | -58.61856 | 21.81 | 4.69 | +0.48 | −0.36 | 1.0 | T6 | 66 to 145 | none |  |
| 46 | J051054.985-295054.91 | 77.72911 | -29.84859 | 21.82 | 4.63 | +0.39 | −0.49 | 4.4 | T8 | 67 to 146 | none |  |
| 47 | J025046.663-393626.77 | 42.69443 | -39.60744 | 21.85 | 4.85 | +0.40 | −0.48 | 3.5 | T6 | 68 to 148 | none |  |
| 48 | J021522.617-544408.45 | 33.84424 | -54.73568 | 21.89 | 4.66 | +0.52 | −0.46 | 3.2 | T6 | 69 to 151 | inconclusive |  |
| 49 | J034418.826-391322.79 | 56.07844 | -39.22300 | 21.89 | 4.72 | +0.47 | −0.31 | 4.0 | T9 | 69 to 151 | none |  |
| 50 | J060612.900-254300.40 | 91.55375 | -25.71678 | 21.90 | 4.62 | +0.49 | −0.35 | 4.7 | T6 | 69 to 151 | none |  |
| 51 | J055015.389-344140.71 | 87.56412 | -34.69464 | 21.91 | 5.24 | +0.45 | −0.44 | 1.8 | T6 | 69 to 152 | none |  |
| 52 | J032941.504-392642.56 | 52.42294 | -39.44516 | 21.95 | 4.82 | +0.47 | −0.54 | 0.5 | T8.5 | 71 to 155 | none | 0.58 |
| 53 | J092847.492+700704.04 | 142.19789 | +70.11779 | 21.97 | 4.77 | +0.43 | −0.41 | n/a | T6 | 71 to 156 | none |  |
| 54 | J015426.486-495719.97 | 28.61036 | -49.95555 | 21.98 | 4.69 | +0.44 | −0.34 | 2.6 | T9 | 72 to 157 | none |  |
| 55 | J050911.927-365047.38 | 77.29970 | -36.84649 | 22.00 | 4.87 | +0.56 | −0.48 | -0.1 | T9 | 73 to 159 | T-like |  |
| 56 | J173956.003+612410.72 | 264.98335 | +61.40298 | 22.03 | 4.80 | +0.41 | −0.48 | n/a | T6 | 74 to 161 | none |  |
| 57 | J041437.167-563221.33 | 63.65487 | -56.53926 | 22.16 | 5.00 | +0.40 | −0.35 | 0.2 | T9 | 78 to 171 | none |  |
| 58 | J134749.019+711200.65 | 206.95425 | +71.20018 | 22.27 | 4.65 | +0.35 | −0.45 | n/a | T8 | 82 to 180 | inconclusive |  |
| 59 | J054154.129-525703.19 | 85.47554 | -52.95089 | 22.40 | 4.65 | +0.39 | −0.32 | 2.0 | T9 | 87 to 190 | inconclusive |  |

## Inferred
- **Types.** Nearest Leggett et al. (2025) synthetic colour in (Y_E − J_E, J_E − H_E): T9 26, T6 23, T8 9, T8.5 1. With colour errors of 0.04 mag and synthetic colours that change little from T6 to T9, these types are rough; read them as "T6 or later".
- **Distances.** From J_E and the absolute J_E of T5 to T8 dwarfs derived from the known Euclid T dwarfs: 58 to 190 pc over the whole list, 100 to 151 pc if every object is a T6. They assume single, solar-metallicity dwarfs. The 5 new candidates with WISE detections have J − W2 = 3.0 to 4.3 (Vega, taking J ≈ J_E − 0.9), which points to types of about T7 or later and distances of a few tens of parsecs rather than ~100 pc; no WISE-based distance is quoted because the W2 detections are faint (signal-to-noise 5 to 17) and the CatWISE motions of these objects are not significant. For the rest, the J-based distances put them well beyond the 20 pc census, which is consistent with their absence from catalogues of nearby dwarfs.

## Confidence
- **What is computed.** Each candidate passes catalogue rules that keep about three in five of the known T5 to T9 dwarfs, a visual check in six images, and the absence of a DES i detection. The rules picked out two known brown dwarfs (a T9 and a T3) that they were not tuned on. 5 new candidates have an independent mid-infrared confirmation of a T-dwarf colour. Of the 14 with spectra, 9 look like T dwarfs and 1 does not; a crude purity from that is 64% (inconclusive spectra counted as failures) to 93% (counted as T dwarfs) for the spectroscopic subset, which is brighter than the median candidate. Expected false-positive rate for the list as a whole: roughly 10 to 35% (a judgment based on that spectroscopic subset, not a computed probability); the 5 WISE-detected candidates have a much lower rate, since none of 354 control positions has a red WISE counterpart.
- **What is judgment.** These are photometric candidates. The visual grading is a single, non-blind inspection of six images per object. No significant motion is measured for any new candidate: most are too faint for WISE, the CatWISE motions of the WISE-detected ones are not significant, and the Euclid catalogue has no motions. Contaminants that could survive are compact galaxies or quasars with blue J − H, and residual detector artefacts in single tiles. A spectrum (JWST, or deeper ground-based near-infrared) or a second Euclid epoch would settle any of them.
- **Not done.** The catalogue-level injection test of the pre-registration was not run, so the completeness at J_E > 21.5 is not measured; the control recovery above applies to brighter objects.

## Left out
- 48 tier-1 objects rejected by eye, the one removed for DES i and the one removed for its spectrum, all in `visual_vetting.csv`.
- 275 objects with the same colours at J_E < 21.5 that are not in the list of arXiv:2611.34388 (147 of them with NISP spectra). 21 of them are in the catalogue of arXiv:2611.35138; the other 254 are in neither Euclid T-dwarf paper. They are within reach of Euclid's spectra and were not vetted or claimed here, but they are an obvious next list to examine.
- The rest of the VIS channel (stage B outside tier 1: brighter or redder objects, early T and L dwarfs).
- The faint NIR-only late-T channel (31,611 sources, J_E 22.5 to 24): about 1,500 of its members are brighter than J_E = 21.5, where a real T dwarf must be detected by VIS, which shows it is dominated by artefacts. Separating real objects needs the per-exposure NISP frames, which were not used. This is the population the search was designed for and it remains unsearched.
- Y-channel pairs that failed (no VIS coverage with DES detections, weak W1 − W2, large offsets): in `y_channel_wise_matches.csv`.

## Open questions
- The 5 WISE-detected candidates (no. 3, 8, 10, 21, 29) are the best targets: their W2 brightness suggests late-T types at a few tens of parsecs, where a motion of order 0.1 to 0.5 arcsec/yr is expected; a second epoch or unWISE time-resolved data could show it.
- Spectra of a few candidates with JWST NIRSpec or a large ground-based spectrograph would give the purity of the list directly; No. 1, 16 and 26 already show T-type NISP spectra.
- A second epoch of comparable resolution (Euclid repeat visits, Roman) would give proper motions and separate disc dwarfs from extragalactic sources.
- Can the per-exposure NISP frames clean the NIR-only channel enough to find Y dwarfs beyond 20 pc?

## Reproduce
`run_all.sh` lists the steps in order. Every input is public and read anonymously: the Euclid DR1 catalogue, mosaics and spectra in the IRSA bucket on AWS, AllWISE on AWS, CatWISE2020 and the object-to-spectrum table through IRSA TAP, SIMBAD and VizieR through their Harvard mirrors. The rules are in `PREREGISTRATION.md` and the deviations in `analysis_log.md`.

## Corrections
None yet.
