# muse_clusterpairs frozen rules - written 2026-12-12 20:33 UTC, BEFORE any environment pair counting

## Novelty check (done before freezing, stop-if-duplicate condition)
- PR819 (muse_galaxypairs, merged 2026-12-12) measured the FIELD close-pair
  fraction in PFAC 1084 only: P21 primary pairs 395 vs randomised-z C1
  396.4+/-1.4, no excess. It made no cluster-environment split.
- muse_triplets (continuation wave) extends PR819 to triplets, field-wide,
  no environment split. muse_jellyfish measured cluster-member morphology,
  not pair fractions. muse_mergers ranked morphology, no photo-z/env split.
- Grep of skydex/ entries for cluster-pair / environment pair fraction found
  no such entry. This task (pair fraction vs clustercentric environment) is
  therefore NOT a duplicate. Proceed.
- Known-group caution carried forward: PR819/triplets pixel members matched
  SIMBAD known groups in a few cases ([SPD2011] 15168 ClG etc.); those flags
  are reused only as checks here, no new-object claim is made for any pair.

## Scope decisions (frozen now, with honest feasibility statements)
- PRIMARY (photo-z pair fraction): PFAC program 1084 only, wave-3 photo-z
  (work/muse_photoz/sample_photoz.parquet, read-only), tiers exactly as PR819.
  Reason: wave-3 photo-z exists only for 1084. COSMOS 1049 clusters (14 in the
  jellyfish frozen list) are therefore EXCLUDED from the primary dz-consistent
  measurement - no validated photo-z table exists for 1049. Deviation from the
  briefs "PFAC/COSMOS field sample" wording is stated, not hidden: the field
  control here is PFAC far-field + PFAC offset apertures (below).
- Abell 3128 / program 1061: NO validated photo-z. Feasibility check done
  pre-freeze: work/muse_clusters/cat/sample2_1061.parquet has only F158 +
  one short filter + F184 aggregate fluxes (C1,C2), not the 5-filter aper02
  photometry the wave-3 kNN estimator was trained/validated on (PFAC DESI,
  slope 0.24, NMAD 0.086 already weak). Applying it to 1061 colours would be
  unvalidated extrapolation. Therefore 1061 enters only as SECONDARY B, an
  angular-only (no dz, no r_proj) close-neighbour diagnostic, clearly labelled
  projection-only and not comparable to the primary photo-z pair fraction.
  No red-sequence membership is attempted for 1061.
- Cluster redshifts/distances: the jellyfish frozen list gives verified
  centres (wave-1 peaks + SIMBAD nearest ClG names) but no cluster redshift.
  SIMBAD HARVARD TAP name/cone probes on 2026-12-12 (control NGC 6543 OK)
  returned the 3 PFAC ClG entries + ACT-CL J0330.9-5228 with no usable
  cluster redshift column in basic (rgz unknown column). Therefore NO
  cluster-z window and NO physical (kpc/Mpc) clustercentric radius is used:
  environment bins are ANGULAR clustercentric radii, and r_proj for a pair
  uses the pair z_mean exactly as PR819 (deviation stated). Physical core
  sizes of the 3 clusters at unknown z may differ; this is a stated limit.

## Frozen cluster centres (machine-copied from work/muse_jellyfish/results/clusters_frozen.csv, prog==1084)
- 1084_[SPD2011]_11001        262.041977, 72.786560
- 1084_NSC_J173609+723758     263.963693, 72.636560
- 1084_NSC_J174442+734146     266.172232, 73.694893
(Angular separation to centres uses cos(dec)-scaled RA differences, verified
against hand-computed values in script 01; nearest centre wins.)
Secondary B centre: Abell3128 ACT-CL J0330.9-5228 52.7347,-52.4720 exactly as
jellyfish (ACO 3128 alias offset noted there and here).

## Environment definition (frozen, per galaxy)
r_cl = angular separation (arcsec) to the nearest frozen 1084 centre.
Bins (headline):
  CORE  r_cl < 180
  NEAR  180 <= r_cl < 600
  MID   600 <= r_cl < 1800
  FIELD r_cl >= 1800
