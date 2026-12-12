---
id: gaia-dr4-sb2-heartbeats
name: CD-22 4422
batch_count: 11
short_description: '11 new heartbeat binaries: TESS light curves alone recover the eccentric orbits Gaia DR4 measured from radial velocities'
subtitle: Gaia DR4 double-lined binaries · P = 2.2–8.9 d · e = 0.11–0.42 · TESS-only e within 0.0233 of Gaia, ω within 8°, periastron within 0.026 of an orbit · method checked on 12 published heartbeats
claim: '11 Gaia DR4 double-lined spectroscopic binaries (P = 2.2–8.9 d, e = 0.11–0.42, G = 6.1–11.0) are heartbeat binaries: their TESS light curves show a 1.2–16 ppt tidal brightness change once per orbit.
  Fitting the equilibrium-tide model to TESS alone recovers each Gaia orbit: eccentricity within 0.0233, argument of periastron within 8.4° (mod 180°) and periastron time within 0.026 of an orbit. None
  is listed as a heartbeat in the catalogues and papers checked. The TESS variability of 4 (HD 38848, HD 59378, HD 10308, HD 74226) was catalogued earlier without that interpretation, as periodic variables
  at about half the orbital period or as γ Dor / δ Sct pulsators. The same method recovers 12 published heartbeat or eccentric variables to the same accuracy.'
claim_type: new discovery
status: candidate
kind: heartbeat-binary
moving: false
discoverer: minimumnz (@minimumnz)
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutout_label: Live public cutout centred on the lead star CD-22 4422 (G = 9.66)
  fov_arcsec: 60
  survey: auto
  blink_surveys:
  - dss2
  - legacy
  - unwise
  scale_label: null
  figure: findings/assets/gaia-dr4-sb2-heartbeats/folds.webp
  figure_caption: 'The 11 new heartbeat binaries: TESS flux folded on the Gaia period from the TESS-fitted periastron (blue, 50 bins), with the equilibrium-tide model fitted to TESS alone (grey).'
coords:
  ra_deg: 110.671845
  dec_deg: -22.653863
  epoch_mjd: 57388.0
identifiers:
- CD-22 4422
- TIC 412390907
- Gaia DR4 5619457527024075520
- HD 38848
- TIC 313129381
- Gaia DR4 210392791223166208
- HD 59378
- TIC 65062000
- Gaia DR4 3055682043550500992
- HD 137407
- TIC 444059873
- Gaia DR4 1594585292441090944
- TYC 6752-239-1
- TIC 294624997
- Gaia DR4 6229281413474875136
- TYC 3997-882-1
- TIC 371741633
- Gaia DR4 2013220500734511104
- TYC 2347-583-1
- TIC 270054166
- Gaia DR4 138773313912417536
- HD 10308
- TIC 26766810
- Gaia DR4 292304861302115072
- HD 74226
- TIC 165882767
- Gaia DR4 717258271418870784
- HD 114948
- TIC 287676188
- Gaia DR4 6137442437022831232
- HD 339939
- TIC 98149548
- Gaia DR4 1835361300810421248
summary_rows:
- label: sample
  value: 11 new heartbeat binaries
  dim: all Gaia DR4 SB2 orbits; G 6.11–11.03; P 2.24–8.90 d; e 0.113–0.416; TESS amplitude 1.17–15.9 ppt
- label: lead star
  value: CD-22 4422 · P = 3.030463 d · e = 0.1715
  dim: TESS e = 0.1679 ± 0.0062, ω = 42.49° vs Gaia 48.01°; periastron -30 min from Gaia's (±12 min)
- label: orbit match
  value: median |Δe| = 0.009, |Δω| = 4.05°
  dim: 'worst: |Δe| 0.0233, |Δω| 8.37°, |ΔT_peri| 0.0256 P (128 min)'
- label: false positives
  value: 0.028 expected by chance
  dim: an unrelated periodic signal passes all three orbit cuts with probability 0.00044; 64 stars were fitted
- label: validation
  value: 12 published heartbeats recovered
  dim: median |Δe| = 0.0094, |Δω| = 2.91°; e.g. TYC 5927-537-1, HD 62811, CPD-71 2740 and six from the 2026 CNN catalogue
