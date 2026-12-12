# muse_galaxypairs frozen rules — written 2026-12-12 17:34 UTC, BEFORE any pair counting

## Boundary (distinct from neighbouring wave searches)
- Distinct from wave-2 muse_mergers (PR 741): that search ranked morphology
  (ellipticity/size/segment/growth/nn-distance) in 1049/1062/1084 parents, inspected
  top-20/field stamps, and made no photo-z cut. This search is a statistical census of
  projected pairs whose wave-3 photo-z values agree, in PFAC program 1084 only, in the
  validated z<0.5 range only. Objects already in muse_mergers draft tables are flagged
  as overlaps and not re-claimed (see dedupe below).
- Distinct from wave-1 muse_clusters (PR 700) and paused qsopair work: no cluster
  overdensity claim, no quasar claim. Pairs here are galaxy-galaxy, both members
  extended catalogue sources with photo-z.
- No spectroscopic confirmation is claimed for any pair. Wording is always
  "photo-z-consistent pair candidate" (or "projected pair").

## What had been seen before this file was frozen
- AGENTS_COMMON.md fully; progress.md sections 2, 3, 7; progress-muse.md
  (wave-3 photo-z entry and wave-5 definition of this search).
- work/muse_photoz/HANDOFF.md and RULES.md, work/muse_photoz/metrics.csv,
  fit_summary.json, cutflow_sample.csv: sample S = 54,088 extended sources
  (master 3,285,788 -> cuts in wave-3 RULES); held-out test (61 DESI galaxies,
  0.05<z<0.5, train/test split by targetid parity, test never fitted):
  bias +0.033, NMAD 0.086, std 0.080, RMSE 0.083, corr 0.50, slope 0.24,
  catastrophic |dz|/(1+z)>0.15 in 1/61; permuted-z control NMAD 0.094,
  catastrophic 9.8%. Bins: z<0.25 NMAD 0.044 (n=31), z>=0.25 NMAD 0.051 (n=30);
  m_f158<=21 NMAD 0.093 (n=49), m_f158>21 NMAD 0.044 (n=12, low-n).
  Full-sample z_phot spans only 0.067-0.463 because it is a kNN mean over
  training neighbours with z_spec 0.061-0.495: values outside the training
  range are impossible by construction, so a z_phot in [0.06,0.49] does NOT
  prove the true redshift is in that range for faint sources whose true
  population extends beyond it. This is why the magnitude tier below matters.
- Inventory counts only (no pair was counted, no separation/dz distribution
  looked at): sample_photoz.parquet has 54,088 rows, z_phot finite for all,
  m_f158<=21: 3,059 rows; m_f158<=22: 9,258 rows; is_outlier (wave-3 d1>D_out,
  ncol>=3) fraction 31% overall, 20% at m<=21. Validation test objects have
  ncol 3 (32) or 4 (29), median m_f158 20.30, range 18.89-23.18.
  PFAC footprint of S: RA 261.33-267.00, Dec 72.43-73.85.
- muse_mergers HANDOFF/summary/classifications.csv inventory (positions only,
  for the dedupe flag defined below; no pixel verdict reused as evidence here).

## Input photo-z table (step 1: reuse with provenance verification, read-only)
- Wave-3 products work/muse_photoz/sample.parquet (54,088 rows) and
  sample_photoz.parquet (same rows + z_phot, z_width_wstd, d1, d10, is_outlier,
  far_sparse), built by code/muse_photoz/01_build.py + 02_fit.py from
  work/highz/master/1084_{0..3}.parquet and the DESI list in
  work/highz/spec/field_redshifts_desi.csv (see wave-3 HANDOFF/RULES for full
  provenance). They are complete (row count, sid set, z range and metrics.csv
  all cross-checked in script 01_verify.py before any pair counting); therefore
  they are REUSED read-only and the wave-3 scripts are NOT rerun over another
  agent's folders. Any mismatch found in verification stops the search and is
  reported, not silently rebuilt.

