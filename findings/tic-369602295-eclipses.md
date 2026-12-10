---
id: tic-369602295-eclipses
name: TYC 8036-594-1
batch_count: null
short_description: 'F star dims 15% for two days every 2.88 years: first eclipses of a Gaia DR4 binary'
subtitle: P = 1050.4 d from 3 eclipses (2017 ASAS-SN, 2020 TESS, 2023 ASAS-SN) · Gaia DR4 orbit P = 1048 ± 4 d, i = 89.4° · next eclipse 2029-04-15
claim: 'TYC 8036-594-1 (TIC 369602295), a known Gaia DR4 astrometric+spectroscopic binary (P = 1048 ± 4 d), shows 14.7%-deep, ~2.3-day eclipses: one in TESS Sector 29 and two in ASAS-SN (2017, 2023) that
  fix the period at 1050.4 d, with the next eclipse predicted for 2029-04-15. The eclipse is about three times deeper than a main-sequence companion of the Gaia-implied mass (~0.5 M☉) could produce.'
claim_type: new discovery
status: candidate
kind: eclipsing-binary
moving: false
discoverer: minimumnz (@minimumnz)
discovered_date: '2026-12-10'
viewer: data-plot
images:
  cutout: null
  cutout_label: Live public cutout centred on TYC 8036-594-1 (G = 11.9)
  fov_arcsec: 60
  survey: legacy
  blink_surveys:
  - dss2
  - legacy
  - unwise
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 21.744625
  dec_deg: -47.565608
  epoch_mjd: 57388.0
identifiers:
- TYC 8036-594-1
- TIC 369602295
- Gaia DR3 4930775945056193792
- Gaia DR4 4930775945056193792
- AV3_012658.71-473356.2
summary_rows:
- label: eclipse
  value: 14.7% deep · ~2.3 d long · V-shaped
  dim: TESS mid-eclipse BTJD 2091.003 (SPOC); QLP depth 14.1%
- label: period
  value: 1050.4 d (2.876 yr)
  dim: intervals 1050.33 and 1050.44 d; only n = 1 of 40 aliases survives TESS + 1441 normal ASAS-SN nights
- label: eclipses seen
  value: 2017-10-14 · 2020-08-29 · 2023-07-15
  dim: ASAS-SN g+V · TESS SPOC+QLP · ASAS-SN g; comparison stars flat on every eclipse night
- label: next eclipse
  value: 2029-04-15 (BTJD 5242.2)
  dim: the 2026-05-31 eclipse fell in a TESS Sector 104 data gap
- label: Gaia DR4 orbit
  value: P 1048 ± 4 d · e 0.55 · i 89.4° ± 0.6°
  dim: AstroSpectroSB1, K₁ 9.0 km/s; predicts this eclipse at BTJD 2088.7 (O−C +2.3 d, T_peri ± 6.5 d)
- label: puzzle
  value: eclipse ~3× too deep for the companion's mass
  dim: f(M) = 0.046 M☉ → M₂ ≈ 0.51 M☉; a 0.48 R☉ star could block ≤ 5%
