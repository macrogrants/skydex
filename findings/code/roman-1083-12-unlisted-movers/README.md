# Roman program 1083: 12 moving-object candidates not previously on Skydex

Entry: findings/roman-1083-12-unlisted-movers.md. Everything in the entry comes from the tables here.

## What rebuilds from this folder (no Roman download needed)
```
python3 known_object_check.py                      # inputs/ -> crosschecks_known.csv
python3 skydex_crossmatch.py --repo /path/to/skydex  # inputs/detections.csv + a clone of macrogrants/skydex -> skydex_crossmatch.csv
python3 build_catalog.py                           # -> catalog.csv, summary.json
python3 make_entry.py                              # -> ../../roman-1083-12-unlisted-movers.md  (use --exclude OL-0494 to drop the weakest object)
```
Needs numpy, pandas, pyyaml (scipy, astropy, asdf, gwcs, Pillow, matplotlib only for make_stamps.py).

## What needs the public Roman data (not committed)
Order: pipeline/download_all_catalogs.sh (L4 *_cat.parquet, 7.8 GB), pipeline/run_all_linker.sh (link_tracklets.py: real run + 3 time-scrambled nulls per detector),
pipeline/postprocess_tracks.py, pipeline/merge_all.py (per-detector null threshold, cross-detector merge), pipeline/streak_test.py, pipeline/rank_stat.py (distance ranging),
pipeline/assemble_final.py. Pixel test: pipeline/pixel_prep_targets.py, pipeline/pixel_extract.py (L2 *_cal.asdf images, streamed and deleted per frame; boxes and static templates),
pipeline/pixel_analyze.py (independent-epoch stacks, decoys, halves, rate grid). make_stamps.py turns the boxes into the north-up stamps.
These scripts are copied as they were run. They contain absolute paths of the machine that ran them (a /workspace tree and a scratch directory); edit the path variables at the top before re-running.
inputs/pipeline_flags.csv holds the per-object values those scripts produced (null threshold, streak test, pixel test, ranging, eye vetting).

## Data and checks
- Roman WFI program 1083 pass 01: s3://stpubdata/roman/public/1083/ (public, anonymous).
- inputs/sbident_field_*.csv: JPL SB Identification from Roman's position at 3 epochs (inputs/sbident_epochs.csv). inputs/horizons_mpconly_mid.csv and horizons_uncertain3.csv: Horizons positions from Roman with 3-sigma for MPChecker-only and uncertain-orbit objects.
- inputs/skybot_nearest.csv: SkyBoT nearest object after shifting from the geocentre to Roman. inputs/itf_field_from_lbillings.csv: the 4 MPC ITF tracklets near the field, pulled 2026-12-10 by @lbillings-pixel (re-pull the ITF before relying on it).
- Not independent confirmation: the pixel test is a second analysis by the same operator. There is no second night.

## Versions
Skydex main at 5fcf38a when checked (2026-12-11). Checker: scripts/check_finding.py at that commit.