- label: mass ratios
  value: K₁/K₂ = 0.773–0.992
  dim: 'from the Gaia double-lined orbits: near-equal stars, as expected for binaries Gaia can resolve as SB2'
- label: known check
  value: 0 of 11 listed as heartbeats; 4 with earlier variability listings
  dim: VSX, ASAS-SN, GCVS (TIC-matched), Gaia DR3/DR4 variability, TESS EB, heartbeat, variability and pulsator catalogues, 25 recent TESS heartbeat papers incl. the 688-star CNN catalogue, Zenodo records,
    SIMBAD, 2026-12-13
viewer_data:
  plot:
    mode: scatter
    title: Eccentricity from the TESS light curve alone vs from Gaia DR4 radial velocities
    x_label: Gaia DR4 eccentricity (radial velocities)
    y_label: TESS eccentricity (heartbeat light curve)
    x_min: 0.08
    x_max: 0.47
    y_min: 0.08
    y_max: 0.47
    series:
    - label: 11 new heartbeat binaries
      color: '#1d4ed8'
      style: points
      points:
      - - 0.1715
        - 0.1679
        - 0.0062
      - - 0.2159
        - 0.1926
        - 0.0013
      - - 0.3102
        - 0.3152
        - 0.0033
      - - 0.1357
        - 0.133
        - 0.0042
      - - 0.1679
        - 0.187
        - 0.0185
      - - 0.1129
        - 0.1033
        - 0.0135
      - - 0.4159
        - 0.407
        - 0.0206
      - - 0.1439
        - 0.1534
        - 0.0085
      - - 0.1199
        - 0.1165
        - 0.0027
      - - 0.2367
        - 0.2527
        - 0.0066
      - - 0.1949
        - 0.1864
        - 0.004
    - label: 12 previously published (validation)
      color: '#f59e0b'
      style: points
      points:
      - - 0.266
        - 0.2612
        - 0.0022
      - - 0.2538
        - 0.2653
        - 0.006
      - - 0.3722
        - 0.3756
        - 0.0027
      - - 0.3597
        - 0.365
        - 0.0075
      - - 0.3797
        - 0.3714
        - 0.0087
      - - 0.418
        - 0.4463
        - 0.0194
      - - 0.3754
        - 0.396
        - 0.004
      - - 0.193
        - 0.2057
        - 0.0054
      - - 0.1886
        - 0.199
        - 0.0176
      - - 0.1595
        - 0.1633
        - 0.0009
      - - 0.2402
        - 0.2691
        - 0.0031
      - - 0.3943
        - 0.3999
        - 0.0082
    - label: '1:1'
      color: '#94a3b8'
      style: line
      points:
      - - 0.08
        - 0.08
      - - 0.47
        - 0.47
reproduce:
  command: python3 findings/code/gaia-dr4-sb2-heartbeats/analyze.py
  files:
  - path: findings/code/gaia-dr4-sb2-heartbeats/analyze.py
    label: Gaia DR4 orbits, TESS light curves, TESS-only heartbeat fits with leave-one-sector-out errors, orbit comparison, false-positive rate, neighbours, catalogue, figure
  - path: findings/code/gaia-dr4-sb2-heartbeats/catalog.csv
    label: 'Catalogue: 11 new + 12 validation stars with TESS and Gaia parameters'
  - path: findings/code/gaia-dr4-sb2-heartbeats/results.json
    label: Every number quoted on this page, plus folded profiles
  - path: findings/code/gaia-dr4-sb2-heartbeats/plot_points.json
    label: Scatter-plot points (Gaia e, TESS e, TESS error)
  - path: findings/code/gaia-dr4-sb2-heartbeats/search_stage_fits.csv
    label: 'Search stage: the 64 Gaia DR4 SB2 stars fitted, with the orbit-match flag (not re-run by analyze.py)'
  - path: findings/code/gaia-dr4-sb2-heartbeats/search_stage_hb_fit.py
    label: Search-stage fitting script that produced search_stage_fits.csv
  repo: null
  data_inputs: MAST HLSP (TESS-SPOC and QLP light curves), MAST TESSCut sector service, Gaia DR4 via ESA TAP