viewer_data:
  plot:
    mode: timeseries
    title: Three eclipses of TYC 8036-594-1, aligned on the 1050.4-day period
    x_label: Hours from mid-eclipse
    y_label: Brightness change (%)
    x_min: -60
    x_max: 60
    y_ref: 0
    legend_pos: bottom-left
    highlight_x:
    - -28
    - 28
    highlight_label: ECLIPSE (~2.3 d)
    series:
    - label: TESS Sector 29 (2020-08-29), SPOC 10-min
      color: '#1d4ed8'
      style: points
      points:
      - - -59.56
        - 0.052
      - - -59.06
        - 0.038
      - - -58.56
        - 0.039
      - - -58.06
        - 0.003
      - - -57.56
        - 0.053
      - - -57.06
        - 0.163
      - - -56.56
        - 0.131
      - - -56.06
        - -0.12
      - - -55.56
        - 0.184
      - - -55.06
        - 0.099
      - - -54.56
        - 0.235
      - - -54.06
        - 0.015
      - - -53.56
        - 0.091
      - - -53.06
        - 0.004
      - - -52.56
        - 0.016
      - - -52.06
        - -0.014
      - - -51.56
        - 0.138
      - - -51.06
        - 0.263
      - - -50.56
        - -0.002
      - - -50.06
        - 0.218
      - - -49.56
        - -0.069
      - - -49.06
        - 0.05
      - - -48.56
        - -0.045
      - - -48.06
        - 0.154
      - - -47.56
        - -0.021
      - - -47.06
        - 0.173
      - - -46.56
        - 0.009
      - - -46.06
        - 0.182
      - - -45.56
        - 0.075
      - - -45.06
        - 0.024
      - - -44.56
        - 0.125
      - - -44.06
        - 0.093
      - - -43.56
        - 0.004
      - - -43.06
        - 0.033
      - - -42.56
        - -0.021
      - - -42.06
        - -0.154
      - - -41.56
        - -0.049
      - - -41.06
        - -0.019
      - - -40.56
        - 0.114
      - - -40.06
        - -0.087
      - - -39.56
        - 0.17
      - - -39.06
        - -0.005
      - - -38.56
        - 0.092
      - - -38.06
        - -0.025
      - - -37.56
        - 0.085
      - - -37.06
        - 0.018
      - - -36.56
        - -0.031
      - - -36.06
        - 0.156
      - - -35.56
        - -0.035
      - - -35.06
        - 0.065
      - - -34.56
        - 0.166
      - - -34.06
        - 0.025
      - - -33.56
        - 0.012
      - - -33.06
        - 0.268
      - - -32.56
        - 0.0
      - - -32.06
        - 0.108
      - - -31.56
        - 0.116
      - - -31.06
        - 0.082
      - - -30.56
        - 0.08
      - - -30.06
        - 0.0
      - - -29.56
        - -0.003
      - - -29.06
        - -0.013
      - - -28.56
        - 0.213
      - - -28.06
        - -0.008
      - - -27.56
        - -0.154
      - - -27.06
        - -0.05
      - - -26.56
        - -0.389
      - - -26.06
        - -0.345
      - - -25.56
        - -0.567
      - - -25.06
        - -1.014
      - - -24.56
        - -1.116
      - - -24.06
        - -1.465
      - - -23.56
        - -1.705
      - - -23.06
        - -1.795
      - - -22.56
        - -2.174
      - - -22.06
        - -2.655
      - - -21.56
        - -2.935
      - - -21.06
        - -3.376
      - - -20.56
        - -3.775
      - - -20.06
        - -3.802
      - - -19.56
        - -4.23
      - - -19.06
        - -4.666
      - - -18.56
        - -4.887
      - - -18.06
        - -5.35
      - - -17.56
        - -5.665
      - - -17.06
        - -6.12
      - - -16.56
        - -6.566
      - - -16.06
        - -6.94
      - - -15.56
        - -7.202
      - - -15.06
        - -7.618
      - - -14.56
        - -8.098
      - - -14.06
        - -8.47
      - - -13.56
        - -8.847
      - - -13.06
        - -9.183
      - - -12.56
        - -9.493
      - - -12.06
        - -9.738
      - - -11.56
        - -10.304
      - - -11.06
        - -10.627
      - - -10.56
        - -10.93
      - - -10.06
        - -11.185
      - - -9.56
        - -11.458
      - - -9.06
        - -11.606
      - - -8.56
        - -12.08
      - - -8.06
        - -12.354
      - - -7.56
        - -12.616
      - - -7.06
        - -12.813
      - - -6.56
        - -13.034
      - - -6.06
        - -13.505
      - - -5.56
        - -13.5
      - - -5.06
        - -13.805
      - - -4.56
        - -13.946
      - - -4.06
        - -14.238
      - - -3.56
        - -14.165
      - - -3.06
        - -14.379
      - - -2.56
        - -14.511
      - - -2.06
        - -14.544
      - - -1.56
        - -14.648
      - - -1.06
        - -14.667
      - - -0.56
        - -14.76
      - - -0.06
        - -14.659
      - - 0.44
        - -14.649
      - - 0.94
        - -14.644
      - - 1.44
        - -14.579
      - - 1.94
        - -14.749
      - - 2.44
        - -14.408
      - - 2.94
        - -14.38
      - - 3.44
        - -14.159
      - - 3.94
        - -14.165
      - - 4.44
        - -14.108
      - - 4.94
        - -13.862
      - - 5.44
        - -13.463
      - - 5.94
        - -13.438
      - - 6.44
        - -12.993
      - - 6.94
        - -13.01
      - - 7.44
        - -12.715
      - - 7.94
        - -12.37
      - - 8.44
        - -12.179
      - - 8.94
        - -11.95
      - - 9.44
        - -11.323
      - - 9.94
        - -11.287
      - - 10.44
        - -10.838
      - - 10.94
        - -10.523
      - - 11.44
        - -10.22
      - - 11.94
        - -9.88
      - - 12.44
        - -9.626
      - - 12.94
        - -9.134
      - - 13.44
        - -8.699
      - - 13.94
        - -8.452
      - - 14.44
        - -8.192
      - - 14.94
        - -7.703
      - - 15.44
        - -7.314
      - - 15.94
        - -7.002
      - - 16.44
        - -6.49
      - - 16.94
        - -6.363
      - - 17.44
        - -5.752
      - - 17.94
        - -5.426
      - - 18.44
        - -4.801
      - - 18.94
        - -4.5
      - - 19.44
        - -4.521
      - - 19.94
        - -4.065
      - - 20.44
        - -3.676
      - - 20.94
        - -3.325
      - - 21.44
        - -2.939
      - - 21.94
        - -2.581
      - - 22.44
        - -2.486
      - - 22.94
        - -1.899
      - - 23.44
        - -1.627
      - - 23.94
        - -1.406
      - - 24.44
        - -1.225
      - - 24.94
        - -0.885
      - - 25.44
        - -0.623
      - - 25.94
        - -0.648
      - - 26.44
        - -0.238
      - - 26.94
        - -0.373
      - - 27.44
        - 0.014
      - - 27.94
        - -0.226
      - - 28.44
        - -0.022
      - - 29.11
        - 0.099
      - - 29.61
        - -0.068
      - - 30.11
        - -0.023
      - - 30.61
        - -0.068
      - - 31.11
        - 0.03
      - - 31.61
        - 0.054
      - - 32.11
        - -0.019
      - - 32.61
        - 0.094
      - - 33.11
        - -0.119
      - - 33.61
        - -0.05
      - - 34.11
        - 0.025
      - - 34.61
        - 0.049
      - - 35.11
        - -0.058
      - - 35.61
        - -0.001
      - - 36.11
        - 0.045
      - - 36.61
        - 0.136
      - - 37.11
        - 0.049
      - - 37.61
        - 0.067
      - - 38.11
        - -0.1
      - - 38.61
        - -0.002
      - - 39.11
        - 0.098
      - - 39.61
        - -0.165
      - - 40.11
        - 0.144
      - - 40.61
        - -0.262
      - - 41.11
        - -0.046
      - - 41.61
        - -0.015
      - - 42.11
        - -0.025
      - - 42.61
        - 0.079
      - - 43.11
        - -0.163
      - - 43.61
        - 0.08
      - - 44.11
        - 0.094
      - - 44.61
        - 0.074
      - - 45.11
        - 0.004
      - - 45.61
        - -0.029
      - - 46.11
        - -0.115
      - - 46.61
        - -0.048
      - - 47.11
        - 0.108
      - - 47.61
        - 0.04
      - - 48.11
        - 0.029
      - - 48.61
        - -0.16
      - - 49.11
        - -0.097
      - - 49.61
        - 0.054
      - - 50.11
        - 0.013
      - - 50.61
        - 0.099
      - - 51.11
        - 0.164
      - - 51.61
        - 0.149
      - - 52.11
        - -0.067
      - - 52.61
        - 0.009
      - - 53.11
        - -0.072
      - - 53.61
        - -0.165
      - - 54.11
        - 0.125
      - - 54.61
        - 0.015
      - - 55.11
        - -0.16
      - - 55.61
        - 0.015
      - - 56.11
        - -0.027
      - - 56.61
        - -0.128
      - - 57.11
        - 0.134
      - - 57.61
        - -0.024
      - - 58.11
        - -0.002
      - - 58.61
        - 0.006
      - - 59.11
        - 0.033
      - - 59.61
        - 0.029
    - label: ASAS-SN g, 2017-10-14 eclipse
      color: '#dc2626'
      style: points
      points:
      - - 2.65
        - -15.315
      - - 2.68
        - -14.926
      - - 2.71
        - -13.815
      - - 26.49
        - 0.871
      - - 26.52
        - 0.75
      - - 26.55
        - 0.738
    - label: ASAS-SN V, 2017-10-14 eclipse
      color: '#f59e0b'
      style: points
      points:
      - - -44.99
        - -1.393
      - - -44.95
        - -0.374
      - - -44.92
        - -0.64
      - - 2.79
        - -15.336
      - - 2.82
        - -15.807
      - - 2.85
        - -15.569
    - label: ASAS-SN g, 2023-07-15 eclipse
      color: '#059669'
      style: points
      points:
      - - -39.64
        - 0.524
      - - -39.61
        - 0.301
      - - -39.58
        - 1.649
      - - -15.32
        - -5.94
      - - -15.29
        - -7.754
      - - -15.25
        - -9.166
      - - 33.03
        - -2.665
      - - 33.06
        - -0.408
      - - 33.09
        - -0.321
