---
id: roman-program-1054-bulge-variable-recovery-census
name: 'Roman program 1054 bulge variable recovery census: OGLE/VSX completeness of the Roman flags'
short_description: '1054 bulge variable recovery census vs frozen Roman flags, by class, period, amplitude and magnitude'
claim: 'A cross-match recovery census (not a new variable search): catalogued variables from on-disk VSX, VVV VIVACE and OGLE Collection of Variable Stars tables were matched to existing Roman program 1054 light-curve products (night-2 F146 within-night variability indices and the night-1 to night-2 two-epoch differences; F146 exposures 60 on 2026-09-15/16 and 210 on 2026-09-29/30). With the frozen flags defined in the dated rules of 2026-12-12, 2799 of 7868 VSX variables matched to a Roman sample are recovered as variables (35.6%), against about 1 percent for position-shifted catalogues at the primary threshold and about 1 percent for epoch-scrambled light curves at the stricter threshold (see Controls). Recovery is tabulated by catalogue class, period, amplitude and magnitude, and decomposed in the full footprint into unmatched catalogue rows and matched-but-unflagged rows. No new candidate is claimed; every counted source is a catalogued variable.'
claim_type: measurement
status: candidate
kind: bulge-variable-recovery-census
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-program-1054-bulge-variable-recovery-census/recovery_vs_period_amp_mag.webp
  figure_caption: 'VSX recovery fraction (matched denominator, Wilson 95% intervals) vs catalogue period, amplitude and Roman F146 magnitude, frozen flags.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 (Galactic bulge time-domain survey fields), F146 nights 2026-09-15/16 and 2026-09-29/30
- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11
summary_rows:
- label: 'VSX recovered (matched denominator)'
  value: '2799 of 7868 (35.6%)'
  dim: 'in-footprint: 2790 of 75738 (3.7%); full decomposition in tables'
- label: 'VIVACE recovered (matched denominator)'
  value: '2186 of 10722 (20.4%)'
  dim: 'in-footprint: 2179 of 16688 (13.1%); full decomposition in tables'
- label: 'OGLE-OCVS recovered (matched denominator)'
  value: '2966 of 5360 (55.3%)'
  dim: 'in-footprint: 2958 of 30084 (9.8%); full decomposition in tables'
- label: cuts frozen
  value: '2026-12-12 20:34 UTC'
  dim: 'before any matching; VSX period<1d night-2 slice reproduces the earlier 68% figure as a check'
reproduce:
  command: sh findings/code/roman-program-1054-bulge-variable-recovery-census/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/tables.txt
    label: 'Concatenated result tables: recovery by class/period/amplitude/magnitude, shifted controls, scrambled summary, pixel spot-check, class diagnostics, astrometry and baselines'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/run_all.sh
    label: 'Gated chain (1 worker, load<27): catalogues and matching, metrics, diagnostics, scrambled calibration, pixel spot-check, this entry'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/01_catalogues.py
    label: 'On-disk VSX/VIVACE/OGLE-OCVS parsing, astrometry controls, footprint assignment, matching'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/02_metrics.py
    label: 'Frozen flags, binned recovery fractions with Wilson intervals, shifted controls, figures'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/02b_diag.py
    label: 'Nearest-Roman-star separation diagnostics per catalogue class'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/03_scrambled.py
    label: 'Epoch-scrambled vchi2 recomputation for matched variables (seed 20261212)'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/03b_sinscr.py
    label: 'Epoch-scrambled sinusoid recomputation for matched variables (seed 20261212)'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/04_pixel.py
    label: 'Level-2 pixel spot-check of up to 12 recovered knowns plus preceding-exposure latent check'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/05_entry.py
    label: 'This entry generator'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/calcut.py
    label: 'Level-2 cutout range-request reader (copied from muse_occulters)'
  - path: findings/code/roman-program-1054-bulge-variable-recovery-census/occ_common.py
    label: 'Range-request helpers (copied from muse_occulters)'
  data_inputs: Roman program 1054 F146 light-curve products of the earlier bulge searches (varindex night 2 and two-epoch night1-night2 tables, read only) and the public bucket s3://stpubdata/roman/public/ for Level-2 spot-check cutouts; on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; bulge2 footprint grid; no new external catalogue queries were made
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge variable recovery census

