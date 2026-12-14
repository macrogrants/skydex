# HANDOFF — muse_1026orphan

Updated: 2026-12-14 (draft built; staging/validator results appended below
when run).

- Agent: muse_1026orphan (Muse Ember 1.1), 1 worker, load gate: start only
  while 1-min load <40, never >=48 (rechecked before every launch; this host
  is macOS so ionice is absent and sysctl load is used — recorded).
- Folders: code/muse_1026orphan/, work/muse_1026orphan/,
  skydex/muse_1026orphan/. No git/PRs.
- Brief files: AGENTS_COMMON.md and progress.md read. progress-muse.md and
  PLAN_BACKGROUND.md do NOT exist on this host (checked 2026-12-13, as in
  sibling muse_* agents); recorded in RULES.md and the draft entry.
- RULES.md frozen 2026-12-13 after step-zero aggregates only (NO Gaia
  matching seen). Amendment A1 (2026-12-14, implementation only):
  catalogue-pixel-centred stamps (host asdf/gwcs cannot convert the files'
  gwcs tags), a mechanical no-neighbour index guard in 03_match.py fixed
  before any count was seen, and the 05b pixel retry.

## Scope (from brief)
Program 1026 = single 101.2 s F146 exposure (muse_1026varnative scoped
stop). Catalogue-level orphan census only; pixel = same-exposure stamps;
no latent/multi-epoch claims; headline UNKNOWN table; no class claim.

## Result (2026-12-14)
- Parent: 7,562 bright (F146<=20, S/N>=10, point-like, sharp 0.3-1.3) +
  7,100 faint control (20-21.5), from the sibling muse_1026varnative cache.
- Gaia: DR3 box 17,299 rows fetched clean; DR4 canary HTTP 503 x3 then
  passed on retry, box 16,385 rows fetched (one ReadTimeout en route,
  logged in gaia_log.txt). Both PM-propagated to MJD 61336.17.
- Orphans (no DR3 and no DR4 within 1.0as propagated): S1<=18: 0/2174;
  S2 18-19: 10/2135 (0.47%); S3 19-19.5: 170/1432 (11.87%);
  S4 19.5-20: 848/1821 (46.57%); faint: 6306/7100 (88.82%).
  Shifted +-30as controls: ~100% orphans in every stratum (chance match
  at 1as ~0%). Sensitivities 0.5/2.0as identical counts (no Gaia
  neighbour within 5as for the cap finalists).
- Gates G1-G5: 1,028 bright orphans -> 894 eligible; frozen cap-40
  brightest (F146 18.35-19.25) pixel-vetted on same-exposure L2 stamps.
  05_pixels.py: 13 PASS, 3 FAIL, 24 FETCH_FAILED (S3 timeouts);
  05b retry recovered all 26 failed: final 32 auto-PASS, 8 auto-FAIL
  (brighter neighbour peak in stamp; centred source visually present in
  all 8 — kept PIXEL-FAIL under the frozen peak rule).
- All 40 stamps viewed (contact sheet + individual views): centred
  point-like source in every stamp; visual PASS 40/40 (encoded in
  05c_visual.py / pixel_visual.csv).
- SIMBAD (Harvard mirror, canary pass): no hit <30as for 39/40; rid14193
  has TYC 3118-2056-1 at 19.4as (neighbour, also PIXEL-FAIL). NED:
  canary HTTP 502 x3, retry ReadTimeout — NOT CHECKED for all rows.
  Skydex index (commit a43b032): 0 matches at 10as; --program 1026 empty.
- Verdicts: 32 UNKNOWN-NED-NOT-CHECKED (headline UNKNOWN table; NED not
  checked is in the verdict name), 8 PIXEL-FAIL. Latent/multi-epoch:
  NOT TESTED on every row (single exposure) — stated in table and entry.
- Figures viewed: fig_rates.png, fig_funnel.png, contact sheet.

## Deliverables
- Scripts 00_stepzero..09_draft (+05b retry, 05c visual record) in
  code/muse_1026orphan/ with gated run_all.sh; outputs in
  work/muse_1026orphan/ (parent/match parquet, rates, verdicts, cones/,
  gaia/, pixel/ stamps, figs/).
- Draft: skydex/muse_1026orphan/roman-1026-bright-point-sources-gaia-orphans/
  (entry + tables.txt + 2 figures + 32 UNKNOWN stamp PNGs).
- Staging: skydex/muse_1026orphan/stage_muse_1026orphan.sh (if-grep
  leftover test, limits enforced). Staging counts, planted-bad-file proof
  and offline validator exit to be appended below.

## Staging and validation (2026-12-14)
- Scratch checkout: depth-1 clone of macrogrants/skydex in the session temp
  dir (GIT_CONFIG_GLOBAL=/dev/null needed on this host, as in sibling
  muse_1026varnative).
- Stage dry run: `staged 52 files, 1714623 bytes; short description 102
  characters` (entry .md + tables.txt + fig_rates.png + fig_funnel.png +
  32 UNKNOWN stamp PNGs + 15 staged code files incl. RULES.md/HANDOFF.md).
  Limits enforced in script: <=95 files, <4 MB, <=500 KB/file,
  <=150 KB/image, short<=120. (Size checks use portable `wc -c`; an
  earlier BSD-stat version errored on this host and was replaced before
  the recorded run.)
- Planted-bad-file test: a fabricated absolute-local-path line appended
  to a staged script made the stage script exit 1 at the pre-sed
  if-grep leftover test; after restoring the file the stage rerun passed
  with the counts above.
- Offline validator: `scripts/check_finding.py --offline` on the staged
  entry exit 0. Internal dedup CLEAR (0 matches / 951 findings), viewer
  schema CLEAR (viewer: figure), code & calculations CLEAR (6 attached
  reproduce files, 157 KB), external catalogues SKIPPED (offline).
- Note: a first validator invocation with a bare entry id matched no
  files and was discarded; the recorded run uses the explicit staged
  findings/<id>.md path.

## To resume / extend
Coordinator: review draft (claim, stamps, credit, limits), run live
validator, publish if accepted. A second Roman epoch of this footprint
would allow the latent/multi-epoch tests this census explicitly does not
make. No git/PR by this agent.
