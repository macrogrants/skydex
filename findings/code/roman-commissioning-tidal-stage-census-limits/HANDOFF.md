# muse_tidalstage handoff (2026-12-12)

Status: COMPLETE pending coordinator review. Draft measurement entry
staged in a scratch checkout and offline-validated (see staging log in
the final report); no git/PR/publishing by the agent. PR741/muse_mergers
files were read-only throughout and are unedited.

## Novelty (checked first)
PR741 (muse_mergers) reported only clear_merger/disturbed/undisturbed/
artefact_blend counts and a disturbed+clear fraction (19/60 ranked vs
2/30 controls). No stage census (pre/coalescence/post) and no stage
fractions exist there (keyword + class-column inspection recorded in
RULES.md). PR746 jellyfish boundary respected (companions here are
pair/tidal morphology, never ram pressure).

## What was done
- RULES.md frozen 2026-12-12 before any stage classification and before
  rendering new stamps; amendment A1 (reporting only: Skydex
  table-origin dedupe + nearest-SIMBAD supplement) dated, with what had
  been seen.
- Sample (120): frozen ranked top-20/field (60) + equal-size controls
  (60 = 30 PR741 legacy seed 20261212 + 30 new seed 20261213, 2 arcsec
  exclusions). Parents verified read-only: 1049: 64,073; 1062: 90,041;
  1084: 217,586. New 30 stamps rendered OK (F158 1-3 visits, same L3
  procedure as muse_mergers, copied photlib, sequential).
- Two blind classifiers on all 120 (C_pix peaks/saddle/A from stamps;
  C_cat catalogue medians only), frozen adjudication with the legacy
  visual class; disagreements without a visual class are U.

## Results (see stages.csv / summary.txt in the bundle)
- Agreement: pooled 37.5%, kappa 0.15; S-only kappa 0.17; legacy-90
  kappa 0.12. Catalogue staging alone is unreliable on these parents.
- Ranked 60 final: S0 11, S1 11, S2 10, S3 2, X 26, U 0 (1084 ranked:
  19 X + 1 S0). Controls 60: S0 32, S1 3, S2 4, S3 0, X 3, U 18.
- Non-X/U: ranked (34) S0 32% S1 32% S2 29% S3 6%; controls (39)
  S0 82% S1 8% S2 10% S3 0%. Parent-scaled control estimates have wide
  Wilson intervals (per-field n=20); see summary.txt.
- PR741 positive control: all 3 clear mergers map to final S2 and are
  deduped (within 0.002 arcsec of TS-1062-39, TS-1062-32, TS-1084-04).
- Highlighted late-stage (S2/S3, nvis158>=2, non-PR741): 12 systems.
  SIMBAD (Antennae control OK, 1,020 rows): 1062 cones 0 rows; 1049
  cones return generic COSMOS2015 G/rG with nearest = the galaxy at
  0.05-0.22 arcsec, no interacting identification. Skydex: only
  table-origin rows of the PR741 entry (+1 dust-lane table row) - all
  12 are already in the PR741 inspected-sample table. NO new candidate
  is claimed in the entry (null-result/measurement draft).
- Planted: synthetic S0/S1/S2 20/20, S3 15/20 (5 to S2); rotated-copy
  disturbance moves 34/34 legacy S0 stamps out of S0 - C_pix is
  neighbour-sensitive (main S1/S2 contamination route).

## Draft
skydex/muse_tidalstage/roman-commissioning-tidal-stage-census-limits/
(entry + 3 webp cutouts + tables.txt), staged by
skydex/muse_tidalstage/stage_muse_tidalstage.sh: planted-bad-file
dry run exit 1 (grep test works), clean restage exit 0 with
16 files, 248,694 bytes, short_description 117 chars, cutouts
29-48 KB. Offline validator (check_finding.py --offline, minimal
scratch with only this finding, so internal dedup is vacuous there)
exit 0, all CLEAR with external catalogues SKIPPED; log in
work/muse_tidalstage/validator_offline.txt. Scratch removed after.

## Failures / not checked
- No human visual inspection of the 30 new control stamps (U = 30% of
  controls is reported, not eye-adjudicated).
- No redshifts (projections not excluded for pairs); NED/VizieR not
  checked (SIMBAD + Skydex only).
- Latent predecessor test not run: no highlighted system rests on a
  single visit (all nvis158>=2 by construction), stated in the entry.
- Load note: the classify step started at load 29.2 (between the
  <27-start and >=32-stop gates, short single step); all later compute
  steps were gated below 27.

Paths: code/muse_tidalstage/ (01,02,03,04,05,05b,06,photlib,run_all.sh),
work/muse_tidalstage/ (RULES.md, sample.csv, new_targets.csv, stamps/,
stages.csv, summary.txt, planted_*.csv/txt, highlighted.csv,
simbad_*.csv, skydex_*.csv, checks_log.txt, render_log.csv, HANDOFF.md),
skydex/muse_tidalstage/.
