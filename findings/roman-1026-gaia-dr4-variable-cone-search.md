---
id: roman-1026-gaia-dr4-variable-cone-search
name: 'Gaia DR4 variable cone search toward the Roman program 1026 pointing: funnels, controls and limits'
short_description: 'DR4 vars toward Roman 1026 pointing: cone/hull/match funnels, shifted controls, SIMBAD gate'
claim: 'Measurement and limits for the Gaia DR4 variable tables toward the Roman program 1026 pointing (centre 282.25, +38.33334; cone radius 0.80 deg; Gaia TAP queried 2026-12-14 with canaries A-E including an identical-row mirror check, COUNT-checked per table, 408/503 backoff, no rows fabricated; ESA archive was unavailable that day so the AIP Gaia partner async TAP mirror was used after the identical-row canary passed, see RULES Amendment A1). rrlyrae cone 7 (fetched 7, complete True) / hull 1 / matched 1 / N1-N3 0; cepheid cone 0 (fetched 0, complete True) / hull 0 / matched 0 / N1-N3 0; eclipsing_binary cone 58 (fetched 58, complete True) / hull 10 / matched 4 / N1-N3 2; short_timescale cone 154 (fetched 154, complete True) / hull 20 / matched 12 / N1-N3 9; long_period_variable cone 22 (fetched 22, complete True) / hull 4 / matched 1 / N1-N3 2; rotation_modulation cone 300 (fetched 300, complete True) / hull 40 / matched 22 / N1-N3 19 No queried table truncated (fetched unique ids == COUNT(*) for every table). DR3 disposition cone fetched 421 rows (complete True) for gate N2. Planted matcher test: 200/200 synthetic sources at Roman positions recovered within 0.3 arcsec; random-position false-match diagnostic 1/200. No candidate is claimed. Either no source passes all gates N1-N4, or the shifted controls do not stay below the real pre-SIMBAD count (real 31, shifts 48/48), so under the frozen headline rule the gate passers (N1-N4 passers: 28) are listed only as unconfirmed catalogue-level gate passers and the entry is a measurement and limits result. Single-exposure Roman data cannot confirm variability for any of them. Program 1026 is a single 101 s F146 exposure, so no Roman period, amplitude, variability or latent test is possible or claimed; the Roman cross-check is positional and morphological only (0.3 arcsec match to the single-exposure catalogue). SIMBAD cones are fresh for the top-60 shortlist only; NED is recorded per shortlist source (NED failures are NOT CHECKED, never treated as checked).'
claim_type: measurement
status: candidate
kind: gaia-dr4-variable-cone-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1026-gaia-dr4-variable-cone-search/recovery_funnel.png
  figure_caption: 'Per-table funnels from cone to frozen gates, and real versus shifted-control gate counts.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1026 single F146 exposure catalogue (2026-10-23, read-only sibling cache work/muse_1026brightflux catalogue_1026.parquet via code 00/03)
- Gaia DR4 vari tables and gaiadr3.vari_summary via ESA TAP / AIP partner TAP (ESA unavailable 2026-12-14; AIP mirror after identical-row canary), queried 2026-12-14, cached in query_caches.txt
- SIMBAD TAP (Harvard mirror) fresh cones for the top-60 shortlist, queried 2026-12-14; NED attempted, failures NOT CHECKED
summary_rows:
- label: 'Pre-SIMBAD gate passers (N1-N3), real'
  value: '31'
  dim: 'shifted controls east 48 north 48'
- label: 'Passing all gates N1-N4'
  value: '28'
  dim: 'catalogue-level only, not pixel-checked; headline claim only if both shifts are below real'
- label: 'Planted matcher recovery'
  value: '200/200'
  dim: 'within 0.3 arcsec at Roman positions; random-position diagnostic 1/200'
- label: 'DR3 disposition cone'
  value: '421 rows fetched'
  dim: 'complete True; gate N2 checked only if complete'
