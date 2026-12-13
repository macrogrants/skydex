# muse_superclusters - frozen rules (written BEFORE any density map / excess region computed)

Date frozen: 2026-12-12 (wave-11). Any later change = dated amendment stating what
had been seen at that point.

## Central caveat (stated in every claim)
Most sources have NO redshift. "Supercluster" here means ONLY a degree-scale
projected overdensity in 2D catalogue (sky) space, defined algorithmically below.
A projected overdensity is NOT a 3D supercluster: it can be a chance line-of-sight
stack of unrelated systems, a real large-scale complex integrated over all
redshifts, a depth/coverage step in the mosaic, or a mixture. No 3D structure,
no distance, and no new supercluster is claimed from projected density alone.
The deliverable is a census: super-threshold area/counts vs identical-pipeline
shuffled controls per field, plus a read-only inventory of already-known /
already-classified cluster centres that fall inside any excess region
(reach-through to known systems). Galaxies and clusters inside excess regions
are catalogued objects in dense projected sky, not new objects.

## Novelty / overlap checked BEFORE freezing (2026-12-12, index not rebuilt)
- Skydex index read (not rebuilt; concurrent agents): work/skydex_index/VERSION.txt
  = commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc, 2026-12-12T20:31:28Z,
  657 findings. grep -i "supercluster|super-cluster" in findings.csv: NO entry.
- Boundaries against the two named neighbours, read before freezing:
  * muse_clusters (PR700, roman-commissioning-galaxy-cluster-search-limits):
    red-sequence OVERdensity at R=90 arcsec, candidate single systems, slice
    FRACTION test, pixel classification of every unmatched candidate (73
    unmatched unique positions: 54 coverage-edge, 15 bright-star, 4 projection,
    0 credible; 22/130 real candidates matched to a SIMBAD ClG within 180 arcsec).
    This search is NOT that: no colour slice, no 90-arcsec aperture, no single
    system claimed. It only READS those centres back (see inventory below).
  * muse_voids (PR851, roman-commissioning-void-galaxy-census-limits): the
    OPPOSITE sign - projected UNDERdensity, R=4 arcmin top-hat on a 1-arcmin
    grid, threshold 0.60x field median, depth-qualified coverage (>=2 F158
    visits), bright-source exclusion, uniform + depth-stratified shuffles.
    This search mirrors that METHOD at large scale and opposite sign only;
    it computes no underdensity and reuses no void survivor.
- Verdict: NOT a duplicate. Novelty condition for proceeding is met. If this
  check had found a degree-scale projected-overdensity census, the search
  would have stopped here.
- Latent-image test: N/A stated for catalogue/coadd-based work. No source is
  claimed from a single date/visit; the parent sample rests on multi-visit L3
  coadds (nvis>=2 recorded per source) and no individual object is claimed.

## Resource gate (this agent brief, newest wins)
Cap 1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in
shell AND os.environ at script tops before numpy import; <20 GB per process;
ps check after 1 min of any worker; 1-min load checked before EACH worker
launch, start only if <27, launch nothing at >=27 under this brief (stricter
than the project <27/>=32 gate; short steps exempt). Own folders ONLY:
code/muse_superclusters/, work/muse_superclusters/, skydex/muse_superclusters/.
No git/PRs/publishing, no edits to other agents files (read-only reuse only).

## Fields (frozen)
Programs 1049 (COSMOS), 1062 (EDFS/HLTDS demo) and 1084 (PFAC deep field):
the same three fields as muse_clusters and muse_voids, so their verified
cluster centres and void controls are directly comparable. Other programs
(1020, 1089 disjoint pointings; 1061 Abell 3128 field) are NOT searched here.

## Galaxy catalogue sample (frozen, read-only reuse)
Per field: work/muse_mergers/parent_<prog>.parquet (consolidated F158
detections on a 0.5 arcsec grid; parent cuts frozen there: 18.0<=m158<=24.0,
median aper08 S/N>=8, median is_extended>0.5, semimajor>=0.12 arcsec,
fluxfrac_radius_50>=0.12 arcsec, psf_flags==0, nrows>=3, nvis>=2).
Exactly the muse_voids sample, so the two censuses differ only in scale/sign.
This agent does not edit that file; scripts read it read-only.

## Supercluster (large-scale overdensity) algorithm (frozen, 2D only)
- Tangent plane per field about the median (ra,dec) of the galaxy sample:
  x=(ra-ra0)*cos(dec0), y=dec-dec0, arcmin (voids convention).
