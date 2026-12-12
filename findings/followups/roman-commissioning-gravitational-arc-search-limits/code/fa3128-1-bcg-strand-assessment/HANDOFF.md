# HANDOFF: muse_bcglens (FA3128-1, possible BCG lens in SPT-CL J0330-5228)

Status: COMPLETE 2026-12-12. Verdict: arc-like strand of uncertain origin
(single strand) — NOT a BCG-lens candidate under frozen criteria L1-L6
(RULES.md, amendments A1-A5; verdict in results/verdict.txt).
Scoped follow-up assessment drafted in skydex/muse_bcglens/
(coordinator decides publication; parent = PR 765 entry
roman-commissioning-gravitational-arc-search-limits). No candidate
draft, no lens model, no source redshift claimed. Not PR 580.

## Headline numbers
- BCG: SIMBAD "NAME CMB2024 SPT-CL J0330-5228 BCG" (rG, rvz 0.43969) at
  (52.737216,-52.470283). ACT-CL J0330.9-5228 (ClG, 0.4400); NED
  SPT-CL J0330-5228 (GClstr, z 0.43420+-0.008745) at (52.7287,-52.4698).
  NED name-LIKE queries failed (HTTP 202 VOTable) = NOT CHECKED by name;
  NED cones returned (29/264/1000 rows) incl. the SPT row. No Roman
  sample2 source within 3as of SIMBAD BCG (nearest 3.73as, m158 20.38);
  L4 F062 label1 at 0.21as (kron_mag 17.72, extended).
- Strand: ONE clean ridge, all 5 filters (f062/f106/f146/f158/f213,
  cell 054m53x63y40 + 3 neighbour cells pooled), PA 178-292 deg,
  r_med 6.10-6.24as about BCG, length ~12.3as (114deg x 6.18as),
  per-PA FWHM median 0.29-0.40as, peak excess SB mu ~22.3-23.1 mag/as2.
  Circle centre offset (f158) 0.77as (R 5.90, jackknife +-1.9as);
  median tangential deviation 14.5deg. f062 free fit offset 2.50as noted.
- Colours (aperture, annulus-subtracted): strand f062-f158 = 0.815
  (per-aperture 0.29-0.90) vs BCG nucleus 2.080 (diff -1.27 mag);
  f106-f158 strand 0.288 vs BCG 0.640. East knot (PA92.5 r5.3 galaxy,
  m158 19.74) colour 1.84 = BCG-like, not strand-like.
- Counterimage: NONE. Antipodal apertures sum <=0 in all filters
  (f158 -1739+-269 vs strand 73153+-367 nJy; per-aperture <~3% of strand).
  Searched PA antipode+-90deg, r 0.7-1.3x strand r (polar, cov 1.00
  about BCG in pooled cells); 5sigma SB limits mu 22.3-24.4 mag/as2.
  No second concentric strand (inner knot = SMH galaxy core; outer
  r11-12 peaks = m19.12 galaxy at r12.1).
- Alternatives: SMH J033056.6-522816.3 (z0.43696 cluster galaxy) centre
  0.73as from ridge polyline inside arc -> tidal contribution not
  excluded (L4 partial fail). DES lens-candidate entries on ridge:
  DES(2) 0.27as, DES(3) 0.13as, OWD2 0.13as, DES(1)/A 0.71as from ridge
  (SIMBAD/NED verbatim in results/02_checks_log.txt); per-knot DES
  redshifts conflict (0.5/0.83/1.4541) - not claimed. Controls: longest
  ridge-window runs 15-70deg at 4 control centres vs strand 114deg.
- Latent: NOT APPLICABLE - multi-exposure L3 coadds (18-36 pointings
  per visit) in 5 filters x 4 cells at same sky position.
- Skydex (aa978173): 30as cone = table-row match (LSB dwarf candidate
  table row24, 14.5as) + cluster-limits text mention; no primary finding.

## Verdict per frozen criteria
L1 PASS, L2 PASS (f158; f062 marginal), L3 PASS, L4 PARTIAL FAIL (SMH),
L5 FAIL (no counterimage/second strand), L6 PASS (colour).
=> arc-like strand of uncertain origin. See results/verdict.txt.

## Draft
skydex/muse_bcglens/fa3128-1-bcg-strand-assessment/ (follow-up note,
parent roman-commissioning-gravitational-arc-search-limits) +
skydex/stage_muse_bcglens.sh. Scratch dry-run (copy of skydex_repo):
staged 24 files, 196,921 bytes (limits 95 files / 4 MB / 500 KB per
file / 150 KB per image all pass; images 24 KB and 16 KB). Planted-file
proof PASS (planted local-path string in staged tables.txt found by
the grep-before-sed test, exit 1; clean restage exit 0). Offline
validator exit 0 (parent verified, follow-up schema CLEAR; log in
results/validator_offline.log). First validator run failed only on
summary length (>280 chars); shortened and restaged, then exit 0.

## Failed / not checked
- NED name lookup by LIKE: FAILED (HTTP 202) -> recorded NOT CHECKED;
  NED cones used instead (must-return via 600as control cone, 1000 rows).
- SIMBAD "Abell 3128" name LIKE: 0 rows; cone control OK (348 rows).
- PR 765 parent entry IS present in skydex_repo snapshot aa978173
  (findings/roman-commissioning-gravitational-arc-search-limits.md;
  offline validator verifies it CLEAR). An early glob for it returned
  empty (pattern miss); the file itself was then read via the
  skydex/muse_arcs/ draft copy (read-only) and verified in scratch.
- One survey run (04 first version) used a wrong fallback centre
  (A4); its polar products overwritten by rerun. No strand identified then.
- Aperture colours: halo-gradient systematics dominate over formal
  errors (per-aperture f062-f158 range 0.29-0.90 quoted).
- Shell vs lens degeneracy not resolved by morphology/colour alone.

## Key files
work/muse_bcglens/{RULES.md,HANDOFF.md,results/{verdict.txt,
final_aperture_photometry.csv,cleanridge_*.csv,companions.csv,
peak_survey.csv,02_checks_log.txt,centres.json},figs/}
code/muse_bcglens/{01_catalogue..14_fix_verdict.py,l3io.py,run_all.sh}
Retained ~168 MB (stamps pooled from 4 cells x 5 filters; L4 parquets deleted).
