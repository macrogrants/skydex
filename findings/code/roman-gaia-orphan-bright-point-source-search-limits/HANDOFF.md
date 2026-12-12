# HANDOFF: muse_gaiaorphans (wave 5) — COMPLETE 2026-12-12

Cap honoured: 1 computing worker, load<26 gate before launches, nice/ionice,
thread vars=1 before numpy. Folders only: code/muse_gaiaorphans/,
work/muse_gaiaorphans/, skydex/muse_gaiaorphans/.

## Result (scoped limits entry drafted, coordinator decides publication)
- Samples (F158<=20, point-like): 1049: 3,372; 1062: 2,902; 1084: 14,100.
- Gaia DR3 via ESA TAP (gea.esac.esa.int, generic UA sky-gaiaorphans/1.0,
  sequential): controls PASS (0.1deg cone = 5 rows; 2arcsec round-trip = 1 row).
  Rows: COSMOS box 19,421; EDFS 31,059; PFAC 48,861 (incl. A1 repair strip
  RA266.5-267.5 — initial box truncated at 266.5, found from orphan clustering).
- Matching (1" on pm-propagated positions; 2-param at catalogue position;
  1-5" extended tier separate): matched 2,488/2,391/11,209; extended-only
  53/39/174; clean orphans 831/472/2,717 (total 4,020).
  Shifted +-60" controls: 3-6 / 3-4 / 27-38 matched per shift (0.1-0.3%).
- Triage (all 4,020): known-pm 9 (2 COSMOS PR533-list, 7 EDFS PR564-list;
  PR532 object F158 23.4 below cut, not in sample); likely-high-PM 3 (1084,
  pixel-FAIL mask edge/offset); transient-like-single-visit 889;
  artefact-spike-single-exposure 1,111 (A5; brightest orphan overall is one,
  COSMOS F158 16.02 nexp=1); faint-below-Gaia 411 (1049/1062 only, matched-
  calibrated predicted G>=21.5); unexplained 1,597 (brightest are pixel-
  verified very red stars at predicted G 20.7-21.5 — Gaia edge, not novel).
- Latent test: 1049/1062 top single-visit subset (19 sources, adapted
  21_latent_check.py, predecessor L4 cats via S3): ALL PASS (no AB<18 star
  same pixel; 1062 hits6 are the sources themselves at AB~19 in-sequence).
  1084 bulk: screened vs transients2 pop_sky latent catalogue (48,689 pos.):
  0 orphan matches <1". Full per-exposure predecessor test for 1084 bulk
  NOT done (stated in entry).
- Pixels: 56 top-subset L3 stamps rendered (photlib range reads, copied from
  muse_mergers); 42 OK, 14 NO_PANEL (cell search radius — not verified).
  Viewed: spike class confirmed (absent in coadd / 2px blobs); unexplained
  brightest are clean red stellar PSFs; 1084 apparent movers fail.
- Skydex match.py (index 901c0603): 0 matches for tested top positions.

## Draft
skydex/muse_gaiaorphans/roman-gaia-orphan-bright-point-source-search-limits/
entry + 4 PNGs + tables.txt; stage script
skydex/muse_gaiaorphans/stage_muse_gaiaorphans.sh (grep-before-sed;
planted-bad-file proof run 2026-12-12: exit 1 pre-sed, plant removed).
Scratch dry-run: 18 files, 269,387 bytes, short_description 118 chars;
offline validator CLEAR (dedup/viewer/code), exit 0. Default three-name
credit used in entry. No git/PRs by agent.

## Failures / not checked
- SIMBAD not queried for bulk orphans (pm lists + Skydex only).
- 1084 bulk latent predecessor test by S3 fetch not done (screen instead).
- 14/56 pixel stamps failed to render; 1084 stamp centres for some
  unexplained sources fall on mask edges (recorded, not verified).
- Two-parameter Gaia sources unpropagatable by construction (extended tier).
- Scripts: code/muse_gaiaorphans/01..08 + photlib.py (copied from
  muse_mergers) + run_all.sh. Outputs: work/muse_gaiaorphans/ (58 MB incl.
  cached Gaia CSVs, match/triage parquets, pixel PNGs, chain cache).