credit:
  observed_by: NASA TESS (FFI; TESS-SPOC and QLP pipelines); ESA Gaia
  measured_by: minimumnz with Claude (AI-assisted analysis)
  found_by: minimumnz with Claude (AI-assisted analysis)
data:
  survey: TESS FFI; Gaia DR4
  release: TESS-SPOC and QLP (sectors 1–98); Gaia DR4 nss_two_body_orbit (SB2)
  usage_rules: Public archives
known_check:
  date: '2026-12-13'
  sources:
  - 'VSX, GCVS, ASAS-SN variables (II/366) via VizieR CfA mirror, same TIC or within 10″ (sanity: AT For recovered): none of the 11'
  - 'Gaia DR3 vari_classifier_result / vari_eclipsing_binary: none. Gaia DR4 vari_eclipsing_binary, vari_classifier_result, NSS Eclipsing* solutions: none (HD 38848, HD 137407 and TYC 6752-239-1 carry phot_variable_flag
    VARIABLE with no class)'
  - 'Gaia DR3 nss_two_body_orbit: already gave orbits for 4 of the 11 (CD-22 4422 (SB2, P = 3.030518 d), HD 59378 (SB2, P = 7.67285 d), TYC 3997-882-1 (SB2C, P = 3.321845 d), HD 339939 (SB2, P = 2.402412
    d)); the others first appear in DR4. Neither release classifies any of them as variable'
  - 'TESS EB, multiple-eclipse and heartbeat catalogues, result tables only, same TIC: Prša+2022 (J/ApJS/258/16), J/ApJ/912/123, Kostov+2025 T10K EBs (J/ApJS/279/50 tables 3-4), J/AJ/167/192, IJspeert+2021
    EBs (J/A+A/652/A120), Kostov+2022 quadruples (J/ApJS/259/66), J/A+A/664/A96, Solanki+2025 heartbeats (J/ApJS/276/17); by position (10″): J/A+A/659/A8, J/A+A/702/A234, Li+2023 Kepler heartbeats (J/ApJS/266/28):
    none of the new stars [sanity: HD 37177 recovered from Prša+2022, TIC 454140642 from Kostov+2022]. An earlier 30″ any-table match had wrongly flagged HD 74226, HD 114948 and HD 339939 (a neighbour''s
    row, a target-list row, a G 17 ZTF variable); checked by TIC and reference titles, they are not catalogued'
  - 'Recent arXiv TESS heartbeat papers, LaTeX source and ancillary tables searched for TIC, Gaia and HD/CD/TYC names of all 24 orbit-matched stars (25 papers for ''heartbeat AND TESS'', incl. the 688-star
    CNN catalogue arXiv:2611.37910, 2506.14869, 2608.12474, 2508.01156, 2407.18621, 2408.01019, 2012.11559, 2407.14421): none of the new stars [8 of the 10 heartbeats published in papers are found there;
    HD 82126 is in a Zenodo record, below]'
  - 'Not checked (no readable star list): MAST-only datasets for 26 and 10 TESS heartbeat stars (doi:10.17909/98h8-sm80, 10.17909/h94b-2h72); an all-catalogue VizieR cone search (every mirror timed out
    or failed on 2026-12-13; the catalogues above and below were queried one by one)'
  - 'SIMBAD (cfa TAP), every reference title of all 11: orbit, photometry, spectroscopy and astrometry catalogues only; no light-curve or variability paper except Wang+2024 above'
  - 'TESS-variability and pulsator catalogues (added 2026-12-13), within 10″, each sanity-checked on one of its own rows: Fetherolf+2023 TESS 2-min variables (J/ApJS/268/4), Skarka+2022 A–F classification
    (J/A+A/666/A142), J/MNRAS/510/5743, J/ApJS/263/34, Wang+2024 TESS radio stars (J/A+A/686/A164), and Zhou''s compiled γ Dor and δ Sct catalogues (doi:10.5281/zenodo.23609657, by TIC): HD 38848: gamma
    Dor (Zhou 2024, RNAAS 8, 81) and delta Sct (Gootkin+2024, ApJ 972, 137) in Zhou''s compiled catalogues; HD 59378: double-sinusoidal TESS variable, P1 = 3.937 d (Fetherolf+2023, J/ApJS/268/4); HD 10308:
    double-sinusoidal TESS variable, P1 = 2.219 d (Fetherolf+2023, J/ApJS/268/4); gamma Dor in Zhou''s compiled catalogue (source tag Balona); TESS radio-star sample (Wang+2024, J/A+A/686/A164); HD 74226:
    double-sinusoidal TESS variable, P1 = 1.119 d (Fetherolf+2023, J/ApJS/268/4). None of these interprets the signal as a heartbeat; the three Fetherolf periods are about half the Gaia orbital period'
  - 'ExoFOP TOI / CTOI: none'
  - 'Zenodo (added 2026-12-12, redone 2026-12-13): API sweep of records published since 2025-06 for Gaia/TESS binary, eclipsing-binary, heartbeat and variable-star catalogues (8 AND-queries, all versions,
    2617 records), every CSV/TXT/JSON/TeX table and zip member searched for all TIC and Gaia IDs (sanity: the two records below are found). Two stars of this sample were listed, and both are now in the
    validation set: HD 82126 as a heartbeat candidate (HB:, P = 3.6008 d) in doi:10.5281/zenodo.24597044 (2026-11-27), and CD-40 4552 as a two-sector heartbeat (HB32) in doi:10.5281/zenodo.24698348 (2026-11-30).
    Other hits are target lists, orbit tables and the γ Dor / δ Sct compilations above'
  - 'Skydex: no finding on main or in open PRs mentions any of the 11 (TIC, Gaia ID or name); re-checked 2026-12-13'
  result: The Gaia double-lined orbits are published (DR4, and DR3 for 4); the photometric heartbeat signals and their independent recovery of those orbits are new for these 11 stars (4 had their TESS variability
    catalogued earlier without a heartbeat interpretation).