## Sample for pair counting — frozen tiers
Reuse wave-3 sample S definition exactly (its cuts 1-5: cell x,y in [100,4900);
m_f158 in [17,24], S/N_f158>=8; >=4 of 5 filters S/N>=5; ext_f158>=0.5;
ncol>=2; 54,088 sources). Then, for PAIR counting only:
- Primary validated sample P21: z_phot in [0.06, 0.49] AND m_f158 <= 21.0
  (both members) — the tier with n=49 held-out test objects, NMAD 0.093,
  close to the overall held-out NMAD 0.086 used for the dz tolerance below.
  The m>21 test bin has n=12 and is explicitly low-n in wave-3, so no
  validated scatter is claimed there. Additionally require, for both members:
  ncol >= 3 (validation objects all have ncol>=3; 2-colour estimates rest on
  missing F087 and are not used) and NOT is_outlier (d1>D_out=0.923 with
  ncol>=3): a colour outlier's kNN z is an extrapolation off the training
  locus, so its z_phot is not trusted for pair matching.
- Secondary tier P22 (reported counts only, labelled magnitude-extrapolated,
  never sufficient alone for a draft candidate): same but m_f158 <= 22.0.
- Full sample S counts (m<=24) are reported for the separation/dz grid
  completeness check only, labelled unvalidated for pair-z matching.
- Per-member fields recorded: sid, ra, dec, cell, x, y, m_f158, all five
  aper02 mags and colours, ncol, d1, is_outlier, z_phot, z_width_wstd,
  ncov_f158, single_visit flag.

## Pair definition — frozen
Cosmology for projected physical separation: flat LambdaCDM H0=70 km/s/Mpc,
Om0=0.3, Ode0=0.7 (astropy cosmology). r_proj uses z_mean=(z1+z2)/2.
Angular separation theta uses cos(dec) scaling on RA differences
(checked against a known close pair in the sample before counting; unit test
in script 02_pairs.py asserts theta for the two DESI validation neighbours
recovered in wave-3 at <0.6 arcsec scale / a hand-computed pair).

Primary close-pair definition (for candidate selection):
  1.5 <= theta <= 20 arcsec, AND r_proj(z_mean) <= 100 kpc, AND
  |z1-z2| <= 2 * U where U = NMAD * (1+z_mean), NMAD = 0.086 (held-out overall).
The dz tolerance is derived from the validation scatter as follows: held-out
NMAD of dz is 0.086 at z~0.25 (i.e. ~0.069 in dz/(1+z)); the pair difference of
two independent estimates has scatter sqrt(2)*0.086=0.122 in dz, so
2*U = 0.172*(1+z_mean) (~0.21 at z=0.25) is ~1.8 sigma of the difference
distribution and retains most true pairs while rejecting far-separated z.
It is deliberately in the prompt's suggested form; the equivalent absolute
numbers are stated here so the inflation by (1+z) is transparent. The
validation slope is only 0.24 and the permuted-z control NMAD (0.094) is
barely worse than the real one (0.086), so photo-z agreement is weak evidence:
this is quantified, not hidden, via the controls below.

Complete frozen census grid (all cells reported, no stopping at close pairs):
- theta bins (arcsec): [1.5,3), [3,5), [5,10), [10,20), [20,40)
- dz bins in units of U=0.086*(1+z_mean): [0,1), [1,2), [2,4)
- z_mean bins: [0.06,0.20), [0.20,0.35), [0.35,0.49]
- r_proj bins (kpc): [0,20), [20,50), [50,100), [100,200)  (cross-tabulated
  against theta for dz<=2U only, to keep tables readable; full pair list saved)
- Tiers: P21 (headline), P22 and S (completeness, labelled).
Pairs with theta<1.5 arcsec are excluded from the primary definition
(blending/segmentation-split risk at ~13 Roman F158 pixels is still present
above 1.5; pixel verification must reject splits) but counted in a separate
[0.5,1.5) diagnostic bin so the exclusion cost is visible.
A "system" for pixel/draft purposes is a connected component of the graph
whose edges are primary-definition pairs (triples+ reported as systems,
not as independent pairs, in candidate lists; pair counts remain pair counts).

## Controls — frozen (built before unblinding excesses; reported per grid cell)
C1 Randomised-z: permute z_phot (with its member's mag/colour-independent
   position fixed) among the tier's members, 200 permutations
   (numpy RandomState(20261212) base, seeds recorded), recompute primary and
   grid counts from the SAME spatial pair list each time. Preserves spatial
   distribution and the z_phot marginal distribution exactly; destroys any
   true position-z correlation.