- Grid centres every 1.0 arcmin over the sample bounding box.
- Aperture: circle radius R=20.0 arcmin (40 arcmin = 0.67 deg diameter
  top-hat; within the brief 30-60 arcmin scale range, >5x the void radius
  and >13x the cluster aperture radius). Area pi*R^2 = 1256.6 arcmin^2.
- Density estimator (grid-binned form of the voids top-hat, frozen): each
  galaxy is assigned to its nearest 1-arcmin grid cell; N(centre) is the sum
  of cell counts for cell centres within R of the centre (disc kernel,
  convolution). This is the same top-hat count on the same 1-arcmin grid,
  evaluated by convolution; binning shifts individual galaxies by <0.71 arcmin,
  negligible at R=20 arcmin, and the identical binning is used for controls.
- Coverage proxy (independent of galaxy density, voids A1 rule): a grid point
  is covered if within 2.5 arcmin of a depth-qualified F158 sky cell
  (>=2 distinct F158 visits, from work/highz/cat/<prog>/meta_*.csv; cell size
  5000 px * 0.055 arcsec = 4.583 arcmin). Aperture coverage fraction =
  covered fraction of the 1-arcmin grid cells inside the aperture disc.
  ELIGIBLE centre: coverage fraction >= 0.90. (Centres failing this are
  excluded, never counted as excess - coverage holes are not overdensities,
  and partial coverage would fake both signs.)
- Bright-source exclusion: centre excluded if within 2.0 arcmin of any
  parent-sample source with m158 < 18.5 (voids rule verbatim; at R=20 arcmin a
  single bright star cannot manufacture a degree-scale excess, so this is a
  conservative local exclusion, recorded per centre).
- Field reference: median N_med over eligible centres (per field).
- SUPER-THRESHOLD aperture (frozen, mirror of the voids 0.60 rule):
  N >= 1.40 * N_med (>=40% overdense vs field median projected density).
  No tuning to survivors.
- Excess regions: connected components (8-connectivity on the 1-arcmin grid)
  of super-threshold apertures; a region is reported only if it contains
  >=5 grid cells. Region stats: n_cells (= area in arcmin^2 at 1x1 arcmin),
  mean/max N/N_med, centre (mean of cells, back to ra/dec), galaxy count in
  the union of region apertures (galaxies whose binned cell lies within R of
  any region cell; dilated-mask count, identical for controls).
- Excess galaxies: parent sources in the union over ALL super-threshold
  cells (reported regions and smaller components kept separate in tables).

## Bright-limit sensitivity (frozen, same algorithm)
Repeat the identical procedure on the m158<=22.0 subset (same eligibility,
same R, threshold 1.40x its own median). If excesses exist only at the faint
limit they are depth/completeness suspects; both results are reported.

## Controls (frozen, identical pipeline/cuts/thresholds, seed 20261212)
(a) Uniform-position shuffle: galaxy positions redrawn uniformly over the
covered footprint (depth-qualified covered 0.5-arcmin sample points + uniform
jitter +-0.25 arcmin, as voids), magnitudes kept as a set; recompute binned
densities, own median, super-threshold cells/fraction/area, regions>=5.
20 realisations per field.
(b) Depth-stratified shuffle: as (a) but positions redrawn within strata of
local F158 depth proxy = number of distinct F158 visits of the nearest sky
cell. 20 realisations per field. Preserves coverage/depth steps, so
(real - (b)) isolates clustering beyond steps.
(c) Magnitude shuffle (diagnostic): magnitudes permuted among positions
(100x); median m158 of excess-union galaxies vs shuffled.
Headline comparison per field: real vs (a) and (b) super-threshold cell count,
fraction of eligible centres, area (arcmin^2), and regions>=5, as mean+-sd
over the 20 realisations. Errors are shuffle/bootstrap/Poisson only - cosmic
variance is a caveat, not folded in, and said so.

## Planted-signal test (frozen design, catalogue-level only)
Into uniform-shuffle catalogues (same N, same footprint), inject extra points
uniform in a disc of radius R=20 arcmin centred on a randomly chosen eligible
centre (5 centres per field per level, seed 20261212): extra counts =
{0.2, 0.4, 0.8} x N_med(real field). Recovery = injected centre is
super-threshold (>=1.40x the planted catalogue own median) under the identical
pipeline. This tests the finder on catalogue synthetics, NOT pixel-level
completeness; stated plainly. No tuning of threshold from this test.

