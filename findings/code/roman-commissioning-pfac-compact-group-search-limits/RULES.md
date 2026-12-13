# muse_compactgroups frozen rules - written 2026-12-13 01:45 UTC, BEFORE any compact-group counting

## Novelty FIRST (done before these rules; no group was counted before this file)
- Skydex index work/skydex_index/VERSION.txt: commit bc40040bc20dd6038abe8e65b5ea01
  2026-12-12T20:31:28Z, 657 findings. Grep findings.csv for compact-group /
  hickson / galaxy-triplet / galaxy-pair: only PFAC hits are
  roman-commissioning-pfac-photoz-validation-limits (PR 756) and
  roman-commissioning-pfac-galaxy-pair-search-limits (PR 819, pairs).
  Triplet entry PR 854 (roman-commissioning-pfac-galaxy-triplet-search-limits)
  was committed after that index version; progress-muse.md and README.md
  tables confirm it: exactly-3-galaxy PFAC photo-z triplets, real 44 vs
  randomised-z 43.36+/-1.07 (no excess).
- Boundary (stated here so the searches cannot be confused):
  * PR 819 pairs: exactly 2 galaxies, PFAC photo-z pair edges.
  * PR 854 triplets: exactly 3 galaxies, all 3 pairwise edges primary-pair.
  * PR 700 clusters (muse_clusters): red-sequence overdensities, aperture
    R=90 arcsec, frozen candidate N>=15 slice sources, excess>=10, S>=7,
    no photo-z pair edges, no <=40 arcsec diameter requirement.
  * THIS search: Hickson-style compact GROUPS of >=4 members, diameter
    (max pairwise separation) <=40 arcsec, magnitude-concordant, high
    surface density vs the field tier, PFAC photo-z primary (and, second,
    angular-only COSMOS/EDFS catalogue counts with stated limits).
  A >=4 system that is also a PR 700 cluster candidate or a PR 854 triplet
  sub-system is flagged as an overlap, not re-claimed. Components with
  >=10 members or diameter >40 arcsec are NOT compact groups here (they
  belong to the cluster/loose-group regime and are reported only as
  excluded-large components).
- Conclusion: not a duplicate. Proceed.

## What had been seen before this file
- AGENTS_COMMON.md entirely (newest wins: 1 worker for this brief, load gate
  start <27, nothing >=32; house credit Muse Ember 1.1 ONLY in any draft;
  staging <=95 files, <4 MB, <=500 KB/file, <=150 KB/image, short_description
  <=120 chars, leftover-path test proven planted).
- progress-muse.md (PR 854 triplets method and +0.6 sigma null; PR 700
  clusters v3 counts and pixel verdicts; PR 819 pairs 395 vs 396.4+/-1.4),
  README.md Skydex table.