reproduce:
  command: python3 findings/code/tic-369602295-eclipses/analyze.py
  files:
  - path: findings/code/tic-369602295-eclipses/analyze.py
    label: TESS template, other sectors, ASAS-SN event fits + comparison stars, period alias test, Gaia DR4 orbit prediction, difference image, orbit geometry
  - path: findings/code/tic-369602295-eclipses/results.json
    label: Every number quoted on this page
  - path: findings/code/tic-369602295-eclipses/plot_points.json
    label: Plot points (hours from mid-eclipse, % change)
  repo: null
  data_inputs: MAST (TESS-SPOC + QLP light curves via lightkurve; TESSCut; TIC v8.2); ASAS-SN Sky Patrol V3 HTTP API; Gaia DR3/DR4 via ESA TAP; Gaia DR3 positions via VizieR (CfA mirror)
credit:
  observed_by: NASA TESS (FFI; TESS-SPOC and QLP pipelines); ASAS-SN; ESA Gaia
  measured_by: minimumnz with Claude (AI-assisted analysis)
  found_by: minimumnz with Claude (AI-assisted analysis)
data:
  survey: TESS FFI; ASAS-SN Sky Patrol V3; Gaia DR3/DR4
  release: TESS-SPOC (S2, S3, S29, S69); QLP (S2, S3, S29, S69, S96, S103, S104); TESSCut (S29); ASAS-SN Sky Patrol V3; Gaia DR3, DR4
  usage_rules: 'Public archives. ASAS-SN Sky Patrol V3: cite Shappee et al. (in prep.), Kochanek et al. 2017, Shappee et al. 2014'