## Member-cluster inventory / pixel-catalogue verification (frozen, read-only)
Sources (never edited, centres taken as published by muse_clusters PR700):
- VERIFIED centres: work/muse_clusters/results/nearest_clg_all.csv rows with
  nearest SIMBAD ClG within 180 arcsec (the clusters continuation matched
  rule; 22 of 130 real v3 candidates). These are reaches to known systems.
- UNVERIFIED centres (listed separately, NOT counted as members):
  work/muse_clusters/results/pixel_classifications.csv (73 unmatched unique
  positions pixel-classified coverage-edge / bright-star / projection; the
  clusters search found 0 credible). A centre in this list inside an excess
  region is an artefact/projection neighbour, not a member cluster.
For each centre: inside a reported excess region = centre within R=20 arcmin
of any super-threshold cell of a >=5-cell region in the same field (distance
to nearest region cell recorded, plus nearest region id). Report per region:
n verified inside (with names/distances), n unverified inside (with pixel
class), and the same counts for the field as a whole. NO new supercluster is
claimed from projected density alone, regardless of inventory outcome; if an
excess region contains verified clusters the wording is "projected excess
region reaching known cluster(s) X, Y", never "new supercluster".
Second-way check: density-ratio maps (figures) with verified/unverified
centres overplotted, so the excess can be seen against the centres by eye.
Latent test N/A (multi-visit coadd census; no single-date source claimed).

## Known-object / catalogue checks (frozen)
No new individual object is claimed, so no SIMBAD cone is run on galaxies.
Reach-through names/distances are the muse_clusters SIMBAD results already on
disk (Harvard TAP, Abell 3128 control OK there; reused read-only, not requoted
as a new query). Skydex index: novelty grep above (index not rebuilt, stated).
NED: not checked (stated). DESI/redshifts: not used; most sources have none.

## Draft rule (frozen)
Stage ONLY a scoped census/limits entry in skydex/muse_superclusters/
(super-threshold area/counts vs controls per field, planted recovery, member
inventory of any excess region, projection caveat front and centre; or a
bounded null if no excess survives the stratified control).
Credit: house three-name credit per AGENTS_COMMON.md (discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by/measured_by with Claude (AI agents)).
Staging limits: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
planted-file proof of the leftover-path test, offline validator run on a
scratch copy. No publishing, no git.

## Amendments
(none yet - dated entries appended below if the pipeline forces a change,
stating what had been seen at that point)

### A1 - 2026-12-12 (AFTER seeing v1 R=20 results; primary R=20 unchanged, sensitivity scale added)
Seen in v1 (R=20 arcmin, threshold 1.40x median unchanged): eligible centres
81/5329 (1049), 73 (1062), 13 (1084); super-threshold cells 0 in all three
fields and both magnitude subsets; real max ratios 1.040 / 1.017 / 1.087;
uniform and stratified controls also 0 super cells (controls_*.json, chain.log).
Diagnosis: the fields are only 66-102 arcmin wide, so a 40-arcmin-diameter disc
with >=90% depth-qualified coverage leaves <2% of centres, all in
well-covered interiors; the eligible median is therefore an interior-only
reference and the R=20 census, while valid as stated, has almost no
independent apertures (especially 1084: 13 centres).
Coverage-only feasibility check (covered grid + bright distances only; no
galaxy-density survivor was looked at for choosing this): eligible counts at
R=15 arcmin are 170/116/35 and at R=10 arcmin 294/201/79 (1049/1062/1084).
Fix (sensitivity only; primary definition above is NOT changed and v1 R=20
numbers above are the primary result):
- Add a sensitivity scale R=10.0 arcmin (20 arcmin diameter, 2.5x the void
  radius) with EVERYTHING else identical: 1-arcmin grid, coverage>=0.90
  depth-qualified, bright exclusion 2 arcmin, threshold 1.40x own median,
  >=5-cell regions, uniform + stratified controls x20, planted test,
  bright m<=22 subset, and the same read-only cluster inventory
  (inside = within R=10 arcmin of a reported region cell).
- Both scales are reported side by side in the draft; neither is tuned to
  survivors (threshold was frozen before either scale was seen, and the
  R=10 density had not been computed when this amendment was written).