C2 Shifted-position: shift all positions by (+300",0), (-300",0), (0,+300"),
   (0,-300") in a tangent plane about the field centre (300" >> 40" max grid
   sep, << field size ~5 deg), recount spatial pairs + dz/r_proj cuts with
   real z unchanged. Edge losses (sources shifted off the sample footprint)
   are counted and stated; no wrap-around is assumed.
C3 Photo-z scatter propagation: perturb each z_phot by Gaussian(0, 0.086)
   (absolute NMAD; also a run with sigma from the m<=21 bin NMAD 0.093),
   clip to [0.0,0.6], 200 realisations (seed 20261213), recount primary-bin
   total. If the perturbed-count spread covers the C1 mean, the excess is
   declared not robust to the stated scatter.

## Frozen excess criterion and trial honesty
- Primary combined bin (P21, theta 1.5-20", dz<=2U, r_proj<=100 kpc):
  excess is "significant" only if real exceeds the C1 mean by >=3 sigma
  (sigma = sd of the 200 C1 counts) AND real > max(C2 counts).
- Any single grid cell (5 theta x 3 dz x 3 z_mean = 45 cells in P21) is
  claimed only at >=3.5 sigma vs C1 (approx. Bonferroni for 45 cells) and
  real > max(C2 in that cell). Cells at 3-3.5 sigma are reported as hints.
- Excess counts are also reported as excess fraction of the primary bin and
  as an implied physical-pair fraction = excess/real with the C3 spread.
  Poisson counting error is reported alongside but never used alone, since
  C1/C2 encode the clustering+scatter trials.
- If the primary bin shows no significant excess, the result is a scoped
  limits statement (upper bound on excess close pairs in P21), and individual
  pixel-verified systems may still be listed as candidates only if they pass
  every pixel/catalogue cut below; the draft then frames them as individual
  photo-z-consistent candidates without a population-excess claim.

## Pixel verification — frozen criteria (L3 cutouts, fetched then deleted)
Subset frozen now, before counting: from P21 primary-definition systems,
pixel-check ALL systems with theta<=20" if their number is <=40; if more,
check the 40 smallest-theta systems and state the truncation (counting grid
is unaffected). For each checked system fetch L3 coadd cutouts (F158 primary;
F106/F129/F184 for the same cell/visit where the wave-3 meta table has them)
via read-only HTTP range reads reusing code/highz/l3io.py / muse_mergers
photlib patterns copied into code/muse_galaxypairs/ (raw arrays deleted after
PNG stamps are written; stamps <=150 KB each go in the draft only for
candidates actually claimed).
Per member, quantitative stamp measures: local peak offset within 5x5 px of
catalogue position, r=5px aperture S/N vs local annulus, non-finite fraction.
Verdicts (visual class recorded after viewing stamps, stated as such):
- PASS-DISTINCT: two (or more) distinct galaxy centres, each within 3 px of a
  catalogue position, each aperture S/N>=5, visually two separate extended
  sources (not knots of one galaxy), no spike/edge/streak artefact at either
  centre. Sub-flag INTERACTING if a bridge/tidal distortion connects them.
- FAIL-SPLIT: a single galaxy (one envelope/centroid) split into two catalogue
  sources, or second "member" is a knot/clump/star-forming region of the first.
- FAIL-ARTEFACT: saturated star/spike, cell edge, streak, or no centred source.
- AMBIGUOUS: anything else (recorded, never claimed).
- Colour dissimilarity note: catalogue Delta(m129-m158) and Delta(m106-m129)
  between members recorded; |Delta colour| > 0.5 mag in either colour flags
  PROJECTION-SUSPECT (still pixel-passable as distinct galaxies, but the draft
  states dissimilar colours argue against a common-redshift pair).
- Companion/artefact check: any additional bright source in the stamp is
  noted; a system whose "second member" is a foreground star (pointlike,
  saturated core) is FAIL-ARTEFACT.
Latent-image applicability: members are multi-visit linked catalogue sources
(master links visits); per member ncov_f158/single_visit are recorded. The
latent test is stated NOT_APPLICABLE for members with ncov_f158>=2 (claim
rests on the stacked multi-visit catalogue, flux present across visits) and
NOT_CHECKED for single-visit members (ncov_f158<2); a candidate with a
single-visit member is flagged as such in every table/draft and the latent
test outcome is stated per candidate. No candidate is claimed from a single
exposure.

## Catalogue checks — frozen (final candidates only, after pixel PASS)
- SIMBAD cone 10 arcsec per member via Harvard TAP (control query NGC 6543
  must return rows first; generic UA; <=4 concurrent; query date recorded).
  Failure = "not checked" with reason, never silently empty.
- Skydex index: build/refresh per AGENTS_COMMON then
  code/skydex/match.py cones (10") on candidate positions.
- muse_mergers dedupe: match each system/member/centroid against
  work/muse_mergers/classifications.csv prog==1084 positions (90 targets:
  60 top + 30 controls across fields; 1084 subset) and the 3 clear-candidate
  positions in work/muse_mergers/clear.csv, radius 10 arcsec. Any hit is
  flagged OVERLAP-MERGERS with that code and the system is not re-claimed as
  new (it may be listed as a flagged cross-reference).

## Draft decision — frozen
- If >=1 P21 primary system passes pixel PASS-DISTINCT, is not
  OVERLAP-MERGERS, and has no SIMBAD known-pair identification: draft a
  candidates entry in skydex/muse_galaxypairs/ framed strictly as
  "photo-z-consistent projected pair candidates (no spectroscopic
  confirmation)", with per-system theta, r_proj, dz/U, mags, colours,
  pixel verdict, catalogue checks, latent applicability.
- If none pass: draft a scoped limits entry (search/limits title, no "null"):
  P21 sample, grid, real vs C1/C2/C3 counts, excess upper bound, pixel
  verdict summary. Coordinator decides publication either way.
- Staging: must fail if >95 files or >=4 MB total, any file >500 KB, any
  image >150 KB, short_description >120 chars, or leftover local
  path/account string; leftover test written `if grep ...; then exit 1; fi`
  and proven with a planted bad file in a scratch dry-run; offline validator
  run in the scratch copy. Default credit lines per AGENTS_COMMON.md
  (three names) unless the coordinator instructed otherwise for this wave.
- Multi-visit sources: latent applicability stated per candidate as above.

## Amendments (dated; none before first pair count)
- 2026-12-12 A1 (before any pair counting, after script-design review; no pair
  counts, separations or dz distributions had been looked at): the C2
  shifted-position control as first written (shift ALL positions by a constant
  300 arcsec) is mathematically vacuous, because a uniform translation
  preserves every inter-source separation exactly. It is replaced by:
  C2a per-source displacement — each position displaced by exactly 300 arcsec
  in a uniformly random direction (RandomState(20261214), 20 realisations),
  z unchanged, pairs recounted (destroys <~300 arcsec clustering, preserves
  smoothed density; edge losses negligible at 300 arcsec vs ~5-degree field);
  and C2b cross-shift — original vs uniformly shifted (+300"/-300"/0/+300"/
  0/-300") catalogues, cross pairs theta<=40 arcsec with dz/r_proj cuts,
  divided by 2 (cross-match neighbour counts are not halved as within-catalogue
  unordered pairs are). The frozen excess criterion's "max(C2 counts)" now
  means max over C2a realisations and C2b/2 values. C1 and C3 unchanged.
- 2026-12-12 A2 (before any pixel stamp was fetched or viewed; catalogue
  positions only): the wave-3 master contains duplicate detections of the
  same sky source in overlapping cell families (e.g. 261p72x32y70 vs
  270p72x67y70 at identical RA/Dec to <0.1 arcsec, near-identical mags);
  P21 has 168 pairs with theta<0.5 arcsec from this. Pair COUNTS above are
  unchanged (real and all controls use the same spatial pair list, so the
  duplication inflates numerator and controls alike and the excess test is
  unaffected), but for SYSTEM definition and pixel verification, members
  within 0.5 arcsec of each other are collapsed to one representative
  (smallest sid) — they are one galaxy detected twice, not a pair. Systems
  are then rebuilt from deduplicated members for the pixel subset only.