reported_to: not yet
---

## Evidence
- **11 stars, one test.** For each Gaia DR4 double-lined binary, the TESS light curves (every available sector, 2–6 per star) are fitted with the Kumar et al. (1995) equilibrium-tide model. The period is held near Gaia's, but the eccentricity (0–0.9), argument of periastron and periastron time (anywhere in the orbit) are free, from 27 starting points. The TESS fit never sees Gaia's e, ω or periastron time.
- **The light curves recover the radial-velocity orbits.** Across the 11, the median difference from Gaia is 0.009 in e and 4.05° in ω. The largest are 0.0233 in e, 8.37° in ω and 0.0256 of an orbit (128 min) in periastron time.
- **Not a coincidence.** A periodic signal unrelated to the orbit (uniform e, ω and phase) would pass the three orbit-match cuts (|Δe| < 0.03, |Δω| < 10°, |ΔT| < 0.03 P) with probability 0.00044. The search fitted 64 stars, so about 0.028 chance matches are expected. Per star, `p_chance` in the table below uses that star's actual differences.
- **The method works on known heartbeats.** The same script, run on 12 Gaia SB2 binaries already published as heartbeat or eccentric variables, gives a median |Δe| of 0.0094 and |Δω| of 2.91°. Those are the same accuracies as for the new stars.
- **It is the binary, not a neighbour.** The signal keeps time with each star's own radial-velocity orbit: its periastron lands where Gaia's spectra put it. A contaminating star could not do that. Summed Gaia flux within 63″ (3 TESS pixels) is below 10% of the target's for 9 of the 11; TYC 3997-882-1 (56%), HD 339939 (56%) are diluted, so their amplitudes are lower limits.