Reported sub-bins (diagnostic, no headline claim): CORE-inner r<60, CORE-outer 60-180.
180 arcsec matches the jellyfish R_search for the PFAC clusters; 600/1800 are
frozen here before counting for the first time.
Offset control apertures (frozen): for each true centre, 4 offsets at
(+1800,0),(-1800,0),(0,+1800),(0,-1800) arcsec (tangent plane). An offset
aperture is DROPPED (counted) if its centre lies within 600 arcsec of any
true centre. Each retained offset aperture is a disc r<180 arcsec; galaxies
in it are counted regardless of their FIELD-bin membership (they are the
field-aperture control). Report per-aperture and pooled offset pair fractions.

## Samples and pair definition (frozen; identical to PR819 where possible)
- Tiers: P21 primary (z_phot [0.06,0.49], m_f158<=21, ncol>=3, not is_outlier;
  N=2431 in PR819), P22 secondary (m<=21 replaced by m<=22; N=7722 in PR819).
  Both members must be in the tier. Expected N re-verified in script 01.
- Primary pair: 1.5<=theta<=20 arcsec AND r_proj(z_mean)<=100 kpc AND
  |z1-z2| <= 2*0.086*(1+z_mean). Cosmology flat H0=70 Om0=0.3 (PR819).
- Deviations from PR819 (stated): (i) pairs are split by environment
  (both members in the same env bin = in-bin pair; cross-bin pairs counted
  separately, never silently assigned); (ii) duplicate detections
  theta<0.5 arcsec are collapsed to one representative BEFORE headline
  env fractions (PR819 A2 applied to systems only; here applied to counts
  too, and raw counts also reported so the cost is visible); (iii) no
  45-cell claim grid - env x z_mean and env x theta tables are reported
  with the same 3.5-sigma caution for any single-cell claim.
- Pair fractions (headline per env E, per tier):
    f_pairs(E)  = N_primary_pairs_both_in_E / N_galaxies_in_E   (pairs/galaxy)
    f_involv(E) = N_galaxies_in_E_with_in-bin_primary_partner / N_galaxies_in_E
  Errors: sqrt(Npairs)/N_E (Poisson, pairs/galaxy); Wilson interval for
  f_involv; C1 sd as control error. Poisson is never used alone for a claim.

## Controls (frozen, built before any env excess is looked at)
- C1-env (headline control): permute z_phot among galaxies WITHIN each env
  bin (positions fixed), 200 permutations, RandomState(20261215...+bin index
  recorded in code), recompute in-bin primary pairs per env. Preserves each
  bins spatial clustering and z marginal (including any cluster-z peak).
- C1-global (diagnostic only): permute z among all tier galaxies, 200,
  seed 20261216. Shows the effect of the shared-z marginal; not a claim basis.
- C2a: per-source 300 arcsec random-direction displacement x20 (PR819 A1
  method, seed 20261214), env recomputed from displaced positions; destroys
  clustering and env assignment jointly - spatial-chance level only.
- C3: Gaussian scatter sigma=0.086 perturbation (PR819), 200, seed 20261213,
  recompute CORE primary count. If C3 spread covers C1, excess not robust.
- Planted-pair code test (measurement validation, not airmass injection):
  plant 200 synthetic pairs (shift copies of 200 field galaxies by exactly
  10 arcsec, same z) into a copy of the P21 table, run the pair counter,
  recovery must be exact for theta/r_proj/dz bookkeeping (unit asserts incl.
  a hand-computed separation, as in PR819 script 01). Report planted N/recovered.

## Frozen claim criteria
- An env excess is claimed only if ALL hold: (a) real - C1env_mean >= 3*C1env_sd;
  (b) excess fraction robust to C3 (C3 range does not cover C1env mean for CORE);
  (c) N_galaxies(E) >= 30 AND real in-bin primary pairs >= 10 (small-N guard).
  Otherwise the env result is reported as a measured fraction with an upper
  bound on excess, or "inconclusive (small N)" - wording frozen here.
