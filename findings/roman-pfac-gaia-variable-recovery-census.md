---
id: roman-pfac-gaia-variable-recovery-census
name: 'Roman PFAC deep field Gaia variable recovery census: recovery fractions and limits by class, period, amplitude and magnitude'
short_description: 'PFAC Gaia variable recovery: 0/8 sample, 0/31 expanded searchable; limits by class and magnitude'
claim: 'Measurement only, no new variable claimed. Gaia DR3 vari_summary rows in a 1.0 degree cone on the Roman PFAC program 1084 field (TAP query 2026-12-13, canary-checked) were matched, after proper-motion propagation to 2026.75, to existing Roman products. No Gaia variable in the matched denominators is recovered by the frozen Roman variability flags: 0 of 8 in the deepvar bright sample (reused Lomb-Scargle screen) and 0 of 31 searchable in the expanded master-catalogue census (recomputed with the deepvar method), against 0 shifted-control matches and a 0 of 2649 all-sample screen baseline. Only 15 of 209 cone rows have a Gaia period in the tables used, none of them is in the deepvar sample, and the 4 period-known rows in the Roman master have at most 35 usable points (9 for three of them), so period recovery is an upper limit on a very small denominator, stated plainly. The denominator decomposition (cone to master to sample to searchable) is the main result: coverage and the bright-end sample cuts, not the flags, remove almost every Gaia variable before any recovery test can apply.'
claim_type: measurement
status: candidate
kind: pfac-gaia-variable-recovery-census
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-pfac-gaia-variable-recovery-census/recovery_limits.png
  figure_caption: 'Recovery fractions are zero in every tier; bars show Wilson 95 percent upper limits for the primary sample (n=8) and the expanded searchable census (n=31).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1084 PFAC deep field, 250-exposure deepvar set (2026-10-01 to 2026-12-07)
- Gaia DR3 vari_summary, vari_classifier_result and period tables (rrlyrae, cepheid, eclipsing_binary, short_timescale, ms_oscillator) via ESA TAP, queried 2026-12-13
summary_rows:
- label: 'Primary recovery (deepvar sample, reused flags)'
  value: '0 of 8'
  dim: 'screen and amp tiers both zero; period-known in sample = 0'
- label: 'Expanded recovery (master census, recomputed, searchable)'
  value: '0 of 31 (95% upper 11.0%)'
  dim: '111 master-matched Gaia rows, 31 searchable at deepvar coverage cuts'
- label: 'Cone denominator'
  value: '209 vari_summary rows'
  dim: '190 with proper motions; 15 period-known; 4 period-known in master'
- label: cuts frozen
  value: '2026-12-13 01:39 UTC'
  dim: 'before matching; Amendment A1 (expanded census) dated 2026-12-13 01:45 UTC with rationale in the rules'
reproduce:
  command: sh findings/code/roman-pfac-gaia-variable-recovery-census/run_all.sh
  files:
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/tables.txt
    label: 'Concatenated result tables: denominators, tiers, controls, period-known detail and binned counts'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/run_all.sh
    label: 'Gated chain (1 worker, load<27): audit, TAP query, matching, expanded recomputation, tables and figures, this entry'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/00_audit.py
    label: 'Astrometry audit on the on-disk PFAC gaia_source table (proper-motion propagation check)'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/01_gaia_tap.py
    label: 'Gaia DR3 vari TAP queries with canaries (ESA archive, generic client)'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/02_match.py
    label: 'Matching to deepvar sample and ucd master, reused tiers, shifted controls, wdvar/ucdvar overlap audit'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/03_expanded.py
    label: 'Expanded master census recomputed from det.parquet with the deepvar method, fixed-period fits and scrambles'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/04_tables_figs.py
    label: 'Recovery tables with Wilson intervals and the three figures'
  - path: findings/code/roman-pfac-gaia-variable-recovery-census/05_entry.py
    label: 'This entry generator'
  data_inputs: deepvar PFAC products (ls_all, range_stats, sample, jitter, ensemble offsets, lightcurves; read only), ucd p1084_p00 det.parquet and master.parquet (read only), Gaia DR3 TAP (2026-12-13) and the on-disk 2026-12-11 PFAC gaia_source table for the astrometry audit only
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1084 (public commissioning release)'
reported_to: not yet
---

# Roman PFAC deep field Gaia variable recovery census