## Measured
| star | TIC | G | P (d, Gaia) | TESS sectors | amplitude (ppt) | e TESS | e Gaia | ω TESS / Gaia (° mod 180) | ΔT_peri (min) | K₁/K₂ | p_chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CD-22 4422 | 412390907 | 9.66 | 3.0305 | 5 | 11.0 | 0.168 ± 0.006 | 0.172 ± 0.018 | 42.5 / 48.0 | -30 (-0.007 P) | 0.992 | 7e-06 |
| HD 38848 | 313129381 | 7.97 | 3.5129 | 3 | 15.0 | 0.193 ± 0.001 | 0.216 ± 0.005 | 67.9 / 68.8 | -26 (-0.005 P) | 0.786 | 5e-06 |
| HD 59378 | 65062000 | 8.36 | 7.6738 | 2 | 5.0 | 0.315 ± 0.003 | 0.310 ± 0.003 | 46.6 / 49.3 | +48 (+0.004 P) | 0.986 | 3e-06 |
| HD 137407 | 444059873 | 8.78 | 4.2363 | 6 | 2.2 | 0.133 ± 0.004 | 0.136 ± 0.005 | 133.5 / 132.7 | -17 (-0.003 P) | 0.971 | 3e-07 |
| TYC 6752-239-1 | 294624997 | 11.01 | 3.4798 | 3 | 4.9 | 0.187 ± 0.018 | 0.168 ± 0.007 | 26.1 / 18.6 | +128 (+0.026 P) | 0.936 | 2e-04 |
| TYC 3997-882-1 | 371741633 | 11.03 | 5.1719 | 5 | 1.2 | 0.103 ± 0.013 | 0.113 ± 0.007 | 141.0 / 132.7 | +127 (+0.017 P) | 0.966 | 7e-05 |
| TYC 2347-583-1 | 270054166 | 10.06 | 8.9038 | 3 | 1.9 | 0.407 ± 0.021 | 0.416 ± 0.005 | 90.8 / 94.9 | -103 (-0.008 P) | 0.773 | 1e-05 |
| HD 10308 | 26766810 | 6.11 | 4.4345 | 3 | 1.4 | 0.153 ± 0.009 | 0.144 ± 0.001 | 73.2 / 80.0 | +46 (+0.007 P) | 0.922 | 2e-05 |
| HD 74226 | 165882767 | 8.39 | 2.2366 | 2 | 4.1 | 0.117 ± 0.003 | 0.120 ± 0.009 | 43.1 / 43.8 | +55 (+0.017 P) | 0.992 | 2e-06 |
| HD 114948 | 287676188 | 8.01 | 3.3619 | 4 | 5.4 | 0.253 ± 0.007 | 0.237 ± 0.003 | 64.8 / 65.8 | -17 (-0.004 P) | 0.992 | 3e-06 |
| HD 339939 | 98149548 | 10.29 | 2.4026 | 6 | 15.9 | 0.186 ± 0.004 | 0.195 ± 0.020 | 65.1 / 60.1 | +58 (+0.017 P) | 0.986 | 4e-05 |

ΔT_peri is TESS minus Gaia periastron time, carried to the Gaia epoch. Errors on the TESS values are the larger of the formal fit error and a leave-one-sector-out jackknife. ω is only defined modulo 180° for a tidal light curve. Amplitudes are peak to peak in the first sector's flux scale, not corrected for dilution. The full table, with periastron times, K₁, K₂, M sin³i and neighbour flux, is `catalog.csv`.

**Validation set (previously published):**

