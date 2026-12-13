# HANDOFF muse_kepnss4 (wave-11) — COMPLETE 2026-12-13

Cap honoured: 1 computing worker, load<35 re-checked per launch (loads 6-13 seen),
nice -n 19 ionice -c3, threads=1 before numpy. Folders only code/work/skydex/muse_kepnss4.
No git/PRs/submissions. L2 cal downloads deleted after each stamp (l2tmp empty).

## Novelty gate PASS (2026-12-13T15:44-16:00Z)
Skydex index 732db32d: Kepler entries = PM/WD/transit only; NSS entries outside tile;
match.py 60" centre/corners = 0. Disk at gate: no muse_kep* folders. gaia4nss (deep
fields PR997/1085) Kepler remainder = this search. kepgaia4new (wave-10, DR4-new scope)
appeared on disk during run; its RULES read (distinct scope); at draft time it has no
matched-output table (still TAP cone phase) — per-object overlap vs its final list
NOT CHECKED, coordinator to recheck. kepxp4/kepvar4 distinct (XP/variables).

## Result (scoped census entry drafted)
- RULES frozen 2026-12-13T16:00Z; A1 (PS1->Roman rra/rdec master positions; counts
  seen, no flagging yet) + A2 (pixel route L3->L2) dated amendments.
- TAP: BH 126 + EXO 9,595 reused read-only from muse_gaia4nss cache (controls PASS
  there, provenance in RULES); NSS2/NSS2S/NSSM Kepler box (ra 279.18-302.10,
  dec 36.38-52.76) fetched 64,786 / 304 / 124 rows, all 17 Dec strips OK each,
  829 NSS2 boundary dupes removed, canary CIRCLE round-trips PASS x3.
- Matching (2017.5 -> 2026.839, 1.0 arcsec, master obj.parquet rra/rdec, n=11,205,030
  PS1-anchored): BH 2 in box / 0 matched (nearest 696", 3118"). EXO 210 / 76 matched
  (71 prop + 5 catalogue), shifts 1/1/3/2. NSS2 64,786 / 23,750 matched, median sep
  0.0179", shifts 679/730/722/715. NSS2S 304 / 30 (med sep 0.52", 0 point-like).
  NSSM 124 / 11 (med 0.10", 0 point-like). Total 23,867 rows, all characterized
  (F146 mag median NSS2 15.17), 749 point-like (ext=max-over-exposures bias stated).
- Skydex 2" cones (749 point-like): 3 prior entries (2080180720201435264 dormant-BH,
  2102982323616952448 WD-IR, 2128489726370885376 IR-dimming) -> 746 first Roman
  characterizations. Overlap vs gaia4nss matched ids: none. Control cone PASS.
- Sole EXO point-like row = known Kepler-835 system Gaia-TROI-00318
  (2107026778358609792, F146 15.94, sep 0.018") — known host, not a new candidate.
- Pixels: 7/7 subset OK (sole EXO + 6 brightest flagged NSS2), L2 cal stamps,
  peak offset 0-1 px, saturated point sources at cross (2 attached). All ndate=1:
  latent predecessor test NOT run, recorded not-checked in entry (bright Gaia-known
  stars; no new-object claim rests on them).
- SIMBAD: NOT CHECKED (no finalist requiring it; stated in entry).

## Draft
skydex/muse_kepnss4/roman-gaia-dr4-nss-kepler-census-limits/ (entry + tables.txt +
2 PNGs); stage skydex/muse_kepnss4/stage_muse_kepnss4.sh. Planted-bad-string proof:
exit 1 pre-sed (plant in tables.txt), then removed. Scratch dry-run: 14 files,
227,842 bytes, short_description 106 chars; offline validator exit 0 — dedup CLEAR
(864 findings), viewer CLEAR, code CLEAR (work/muse_kepnss4/validator_offline.log).
Scratch checkouts deleted after dry-runs.

## Failures / not checked
- Latent predecessor test not run (7/7 subset ndate=1; justification in entry).
- SIMBAD not queried. kepgaia4new final-list dedupe not decidable at draft time.
- No Roman colour (single-filter F146 master). obj.parquet PS1-anchored: 220,964
  ps1_orphans rows without Roman characterization not matched.
- Scripts: code/muse_kepnss4/01_fetch,02_canary,03_match,04_cones,05_pixels,
  06_make_entry, photlib (copied), run_all.sh. Outputs in work/muse_kepnss4/.
