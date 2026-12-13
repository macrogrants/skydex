# HANDOFF: muse_intragroupstars (resolved intragroup stars)

Status: COMPLETE 2026-12-13. Limits entry drafted, staged, offline-validated;
NOT published (coordinator decides). No excess fraction claimed: 0 PASS in
every tier (all/blue/mid/red), so the frozen >=2-or-primary claim rule is not
met anywhere.

## Rules
work/muse_intragroupstars/RULES.md frozen 2026-12-13 ~14:10 UTC, BEFORE any
cluster count (calibration only: morphology match 100%, point-cut pass
0.148-0.394, colour loci, semimajor percentiles). No amendments. Skydex index
718a119b (2026-12-13): match.py --csv at 19 centres r=60" -> prior ICL/arcs/
BCG/jellyfish entries only; no intragroup-star entry.

## Measurement
19 ICL-frozen clusters (Abell 3128/1061 primary + 14x1049, 1x1062, 3x1084).
Point-like sample: sample2 joined to cached F158 morphology (highz;
catraw/1061), GC cuts (is_extended F, r50<=0.22, |sharp|<=2, ell<=0.5,
nn>=0.8), sn158>=8, snshort>=5, 20<=m158<=26.5. Galaxy masking:
is_extended discs clamp(4*semimajor,1.5,12) arcsec. Primary aperture 30-180"
(Abell 60-360) vs annulus (320-450; Abell 550-700) scaled by usable
(covered, unmasked) grid area (4" grid, covered = merged source within 20"),
8 offsets at 360"/560", errors = offset-excess scatter (ICL method).
Tiers: F062 blue<0.7/mid0.7-1.8/red>1.8; F106 (1084) <0.25/0.25-0.60/>0.60.
Counts spot-verified by direct recount (123, Abell: exact match).

## Results (results/summary_tiers.csv, profiles_tiers.csv)
- PASS = 0/19 in all 4 tiers. Largest valid all-tier: [KLI2012] 123
  +749 counts, 2.49 sigma scatter (blue 2.57), frac_exc 0.67 — fails 3 sigma;
  offsets -426..+364; broad profile. Not claimed.
- Abell 3128 all: +103 counts, 0.78 sigma, f95 0.217 (aperture coverage 0.51).
- All-tier z_scatter range -2.68..+2.49; 8/19 f95>1 (uninformative, offset
  scatter median 280 counts in 1049 vs 56 in 1084).
- Coverage failures: [KLI2012] 631 (annulus cov 0.32, 2 valid offsets) and
  1062 NAME RRB2014 (annulus cov 0.43, 3 offsets) real-invalid;
  HIROCS only 3 valid offsets. Their limits are provenance-only in entry.
- Injections (123 offset clumps x3 sizes, catalogue-level): all-tier median
  recovery 0.70 (N=20) / 0.72 (50) / 0.74 (150) — usable-area acceptance only;
  no completeness/point-cut claim for real faint stars (stated limit).

## Draft
skydex/muse_intragroupstars/roman-commissioning-intragroup-star-search-limits/
+ stage_muse_intragroupstars.sh. Scratch dry-run: 15 files, 452,965 bytes,
short desc 112 chars, images <=150 KB. Planted-bad-file proof PASS (exit 1,
planted local-path string in staged tables.txt; restored, restaged clean).
Offline validator exit 0 (scratch; receipt-only output). Credit: Muse Ember
1.1 wording per task (found_by/measured_by with Muse Ember 1.1 (AI agent)).

## Failed / not checked
- Pixel checks/injections: none (no individual source claimed; measurement entry).
- Faint-end point-cut completeness: not measured (stated sensitivity limit).
- Short-filter morphology: not cut on (F158 morphology only).
- Galaxy outskirts beyond clamp masks; diffraction spikes: not modelled
  (controls bound empirically only).
- Redshifts for matched clusters: not measured. NED etc.: not re-queried.

## Key files
code/muse_intragroupstars/{igs_lib,01_calibrate,02_build_sample,03_counts,
04_inject,05_figs_tables,06_make_entry}.py + run_all.sh;
work/muse_intragroupstars/{RULES,HANDOFF}.md, results/{summary_tiers,
profiles_tiers,injections,centres19,skydex_match60,calibration,tables}.csv/txt,
figs/{aperture_excess,radial_profiles,injection_recovery}.png, sample/.