- Field comparison: report f_pairs(core)-f_pairs(field) with combined Poisson
  error, labelled RAW (density+shared-z driven); the C1-env excess is the
  z-correlation test. Both are reported; neither alone is called
  "enhancement/suppression" without the other stated.
- Stratified tables env x z_mean-bin ([0.06,0.20),[0.20,0.35),[0.35,0.49]) and
  env x theta-bin ([1.5,3),[3,5),[5,10),[10,20)) reported for P21; single-cell
  claims need >=3.5 sigma vs C1-env (PR819 trial honesty).
- Magnitude-fixed check: also report P21 split m_f158<=20 vs 20<m<=21 per env
  (diagnostic).

## Pixel verification (frozen ranked subset)
- Systems: connected components of deduped primary pairs (PR819 method/geometry).
- Ranked subset: primary systems with ALL members in CORE, ranked by minimum
  theta ascending; check ALL if <=40 else smallest 40. If CORE systems <15,
  supplement with NEAR systems (smallest theta) up to 40 total, labelled by env.
- L3 F158+F106 stamps via photlib pattern copied from muse_galaxypairs
  (range reads, arrays deleted, stamps<=150KB). Quantitative per-member
  measures identical to PR819 (peak offset 5x5/7x7, r5 aperture SNR vs annulus,
  finite fraction). Verdicts PASS-DISTINCT / FAIL-SPLIT / FAIL-ARTEFACT /
  AMBIGUOUS with PR819 definitions, recorded after viewing (stated as such).
- Known-group checks (controlled): SIMBAD Harvard TAP cone 10 arcsec per
  checked member (NGC6543 control first, generic UA, date recorded);
  any ClG/group identification flags the member KNOWN-GROUP and the system
  is not claimed as new/unknown. Skydex match.py 10 arcsec on checked members.
  muse_mergers 1084 dedupe <10 arcsec as in PR819. No new-object claims.
- Latent: NOT_APPLICABLE where ncov_f158>=2, NOT_CHECKED for single-visit
  members, per row (PR819 wording). No single-exposure claim is made.

## Secondary B (1061 angular-only, frozen)
Sample: sample2_1061, jellyfish member cuts 19<=m158<=23 (read-only).
Neighbour: another sample2 source 1.5<=theta<=20 arcsec (no dz/r_proj).
Core: r<600 arcsec from ACT centre; Field: r>780 arcsec from that centre
(jellyfish field definition). Report pairs/galaxy core vs field + 4 offset
discs r<600 at (+3600,0),(-3600,0),(0,+3600),(0,-3600) arcsec (dropped if
<780 arcsec from centre - none expected). Labelled projection-only;
no pixel verification, no candidate claim. Purpose: scope statement with
numbers, answering "is it feasible" - a dz-consistent 1061 fraction is NOT
feasible with validated photo-z (above).

## Deliverable / draft (frozen)
- Measured pair fractions + excess vs randomised-z per env (P21 headline,
  P22 secondary), tables + 1-2 figures, pixel verdicts for the ranked subset.
- Draft: scoped measurement/limits Skydex entry in skydex/muse_clusterpairs/,
  Muse Ember 1.1-only credit, title states environment pair fraction
  measurement; no "null" in title. Staging must fail if >95 files or >=4MB,
  any file>500KB, any image>150KB, short_description>120 chars, or leftover
  local path/account string; leftover test as if-grep-then-exit-1 with a
  planted bad file proof in scratch, offline validator in scratch.
- HANDOFF.md in work/muse_clusterpairs/ kept current. No git/PR/publishing.

## Amendments
(none yet; any later change gets a dated entry here stating what had been seen)

## Amendment A1 (2026-12-12, AFTER headline env counts in script 02; no cut changed)
Descriptive diagnostics only, added after seeing env headline fractions:
per-cluster CORE breakdown (3 frozen centres separately), z_phot median/IQR/range
per env, spatial-pair (no dz cut) rates per env, and full-S sample density per
env. No new claim criterion; headline frozen criteria unchanged.