## What was counted

The denominator is catalogued variable stars, not Roman sources. Three on-disk catalogues obtained on 2026-12-11 are reported separately (they overlap and are never merged): VSX (B/vsx/vsx, the primary census, including the OGLE bulge collection), VIVACE (VVV near-infrared variables), and the OGLE Collection of Variable Stars bulge classes as assembled by bulge2. The Roman footprint is the bulge2 geometric grid (F146 coverage on either night). Each catalogue row is classed as in-footprint or not, matched or not to an existing Roman light-curve sample, and flagged or not by the frozen Roman variability flags. The earlier bulge search reported that 68 percent of catalogued short-period variables were recovered within night 2 (code/bulge 09_known.py, periods below 1 day only); this census extends that slice to all periods and classes, adds the cross-night flag, and adds magnitude stratification and a footprint decomposition. The P<1 d slice below reproduces the earlier figure, which validates the matching chain.

Roman data and exposures. Program 1054 F146: night 1 (E1) 2026-09-15/16, 60 exposures; night 2 (E2) 2026-09-29/30, 210 exposures (35 per field per detector unit). The within-night flag uses the existing night-2 varindex product (2,738,641 stars, visit-mean chi2 indices); the cross-night flag uses the existing two-epoch table (1,264,366 stars, night1-minus-night2 aperture magnitudes). Night 1 has no within-night index product (its first exposures are trailed); it enters only through the cross-night difference, as published.

## Frozen flags (rules dated 2026-12-12, before matching)

M_within: night-2 visit-mean chi2 above the 99th percentile of all varindex stars (T99 = 564.2; secondary 99.9th percentile T999 = 7351.5). M_cross: two-epoch |dm| at least 0.25 mag and |z| at least 5 (the earlier E1 criterion; secondary: the full two-epoch selection flag). Recovered = M_within or M_cross. Match radii 0.2 arcsec (varindex) and 0.25 arcsec (two-epoch) after a median catalogue offset of about (-0.05, -0.10) arcsec removed per catalogue; the astrometry controls are in the tables (the VIVACE control matches at 0.02 arcsec; the bright OGLE LPV control, Ic maximum 13.66, has no varindex star within 3.9 arcsec because the varindex magnitude range starts at 15.5, so it is a saturation/sample-limit control, not an astrometry failure).

## Headline fractions

- VSX: matched denominator 2799/7868 = 35.6%; in-footprint 2790/75738 = 3.7%; within-night flagged 2731, cross-night flagged 150.
- VIVACE: matched denominator 2186/10722 = 20.4%; in-footprint 2179/16688 = 13.1%; within-night flagged 2084, cross-night flagged 197.
- OGLE-OCVS: matched denominator 2966/5360 = 55.3%; in-footprint 2958/30084 = 9.8%; within-night flagged 2924, cross-night flagged 131.

The matched-versus-footprint gap is mostly catalogue depth and sample limits, not flags: most in-footprint VSX rows have no Roman light curve in either sample (they are fainter than the varindex completeness cuts, brighter than its bright limit, or in detectors/fields outside the two published samples). The decomposition counts are in tables.txt (recovery_tables.csv and the summary text).

## By class, period, amplitude and magnitude

### VSX_by_period_matched