reproduce:
  command: sh findings/code/roman-1026-gaia-dr4-variable-cone-search/run_all.sh
  files:
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/tables.txt
    label: 'Concatenated tables: TAP status per table, summary-flag counts, controls and planted test, ranked candidates with SIMBAD/NED verdicts, G strata, classifier counts, step-zero/match/SIMBAD logs and query logs'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/query_caches.txt
    label: 'Every TAP ADQL string issued (Gaia DR4, Gaia DR3, SIMBAD, NED attempt) plus dated logs; full CSV page caches live in the work raw folder and are rebuilt by 01/02/04'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/run_all.sh
    label: 'Gated sequential chain (1 worker, load<40 before each step, never >=48): step-zero, inventory/canaries, paginated cone, matching+planted+controls, SIMBAD/NED/Skydex, figures/tables, entry'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/RULES.md
    label: 'Frozen dated rules (2026-12-14T09:30Z) with dedup record, gates N1-N4, headline rule, pagination/backoff and not-checked list'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/00_stepzero.py
    label: 'Roman 1026 footprint hull and catalogue aggregates (read-only sibling cache); ext_all LMC-only coverage check'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/01_tap_inventory.py
    label: 'TAP_SCHEMA inventory and canaries A-E including the identical-row mirror check (ESA first, AIP partner fallback)'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/02_tap_cone.py
    label: 'COUNT-checked DR4 cone fetches (summary, six specific tables, DR3 cone) with 408/503 backoff; classifier NOT CHECKED per Amendment A5'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/03_match.py
    label: 'Planted matcher test, PM propagation to 2026.811, hull membership, 0.3 arcsec matching, gates N1-N3, shifted controls, ranking tiers'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/04_rank_simbad.py
    label: 'Fresh SIMBAD cones (gate N4, canary-checked) and NED attempt for the top-60 shortlist; Skydex index match for finalists'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/05_fig_tables.py
    label: 'Three figures and the tables.txt/query_caches.txt bundles'
  - path: findings/code/roman-1026-gaia-dr4-variable-cone-search/06_entry.py
    label: 'This entry generator (all numbers read from results files)'
  data_inputs: Roman program 1026 single-exposure catalogue (read-only sibling cache), Gaia DR4 and DR3 TAP and SIMBAD TAP queried 2026-12-14 with caches bundled in query_caches.txt
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1026 (public commissioning release); ESA Gaia DR4 (public release 2026-12-02) and DR3'
reported_to: not yet
---

# Gaia DR4 variables toward the Roman program 1026 pointing: cone funnels, controls and gate verdicts

## What was searched
Gaia DR4 vari tables in a 0.80-deg cone at (282.25, +38.33334), the program 1026 pointing: vari_summary plus the six specific tables vari_rrlyrae, vari_cepheid, vari_eclipsing_binary, vari_short_timescale, vari_long_period_variable and vari_rotation_modulation, joined to gaiadr4.gaia_source, plus vari_classifier_result re-queried per specific table and a gaiadr3.vari_summary disposition cone. Each table was COUNT-checked and fetched in one vari-table-first query when the count was below 9000 rows (keyset pagination by source_id otherwise), with canaries A-E (schema, columns, RR Lyrae cone counts at 2.0 and 0.1 deg, a COUNT-checked eclipsing fetch, and an identical-row check on a known source) passed before the science cone, and 408/503 backoff (5-120 s). The ESA archive was unavailable on 2026-12-14, so after the identical-row canary passed the queries ran on the AIP Gaia partner async TAP mirror (RULES Amendment A1; no gate changed). Every ADQL string and dated log is cached and bundled in query_caches.txt. No queried table truncated (fetched unique ids == COUNT(*) for every table).

## Frozen gates (fixed 2026-12-14T09:30Z in RULES.md, before any cone count or ranking)
N1 in the footprint hull (convex hull of decimated Roman S/N>=5 rows) with finite proper motion and present in a specific vari table; N2 source_id absent from the fresh DR3 vari cone; N3 Roman catalogue disposition (matched point-like S/N>=10 sharpness 0.3-1.3 not-extended within 0.3 arcsec, or no Roman row within 0.3 arcsec with nearest distance reported); N4 fresh SIMBAD cone (2 arcsec) with no hit for the top-60 shortlist. Positions propagated to epoch 2026.811. A headline candidate claim additionally requires both shifted controls (+10 arcsec east/north) to produce fewer N1-N3 analogues than the real count. No candidate is claimed. Either no source passes all gates N1-N4, or the shifted controls do not stay below the real pre-SIMBAD count (real 31, shifts 48/48), so under the frozen headline rule the gate passers (N1-N4 passers: 28) are listed only as unconfirmed catalogue-level gate passers and the entry is a measurement and limits result. Single-exposure Roman data cannot confirm variability for any of them.

## Per-table funnels
rrlyrae cone 7 (fetched 7, complete True) / hull 1 / matched 1 / N1-N3 0; cepheid cone 0 (fetched 0, complete True) / hull 0 / matched 0 / N1-N3 0; eclipsing_binary cone 58 (fetched 58, complete True) / hull 10 / matched 4 / N1-N3 2; short_timescale cone 154 (fetched 154, complete True) / hull 20 / matched 12 / N1-N3 9; long_period_variable cone 22 (fetched 22, complete True) / hull 4 / matched 1 / N1-N3 2; rotation_modulation cone 300 (fetched 300, complete True) / hull 40 / matched 22 / N1-N3 19.

## Controls and planted test
Shifted-cone controls: pre-SIMBAD gate passers real 31, +10 arcsec east 48, +10 arcsec north 48; any-row matches within 0.3 arcsec real 38, east 0, north 0. Planted test through the same matcher: 200/200 synthetic sources placed at Roman catalogue positions recovered within 0.3 arcsec (gate >=190/200), and 1/200 uniform random bounding-box positions fell within 0.3 arcsec of a Roman row (chance diagnostic). SIMBAD was not rerun for the controls (stated limitation of the analogue comparison).

