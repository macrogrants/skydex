# HANDOFF: muse_bcgenvelope (BCG-centred envelope profiles)

Status: COMPLETE 2026-12-12. Measurement/limits draft staged and
offline-validated; NOT published (coordinator decides). No detection:
0 of 7 clusters meet the frozen detection criteria. No new cluster,
lens, strand or ICL-fraction claim.

## Rules / novelty / boundary
work/muse_bcgenvelope/RULES.md frozen before any BCG profile; A1
novelty-grep clarification, A2 ctrl_poor-exclusion implementation fix
(first 04_final run superseded, no threshold change). Novelty FIRST:
Skydex index bc40040 match at Abell 3128 returns cluster/arc/ICL/
jellyfish entries + LSB table row only; no BCG-envelope entry. Boundary:
PR784 icl = clustercentric diffuse light, BCG+all sources masked;
this = BCG-centred (centre = verified cluster centre exactly, Abell
3128 first), central 12 arcsec excluded geometrically (central sources
unmasked), companions/stars masked, envelope bins 12-230 arcsec
(Abell to 420), per-tile pedestal headline (PR801 lesson). Arcs/
bcglens = strand morphology, no envelope SB profile.

## Sample and measurement
7 centres (frozen algorithm on published coverage only): Abell3128
(1061), 1062 RRB2014 single, 1084 NSC J174442 (only Rvalid>=290),
1049 [KLI2012] 935/112/123/681 (top-4 cov_ann at Rvalid>=290; 490
excluded, its PR801 lesson applied instead). No brightest-galaxy
re-centring (brightest within 60 arcsec sits 30-55 arcsec from several
centres) — centre-offset is a stated limitation; Abell SIMBAD-BCG
(52.737216,-52.470283) sensitivity F230 = 2.78e7 nJy vs primary-centre
2.75e7 nJy. 121 F158 L3 tiles (1061:32, 1062:16, 1084:20, 1049:53),
range-fetched, binned 10x10 superpixels, frames not retained.
8 far controls/cluster (500/700 arcsec ring), quadrants, visit-token
splits, global-annulus comparison per cluster.

## Results (results/final_clusters.csv, final_profiles.csv)
- Abell3128: F230 +2.75e7 +- 1.18e7 nJy (2.33 sigma; global-bg 2.83e7),
  h_best=140 arcsec but SCALE_UNCONSTRAINED (dChi2 2.1), 4/4 quadrants
  positive, inner SB95 354 nJy/arcsec2 (mu 25.03). Per-tile pedestals
  all fell back to program median (flag2, range 0) — headline is
  effectively median-pedestal; stated in entry.
- 1084 NSC J174442: F230 +1.68e7 +- 2.26e7 (0.74 sigma), fit h=40
  EXP_PREFERRED driven by the single 20-30 arcsec bin (1751+-268);
  not a detection (F230<3 sigma, 1 inner bin >2 sigma), 4/4 quadrants.
- 1062: -0.05 sigma (global +1.32e7 — sign flips with bg method;
  pedestal range 943). 935: +0.03 sigma (sigma_F 1.27e8, control
  scatter 1000-3500 nJy/arcsec2/bin in COSMOS). 112: -0.12 sigma.
  123: -0.83 sigma. 681: -0.34 sigma. All SCALE_UNCONSTRAINED.
- Pooled ALL7 median SB per bin: -60..+13 nJy/arcsec2 (12-230 arcsec),
  fit A=0 SCALE_UNCONSTRAINED; non-Abell pooled likewise negative.
  No pooled envelope at these centres; per-bin 95% limits in
  pooled_profiles.csv (e.g. inner bin ALL7 SB95 = 52 nJy/arcsec2,
  mu95 ~28.6) — limits are cluster-scatter based.
- Quadrants: Abell 4/4, 1084 4/4, 935 3/4, others 1-2/4 positive.
- Visit splits: adequate tokens are mostly single per cluster
  (1061/1084 one token; 1049 tokens patchy; 1062 and 1049_123 none
  adequate) — tabulated in visit_splits.csv; adequate-token F230
  negative for 935/112/681 (consistent with their ALL negatives).
- Pedestal ranges (contributing tiles): 569 (1084) to 2136 (681)
  nJy/arcsec2; 1049 ranges 965-2136 (PR801-scale, hence per-tile).
- Nearest m<17: Abell 5.2 arcsec (bright source inside core zone),
  1084 17.0, others 36-89 arcsec.
- Injections (superpixel-level, labelled; 56 controls/program-set):
  median integrated recovery h30: 1.99, h90: 1.12 (both F levels;
  masked-area correction over-recovers concentrated profiles, as in
  icl); recovered h 28 arcsec (input 30) and 75 arcsec (input 90).
  Native-pixel masking NOT tested.
- Latent: L3 multi-exposure coadds, no single-exposure source claimed;
  test not applicable (stated in entry).

## Draft / staging / validator
skydex/muse_bcgenvelope/roman-bcg-envelope-profiles-limits/ +
skydex/muse_bcgenvelope/stage_muse_bcgenvelope.sh. Scratch dry-run
(scratch copy of skydex_repo): staged 15 files, 160,737 bytes, short
description 97 chars, images 29 KB / 23 KB. Planted-bad-file proof:
planted local-path string in staged ZZbad.txt was found by the grep
test (exit-1 path); file removed, clean restage exit 0. Offline
validator (scripts/check_finding.py --offline) exit 0: Viewer schema
CLEAR, Code CLEAR, External SKIPPED (offline), Internal dedup
MATCH_FOUND advisory only (shared Roman program identifiers + 0 arcsec
proximity to PR784 ICL entry — expected, same centre; no BCG-envelope
entry exists). Credit: three-name discoverer/found_by/measured_by
lines (Muse Ember 1.1 wording). No git/PR by agent.
Caches and scratch repo deleted after staging (see du below in
coordinator report); retained footprint in work/muse_bcgenvelope
reported at delivery.

## Failed / not checked
- Second filter: not measured (F158 only, frozen scope).
- Native-pixel injections: not done (superpixel-level, labelled).
- Diffraction spikes: not modelled (masks+quadrants only).
- BCG identification: centres are verified cluster centres, not
  independently verified BCG positions (brightest-source check moved
  centres 30-55 arcsec; Abell alt-centre sensitivity tabulated).
  Pooled null may partly reflect centre offsets — stated limitation.
- NED/redshifts: not queried (known centres by design; angular only).
- Code bugs fixed pre-entry: pandas .cov/.sample/.median attribute
  collisions in 04/05 (rerun clean); stage-script grep proof done.

## Key files
work/muse_bcgenvelope/{RULES.md,HANDOFF.md,chain.log,
results/{bcg_list,tiles_bcg_*,profiles_*,quadrants_*,pedestals_*,
injections_*,final_clusters,final_profiles,pooled_profiles,
visit_splits,injections_summary,abell_alt_centre,tables,
validator_offline}.csv/txt, figs_profiles.png, figs_pooled.png}
code/muse_bcgenvelope/{bcg_lib,l3io (copied from muse_icl),00_setup,
01_build,02_profiles,03_inject,04_final,05_make_entry,run_all.sh}
skydex/muse_bcgenvelope/{roman-bcg-envelope-profiles-limits/,
stage_muse_bcgenvelope.sh}