- (missing): 72/2321 = 3.1% [2.5%, 3.9%] (within 2.5%, cross 0.6%)
- 0.1-0.5: 1141/1666 = 68.5% [66.2%, 70.7%] (within 68.0%, cross 2.2%)
- 0.5-1: 1152/1806 = 63.8% [61.5%, 66.0%] (within 63.1%, cross 2.4%)
- 1-5: 387/1491 = 26.0% [23.8%, 28.2%] (within 24.3%, cross 2.7%)
- 30-100: 0/33 = 0.0% [0.0%, 10.4%] (within 0.0%, cross 0.0%)
- 5-30: 46/535 = 8.6% [6.5%, 11.3%] (within 7.3%, cross 2.4%)
- <0.1: 0/7 = 0.0% [0.0%, 35.4%] (within 0.0%, cross 0.0%)
- >=100: 1/9 = 11.1% [2.0%, 43.5%] (within 0.0%, cross 11.1%)

### VSX_by_amp_matched

- (missing): 0/5 = 0.0% [0.0%, 43.4%] (within 0.0%, cross 0.0%)
- 0.1-0.3: 900/3133 = 28.7% [27.2%, 30.3%] (within 28.2%, cross 0.6%)
- 0.3-1: 1770/4157 = 42.6% [41.1%, 44.1%] (within 41.7%, cross 2.6%)
- <0.1: 49/279 = 17.6% [13.5%, 22.5%] (within 16.1%, cross 1.4%)
- >=1: 80/294 = 27.2% [22.4%, 32.6%] (within 24.1%, cross 5.8%)

### VSX_by_romanmag_matched

- (missing): 13/283 = 4.6% [2.7%, 7.7%] (within 0.0%, cross 4.6%)
- -99-16: 6/92 = 6.5% [3.0%, 13.5%] (within 5.4%, cross 1.1%)
- 16-17: 1003/3690 = 27.2% [25.8%, 28.6%] (within 26.1%, cross 2.3%)
- 17-18: 1349/3008 = 44.8% [43.1%, 46.6%] (within 44.4%, cross 1.5%)
- 18-19: 428/794 = 53.9% [50.4%, 57.3%] (within 53.7%, cross 0.9%)
- 19-21: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)

### VSX_by_class_matched

- AM: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- CWA: 2/5 = 40.0% [11.8%, 76.9%] (within 0.0%, cross 40.0%)
- CWB: 0/3 = 0.0% [0.0%, 56.1%] (within 0.0%, cross 0.0%)
- DSCT: 0/3 = 0.0% [0.0%, 56.1%] (within 0.0%, cross 0.0%)
- E: 1410/3684 = 38.3% [36.7%, 39.9%] (within 37.3%, cross 1.9%)
- EA: 5/14 = 35.7% [16.3%, 61.2%] (within 28.6%, cross 7.1%)
- EC: 446/555 = 80.4% [76.9%, 83.5%] (within 80.0%, cross 2.5%)
- ELL: 76/196 = 38.8% [32.2%, 45.8%] (within 37.8%, cross 1.0%)
- EW: 1/2 = 50.0% [9.5%, 90.5%] (within 50.0%, cross 50.0%)
- L: 64/2183 = 2.9% [2.3%, 3.7%] (within 2.3%, cross 0.6%)
- M: 2/48 = 4.2% [1.2%, 14.0%] (within 2.1%, cross 2.1%)
- PER: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- PULS: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- ROT: 6/90 = 6.7% [3.1%, 13.8%] (within 4.4%, cross 2.2%)
- RR: 2/2 = 100.0% [34.2%, 100.0%] (within 100.0%, cross 0.0%)
- RRAB: 542/697 = 77.8% [74.5%, 80.7%] (within 76.9%, cross 6.0%)
- RRC: 235/302 = 77.8% [72.8%, 82.1%] (within 77.5%, cross 0.3%)
- RRD: 3/4 = 75.0% [30.1%, 95.4%] (within 75.0%, cross 0.0%)
- RS: 1/9 = 11.1% [2.0%, 43.5%] (within 11.1%, cross 0.0%)
- S: 4/47 = 8.5% [3.4%, 19.9%] (within 4.3%, cross 4.3%)
- SDOR: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- SR: 0/3 = 0.0% [0.0%, 56.1%] (within 0.0%, cross 0.0%)
- UG: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- UGSU: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)
- VAR: 0/10 = 0.0% [0.0%, 27.8%] (within 0.0%, cross 0.0%)
- YSO: 0/4 = 0.0% [0.0%, 49.0%] (within 0.0%, cross 0.0%)
- ZAND: 0/1 = 0.0% [0.0%, 79.3%] (within 0.0%, cross 0.0%)