- work/muse_triplets/{RULES.md,HANDOFF.md,summary.txt,triplet_summary.json}
  and code/muse_triplets/*.py (method copied/adapted, never edited);
  work/muse_galaxypairs/{RULES.md,HANDOFF.md,summary.txt};
  work/muse_photoz/{HANDOFF.md,fit_summary.json,metrics.csv} (read-only);
  work/muse_clusters/{RULES.md,HANDOFF.md} (PR 700 boundary, sample2 fields).
- Inventory only (no group counted, no diameter/dz/density distribution
  looked at): sample_photoz.parquet 54,088 rows, P21 raw 2,431 / P22 raw
  7,722 (PR 819/PR 854 counts); sample2_{1049,1062,1084}.parquet column
  lists and row counts (140,022 / 439,792 / 658,682; PR 700 HANDOFF);
  sample2 has NO cell/sid/photo-z/extendedness, so secondary pixel
  verification via cell x,y is NOT available from sample2 alone (see below).
  No member list, separation list or density list for any >=4 system was
  extracted before this file.

## Resource / delivery constraints (frozen)
- Own folders ONLY, created by this agent: code/muse_compactgroups/,
  work/muse_compactgroups/, skydex/muse_compactgroups/. No git/PRs/publishing.
- 1 computing worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR=1 set
  in os.environ before numpy import AND in shell; one process at a time;
  check 1-min load before EACH launch: start only if <27, nothing at >=32.
  No process >~20 GB. Retained footprint small; L3 range-reads only.
- Deliverable: group counts vs controls + dispositioned systems or scoped
  limits. No new group claimed from catalogue density alone without
  pixel + photo-z checks passing (and, for a candidate entry, a
  significant primary excess - see draft decision).

## Inputs (read-only, verified in step 01 before any counting)
- PFAC primary: wave-3 work/muse_photoz/sample_photoz.parquet (54,088 rows;
  held-out DESI test n=61, 0.05<z<0.5: bias +0.033, NMAD 0.086, slope 0.24,
  corr 0.50, catastrophic 1/61; permuted-z NMAD 0.094; z_phot spans only
  0.067-0.463 by construction). Reused read-only; wave-3 scripts NOT rerun.
- Secondary angular-only: work/muse_clusters/cat/sample2_{1049,1062}.parquet
  (PR 700 v3 sample2: F158 S/N>=5, colour partner S/N>=3, m158 17-26.5,
  median psf_flags==0, extended sources kept, NO morphology/extendedness
  column retained, NO photo-z, NO cell/x/y/sid). Used for angular counts
  only, labelled as such everywhere; stars cannot be excluded there.

## PFAC tiers and deduplication (identical to PR 819/PR 854, frozen)
- P21 primary: z_phot in [0.06,0.49] AND m_f158<=21.0 AND ncol>=3 AND NOT
  is_outlier (raw 2,431).
- P22 secondary: same but m_f158<=22.0 (raw 7,722), magnitude-extrapolated,
  never sufficient alone for a claim.
- Full S is NOT group-counted (unvalidated for z matching).
- Duplicate detections: within each tier, connected components of the
  theta<0.5 arcsec graph are collapsed to ONE representative (smallest sid),
  exactly as PR 854 (P21 dedup 2,267; P22 dedup 7,223 - reported, recomputed).
  ALL group counting/controls/pixel ranking use the deduplicated list.

## PFAC group definition (frozen; Hickson-style adapted to Roman+photo-z)
Cosmology flat LambdaCDM H0=70, Om0=0.3 (astropy, as PR 819/PR 854).
Angular separation exact: 3600*hypot(dRA*cos(dec_j), dDec) (unit-checked).

Primary-pair edge (PR 819/PR 854, unchanged):
  1.5 <= theta <= 20 arcsec AND r_proj(pair, z_mean_pair) <= 100 kpc AND
  |z_i-z_j| <= 2*U_pair, U_pair = 0.086*(1+z_mean_pair).
Spatial universe: deduped pairs with theta < 40 arcsec.

Primary compact group (headline): a connected component of the
primary-pair-edge graph on the deduped tier catalogue with:
  (a) N >= 4 members;
  (b) N <= 9 (components >=10 are excluded-large, reported separately;
      they are the PR 700/loose regime, not Hickson compact groups);
  (c) diameter Dmax = max pairwise theta <= 40 arcsec (compactness:
      the whole group fits in a 40 arcsec diameter; equivalently
      Hickson theta_G (smallest enclosing radius) <= ~20-23 arcsec);
  (d) min pairwise theta >= 1.5 arcsec (split/blend guard, as PR 854;
      components failing this are counted in a diagnostic, not primary);
  (e) magnitude concordance (Hickson within-3-mag rule): max(m_f158) -
      min(m_f158) <= 3.0 mag over members;
  (f) surface-density threshold: Sigma = N / (pi * R_G^2) >= 20 * Sigma_field,
      where R_G = max distance from the group centroid (tangent plane,
      arcsec) to a member, and Sigma_field = N_tier_dedup / A_footprint,
      A_footprint = (RA range)*(Dec range)*cos(dec_median) in arcsec^2
      over the deduped tier catalogue (exact numbers printed by script 02
      from the tier list only, before component counting is reported).
      Justification (stated a priori, not tuned): Sigma_field is the mean
      projected density of the same tier; a Hickson group is by definition
      a surface-density excursion, and 20x the mean is the order of the
      faintest Hickson systems vs the field. The threshold is applied to
      real and every control identically, so C1 (same positions) tests
      whether photo-z agreement, not geometry, drives any excess.
      Mean surface brightness mu_G = m_tot + 2.5*log10(pi*R_G^2),
      m_tot = -2.5*log10(sum 10^(-0.4*m_i)), is REPORTED for each group
      (Hickson mu_G<=26.0 is a low-z, photographic-plate, brightest-galaxy
      criterion; it is not a frozen gate here because at z~0.25 a
      m<=21 group of 4 within R_G~15 arcsec has mu_G~26-28 by construction
      - gating on 26.0 would select on distance/magnitude, not compactness.
      Reported values let a reviewer apply it.)
Isolation (Hickson-adapted sub-flag, reported real vs C1, NOT a primary gate):
  isolated = no deduped tier member OUTSIDE the group with
  m_f158 <= m_brightest(group)+3.0 within 3*R_G of the group centroid.
  (Hickson isolation uses 3*theta_G; here R_G is the centroid radius,
  the annular/population test is the same idea. Non-isolated groups are
  still counted primary; the isolated count is the stricter headline
  sub-count.)
A "group system" for pixel reporting is one primary component (members
listed once). Overlapping PR 854 triples inside a group are expected
(every >=4 primary component containing a triangle contains triples);
that overlap is flagged, not double-claimed.

Complete frozen census grid (all cells reported; P21 headline, P22 secondary):
  N bins [4,5,6-9], Dmax bins [0,20),[20,40] arcsec (min_theta>=1.5 only),
  isolation [isolated, not], z_mean bins [0.06,0.20),[0.20,0.35),[0.35,0.49].
  Excluded diagnostics reported: components N>=10, Dmax>40, min_theta<1.5,
  mag-range>3, Sigma<20x, each as a cut-flow line from the >=4 component list.

## PFAC controls (frozen; built before any excess is read)
C1 Randomised-z (PRIMARY null, PR 854 method): permute z_phot among deduped
  tier members (positions/magnitudes fixed), 200 permutations
  (RandomState(20261212) base), recompute primary-pair edges, components and
  ALL primary gates + isolation from the SAME spatial pair list (<40 arcsec)
  each time. Preserves clustering, magnitudes, geometry, Dmax, Sigma and
  the z marginal exactly; destroys only position-z correlation. This is
  the only control that can separate physical groups from chance assemblies
  of clustered pairs with concentrated z_phot.
C2a Displaced positions: each position displaced exactly 300 arcsec in a
  uniform random direction (RandomState(20261214), 20 realisations, as
  PR 854), z/magnitudes unchanged, spatial pairs + components recounted
  de novo. Destroys <300 arcsec clustering too: real >> C2a is expected
  from ordinary clustering and is NOT evidence of physical groups.
C3 Photo-z scatter: perturb each z_phot by Gaussian(0,0.086) (plus 0.093),
  clip [0.0,0.6], 200 realisations (RandomState(20261213)), recount primary
  groups from the same spatial pairs. If C3 spread rivals any real-C1 gap,
  no excess is robust.

Frozen excess criterion: "significant excess" only if real > C1_mean +
3*C1_sd (200 perms) AND real > max(C2a counts). Approx 95% upper bound on
excess over C1: max(0,excess) + 1.645*sqrt(max(real,1)+C1_sd^2) (as PR 854).
Any single grid cell claimed only at >=3.5 sigma vs C1 (Bonferroni-honest);
3-3.5 sigma = hint only, never a claim basis.

## Secondary angular-only census (COSMOS 1049 / EDFS 1062; frozen, scoped)
Sample: sample2_{1049,1062} with m158<=21.0 (bright tier matching the PFAC
primary magnitude limit; tier sizes reported by script 02b). NO photo-z,
NO extendedness (stars retained - stated limit), dedupe theta<0.5 arcsec
collapsed to brightest (smallest m158, tie smallest ra) as a secondary-only
rule (sample2 already deduped at 1.5 arcsec in PR 700 v2 build; the 0.5
collapse is still applied and reported).
Angular compact group (secondary): connected component of the graph with
edges 1.5<=theta<=20 arcsec, with N in [4,9], Dmax<=40 arcsec,
min_pairwise>=1.5, mag range<=3.0, Sigma>=20*Sigma_field (Sigma_field from
that program/tier footprint exactly as PFAC). No dz/r_proj term exists.
Controls (secondary): D1 displaced positions 300 arcsec x20 (RandomState
20261214, recount de novo); D2 magnitude-shuffle x200 (RandomState 20261212:
permute m158 among fixed positions, recount - preserves clustering and the
magnitude marginal, destroys any position-magnitude correlation; the C1
analogue available without redshifts). NO randomised-z control is possible
and none is pretended. Secondary counts are a projected-angular census
only: no physical group, no candidate and no entry claim rests on them.
Pixel verification: NOT done for secondary (sample2 has no cell/x/y; a
renaming/matching reconstruction would be a new catalogue, not attempted
here - stated limit). Secondary systems are listed (ranked table attached
by script) as projected angular systems at whatever rate the controls give.
If either secondary count is enormous (dense faint catalogue), that itself
is reported as the limit (surface-density selection in a star-contaminated
catalogue), not trimmed post hoc.

## Pixel verification - PFAC primary only (frozen)
Ranked subset: distinct P21 primary groups sorted by
(Dmax asc, dz_range/U_t asc where dz_range=max(z)-min(z), U_t=0.086*(1+zmean),
then member sids); pixel-check ALL if <=40, else top 40 (truncation stated
in every table/draft; counting grid unaffected). Cap = 40 stated here.
Per member: own-cell F158 stamp quant (peak offset in 7x7 px, which must be
<=3 px, r=5 px aperture S/N vs annulus >=5, finite fraction) exactly as
PR 819/PR 854; panel per group on the first member cell (F158+F106)
covering same-cell members; cross-cell / panel-truncated members get
own-cell zoom stamps (PR 854 amendment A1 adopted a priori here).
Verdicts (visual class after viewing, stated as such):
- PASS-GROUP: >=4 distinct galaxy centres, each within 3 px of catalogue
  position, each aperture S/N>=5, visually separate extended sources.
- FAIL-SPLIT: any member is a knot/split of another / one envelope.
- FAIL-ARTEFACT: saturated star/spike, cell edge, streak, no centred source.
- AMBIGUOUS: anything else (never claimed).
- Colour flag: max pairwise |Delta(m129-m158)| or |Delta(m106-m129)| >0.5 mag
  flags COLOUR-DISSIMILAR over all member pairs (still pixel-passable).
Latent test: catalogue search on multi-visit linked sources; latent-image
test N/A as a claim basis, per member ncov_f158/single_visit recorded as
NOT_APPLICABLE (ncov>=2) / NOT_CHECKED (single-visit), as PR 854. No claim
rests on a single exposure/date.

## Catalogue checks - frozen (pixel-checked PFAC groups unique members + centroids)
- SIMBAD cone 10 arcsec per member via Harvard TAP (control NGC 6543 must
  return rows first; generic client; <=4 concurrent; date recorded).
  Known-group flag: any member SIMBAD otype ClG/CGG/group or a named
  compact-group/cluster id within 10 arcsec flags the group
  KNOWN-GROUP-SUSPECT; plus a centroid cone of 60 arcsec for ClG/ClG-type
  otypes (PR 700 used 120-180 arcsec for R=90 arcsec clusters; 60 arcsec
  here matches Dmax<=40 arcsec). Suspect groups are not claimed as new.
  NED: separate TAP cone optionally only if SIMBAD path works; otherwise
  recorded "not checked" with reason (not pretended).
- Skydex index: existing work/skydex_index (version above, no rebuild) via
  code/skydex/match.py cones 10 arcsec on members, 60 arcsec on centroids.
- PR 700 overlap: centroid within 90 arcsec of a work/muse_clusters/results/
  candidates3_{1084}.csv (prog 1084) candidate flags OVERLAP-PR700.
- PR 854 overlap: any member in work/muse_triplets/system_verdicts.csv
  (40 pixel-checked triples) flagged informationally (expected by construction).
- muse_mergers dedupe: members vs work/muse_mergers/classifications.csv
  (prog==1084) 10 arcsec, as PR 854.

## Draft decision (frozen)
- Candidates entry ONLY if ALL of: PFAC P21 primary excess significant
  (above) AND >=1 P21 primary group PASS-GROUP at pixel level AND not
  KNOWN-GROUP-SUSPECT, not OVERLAP-PR700, no SIMBAD known-group id.
  Frame: "photo-z-consistent compact group candidates (no spectroscopic
  confirmation)".
- Otherwise (expected a priori given PR 819/PR 854 nulls, but NOT assumed):
  scoped limits entry (search/limits title, no "null" in title per house
  style), real vs C1/C2a/C3 (+ secondary D1/D2) counts at every cut, grid,
  cut-flow, pixel verdict summary, secondary scoped as catalogue-only.
- Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
  short_description <=120 chars, no leftover local path/account string;
  leftover test written as `if grep ...; then exit 1; fi` and proven with
  a planted bad file in a scratch dry-run; offline validator in scratch.
  Staging script must FAIL if either limit is exceeded.
- Credit: Muse Ember 1.1 ONLY (discoverer/measured_by/found_by house lines;
  no other AI attribution anywhere). No git/PRs/submissions by this agent.

## Amendments (dated; none before first group count)
- (none at freeze time)
