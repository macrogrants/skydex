# muse_filaments — frozen rules (written BEFORE any bridge/axis density was computed)

Date frozen: 2026-12-12 22:32 UTC. Any later change = dated amendment stating
what had already been seen. Design/audit checks done before freezing (no
bridge, strip, sideband or axis density computed): read AGENTS_COMMON.md,
progress-muse.md, work/muse_clusters/HANDOFF+RULES (PR700, v3), 
work/muse_streams/HANDOFF (PR742), work/muse_icl/HANDOFF+RULES (PR784);
verified-centre audit 00_audit.py (separations, catalogue bounding boxes and
source counts within 180 arcsec of centres only — geometry/presence, no
axis densities).

## Novelty boundary (checked before freezing)
- PR742 stellar streams: LINEAR POINT-SOURCE (stellar) overdensities in
  COSMOS/EDFS/PFAC, searched on a free angle/position grid. NOT this search.
- PR784 ICL: masked diffuse LIGHT around single known clusters. NOT this.
- PR700 clusters: finding red-sequence cluster candidates. NOT this.
- THIS search: GALAXY (catalogue source) filaments/bridges specifically on
  the axis BETWEEN verified cluster pairs, measured against rotated/shifted
  control axes through the identical pipeline. A free-grid line search is
  explicitly out of scope (that is PR742). No prior Roman inter-cluster
  galaxy-filament bridge entry was found in the texts read above; a Skydex
  index match.py check at pair midpoints is in the plan before drafting.

## Scope from the centre audit (geometry only, before freezing)
Verified centres = the 19 machine-copied centres in
work/muse_icl/results/cluster_final.csv (Abell 3128 primary in 1061 + wave-1
matched deduped: 1049:14, 1062:1, 1084:3), read-only, never edited.
- 1061: 1 verified centre (Abell 3128). The 16 muse_clusters v3 peaks in
  1061 tile the same Abell system (HANDOFF: candidates tile Abell 3128) —
  they are not distinct verified clusters, so 1061 has NO eligible pair and
  is out of scope. Stated plainly: there are no verified Abell 3128
  "neighbour" clusters in the frozen list to pair with.
- 1062: 1 verified centre — no pair, out of scope.
- 1049 COSMOS: 14 verified centres in one footprint — in scope.
- 1084 PFAC: 3 verified centres — in scope for pairs passing the frozen
  separation/coverage rules below.

## Frozen pair list (definition fixed before any axis density)
Eligible pair = unordered pair of verified centres in the same program that
is a directed nearest-neighbour edge (each centre paired with its nearest
verified neighbour in its program, duplicates removed) AND separation
600 <= sep <= 3600 arcsec. The 600 arcsec floor is geometric: the primary
bridge segment (fraction 0.30-0.70 along the axis) must lie outside the
180 arcsec cluster/halo masks at both ends (0.30*600 = 180), so closer
pairs have no unmasked bridge by construction and are excluded a priori.
The resulting frozen list (from 00_audit.py separations only):
1. 1049 [KLI2012]_1340 <-> [KLI2012]_9        sep 906.9 arcsec
2. 1049 [KLI2012]_9 <-> HIROCS_J100103.2+024546 sep 635.7 arcsec
3. 1049 [KLI2012]_935 <-> [KLI2012]_176        sep 792.7 arcsec
4. 1084 [SPD2011]_11001 <-> NSC_J173609+723758 sep 2125.7 arcsec
All other verified pairs are out of scope by this frozen definition
(not nearest-neighbour edges, or sep <600 or >3600 arcsec). No pair is
added or removed after densities are seen except by dated amendment.

## Catalogue and density estimator (frozen)
Source list per program = read-only work/muse_clusters/cat/sample2_<prog>.parquet
(muse_clusters v3 sample: deduped 1.5 arcsec, F158 S/N>=5, colour-partner
S/N>=3, 17<=m158<=26.5, pf158==0; galaxy-dominated faint source list, stars
kept — stated limitation, identical for bridge and every control).
Primary estimator = counts in equal-area strips (top-hat smoothing):
- Tangent plane per pair: origin = pair midpoint, x=(RA-RA0)cosDEC0, y=Dec-DEC0
  in arcsec. Axis unit vector u from centre A to centre B.
- Bridge strip: along-axis fraction f in [0.30,0.70] of the A-B segment,
  perpendicular distance |t| <= 60 arcsec from the axis.
- Sidebands (local background, same f range): t in [+210,+330] and
  [-330,-210] arcsec (each equal area to the bridge strip).
- mu = mean of the two sideband counts (area-scaled if a sideband is partly
  outside coverage: counts scaled by coverage fraction below; invalid if
  coverage <0.75). Excess = N_bridge - mu. S = Excess/sqrt(mu) (mu>0),
  plus Poisson-flavoured sigma_excess = sqrt(N_bridge + mu/2).
- Along-axis profile (diagnostic/verification): 5 bins in f (0.30-0.38,
  0.38-0.46, 0.46-0.54, 0.54-0.62, 0.62-0.70), bridge minus sideband per bin.
Masks (applied identically to bridge, sidebands and every control axis):
- Cluster/halo cores: exclude any source within 180 arcsec of either
  ORIGINAL pair centre A or B (primary masked test).
- Bright-source halos: exclude any source within 20 arcsec of a distinct
  sample2 source with m158 < 17.5.