Reading: short-period classes (RR Lyrae subtypes, eclipsing) are recovered at 60-80 percent among matched rows, driven by the within-night flag; long-period and missing-period rows are recovered at a few percent, because a 5-hour within-night series cannot see them vary and a 14-day two-epoch difference crosses only a small phase interval for periods of tens to hundreds of days — and, for the brightest long-period variables, because no Roman sample star exists at their position (see diagnostics). Amplitude bins use the VSX amplitude derivation of the earlier search; catalogue-magnitude bins mix photometric bands row by row and are reported in tables with that caveat, while the Roman F146 magnitude bins are homogeneous.

## Controls

Shifted positions (+10 arcsec in RA and separately in Dec, identical matching and flags): the shifted catalogues match 0.2-1.4 percent-flagged rows to varindex stars, consistent with the 1 percent all-star rate built into T99, and 0.3-1.2 percent cross-flagged, against the all-two-epoch-star cross rate of 0.9% and real matched cross rates of a few percent. Full counts in shifted_controls.csv.

Scrambled epochs (one exposure-order permutation per matched star, seed 20261212; vchi2 recomputed on the cleaned detrended fluxes with varindex sigmas):

- recomputed/ varindex vchi2 ratio percentiles [50,90,99]: [1.0, 1.0, 1.0]
- frac within 20pct of varindex value: 1.0000
- OGLE-OCVS n=5226 real-flag(T99, recomputed)=0.5595 scrambled-flag=0.3408 varindex-flag=0.5595
- VIVACE n=10654 real-flag(T99, recomputed)=0.1956 scrambled-flag=0.1363 varindex-flag=0.1956
- VSX n=7585 real-flag(T99, recomputed)=0.3601 scrambled-flag=0.2245 varindex-flag=0.3601
- Sinusoid statistic, same permutations:
- sin recomputed/varindex ratio pct [50,90,99]: [1.0, 1.0, 1.0]
- sin thr99=379.01 thr999=5604.49 (all varindex stars)
- OGLE-OCVS n=5226 real-flag99=0.5932 scrambled-flag99=0.3446 real-flag999=0.1512 scrambled-flag999=0.0136
- VIVACE n=10654 real-flag99=0.2026 scrambled-flag99=0.1368 real-flag999=0.0671 scrambled-flag999=0.0079
- VSX n=7585 real-flag99=0.3804 scrambled-flag99=0.2285 real-flag999=0.0997 scrambled-flag999=0.0096
- Note: exposure permutation preserves each star flux distribution, so amplitude-normalised statistics with within-visit errors stay inflated at the 99th percentile for genuinely large-amplitude known variables; time coherence is shown by the strict-threshold collapse to about 1 percent, by the median statistic reduction under scrambling, and by the shifted-position control.

## Pixel spot-check

Up to 12 recovered known variables (frozen round-robin selection by highest within-night chi2 per catalogue-class group, distinct units) were checked on Level-2 F146 cutouts at one night-2 and one night-1 exposure, with the preceding night-2 exposure at the same detector pixel as the latent check. 12 rows are in pixel_spotcheck.csv; aperture sums, peak offsets, neighbour distances and latent flags are reported per row there and summarised in the body table accompanying this entry in tables.txt. Failures and fetch errors are recorded per row, not dropped. Rows whose E1 nearest-neighbour separation exceeds a few arcsec (E1_nearest_sep_as column) were not covered by the night-1 unit footprint for that detector, so their E1 cutout is not a valid check and only the E2 rows should be read for those.