| star | TIC | G | P (d, Gaia) | TESS sectors | amplitude (ppt) | e TESS | e Gaia | ω TESS / Gaia (° mod 180) | ΔT_peri (min) | K₁/K₂ | p_chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TYC 5927-537-1 | 424993817 | 10.97 | 2.1258 | 4 | 8.0 | 0.261 ± 0.002 | 0.266 ± 0.013 | 87.1 / 84.5 | +3 (+0.001 P) | 0.99 | 5e-07 |
| TYC 7620-1150-1 | 231937440 | 10.84 | 5.1881 | 6 | 3.7 | 0.265 ± 0.006 | 0.254 ± 0.016 | 24.9 / 23.7 | +26 (+0.004 P) | 0.82 | 3e-06 |
| TYC 3569-825-1 | 27687462 | 10.28 | 5.7999 | 13 | 3.3 | 0.376 ± 0.003 | 0.372 ± 0.015 | 139.0 / 133.6 | +64 (+0.008 P) | 0.887 | 7e-06 |
| TYC 9207-2042-1 | 452387845 | 10.87 | 7.7310 | 11 | 2.4 | 0.365 ± 0.007 | 0.360 ± 0.006 | 34.8 / 39.0 | -28 (-0.003 P) | 0.989 | 3e-06 |
| TYC 7788-113-1 | 461247919 | 10.53 | 8.3545 | 5 | 3.7 | 0.371 ± 0.009 | 0.380 ± 0.014 | 31.9 / 38.7 | -175 (-0.015 P) | 0.857 | 4e-05 |
| BD-10 2610 | 54846979 | 9.78 | 10.0113 | 5 | 2.3 | 0.446 ± 0.019 | 0.418 ± 0.007 | 84.4 / 79.7 | +114 (+0.008 P) | 0.804 | 5e-05 |
| HD 62811 | 266894805 | 7.98 | 5.7867 | 3 | 5.6 | 0.396 ± 0.004 | 0.375 ± 0.002 | 67.6 / 66.9 | +3 (+0.000 P) | 0.842 | 3e-07 |
| CPD-71 2740 | 260711426 | 10.57 | 2.9706 | 10 | 3.3 | 0.206 ± 0.005 | 0.193 ± 0.015 | 97.5 / 89.5 | +69 (+0.016 P) | 0.972 | 8e-05 |
| HD 57452 | 317766125 | 9.57 | 6.3543 | 3 | 2.5 | 0.199 ± 0.018 | 0.189 ± 0.011 | 27.5 / 30.4 | -229 (-0.025 P) | 0.7 | 4e-05 |
| HD 37177 | 24588623 | 8.22 | 2.7403 | 6 | 7.1 | 0.163 ± 0.001 | 0.160 ± 0.002 | 123.9 / 121.0 | +28 (+0.007 P) | 0.995 | 4e-06 |
| HD 82126 | 304173956 | 8.26 | 3.6009 | 9 | 3.8 | 0.269 ± 0.003 | 0.240 ± 0.007 | 51.3 / 51.9 | +35 (+0.007 P) | 0.91 | 6e-06 |
| CD-40 4552 | 181354846 | 10.55 | 7.0484 | 6 | 4.2 | 0.400 ± 0.008 | 0.394 ± 0.013 | 4.2 / 3.7 | +11 (+0.001 P) | 0.957 | 2e-07 |

References for the validation set: BD-10 2610: Kalapotharakou+2026 arXiv:2611.37910; CD-40 4552: Zenodo doi:10.5281/zenodo.24698348 (2026-11-30): two-sector heartbeat candidate (HB32); CPD-71 2740: Li+2025 arXiv:2508.01156; HD 37177: Prsa+2022 TESS-EBs (J/ApJS/258/16); HD 57452: Astronomical Cardiology II (arXiv:2608.12474); HD 62811: Li+2024 arXiv:2408.01019; HD 82126: Zenodo doi:10.5281/zenodo.24597044 (2026-11-27): heartbeat candidate (HB:); TYC 3569-825-1: Kalapotharakou+2026 arXiv:2611.37910; TYC 5927-537-1: Kalapotharakou+2026 arXiv:2611.37910; TYC 7620-1150-1: Kalapotharakou+2026 arXiv:2611.37910; TYC 7788-113-1: Kalapotharakou+2026 arXiv:2611.37910; Callahan+2025 arXiv:2506.14869; TYC 9207-2042-1: Kalapotharakou+2026 arXiv:2611.37910.

Earlier variability listings of new stars, none of them as a heartbeat: HD 38848: gamma Dor (Zhou 2024, RNAAS 8, 81) and delta Sct (Gootkin+2024, ApJ 972, 137) in Zhou's compiled catalogues; HD 59378: double-sinusoidal TESS variable, P1 = 3.937 d (Fetherolf+2023, J/ApJS/268/4); HD 10308: double-sinusoidal TESS variable, P1 = 2.219 d (Fetherolf+2023, J/ApJS/268/4); gamma Dor in Zhou's compiled catalogue (source tag Balona); TESS radio-star sample (Wang+2024, J/A+A/686/A164); HD 74226: double-sinusoidal TESS variable, P1 = 1.119 d (Fetherolf+2023, J/ApJS/268/4).

