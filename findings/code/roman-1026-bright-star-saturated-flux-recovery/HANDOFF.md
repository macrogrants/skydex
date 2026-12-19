# HANDOFF — muse_1026brightflux

Updated: 2026-12-13 (measurement complete; staging/validator below).

- Agent: muse_1026brightflux (Muse Ember 1.1), own folders
  code/muse_1026brightflux/, work/muse_1026brightflux/,
  skydex/muse_1026brightflux/. No git/PRs.
- Gates: 1 worker; start only while 1-min load <40, never >=48
  (run_all.sh gate()). Load during the run stayed ~4-15.
- Brief files: AGENTS_COMMON.md read. progress-muse.md and
  PLAN_BACKGROUND.md do NOT exist on this host (glob-checked 2026-12-13,
  as in sibling muse_* agents); recorded in RULES.md and the entry.
- RULES.md frozen 2026-12-13 before any Gaia query / L2 photometry /
  flux ratio; amendments A1 (DQ cache in copied calcut), A2 (M-band
  stratified subsample cap, counts only), A3 (displaced-control
  correction to bright catalogue rows), A4 (re-centring B/M on the Gaia
  polynomial projection after stamp QA showed catalogue centroids of
  saturated stars offset a median 12.9 px; v1 measurements superseded
  and retained as *_v1.csv in work results).
- Single epoch: 1026 = one 101.19905 s F146 exposure
  r0102601001001001001_0001 (2026-10-23T04:04:01-04:05:45 UTC). This is a
  single-epoch measurement entry; no variability claim anywhere.
- House credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
  out by Muse Ember 1.1 (AI agent) on the public products".

## Result (frozen gates, re-centred v2 measurements)
- Gaia DR4 cone 0.80 deg (Sirius canary PASS): 39,672 rows G<20; 497 with
  G<13, 66 inside the 1026 footprint; 65 measured on L2 (1 edge-excluded,
  projected centre off-detector). Catalogue rebuilt: 160,795 rows.
- Unsaturated controls: 141 measured on L2 (all 141 pass the DQ cut and
  enter the fit; 133 kept after clipping). Quadratic (F146_R30 - G) vs
  BP-RP: scatter 0.042 mag, median ratio 0.997, 0/141 below 0.80.
  Prediction validity gate (scatter <=0.06, median in [0.97,1.03]): PASS.
  aper16 cross-check scatter 0.033 mag. Even/odd-detector split fits in
  tables.txt.
- Bright B: all 65 measured stars have R30 recovery <0.80 (median ratio
  by predicted bin: 0.076 at pred 8-9 rising to 0.17 at pred 13).
  61 pass ALL frozen outlier gates and are tabled in the entry; 4 fail
  gate_i (isolation/colour) and/or gate_vii (bright neighbour <7.2").
  Per-gate counts: i 61/65, ii 65/65, iii 65/65, iv 65/65, v 65/65,
  vii 63/65, vi PASS. R30 ratios of outliers: 0.068-0.24; R65 ratios
  only slightly higher (bleed largely beyond 7.2" / in the annulus).
- Mid band M (727 in footprint; 177 measured of the A2 stratified
  subsample + 2 edge-excluded): median ratio ~0.20 at pred 13, 0.34 at
  pred 15, 1.01 at pred 16 - transition at predicted F146 ~16.
- Controls: planted test PASS (clean 1.000 at R30; saturated synthetic
  0.663, F65/F12 1.68); displaced +60" Gaia bright positions match 1/66
  bright-catalogue rows (real: 51); shifted-pixel L2 apertures median
  ratio 1.1e-05 over 117 placements (max 0.37, one placement on a
  neighbour; full list in work results).
- Skydex --program 1026: no rows (index commit a43b032).
- Figure viewed by the agent (fig_main.png and the staged webp): ratio
  vs predicted panel, growth panel, and 12 centred outlier stamps all
  legible and as captioned. An earlier catalogue-centred figure showed
  offset apertures and triggered Amendment A4; it is not used.

## Not checked / not run (recorded, never as passes)
- SIMBAD and Gaia DR4 vari_summary per-outlier dispositions: not queried
  (known Gaia sources; detector measurement, no new object). Gaia
  variability flags only kept flagged stars out of the control fit.
- Second epoch / other programs / trail-masked large apertures: out of
  task scope; stated as open questions in the entry.

## Deliverables
- code/muse_1026brightflux/: 00_gaia.py, 01_plantedtest.py,
  02_l2growth.py, 02b_retry.py, 02c_remeasure.py, 03_ratios.py,
  04_fig_entry.py, growthlib.py, calcut.py + common.py (copies from
  code/lmc, Amendment A1), run_all.sh (gated chain).
- Draft: skydex/muse_1026brightflux/roman-1026-bright-star-saturated-flux-recovery/
  (entry .md with claim:/reproduce: complete, saturation_recovery.webp
  128,976 B viewed, tables.txt 56,547 B bundle).
- Staging: skydex/muse_1026brightflux/stage_muse_1026brightflux.sh.

## Staging and validation (2026-12-13)
- Scratch checkout: depth-1 clone of macrogrants/skydex in the session
  temp dir (GIT_CONFIG_GLOBAL=/dev/null needed on this host, as in the
  sibling entries).
- Stage dry run: `staged 16 files, 315434 bytes; short description 96
  characters` (entry .md 27,921 B + saturation_recovery.webp 128,976 B +
  14 code files incl. RULES.md/HANDOFF.md/tables.txt 56,547 B). Limits
  enforced in the stage script: <=95 files, <4 MB total, <=500 KB/file,
  <=150 KB/image, short_description <=120.
- Planted-bad-file test: a fabricated absolute-local-path line appended
  to the source 00_gaia.py made the stage script exit 1 at the pre-sed
  if-grep leftover test; after restoring the file the stage rerun passed
  with the counts above.
- Offline validator: `scripts/check_finding.py --offline` on the staged
  entry+figure+tables exit 0. Internal dedup CLEAR (0 matches / 951
  findings), viewer schema CLEAR (1 series, 65 points), code &
  calculations CLEAR (15 files, 281 KB), external catalogues SKIPPED.
  First run failed only on invalid YAML in short_description (unquoted
  colon); text shortened and revalidated to exit 0.
- Figure viewed by the agent (fig_main.png / staged webp): ratio panel,
  growth panel and 12 centred outlier stamps legible and as captioned.

## To resume / extend
A saturation-versus-exposure-time curve from other programs, or wider
stamps measuring flux beyond R65 in the bleed trails, would extend this
single-exposure measurement. Coordinator: review draft, run live
validator, publish if accepted. No git/PR by this agent.