## What was counted
The denominator is catalogued Gaia DR3 variables, not Roman sources. A 1.0 degree cone at RA 264.094, Dec 73.103 (covers the whole deepvar PFAC sample extent, RA 262.49 to 265.70, Dec 72.78 to 73.43) was queried against Gaia DR3 vari_summary joined to gaia_source on 2026-12-13 through the ESA TAP sync service with a generic client name. Two canaries ran first and passed: a known M13 eclipsing system (source_id 1328057733933165056) returned exactly one row by source_id, and a 0.1 degree PFAC cone returned 2 vari_summary rows. The cone returned 209 vari_summary rows; vari_classifier_result supplied classes for 205, and the period tables listed in the identifiers supplied a period for 15 rows (precedence rrlyrae, cepheid, eclipsing_binary, short_timescale, ms_oscillator, as frozen in the dated rules). The on-disk PFAC gaia_source table obtained 2026-12-11 contains only the photometric variability flag (415 VARIABLE of 38,791) and no class, period or amplitude, so it was used only for the astrometry audit; that provenance difference is stated here rather than silently mixing tables. Rows lacking proper motions (19 of 209) are counted and excluded from matching.

Roman data are existing products, read only. Primary: the deepvar PFAC program 1084 sample (2,656 stars, AB 17 to 22 in F158, point-like, isolated, coverage cuts) and its searched subset (2,649 stars, 250 exposures, 12 nights 2026-10-01 to 2026-12-07, filters F087 to F184), with per-star Lomb-Scargle results in ls_all.csv. Secondary (Amendment A1): the ucd master catalogue for the same exposures (3,257,839 linked sources) and its per-exposure detections in det.parquet, recomputed with the deepvar method for the 111 Gaia rows matched to the master. The full 445-exposure program 1084 index contains 195 exposures outside the cached 250-exposure set; that coverage limit is inherited from deepvar and stated here.

## Frozen rules and flags
Rules were frozen on 2026-12-13T01:39Z, before any Gaia-variable matching in this task, after the astrometry audit and the novelty check (bulgecross PR908 is program 1054 only against OGLE/VSX/VIVACE; deepvar PR754 is a Roman-native PFAC search with no Gaia denominator; gaiaophans PR825 is the inverse direction). Amendment A1, dated 2026-12-13T01:45Z after the primary denominators were known (8 sample matches, 0 of them period-known) and before any expanded-set variability was computed, adds the master-catalogue census with the same thresholds; no threshold changed.
Astrometry: Gaia positions propagated from epoch 2016.0 to 2026.75 with gaia_source pmra/pmdec. On the audit pairs (on-disk gaia_source against the deepvar sample) the median separation falls from 0.060 arcsec raw to 0.0044 arcsec propagated (1,145 matches within 0.3 arcsec, median offset below 0.001 arcsec), which also verifies the arcsec units with a known-pair style check. Final match radius 0.3 arcsec, nearest neighbour only. Matched Gaia-variable to sample separations: median 0.0033 arcsec, maximum 0.028 arcsec.
Tiers, all reported: R_screen is the deepvar screen reused as-is (power at least 0.30, Baluev FAP at most 1e-4, sampled-times semi-amplitude at least 0.15, amplitude significance at least 6). R_amp is Roman amplitude at least 0.15. R_period (period-known rows only) requires the Roman best period within 3 percent of the Gaia period or at a harmonic ratio (0.5 or 2 within the frozen windows), with power at least 0.30 and amplitude at least 0.05. R_fixedP (recomputed, period-known only) requires a fixed-period sine semi-amplitude at least 0.10 at significance at least 5, with jitter errors from deepvar. Recovered_any is the union where defined.
Reused versus recomputed, exactly: reused read-only are deepvar ls_all (P_best, power, fap_baluev, amp, amp_sig, phase_cov, screen_pass), range_stats, sample fluxes, jitter.csv, ensemble_offsets.csv, scrambles.csv and the injection summary. Recomputed here are only the expanded master-census light curves from det.parquet (deepvar point selection, per-filter median normalisation, ensemble corrections where the offset is at least 2 percent, jitter in quadrature), their Lomb-Scargle metrics, fixed-period fits at Gaia periods, and 200 within-filter scrambles per period-known star. The wdvar and ucdvar screens were not reused: their target lists (790 and 677 rows) contain zero targets within 1 degree of the PFAC centre (minimum separations 22.2 and 4.7 degrees), so they describe other fields, as recorded by script 02.

## Headline result
No Gaia variable is recovered in any tier on either denominator. Primary: 0 of 8 sample-matched rows pass R_screen and 0 of 8 pass R_amp; all 8 are classifier AGN, and none has a Gaia period in the tables used, so R_period and R_fixedP are undefined (not zero) on the primary denominator. Expanded: 111 Gaia rows match the Roman master, 31 are searchable at deepvar coverage (at least 40 points and the frozen date/filter requirements), and 0 of those 31 pass any tier; the 95 percent Wilson upper limit is 11.0 percent. The other 80 master rows are unsearchable at that cadence (median 9 points per star over the 111), which is a coverage statement, not a recovery failure. Period-known rows: 15 in the cone, 4 in the master, 0 in the sample, 0 searchable; three of the four have 9 usable points and one has 35 points with fixed-period amplitude 0.023 and scramble fraction 0.52 (a null at the Gaia period). Every period-known recovery number in this entry is therefore a small-count limit, and the tables give counts where n is below 10.

