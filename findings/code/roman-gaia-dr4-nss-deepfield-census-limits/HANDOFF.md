# HANDOFF muse_gaia4nss (wave-8) — COMPLETE 2026-12-13

Cap honoured: 1 computing worker, load<27 gate checked before launches (loads seen
13-19), nice -n 19 ionice -c3, thread vars=1 before numpy, <=20GB (work footprint 3.3 MB).
Folders only: code/muse_gaia4nss, work/muse_gaia4nss, skydex/muse_gaia4nss. No git/PRs.

## Result (scoped census/limits entry drafted, coordinator decides publication)
- TAP inventory (ESA, generic UA sky-gaia4nss/1.0, sequential, 120s/180s stated,
  3 attempts): bh_two_body_orbit 126, gaia_exoplanet_candidates 9,595 (9,586 joined
  to gaia_source), nss_two_body_orbit 5,901,111, _supp 37,603, nss_multiple_orbits
  16,681, nss_masses 4,323,300 (no coords, not matched). ALL controls PASS
  (BH TOP1 Gaia-BHOI-044 by-id+cone; EXO/NSSx3 round-trips). Diagnosed pre-match:
  ESA cones need 1=CONTAINS (plain CONTAINS -> HTTP400); mass-gap BH pair source is
  outside bh_two_body_orbit by design. DR4 ref_epoch = 2017.5. No TAP timeouts this
  run (occasional 503 recovered on retry); prior validator timeouts noted in RULES.
- RULES.md frozen 2026-12-13T05:30Z before fetch/matching; amendment A1 (S/N
  conformance + filter-key bugfix) dated 05:45Z.
- Matching (propagated 2017.5 -> Roman median epochs 2026.76-2026.86, 1.0 arcsec):
  BH: 0 in box, 0 matched (all fields). EXO: 0/0/1 in box, 0 matched — the 1084
  row Gaia-ASOI-00604 (G12.73) nearest master source 34.9 arcsec, not characterized.
  NSS2: in-box 62/59/217, matched rows 30/34/130 (unique 28/33/122), median sep
  10.7/6.5/6.6 mas; shifted +-60" controls 7-10 / 7-9 / 28-40 per shift.
  NSS2S: 0/1/0 in box, 0 matched. NSSM: 0/0/1, 1 marginal 0.49" alignment (ext=1,
  shifts match too) — not credible, stated.
- Characterization: all 195 matched rows (183 unique sources) characterized
  (multi-filter AB mags; NSS2 F158 median 14.57/14.59/14.81). Point-like (frozen
  ext/sharp cuts): 86 rows / 85 sources (ext=1 saturation dominates failures).
- Skydex cones (index c6143cc7, 2"): 3 point-like sources already published
  (4829970416919005824 dark-remnant/dormant-BH; 1652341813615032064 +
  1652358929060760704 PFAC T-dwarf tables) -> excluded. 82 sources = first Roman
  characterization, no index hit. BH/EXO flagged: 0 -> no per-object entries.
- Pixels: 6 brightest flagged NSS2 stamps all OK (saturated point sources at
  cross, peaks 1-3px). Latent test NOT run for 2 nep=1 exemplars (bright
  Gaia-known stars at 2.5-3.2 mas; stated not-checked in entry, not passed).
  4/6 multi-visit -> latent inapplicable stated.
- SIMBAD: NOT CHECKED (no BH/EXO finalist; census rests on DR4 tables).

## Draft
skydex/muse_gaia4nss/roman-gaia-dr4-nss-deepfield-census-limits/ (entry + tables.txt
+ 2 PNGs <=65KB); stage skydex/muse_gaia4nss/stage_muse_gaia4nss.sh.
Planted-bad-file proof 2026-12-13: exit 1 pre-sed, plant restored/removed.
Scratch dry-run: 17 files, 245,355 bytes, short_description 100 chars; offline
validator CLEAR (dedup/viewer/code), exit 0 (work/muse_gaia4nss/validator_offline.log).
Scratch checkout deleted after dry-run. Muse Ember credit wording in entry.
First validator run MATCH_FOUND on a generic shared identifier string; fixed by
making identifiers entry-specific (recorded here; no science change).

## Failures / not checked
- SIMBAD not queried (no finalist requiring it).
- Latent predecessor test not run for 2 single-visit pixel exemplars (stated).
- EXO Gaia-ASOI-00604 not pixel-characterized (no master counterpart; frozen rule).
- nss_masses annotation not used. NSSM single match not credible (stated).
- Scripts: code/muse_gaia4nss/00..08 + photlib.py (copied from muse_gaiaorphans) +
  run_all.sh. Outputs: work/muse_gaia4nss/ (raw TAP cache, matches/mags/stats,
  diagnostics, cones, pixel PNGs+log).
