# HANDOFF: muse_arcs (giant/gravitational arcs around known clusters)

Status: COMPLETE 2026-12-12. No cluster-arc candidate. Scoped limits draft
staged in skydex/muse_arcs/ (coordinator decides publication). RULES.md
frozen before any core pixel viewed; amendments A1 (recording set), A2/A3
(failed 1049 controls replaced; originals reported as failed).

## Numbers
- 19 clusters inspected (Abell 3128 primary 10-600", 18 others 10-180"),
  StageA ds4 full discs + StageB ds2 inner-90" cores, every panel viewed.
  Coverage-weighted annulus 794.2 of 821.4 arcmin^2 (worst [KLI2012]631 66%).
- 8 field control discs inspected identically (CTRL1049_1/2 are A3
  replacements, covA 0.97/0.72; CTRL1061_1 partial 0.49).
- Features: 2 recorded in cluster discs, 0 in controls, 0 candidates.
  FA3128-1 (52.7352,-52.4706): two thin strands wrapping catalogued BCG of
  background SPT-CL J0330-5228 (SIMBAD rvz 0.43969) projected on Abell 3128
  centre - galaxy-centred, REJECTED as Abell arc; possible BCG-scale lens
  in background cluster, referred to coordinator (out of scope, not PR580).
  F1062-1 (58.2023,-49.4695, r72"): bright red group + tidal wisp, F062
  zoom panel uncovered -> tidal/merger, colour unmeasured.
  FA3128-2: no feature at zoom. C1084-1 (control): ordinary edge-on galaxy.
- Orientation: recorded taus 15deg, 20deg (both tangential); binomial vs
  p=1/3 p=0.111, n=2 (not significant); controls 0 features.
- SIMBAD Harvard TAP control 348 rows OK. Skydex index aa978173: PR580
  control returns only PR580 entry (exclusion verified); FA3128-1 one
  table-row match 10.9"; F1062-1/C1084-1 none within 30".
- Latent: L3 multi-exposure coadds, single-date test not applicable
  (stated in entry); no single-visit claim.

## Draft
skydex/muse_arcs/roman-commissioning-gravitational-arc-search-limits/ +
stage_muse_arcs.sh. Generator code/muse_arcs/06_make_entry.py (tables.txt
bundle). Scratch dry-run (copy of skydex_repo in /tmp): staged 16 files,
162,053 bytes, short_description 105 chars, images 24/39 KB; planted-bad-file
proof PASS (grep found the planted local-path string in staged tables,
exit 1; clean restage exit 0, grep-before-sed order); offline validator
exit 0 (MATCH_FOUND advisory = shared program identifiers only, expected).
Log: work/muse_arcs/validator_offline.log. NOT published (coordinator decides).

## Failed / not checked
- Original CTRL1049_1/2 and A2 replacements: failed controls (chosen-visit
  footprints cover 0.05-16% of discs; hint cells cover 8%/2% of cell).
  Replaced per A3 by coverage-screened centres (finite-fraction only).
- NED/COWLS/lenscat: not queried. Pixel aperture colours: catalogue only
  (no candidate arose). SIMBAD cone for C1084-1 returned empty (not checked).
- Faint arcs below overview stretch, arcs in uncovered wedges, <10" central
  zone (recorded class, never candidates): not excluded.
- Centre ambiguity: Abell alias centre ~365" away checked for FA3128-1
  (classification unchanged); wave-1 peak vs SIMBAD centres differ by
  8-157" for others (frozen centres used throughout).

## Key files
work/muse_arcs/{RULES.md,HANDOFF.md,inspection_notes.md,
results/{features,simbad_*,annulus_medians,orientation_summary,zoom_log,
rendered_*,controls_*}.csv,figs/{stageA,stageB,zoom}/}
code/muse_arcs/{00_simbad_clusters,01_render,01c_pick_controls,02_catalogue,
03_zoom,04_checks,05_features,06_make_entry,l3io,run_all.sh}
Retained footprint ~90 MB (panels + zooms; no L3 data retained).
