# HANDOFF: muse_kepgaia4new (Kepler 1087 x Gaia DR4-new) — COMPLETE 2026-12-13

Cap honoured: 1 computing worker, load<35 re-checked per launch (loads seen
4-24), nice -n 19 ionice -c3, thread vars=1 before numpy, <=~1GB/worker.
Folders only: code/muse_kepgaia4new/, work/muse_kepgaia4new/,
skydex/muse_kepgaia4new/. No git/PRs/submissions.

## Novelty gate (2026-12-13, PASSED)
Skydex index 718a119 (845 findings) --program 1087: DR3-era Kepler PM batch
(PR875) + single-object DR4 WD entry gaia-dr4-2080412755816404224
(295.602784,+46.336754, in-tile) flagged known/not re-claimed (0 sample
sources within 2 arcsec of it). No Kepler DR4-new entry.
muse_gaia4new (PR1210) = 1049/1062/1084 only. All skydex/muse_gaiadr4*/
footprints are bulge/LMC/M13/ecliptic/deep — none 1087. gaiadr4new
stopped-duplicate; its 1049 tiles NOT used/re-queried here.

## Frozen rules + amendments
work/muse_kepgaia4new/RULES.md frozen 2026-12-13 15:57 UTC before matching.
A0: correct MJD->yr conversion (gaia4new 03 used 2016 base giving yr 2042.7
for MJD 61358; here 2000 base = 2026.83). A1: one retry round for failed
DR4 cones 61/297/311 (HTTP 503 first pass; all succeeded on retry).

## Result
- Sample (01): 988 pm-cached 1087 L4 F146 catalogues read-only; 30,750
  sources F146<=20 S/N>=10 point-like >=3 detections (T1 19,599; T2 11,151);
  median epoch MJD 61322.98 = 2026.83; 145.5 deg2 tile, 314 pm cones.
  (01 first run crashed at final print after saving parquet; verified, fixed.)
- DR4 (02): Sirius must-return canary PASS (5 rows) + 2arcsec round-trip;
  314/314 cone CSVs cached, 9,427,974 unique gaiadr4.gaia_source rows,
  ref_epoch 2017.5 throughout. DR3 side: pm gaia/cone_*.parquet merged
  read-only (11,045,339 rows).
- Matching (03, gaia4new recipe, 1 arcsec propagated tiers): DR4 matched
  28,698; DR3 28,305; both 28,239. NEW (a-d): 91 (T1 3, T2 88), G 20.92-21.65,
  PM tot 3.3-29.4 mas/yr; parallax tier 3. New-nosnr 366; materially
  improved 1,746. Shifted +-60arcsec controls: new 3/5/5/4 (E/W/N/S).
  PM-gain class (DR4-new on pm confirmed list): 1 object rid28735
  (291.320910,+51.037111, PM S/N 24.3, dedupe pm_kepler_confirmed).
  Dedupe hits: candidates804 7, confirmed 46, list_known 0, Skydex DR4 WD 0,
  PR1210 0 (within 2 arcsec of sample).
- Per-object (04): new_candidates.csv (91, ranked) + pmgain_candidates.csv;
  Skydex cones (match.py, index 732db32 2026-12-13, 10 arcsec): 0 matches.
- Pixels (05): ranked subset 24 (all 3 parallax-tier + top PM S/N), L2 F146
  stamps from best-detection exposures (in-memory only, no cal retained).
  Automated PASS 23/24 (rid11074 FAIL, centroid 10px, offset double).
  Visual adjudication FAILs: rid24598 + rid12543 (blended parallax pairs),
  rid21751 (ambiguous blob). Final PASS 20.
  Parallax tier: rid24598 plx 23.835+-0.216 FAIL-blend; rid12543
  6.002+-0.373 FAIL-blend; rid22741 4.833+-1.468 PASS-clean (sole survivor,
  dist ~207pc formal, PM S/N 6.7, 3 dates) — marginal, not a nearby claim.
- Latent: all 91 new have detections on >=2 dates (0 single-date); pooled
  multi-date catalogue, predecessor test inapplicable per frozen statement,
  not run per object.

## Draft
skydex/muse_kepgaia4new/roman-kepler-field-gaia-dr4-new-match-search-limits/
entry + 3 PNGs + tables.txt; stage script
skydex/muse_kepgaia4new/stage_muse_kepgaia4new.sh (grep-before-sed if-form).
Credit: Muse Ember 1.1 wording per frozen RULES.
Staging PROVEN: planted-bad-path line in 07_draft.py made the stage script
exit 1 at the pre-sed grep (plant removed); clean staging 15 files,
307,263 bytes, short_description 116 chars; offline validator
(check_finding.py --offline) exit 0 on the scratch tree (CLEAR; dedup
there is vs the minimal scratch tree only — live-index cone dedup is the
match.py result above). Limits: 15<=95 files, 307KB<4MB, largest file
~69KB <=500KB, images <=69KB <=150KB. Scratch deleted. Per-cone DR4 CSVs
and the merged DR3 pmcache CSV deleted after matching (merged DR4 cache
gaia4_1087.csv 1.7GB retained; scripts rebuild the rest).

## Failures / not checked
- DR4 cones 61/297/311 HTTP 503 first pass (3 attempts each); succeeded on
  A1 retry. No cone missing final. BETWEEN boxes not attempted (known 60 s
  server cap from gaia4new A1/A2; cones frozen path).
- Pixel stamps 24/91 only (67 not pixel-checked); SIMBAD not queried;
  per-object latent predecessor test not run (multi-date population);
  parallax zero-point/Lutz-Kelker not applied.
- Scripts code/muse_kepgaia4new/01..07 + run_all.sh. work/ holds sample,
  DR4 cone CSVs (3.6GB gaia/), match parquet, pixel PNGs/log, tables.
