# HANDOFF muse_1007pmroman - Roman-only PMs in 1007 pointings
Started 2026-12-13 (kurn). Folders ONLY code/muse_1007pmroman,
work/muse_1007pmroman, skydex/muse_1007pmroman. No git/PRs.
Gates: 1 worker, start only 1-min load <40 never >=48, nice -n 19 ionice -c3,
threads=1 before numpy. RULES.md frozen 2026-12-13 before any PM fit.
Audit: 1007 alone 0.568 d (no baseline); Roman-only baseline via 1043 stare
(Sep-Dec) + 1087 (Oct/Nov) overlapping the 1007 footprint. Proceeding scoped.
Next: 00 audit -> 01 fetch (1007+1043 F146; 1087 pm cache) -> 02 build/cluster/
frame/QC -> 03 PM fit+sigma -> 04 shuffle/injections/positive control ->
05 Gaia verdicts -> 06 SIMBAD/Skydex/pixel -> 07 figs -> 08 draft/stage/
planted test/offline validator -> view figs -> final report.

## Status 2026-12-13 (scripts written, fetch running)
- RULES.md frozen before any PM fit; Amendments A1 (pixel stamp geometry,
  mechanics) and A2 (pixel cap handling, stricter) recorded before pixel.
- 00_audit DONE: 1007 F146 1224 det cats/68 exp; 1043 F146 88 exp by wcs MJD,
  64 EARLY+LATE selected (MID not fetched); 1087 cache 988 cats. See audit.txt.
- 01_fetch running gated (launch_fetch.sh, 1 worker): 1087 bbox subset from
  pm cache, then 1007 and 1043 F146 cats from bucket (deleted after extract).
- Scripts 02-08 + calio.py + run_all.sh written and compile-checked.
  08_figs_entry generates figs/tables/entry; stage script ID filled after 08
  (depends on unknown count). Then: scratch stage, planted-path test,
  offline validator, view figs (scp to local, read), final numbers here.
- Process note: one heredoc write of 08 on kurn suffered shell dollar
  expansion in its stage-template block; detected by compile warnings,
  repaired locally and scp-backed (stage generation removed from 08).
  No other script affected (grep clean). Local mac fragments were read-only.

## COMPLETE 2026-12-13 (final numbers; entry staged locally, no git/PR by agent)
- Fetch: 1007 F146 1,416,792 dets/68 exp; 1043 F146 (EARLY+LATE only)
  1,526,847/64 exp; 1087 bbox subset 68,672/14 exp (Oct 2026 only in box).
- Build: 3,012,311 dets, 69,796 clusters (0.5 arcsec), frame tie median
  |corr| 0.54 mas iter0; QC dropped 2 exposures (MAD>40), 2,322 expdet kept,
  fit-use 3,005,302 dets; eligible fitted 37,905 sources (>=1 1007 det).
- Sigma (repeat scatter about own-group means): 2.7-3.1 mas at F146 18.5-21,
  6.2-6.4 mas at 15.5-16.0; within-1007 pooled diagnostic 3.18 mas.
  Median EARLY-LATE baseline 40.7 d (range 22-64 d). MID group empty.
- Gates: 1,035 passers (S/mu/groupMAD), 95 headline (+iso>=2as, nE,nL>=2),
  mu 251-4,775 mas/yr. Epoch shuffles (20): 51-70, mean 62.8 -> excess ~32
  over shuffle mean, above shuffle max. Injections: 0/300 at 150, 299/300
  at 300, 300/300 at 600 and 1200, 170/300 at 2400 mas/yr (cluster-splitting).
- Gaia DR4 verdicts (all 1,035 passers): INCONSISTENT 626, ABSENT 337,
  AMBIGUOUS 47, NOPM 25, CONSISTENT 0. Headline 95 breakdown (final):
  INCONSISTENT-SYSTEMATIC 42, AMBIGUOUS-GAIA 22, UNKNOWN-PASS 13,
  ABSENT-NOT-PIXEL-VETTED-CAP 14, NOPM-UNRESOLVED 2, ABSENT-PIXEL-FAIL 1,
  KNOWN-SIMBAD 1. Positive control: frozen mu>=300 threshold = 0 in box
  (cache max 290); A3 supplementary mu>=150: 19 in box, 1 matched, agrees
  (Roman 179 vs Gaia 196 mas/yr, diffs 17/9 mas/yr).
- UNKNOWN-OBJECTS (13, pixel PASS both epochs, Gaia DR4+DR3 absent >=2as,
  pm-list sep >1,000as, keppmroman sep >11,000as, Skydex none <10as,
  SIMBAD none <=10as; canary 3C273 PASS via Harvard TAP 2026-12-13):
  clusters 56787, 55842, 53618, 56793, 55709, 7164, 67974, 56511, 45784,
  13636, 56296, 54172, 56050 (full rows in entry + tables.txt).
  Pixel viewing by agent: 55842 stamps clean single source both epochs;
  13636 both epochs show a faint NE neighbour ~0.3as from centre;
  56787 late stamp is elongated/double at centre (early stamp single) -
  blend-flip remains a live alternative for at least this source, and the
  0 CONSISTENT Gaia verdicts mean the systematic (neighbour-centroid) tail
  demonstrated by the 42 INCONSISTENT headline passers may also contaminate
  the ABSENT subset. Entry wording is unresolved-candidates only.
- Figs viewed by agent (scp + image read): fig_pm_plane (passers visible,
  axes widened on rerun), fig_sigma (bins n>=200 only), fig_epoch_coverage.
- Draft: skydex/muse_1007pmroman/roman-1007-pointings-roman-only-proper-motion-candidates/
  claim:/reproduce:/images complete, house credit EXACT (grep verified),
  batch_count 95, short_description 99 chars.
- Staging: clean 18 files / 522,347 bytes rc0; planted /home line in entry
  source -> stage rc1; restored clean rc0. Offline validator rc0 all CLEAR
  (work/muse_1007pmroman/validator_offline.txt). Scratch removed; loose
  det/detections parquets deleted (01/02 rebuild them).
- Ku faults: 02 tuple-unpack bug and 03 summary-format bug, both fixed and
  rerun (no gate affected); one 08 heredoc dollar-expansion repaired via
  local edit + scp (see earlier note). SSH to kurn was intermittently
  refused for ~20 min mid-evening; no processes were lost (detached chain).
- Not checked: NED; 1043 MID-date cats (by design); 1087 Nov-03 (none in
  footprint); pixel cap 14 ABSENT headline sources not vetted; Skydex index
  is the on-disk build dated 2026-12-13 (commit 732db32 in checks.csv).
Next: coordinator local check (view figs, live validator) and publish
decision. No git/PR by agent. No processes left running by this agent.