- VSX 260468 (RRAB): E2 aperture 453130 nJy vs catalogue 396577, peak offset (0.0, -1.0) px, latent_flag=False.
- VIVACE VIVACE 470350 (RRab): E2 aperture 790834 nJy vs catalogue 867170, peak offset (-2.0, 2.0) px, latent_flag=False.
- OGLE-OCVS OGLE-BLG-RRLYR-04082 (rrlyr): E2 aperture 510533 nJy vs catalogue 900080, peak offset (-2.0, 3.0) px, latent_flag=False.
- VIVACE VIVACE 433937 (LPV): E2 aperture 402963 nJy vs catalogue 497781, peak offset (0.0, -2.0) px, latent_flag=False.
- VSX 1219176 (E): E2 aperture 336740 nJy vs catalogue 309310, peak offset (-2.0, 2.0) px, latent_flag=False.
- VIVACE VIVACE 438857 (EA/EB): E2 aperture 528811 nJy vs catalogue 473485, peak offset (-1.0, 0.0) px, latent_flag=False.
- OGLE-OCVS OGLE-BLG-ECL-181042 (ecl): E2 aperture 819700 nJy vs catalogue 747716, peak offset (-2.0, 0.0) px, latent_flag=False.
- VIVACE VIVACE 371083 (EW): E2 aperture 393650 nJy vs catalogue 426163, peak offset (-2.0, 2.0) px, latent_flag=False.
- VSX 1241195 (EC): E2 aperture 408179 nJy vs catalogue 382412, peak offset (-2.0, -1.0) px, latent_flag=False.
- VSX 10707720 (L): E2 aperture 1502262 nJy vs catalogue 1598086, peak offset (-3.0, 0.0) px, latent_flag=False.
- VIVACE VIVACE 373200 (T2CEP): E2 aperture 487278 nJy vs catalogue 523971, peak offset (-1.0, -3.0) px, latent_flag=False.
- VIVACE VIVACE 431212 (Ell): E2 aperture 271584 nJy vs catalogue 364503, peak offset (-1.0, 1.0) px, latent_flag=False.

## Limits and not checked

- OGLE-OCVS lpv and o3lpv classes: their catalogue positions are coarse (median nearest Roman varindex star 2.7-3.2 arcsec; only 1-3 percent within 1 arcsec, class_nearest_diag.csv), so their near-zero matched recovery at a 0.2 arcsec radius measures catalogue astrometry, not Roman blindness. Those two classes should not be quoted as a Roman completeness result.
- Bright long-period variables (Miras, many VSX L/M rows) fall below the varindex bright limit (F146 15.5) or saturate, and several VSX long-period classes (SR, SRS, L, M) also have coarse catalogue positions (median nearest Roman varindex star 1.7-2.9 arcsec, class_nearest_diag.csv); VSX period bins above 30 days therefore have almost no matched denominator for both reasons. The footprint fraction for those bins is an upper bound on recovery in the published samples, not on recoverability from the images.
- No night-1 within-night index exists in the published products, so short-period recovery is measured on night 2 only; night 1 enters through the 14-day difference.
- Catalogue magnitudes in VSX max are in mixed bands (recorded per row); amplitude likewise mixes definitions where the min column is a magnitude versus an amplitude, following the earlier derivation stated in the tables.
- No new catalogue queries were made; VSX/VIVACE/OGLE-OCVS are the on-disk tables of 2026-12-11. Gaia and SIMBAD were not queried for this census (known-variable catalogue check only).
- Unmatched Roman variables are counted in the denominators only; none is listed, and no new variable claim is made anywhere in this entry.

## Artefacts in this folder

- findings/assets/roman-program-1054-bulge-variable-recovery-census/recovery_vs_period_amp_mag.webp
- findings/assets/roman-program-1054-bulge-variable-recovery-census/recovery_by_class.webp
- findings/code/roman-program-1054-bulge-variable-recovery-census/tables.txt (all result tables concatenated)