## Inferred
- **Heartbeat binaries, by the usual definition.** Each signal is the tidal distortion of the stars changing with separation around an eccentric orbit. For CD-22 4422, HD 137407, TYC 6752-239-1, TYC 3997-882-1, HD 10308, HD 74226 (e < 0.18) it looks closer to a lopsided ellipsoidal variation than to a sharp periastron flash; the physics is the same.
- **Near-equal stars.** K₁/K₂ is 0.773–0.992. Gaia mostly resolves double-lined orbits when both stars contribute similar light, so this reflects how the sample was selected.
- **TESS picks the Gaia DR4 period for TYC 3997-882-1.** Gaia DR3 gave a SB2C orbit with P = 3.321845 d; DR4 gives 5.171942 d. The heartbeat model improves χ² by 5375 at the DR4 period and by 159 at the DR3 period.
- **The same holds for the validation set:** for TYC 3569-825-1, TYC 9207-2042-1, TYC 7788-113-1, BD-10 2610, whose Gaia DR3 periods differ from DR4, the TESS heartbeat fits far better at the DR4 period (Δχ² 70498 vs 2563; Δχ² 24843 vs 12208; Δχ² 33112 vs 18933; Δχ² 23242 vs 1482).
- **Inclinations are not reported.** The simple model's sin²i trades off against amplitude and dilution, and is not reliable on its own.

## Confidence
- **High (computed):** each signal is tied to its Gaia orbit (e, ω and periastron time all match; expected chance matches 0.028).
- **Judgment call:** "new" rests on the catalogues and papers listed in the known check. Two MAST-only heartbeat datasets could not be read, and VizieR's all-catalogue search was unavailable.
- **Formal errors are too small for the brightest stars.** HD 62811 (4.7σ in e), HD 38848 (4.12σ in e), HD 82126 (3.58σ in e) differ from Gaia by more than 3σ in e although |Δe| < 0.03. The simple model (no reflection, beaming or pulsation terms) dominates the error there. The validation stars behave the same way.

## Left out
- **Detrending.** None is applied, because the signal fills the orbit. Each sector gets its own offset, slope and amplitude scale (SPOC and QLP dilute differently).
- **HD 85889 (TIC 132161022).** Its orbit also matches, but it has a visual companion (HD 85889B) and the fit is poor (reduced χ² ≈ 80). It is left out.
- **A null test at a slightly wrong period** was tried and dropped: with few sectors it still absorbs much of the signal, so it does not discriminate.
- **Tidally excited oscillations** were not searched for.

## Open questions
- **Joint fits.** Fitting each light curve together with the Gaia radial velocities (adding beaming and reflection) would give inclinations, radii and masses.
- **Tidally excited oscillations.** Several stars have many TESS sectors (HD 82126 has 9), enough for a search.
- **The 26- and 10-star TESS heartbeat lists** on MAST should be checked against these stars when their tables become readable.

## Reproduce
`python3 findings/code/gaia-dr4-sb2-heartbeats/analyze.py` (numpy, scipy, astropy, requests, pandas, matplotlib; about 40 min on 6 cores). It downloads everything from MAST and the ESA Gaia TAP and writes `results.json`, `catalog.csv`, `plot_points.json` and `folds.png`. The search stage (the 64 stars and the orbit-match flag) is in `search_stage_fits.csv` and is not re-run. Last run 2026-12-12 from a fresh copy.

## Corrections
- 2026-12-13: After first posting, @4Jackle4 pointed out (follow-up `earlier-listing-hd-82126`) that HD 82126 was already listed as a heartbeat candidate (HB:, P = 3.6008 d) in their Zenodo catalogue doi:10.5281/zenodo.24597044, posted 2026-11-27 and now on Skydex as `gaia-dr3-sb-tess-98-catalogue`. Our checks had not covered Zenodo. A sweep of the Zenodo API (all record versions) then found the lead star CD-40 4552 listed as a two-sector heartbeat (HB32) in doi:10.5281/zenodo.24698348, posted 2026-11-30. Both move to the previously published validation set: the count is now 11 (was 13) and the lead star is CD-22 4422. A new check of TESS-variability and pulsator catalogues showed that the TESS variability of 4 of the remaining stars was catalogued earlier without a heartbeat interpretation (HD 38848, HD 59378, HD 10308, HD 74226; details in the known check). The claim now says so; the first version's "none has a variability class" was wrong. The fit of every star is unchanged; the summary statistics were recomputed from a fresh run. The earlier listings of HD 82126 and CD-40 4552 agree with this entry's orbit matches.