known_check:
  date: '2026-12-11'
  sources:
  - 'VSX (20″): none [sanity: AT For returned]'
  - 'ASAS-SN variables II/366/catv2021 (20″): none [sanity: AT For returned]'
  - 'TESS EB catalogues J/ApJS/258/16, J/ApJ/912/123, J/ApJS/279/50, J/AJ/167/192, J/A+A/652/A120 (30″): none'
  - 'Gaia DR3 vari_classifier + vari_eclipsing_binary: none. Gaia DR3 nss_acceleration_astro: Acceleration7 solution (significance 41.7), consistent with this binary'
  - 'Gaia DR4: phot_variable_flag NON_VARIABLE; no vari_eclipsing_binary / vari_classifier_result entry [sanity: known EB returned]. nss_two_body_orbit: AstroSpectroSB1, P = 1048 ± 4 d, i = 89.4° (the binary
    itself is known; no eclipses reported)'
  - 'SIMBAD (cfa TAP, 30″): TYC 8036-594-1 (*), no variability or binary type [sanity: Sirius, Vega returned]'
  - 'ExoFOP TOI / CTOI: none'
  - 'OpenAlex/arXiv (Skydex checker, exact phrase): 0 works for TYC 8036-594-1, TIC 369602295, Gaia 4930775945056193792 [sanity: KIC 8462852 returned 423]'
  - 'Skydex: no existing finding; open PRs #73 (Gaia DR3 orbits with TESS eclipses, P < 8 d) and #80 do not include this star'
  result: The binary orbit is in Gaia DR4, but no eclipses or photometric variability are on record. The eclipses, the period, and the depth puzzle are new.