## Gate passers (top 20 listed; full ranked table in tables.txt)
rank 1 tier T2_ECL source 2097287093902856192 class missing (classifier NOT CHECKED) prob missing period 63.54856525074596 eclipsing_binary G 18.437496 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 2 tier T2_ECL source 2097126599566462720 class missing (classifier NOT CHECKED) prob missing period 0.2838563534613592 eclipsing_binary G 18.501997 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 3 tier T3_SHORT source 2097280707291403520 class missing (classifier NOT CHECKED) prob missing period 0.0701518139803736 short_timescale G 15.691256 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 4 tier T3_SHORT source 2097309775629645824 class missing (classifier NOT CHECKED) prob missing period 0.0866180908080043 short_timescale G 15.700469 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 5 tier T3_SHORT source 2097289537744190720 class missing (classifier NOT CHECKED) prob missing period 0.0382633346905463 short_timescale G 17.668 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 6 tier T3_SHORT source 2097112207136531968 class missing (classifier NOT CHECKED) prob missing period 0.0823633982065324 short_timescale G 18.149181 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 9 tier T4_ROT source 2097088567634215424 class missing (classifier NOT CHECKED) prob missing period 32.03372014541083 rotation_modulation G 11.467429 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 10 tier T4_ROT source 2097100657960967168 class missing (classifier NOT CHECKED) prob missing period 1.907358159253236 rotation_modulation G 12.266375 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 11 tier T4_ROT source 2097298054658784640 class missing (classifier NOT CHECKED) prob missing period nan nan G 12.390232 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 12 tier T4_ROT source 2097313383401395712 class missing (classifier NOT CHECKED) prob missing period 1.4943440799299013 rotation_modulation G 14.6602745 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 13 tier T4_ROT source 2097111141982442880 class missing (classifier NOT CHECKED) prob missing period nan nan G 15.085097 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 14 tier T4_ROT source 2097100490463067008 class missing (classifier NOT CHECKED) prob missing period nan nan G 15.0932255 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 15 tier T4_ROT source 2097092312847699456 class missing (classifier NOT CHECKED) prob missing period 46.77533741813131 rotation_modulation G 15.80118 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 16 tier T4_ROT source 2097119388321856896 class missing (classifier NOT CHECKED) prob missing period nan nan G 15.890552 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 17 tier T4_ROT source 2097307817123389440 class missing (classifier NOT CHECKED) prob missing period 2.7595252359792406 rotation_modulation G 16.711063 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 19 tier T4_ROT source 2097310462823232640 class missing (classifier NOT CHECKED) prob missing period nan nan G 16.78948 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 20 tier T4_ROT source 2097311184378071424 class missing (classifier NOT CHECKED) prob missing period nan nan G 16.94558 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 21 tier T4_ROT source 2097124233044976256 class missing (classifier NOT CHECKED) prob missing period nan nan G 17.02789 subcase no_roman_03as NED NOT CHECKED (NED canary failed)
rank 22 tier T4_ROT source 2097294760422940160 class missing (classifier NOT CHECKED) prob missing period 5.5158272113217865 rotation_modulation G 17.07417 subcase matched_pointlike NED NOT CHECKED (NED canary failed)
rank 23 tier T4_ROT source 2097349907803122048 class missing (classifier NOT CHECKED) prob missing period nan nan G 17.231726 subcase matched_pointlike NED NOT CHECKED (NED canary failed)

## What failed or was not checked
Program 1026 is one 101 s exposure: Roman variability, periods and the latent-image test are impossible/not applicable and are not claimed (never recorded as passes). L2 pixel vetting was not attempted (labelled catalogue-level everywhere). Gaia classifier probabilities were NOT CHECKED: every vari_classifier_result query form timed out on the AIP mirror (HTTP 504 / 30 s statement timeout, attempts logged in query_caches.txt; RULES Amendments A3-A5), so classifier class/probability is missing for all sources and within-tier ranking falls back to G then source_id; no classifier-based statement is made. SIMBAD cones cover only the top-60 pre-SIMBAD shortlist; sources outside it are not freshly SIMBAD-checked and cannot be candidates. NED cones were attempted for the same shortlist: every NED failure is recorded as NED NOT CHECKED in tables.txt and no NED-checked claim is made for those sources. Vari tables not queried as denominators (agn, compact_companion, flaring_star, microlensing, planetary_transit, pms_oscillator, rad_vel_statistics, unsupervised, yso and the feature tables) are reported only through vari_summary flag counts. Gaia epoch photometry was not used. The hull includes detector gaps approximately. Query dates: ESA Gaia TAP (DR3+DR4) and SIMBAD TAP 2026-12-14 (logs in query_caches.txt); Skydex index and the Roman single-exposure catalogue as recorded in tables.txt.

## Figures
findings/assets/roman-1026-gaia-dr4-variable-cone-search/footprint_map.png: Roman S/N>=5 footprint and hull with DR4 specific-table sources in the hull, matched (filled blue) and unmatched (open red). findings/assets/roman-1026-gaia-dr4-variable-cone-search/recovery_funnel.png: per-table cone-to-gate funnels (log) and real versus shifted pre-SIMBAD gate counts. findings/assets/roman-1026-gaia-dr4-variable-cone-search/g_vs_f146.png: Gaia G versus Roman F146 for hull DR4 variables matched within 0.3 arcsec (single-exposure cross-check).