Denominator decomposition (pm-ok cone rows, 190): 111 in the Roman master and 79 not in the master within 0.3 arcsec (outside the mosaic footprint, below the master linking limit, or spurious Gaia rows; not further decomposed). Of the 111 in the master, 8 are in the deepvar sample, 37 are outside the sample F158 range (mostly bright, F158 AB 15 to 17, including all 4 period-known master rows), and 66 fail other sample cuts (isolation, extent or coverage). The bright end matters: the deepvar AB at least 17 guard exists because brighter stars saturate, and the three period-known stars with 9 points are exactly that population.

## By class, period, amplitude and magnitude
Counts only where n is below 10, per the frozen rules. Expanded searchable (n=31) by classifier class: AGN 0/21 (95 percent upper 15.5 percent), SOLAR_LIKE 0/6, ECL 0/2, DSCT/GDOR/SXPHE 0/1, RS 0/1. Primary sample by class: AGN 0/8. By Gaia G magnitude (expanded searchable): G below 16: 0/7; 16 to 18: 0/3; 18 to 19: 0/2; 19 to 20: 0/6; 20 and fainter: 0/13 (upper 22.8 percent). By Roman master F158 AB: below 17: 0/10 (upper 27.8 percent); 17 to 18: 0/0; 18 to 19: 0/3; 19 to 20: 0/9; 20 and fainter: 0/9. By Gaia amplitude range_mag_g_fov: below 0.1 mag 0/7; 0.1 to 0.3: 0/3; 0.3 to 1: 0/21 (upper 15.5 percent); at least 1 mag: 0/0 searchable (the large-amplitude period-known rows are bright or outside the master). By Gaia period (cone rows): 15 period-known (0.027 to 23.6 d; 2 RR, 11 ECL-classified or eclipsing-table, the rest short-timescale without classifier class), of which 4 reach the master and none is recoverable at the frozen coverage, as listed row by row in tables.txt. The largest Roman amplitude among the 31 searchable expanded rows is 0.144, just below the frozen 0.15 cut, with median 0.017; five rows are at or above 0.10. No post-hoc threshold change was made to include them.

## Controls
Shifted positions (+10 arcsec in RA and separately in Dec, after propagation): zero matches to the deepvar sample under either shift (0 of 190 cone rows), and zero tier passes among the 5 (RA shift) and 8 (Dec shift) shifted matches to the master (1 of the 13 searchable). The all-sample baseline from the reused deepvar product is 0 screen passes in 2,649 searched stars, 3 with amplitude at least 0.15, and 770 with power at least 0.30, so a zero count on 8 or 31 matched rows is also consistent with the field baseline; the measurement is the denominator decomposition plus the upper limits, not a claim that Roman is blind to variables in general (deepvar injections, reused as context: sine semi-amplitude at least 0.20 recovered by the screen at 98.7 to 100 percent at all tested periods, amplitude 0.10 period-precise at 98 to 100 percent but never passing the strict screen, eclipses at 33 to 37 percent for depth 0.5). The single computable fixed-period scramble test (200 within-filter permutations) gives fraction 0.52 at or above the real amplitude, i.e. null, as expected for the zero result. Deepvar scrambles reused as context: 2,000 scrambles, 0 screen passes.

## What failed or was not checked
Pixel spot-check: the frozen trigger was recovered_any rows; there are none, so no Level-2 pixel check was run and no row in this entry is pixel-verified. The latent-image test likewise did not fire; the sample is AB at least 17 in F158 by construction in the primary census, and the expanded bright rows are reported as a separate magnitude stratum. COSMOS (1049) and EDFS (1062) were audited and not run: no deepvar-equivalent field-wide light-curve and Lomb-Scargle product exists on disk for those fields (wdvar and ucdvar target lists are candidate lists in other fields, verified above), and building new field light curves was out of scope. SIMBAD and VSX were not queried (the denominator here is the Gaia vari tables themselves; deepvar recorded both as not checked for its own search). Gaia period tables beyond the five frozen in the rules were not queried; rows whose only period lives in other tables (for example long-period variables) therefore count as period-missing. Nineteen cone rows without proper motions were excluded from matching and counted. The 79 cone rows not in the Roman master were not further decomposed into outside-footprint versus below-limit versus spurious. Query dates: Gaia TAP 2026-12-13 (canaries and cone, log in the work folder tables); on-disk gaia_source table dated 2026-12-11.

## Figures
findings/assets/roman-pfac-gaia-variable-recovery-census/denominator_flow.png: cone to proper-motion-available to master to sample to searchable counts. findings/assets/roman-pfac-gaia-variable-recovery-census/recovery_limits.png: zero recovery in every tier with Wilson 95 percent upper limits (headline figure). findings/assets/roman-pfac-gaia-variable-recovery-census/roman_vs_gaia_amp.png: Roman recomputed amplitude against Gaia G range for the 31 searchable expanded rows, with the frozen 0.15 amplitude cut.