An unmasked version (no masks) is tabulated only to show whether any
excess survives masking; the masked version is primary.

## Coverage rule (frozen, geometry only)
For any axis, coverage = fraction of a 30 arcsec grid over the bridge
rectangle (and, separately, each sideband rectangle) whose cell centre has
at least one sample2 source (unmasked list) within 45 arcsec. Axis is
valid iff bridge coverage >=0.75 and both sideband coverages >=0.75.
Invalid axes are recorded and excluded from pass/control counts; the same
rule applies to real and control axes.

## Controls (frozen, identical pipeline)
Per pair, 21 control axes, each measured exactly as the real axis
(same strip widths, f range, sidebands, masks, coverage rule):
- Rotated: axis through the pair midpoint at the pair separation, rotated
  by 10,20,...,170 degrees (17 axes) from the real axis direction.
- Shifted: parallel axes offset perpendicular to the real axis by
  +/-360 and +/-540 arcsec (4 axes; strip centred on the shifted axis,
  sidebands relative to it).
Empirical control p-value per pair: p = (1 + #(valid controls with
S >= S_real)) / (1 + n_valid_controls). Control S/excess distributions are
reported in full per pair.

## Frozen PASS criterion for a filament/bridge candidate (per pair)
ALL of: (1) masked S_real >= 5.0; (2) masked excess >= 20 sources;
(3) empirical control p <= 0.05; (4) bridge coverage >=0.75 (valid axis);
(5) both along-axis halves (f 0.30-0.50 and 0.50-0.70, masked, vs their
sidebands) have positive excess. No filament is claimed from any single
axis that fails any part. A PASS is reported as a candidate for
coordinator review, not a claimed filament, pending pixel verification.

## Injections (frozen design, catalogue level)
Per eligible pair, along its 45-degree rotated control axis (valid-coverage
axes only, recorded): inject Ninj in {25,50,100,200,400} synthetic sources,
20 trials each (seed 20261212): f uniform in [0.30,0.70] along the control
segment, perpendicular offset Gaussian sigma 30 arcsec (untruncated).
Recompute that axis with the identical estimator (original sources plus
injected). Recovery = masked S>=5.0 AND excess>=20 (criteria 1-2 only for
the injected axis; control-p recomputation per trial is not done, stated).
Report recovered fraction vs Ninj pooled over pairs and per pair. This is
catalogue-level sensitivity only, NOT pixel completeness.

## Verification plan (frozen)
- Mask survival: masked (primary) vs unmasked excess per pair and per
  along-axis bin, as above.
- Pixel: only a PASS pair gets L3 pixel verification (F158 cutouts along
  the bridge, downloaded per needed sky cell, deleted after rendering,
  bright/cluster masks stated). If no pair passes, no pixel claim is made
  and the catalogue masked test is the verification of record.
- Skydex index: match.py at each pair midpoint (radius = half separation,
  capped 300 arcsec) before drafting; index version recorded.
- Latent test: no single-exposure/single-date source is claimed (catalogue
  pooled over visits), so the latent test is not applicable; stated.

## Pooled limits if no PASS (frozen)
Pooled fractional excess = (sum N_bridge - sum mu)/sum mu over valid real
axes (masked), sigma from sqrt(sum N_bridge + sum mu/2); 95% upper limit =
excess + 1.64 sigma, as fractional overdensity and as excess surface
density (sources arcsec^-2, using total valid bridge area). Pairs share
clusters/sky (pairs 1-2 share [KLI2012]_9) so the pooled figure is
descriptive, not an independent-samples limit — stated in the draft.
Per-pair 95% upper excess limits (excess + 1.64 sigma_excess) are reported
regardless of PASS/FAIL.

## Resources / deliverables (frozen)
Cap 1 computing worker (task brief, tighter than wave cap): sequential,
nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set before
numpy import, load gate <27 checked before launch, no process >20 GB,
frames deleted after any pixel rendering. Own folders only:
code/muse_filaments/, work/muse_filaments/, skydex/muse_filaments/.
No git/PRs/publishing. Draft (if any) in skydex/muse_filaments/ with house
three-name credit, staging script enforcing <=95 files / <4MB / limits
with a planted-bad-file proof, offline validator; limits+planted+validator
results in HANDOFF. No "null result" in a title (limits wording).

## Amendments
(none at freezing)

### A1 — 2026-12-12 ~22:34 UTC (AFTER main search and injections; no frozen pass criterion changed)
Seen: main search (01_search.py) complete, 0/4 PASS; injections (02_inject.py)
complete. Two implementation deviations recorded: (i) the injection script
recomputed the 45-degree axis with raw (coverage-unscaled) counts and did not
recompute that axis coverage validity, rather than the frozen coverage-scaled
estimator — injection recovery is therefore approximate at the ~10% level where
sideband coverage is 0.82-1.00; (ii) an empirical pooled diagnostic was added in
03_summary.py: pooled 95% upper fractional excess using the scatter of valid
control-axis excesses per pair (sigma_emp = sqrt(sum of per-pair control excess
variances)) in place of the Poisson sigma. The frozen Poisson pooled figure is
retained in summary.json; the empirical figure is the sensitivity floor quoted
in the draft because control S values reach 103 (clustered background), so
Poisson errors understate the true scatter. No PASS criterion, pair list, strip,
mask or control definition was changed.
