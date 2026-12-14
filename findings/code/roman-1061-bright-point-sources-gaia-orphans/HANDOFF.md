# muse_1061orphan HANDOFF

Topic: Roman program 1061 (Abell 3128 field) bright sources with no Gaia
DR3 and no Gaia DR4 counterpart (PM-propagated, frozen radii). Bright
tier first (m158<=20 headline; 20-21.5 faint control stratum only).
Single visit per filter (span 0.282 d): no Roman PM possible, stated.
Dedup: romanredorphan = faint/red deep+LMC (disjoint); keporphanx PR1372
= Kepler tile (template adapted); gaiaorphans PR825 = deep fields.

Status 2026-12-13:
- RULES.md frozen before any Gaia matching (step-zero aggregates only).
  00_stepzero done on kurn: bright m158<=20 S/N>=10 ext<=0.5 parent = 1,985
  (stepzero.json). Gaia DR3/DR4 1061 cone caches (roman213excess,
  read-only reuse) fully enclose the footprint.
- Pipeline 01_match -> 02_select -> 03_latent -> 04_pixels (L3 F158+F062
  stamps) -> 03_cones (SIMBAD/NED, canaries; NED may fail -> NOT CHECKED)
  -> 03d_ned_retry -> 03b_skydex_dedupe -> 05_figs, then MANUAL pixel
  visual adjudication (pixel_visual.csv from viewed montages), then
  06_verdicts, 07_draft, staging, offline validator, planted test.
- Gates: 1 worker, wait while load>=40, never start >=48, nice/ionice,
  thread vars=1. Run host is kurn in the project tree (scripts developed
  in the Mac checkout and rsynced; kurn outputs are authoritative, small
  tables and figs rsynced back for viewing).

Next: run gated chain on kurn; view pixel montages; write
pixel_visual.csv; run 06/07; stage + validate offline; view figs.

UPDATE 2026-12-13 (first chain + chord-bug rerun):
- First full chain completed; diagnostic then found a chord-radius bug
  in 01_match.query() (np.radians applied to an already-radians angle;
  effective search radius 0.087" not 5"). Evidence: several buggy-run
  UNKNOWN rows have a DR4 catalogue source within 0.2 arcsec; matched
  parents pile at <=0.1 arcsec. Amendment A3 in RULES.md; chord fixed;
  buggy downstream archived in work/muse_1061orphan/buggy_run_chord/;
  chain rerunning from 01_match (run_all2.log).
- Fixed rates: bright orphans S1<=18: 2/858, S2 18-19: 17/508,
  S3 19-19.5: 78/283, S4 19.5-20: 226/336; faint 20-21.5: 1179/1361;
  shifted controls ~0 matches. Eligible 192, cap 40.
- Latent: Amendment A1 cache-column mapping (ra_psf etc.); outcomes
  PASS or NOT_RUN-NO-CACHE-ROW per finalist (ccd cache is varnative
  seeds). SIMBAD canary Amendment A2 (rows-returned criterion).
  NED unreachable from kurn (HTTP 502 proxy, then read timeouts;
  canary + retry logged) -> NED NOT CHECKED per row, honestly.
- After rerun: view NEW pixel montages, rewrite pixel_visual.csv
  (old one archived with buggy run), run 06_verdicts + 07_draft,
  stage dry-run + planted test + offline validator.

COMPLETE 2026-12-13/14 (rerun):
- New montages viewed (incl. zoomed crops): visual PASS 38, FAIL 2
  (rid485230 noise-dominated stamp; rid22539 coverage-edge stamp).
  Pixel metric PASS 40/40. Latent: PASS for finalists in the varnative
  cache, NOT_RUN-NO-CACHE-ROW otherwise, no SUSPECT in new finalists.
  SIMBAD: 0 identity hits (<2 arcsec) among 40 (8 neighbours 2-30 arcsec).
  NED: canary HTTP 502 + retry read-timeouts -> NED NOT CHECKED all rows
  (logged in cones_log.txt). Skydex: 0 matches within 10 arcsec
  (index commit 732db32, 865 findings). Dedupe vs roman213excess/
  varnative lists: min >=11 arcsec for all finalists.
- Verdicts: 38 UNKNOWN-PIXEL-PASS-SINGLEVISIT-NED-NOT-CHECKED (headline
  table in entry tables.txt), 2 PIXEL-FAIL. No class claimed.
- Entry roman-1061-bright-point-sources-gaia-orphans staged:
  21 files, 438,810 bytes, short_description 91 chars; planted-bad-file
  test trips (rc=1) and clean restage rc=0; offline validator exit 0
  (all CLEAR) on kurn scratch checkout. Figs viewed: rates, funnel,
  both pixel contact sheets.
- Coordinator: local check + live validator before any PR (wave-12
  rule: PR only for confirmed new finding). Scratch checkout under
  work/muse_1061orphan/scratch_skydex/ can be deleted.