reported_to: not yet
---

## Evidence
- **TESS sees one eclipse.** In Sector 29 the star dims by 14.7% (SPOC) and 14.1% (QLP), two independent reductions. The dip is smooth and symmetric, centred at BTJD 2091.003, with no quality flags.
- **The eclipse is on this star.** Neighbouring stars contribute 0.75% of the aperture flux (TIC contamination ratio), so even a neighbour vanishing completely could not make a 15% dip. A TESSCut difference image (144 in-eclipse cadences) puts the source 2.0″ from the star. Every other Gaia star within 60″ fits worse by Δχ² ≥ 71,169, and would need an impossible >2000% eclipse. At this signal strength the point-spread model is imperfect (best χ² 544.5 for 47 degrees of freedom), so the star's exact position fits Δχ² +398 worse than the best-fit point 2″ away.
- **No other TESS sector shows an eclipse.** The deepest 0.5-day dip in any other sector is ≤ 0.8% (S2, S3, S69, S96, S103, S104), and those are edge ramps.
- **ASAS-SN caught two more eclipses, and the comparison stars stayed flat.** Only good-quality points are used. On 2017-10-14 the star was +0.176 mag fainter in g and +0.184 in V, while four comparison stars within 6′ changed by -0.007 and +0.007. The good nights 2 days before and 1 day after are normal. On 2023-07-15 it was +0.088 mag fainter in g (comparison stars -0.002), with normal nights on either side.
- **The TESS eclipse shape fits both ASAS-SN events.** χ² = 11.8 for 21 points (2017) and 26.5 for 15 (2023), against 1030 and 160 with no eclipse.
- **The eclipses are periodic.** The 2017→2020 and 2020→2023 intervals are 1050.328 and 1050.437 d. They agree to 2.6 h, which is reasonable because each ASAS-SN time rests on a single in-eclipse night. Of the aliases P = 1050/n for n = 1–40, only n = 1 avoids putting an eclipse inside covered TESS data or on one of 1441 normal ASAS-SN nights.
- **The Gaia DR4 orbit, derived independently, predicts this eclipse.** Its period (1048 ± 4 d) matches. Its inclination is 89.4° ± 0.6°. Its ω and periastron time put the primary eclipse at BTJD 2088.7, versus the observed 2091.0 (O−C +2.3 d, within the ±6.5 d periastron uncertainty).

## Measured
- **Ephemeris:** mid-eclipse BTJD = 2091.003 + 1050.38 × E (BTJD = BJD_TDB − 2457000). Epochs: BTJD 1040.675 (ASAS-SN; 1σ 1040.630–1040.685), 2091.003 (TESS), 3141.440 (ASAS-SN; 1σ 3141.410–3141.440). The ASAS-SN times assume the TESS eclipse shape.
- **Depth:** 14.7% (TESS); +0.176 mag in g and +0.184 mag in V on the 2017 eclipse night, so there is no obvious colour dependence.
- **Shape:** V-shaped, with no flat bottom. Depth is 9.8% at ±0.5 d, 1.4% at ±1.0 d, and zero by ±1.25 d.
- **The star:** G = 11.93, BP−RP = 0.71, Gaia DR4 ϖ = 1.448 ± 0.008 mas (~691 pc). TIC v8.2 gives Teff 6158 K, R 2.15 R☉, M 1.17 M☉, log g 3.84: an F-type subgiant.
- **Gaia DR4 orbit (AstroSpectroSB1):** P = 1048.0 ± 4.1 d, e = 0.548 ± 0.023, ω = 292.1°, i = 89.43° ± 0.59°, K₁ = 8.98 ± 0.64 km/s, γ = 15.6 km/s.

## Inferred
- **Companion mass ≈ 0.51 M☉.** This comes from the mass function f(M) = 0.0460 M☉, assuming M₁ = 1.17 M☉ (TIC) and sin i ≈ 1.
- **The geometry fits the duration.** The eclipse happens at true anomaly 158°, on the slow, far side of the eccentric orbit (separation 1.42a, with a ≈ 2.40 AU). The relative transverse speed there is ~15 km/s, so a central crossing would last at most ~2.9 d, consistent with the observed ~2.3 d. Eclipses need i ≳ 89.8°, which is within Gaia's 89.4° ± 0.6°.
- **The depth does not fit a normal star.** A main-sequence 0.5 M☉ companion (R ≈ 0.48 R☉) crossing a 2.15 R☉ star can block at most ~5%. The observed 15% and the V shape suggest either that the occulter is larger than a star of that mass (a circumsecondary disk, as in ε Aur or EE Cep), or that the primary is much smaller than the TIC radius. This is an inference, not a result.
- **A secondary eclipse, if any, comes near periastron:** true anomaly 338°, separation 0.46a, about 684 d after each primary. It would last at most ~0.9 d, and be shallow if the companion is faint. None has been observed.

## Confidence
- **High (computed):** the eclipses are real and on this star, and the period is 1050.4 d. The evidence: three epochs from two instruments, flat comparison stars, a unique surviving alias, and independent agreement with the Gaia orbit.
- **Judgment call:** what the occulter is. The depth puzzle depends on the TIC radius and on the Gaia K₁.

## Left out
- **Quality-flagged ASAS-SN points**, which are excluded throughout. These include the night before the 2017 eclipse (+0.058 mag in g, every point flagged); including them would shift the 2017 time by about 2 h.
- **A possible fourth eclipse on 2026-05-31** (predicted BTJD 4191.8). It fell in the TESS Sector 104 inter-orbit gap. The ASAS-SN data around it are inconclusive, so it is not counted.
- **The QLP end-of-orbit and start-of-orbit ramps** in S96, S103 and S104 (instrumental).

## Open questions
- **The 2029-04-15 eclipse** (BTJD 5242.2, uncertain by a few hours) is the key test. Multi-colour photometry through the eclipse would show whether the occulter is grey (a disk) or stellar, and spectra during it could detect absorption from a disk.
- **The secondary eclipse** near periastron (~684 d after primary) would constrain the companion's brightness.
- **A spectroscopic radius for the primary** would settle the depth puzzle.

## Reproduce
`python3 findings/code/tic-369602295-eclipses/analyze.py` (numpy, scipy, astropy, astroquery, requests, lightkurve). It downloads everything from MAST, ASAS-SN Sky Patrol V3, the ESA Gaia TAP and VizieR, and writes `results.json` and `plot_points.json`. Last run 2026-12-11 from a fresh copy.

## Corrections
