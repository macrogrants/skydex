# muse_icl — frozen rules (written BEFORE measuring any radial profile)

Date frozen: 2026-12-12 13:32 UTC. Any later change = dated amendment stating
what had already been seen. Design checks done before freezing (no cluster
profile measured): wave-1 cluster lists/HANDOFFs read; jellyfish frozen cluster
table read (same dedup); one 1049 L3 header + photometric calibration check
(data are MJy/sr at 0.055 arcsec/pix: aperture sums agree with catalogue nJy
at the expected factor ~71 nJy per data unit per pixel for bright sources);
cell-geometry checks (5000x5000 pix, 275 arcsec tiles, overlapping visits).

## Scope
NEW measurement (not a discovery claim by itself): masked radial
surface-brightness profiles of diffuse light around known clusters in Roman
L3 F158 coadds, with in-cell offset/field controls, quadrant (rotated-annulus)
consistency, a second filter, and synthetic diffuse-component injections.
Claim ICL fractions only under the frozen pass criterion below; otherwise
scoped limits. Coordinator decides publication.

## Resources (binding)
Max 2 computing workers; start a worker only while 1-min load < 26
(re-checked before each launch); keep 1 core on kurn free; `nice -n 19
ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in os.environ before
numpy/scipy import; no process >~20 GB; retained footprint <30 GB (L3 data
blocks are fetched by HTTP range requests and released per cell; nothing
retained). Own folders only: code/muse_icl/, work/muse_icl/,
skydex/muse_icl/. Read-only reuse: wave-1/jellyfish catalogues and cell lists
(work/muse_clusters/cat/, work/muse_jellyfish/results/cells_<prog>.csv).
No git/PRs/submissions; outside queries read-only, generic User-Agent.

## Frozen cluster list (19 = Abell 3128 primary + wave-1 matched, deduped)
Selection: (a) Abell 3128 (prog 1061, wave-1 positive-control field), centre
52.7347, -52.4720 (SIMBAD ACT-CL J0330.9-5228, as frozen by muse_jellyfish);
(b) every DISTINCT nearest-SIMBAD-ClG name among wave-1 muse_clusters real v3
candidates with nearest ClG <=180 arcsec (22 rows), deduplicated by
(program, SIMBAD name) keeping the first/highest-S peak: 14 in 1049, 1 in
1062, 3 in 1084. Centres = wave-1 v3 peak positions, machine-copied from
work/muse_jellyfish/results/clusters_frozen.csv by the setup script (that
file encodes exactly this dedup); the table is printed in
work/muse_icl/results/clusters_frozen.csv. No other clusters are added.

## Sky cells and filters (frozen)
Per cluster, ONE primary F158 L3 sky cell: among cells_<prog> rows with meta
centre within 400 arcsec (Abell 800 arcsec) of the cluster centre, take the
6 nearest by meta-centre distance, fetch their headers only, compute the
cluster-centre pixel position from the WCS, and choose the cell maximising
the minimum distance from the centre pixel to any array edge (geometry only,
no pixel values beyond finite coverage are used in the choice). If all 6
headers fail, the nearest-meta cell is used and the failure recorded.
Rationale stated plainly: sky cells overlap heavily between visits; a
multi-cell mosaic would need per-pixel nearest-tile assignment across
hundreds of tiles. The single-cell design truncates profiles at cell edges;
coverage per radial bin is measured exactly and bins failing the frozen
coverage cut are excluded from the pass test and from integration (reported).
Second filter: the same cell name in F062 (1049, 1062, 1061) or F106 (1084)
from data/index/keys.tsv, preferring the visit matching the F158 cell visit,
else the first sorted key; if none, recorded NOT_COVERED. Second-filter
profiles are a consistency check only (same masks/bins, own WCS/coverage).

## Pixel preparation, masking, binning (frozen)
- Data block fetched via the l3io range-request pattern (copied from
  muse_jellyfish); array released after the cell is processed. WCS: TAN
  fitswcs parse copied from muse_jellyfish/02_measure.py (verified there
  against GWCS to <1e-9 pix on a 1049 cell).
- Superpixels: native pixels binned 10x10 (0.55 arcsec). Per superpixel:
  mean SB of finite native pixels (MJy/sr), finite fraction, masked fraction.
  Superpixel centres are placed by WCS pix2world and converted to sky offsets
  (dRA*cosDec, dDec) from each profile centre.
- Mask sources: merged wave-1 catalogue work/muse_clusters/cat/merged_<prog>.parquet
  rows with fl158 > 0 (includes bright sources below the sample2 mag-17 cut).
  Mask radius by catalogue m158, grown apertures stamped as pixel discs:
  m<17: 30 arcsec; 17<=m<18: 20; 18<=m<20: 12; 20<=m<22: 8; 22<=m<24: 5;
  m>=24: 3 arcsec. Diffraction spikes are NOT modelled (stated limitation);
  the quadrant check and masked-fraction reporting bound their effect.
  A superpixel is usable if finite fraction >= 0.5 and masked fraction <= 0.5.
- Units: SB in nJy/arcsec^2 = data(MJy/sr) * 1e15 / (206265^2); AB surface
  brightness = 31.4 - 2.5*log10(SB_nJy_arcsec2). Fluxes in nJy use the same
  conversion with pixel solid angle (0.055 arcsec)^2. Calibration validated
  before freezing (see header note).

## Radial bins, background, controls (frozen)
- Bins (arcsec): Abell 3128: 0-30,30-60,60-100,100-150,150-210,210-280,
  280-360,360-450,450-540,540-640. All other clusters: 0-15,15-30,30-50,
  50-75,75-105,105-140,140-180,180-230,230-290,290-360.
- Per bin, report: SB (masked-area-weighted mean of usable superpixels),
  n_superpixels expected from annulus area, n_finite, coverage_frac =
  finite/expected, masked_frac = masked native pixels / finite native
  pixels in the bin (within the cell), and the same for quadrants (PA east
  of north in 4 quadrants) for the cluster centre.
- Background: weighted median SB of usable superpixels in the local annulus
  400-550 arcsec (others) / 700-900 arcsec (Abell), in the same cell.
  Fallback (frozen): if annulus coverage_frac < 0.5, background = weighted
  median in the outermost bin with coverage_frac >= 0.5, flag bg_fallback=1,
  and that bin is excluded from the pass test/integration (it is zero by
  construction).
- Excess profile: SB_bin - background, per centre. Each control centre gets
  its own annulus background at the same radii relative to itself.
- Controls per cluster (same cell, same bins/masks): 4 cardinal offsets at
  +/-D along RA/Dec with D = 180 arcsec (others) / 300 arcsec (Abell), kept
  only if the offset centre pixel lies inside the cell array; plus rotated
  annuli = the 4 quadrant profiles of each centre (for the cluster centre
  these are also its quadrant-consistency check). Field stamps: the offset
  centres serve as the field/no-cluster stamps when their distance from the
  cluster centre exceeds the profile's outer bin (others offsets at 180"
  < 360" outer bin: NOT clean field stamps — labelled offset controls, and
  their inner bins are >=180" from the cluster centre, i.e. in the
  background-annulus regime; this contamination makes control profiles
  conservative, stated plainly). Errors per bin = scatter (sample SD) of
  valid control excesses in that bin (coverage_frac >= 0.6 required for a
  control to count in a bin); if <2 valid controls, error = pixel-scatter
  estimate sigma_pix/sqrt(N_usable/25) (25 = superpixel correlation factor
  for 10x10 binning of 2x-oversampled pixels) and the bin is flagged
  ctrl_poor=1 and excluded from the pass test.

## Frozen pass criterion for an ICL excess (per cluster)
Rvalid = largest radius such that every bin inside it has coverage_frac
>= 0.6, masked_frac <= 0.5, and >=2 valid controls (contiguous from centre).
Integrated diffuse flux F_exc within Rvalid = sum over valid bins of
excess_SB * bin_area * (1/(1-masked_frac_bin)) (masked-area correction,
assuming diffuse light is uniform within a bin), with sigma_Fexc from the
sum of per-bin control variances (independent-bin approximation, stated).
PASS (clean excess) iff ALL hold:
1. F_exc > 3 * sigma_Fexc;
2. at least 2 bins with r_out <= 180 arcsec (Abell <= 360) each have
   excess > 2 * sigma_bin (control-scatter sigma);
3. quadrant consistency: integrated excess to Rvalid positive in >=3 of 4
   quadrants (quadrants with coverage-integrated fraction >=0.5 of their
   geometric area count; fewer than 3 such quadrants = fail);
4. second filter (if covered): integrated excess to its own Rvalid > 0.
Galaxy catalogue light Fgal = sum of merged-catalogue fl158 (nJy, fl158>0)
of all sources within Rvalid of the cluster centre (stars included —
stated; this can only dilute the fraction). ICL fraction reported only for
PASS clusters: f = F_exc / (Fgal + F_exc). Fractions are claimed in the
draft only if >=2 clusters PASS or the primary (Abell 3128) PASSes (task
rule); otherwise scoped limits for every cluster:
95% upper limit F95 = F_exc + 1.64*sigma_Fexc (floored at 0 if negative
after flooring the limit itself at the 1.64 sigma value) and
f95 = F95 / (Fgal + F95), each scoped to Rvalid and the stated masks.

## Injection / recovery (frozen plan)
At each valid offset-control centre (same cell, superpixel array): inject a
centred exponential diffuse component SB(r) = SB0 * exp(-r/rscale),
rscale = 60 arcsec (others) / 150 arcsec (Abell), truncated at the control's
Rvalid, with total injected flux F_inj = {0.05, 0.15, 0.40} * Fgal(cluster,
Rvalid). Injection is added to superpixel SB everywhere (masked superpixels
included, so recovery tests the frozen masking/background/profile machinery
on binned data; it does not test native-pixel masking — stated). Recovery =
recomputed integrated excess (same annulus-bg method, masks unchanged) /
F_inj, per amplitude pooled over controls/programs. Report the recovered
fraction vs input and the implied sensitivity floor; flat/coadd systematics
are expected to dominate over photon noise and are represented empirically
by the control scatter, not by pixel noise alone.

## Systematics checks (frozen)
Per bin: masked_frac and coverage_frac reported (above). Per cluster:
bright-star proximity = distance to nearest merged-catalogue m158<17 source
and its mask radius; cell-edge distance of the centre pixel; quadrant
profile spread. Checks in summary: (a) excess vs radius for controls
(scatter used as error), (b) quadrant sign consistency, (c) second-filter
sign, (d) injection recovery. Any cluster whose inner bins have
masked_frac > 0.5 cannot PASS (by criterion 4/Rvalid definition).

## Known-object / index / latent checks (frozen plan)
- Skydex index: `.venv/bin/python code/skydex/match.py <ra> <dec> 120` for
  Abell 3128 and every PASS cluster centre (and the full frozen table via
  --csv) before any fraction is drafted; index version recorded. Known
  cluster names are from wave-1 SIMBAD matching (already published repeats,
  not new objects).
- Latent/persistence: profiles rest on L3 coadds (one visit per cell per
  filter; visit ids and exposure times recorded per cell from headers), not
  a single exposure or a claimed faint point source, so the
  predecessor-exposure latent test does not apply (same reasoning as
  muse_jellyfish RULES). Stated in the draft with visit counts; bright-star
  masks/proximity handle saturated-star halos at the measurement level.

## Draft rule (frozen)
Draft in skydex/muse_icl/ as a measurement/limits entry: staging script with
`if grep ...; then exit 1; fi` leftover-path test proven by a planted bad
file in a scratch dry-run, <=95 staged files, <4 MB total, <=500 KB/file,
<=150 KB/image, short_description <=120 chars, default three-name credit
(found_by/measured_by lines per AGENTS_COMMON.md 2026-12-11; discoverer
"@pmcao, Anna Cao, Alex Cao"), offline validator exit code recorded.
No "null result" in the title (limits wording). No git/PRs by the agent.

## Amendments
### A8 — 2026-12-12 ~16:40 UTC (final-script variable bug; analysis only, no rule change)
The first 06_final run used a leaked loop variable `cid` instead of
`r.cid` in the second-filter lookup, assigning every cluster the last
cluster's second-filter result. Fixed to `r.cid` and rerun; profiles,
prelims and injections are unaffected. (Recorded here because the
second-filter verdict for [KLI2012] 490 depends on it: its F062 excess
is positive in all 9 bins.)
### A7 — 2026-12-12 ~15:50 UTC (WCS bug fix; ALL measurements to date discarded)
Seen: masked fractions exactly 0.00 in every bin for 1084 (all tiles) and
1061 (42/44 tiles), while 1049/1062 had masks. Root cause: a transcription
error in this search's world2pix eta term,
(sinδ·cosΔα − sinδ0)/den instead of
(sinδ·cosδ0 − cosδ·sinδ0·cosΔα)/den (jellyfish reference correct).
Pixel->sky (pix2world) was correct, so tile selection/centres stand, but
mask placement at high |Dec| was wrong/absent, so all F158/second-filter
profiles, prelims and injections computed so far are INVALID and are
discarded (caches deleted). Apparent excesses in 1084/1061 (unmasked
galaxy light) are not taken as results. Fix verified by round-trip
world2pix<->pix2world and per-tile inside counts before rebuilding.
All programs are rebuilt under the fixed WCS; no other rule changes.
### A6 — 2026-12-12 ~15:30 UTC (injection recovery definition; after 1061 injections only)
Seen: 1061 raw recovery (recomputed excess / injected) median 10.1 at
input fraction 0.05 — dominated by each control's own pre-existing
residual excess (not subtracted in the frozen wording) amplified by
masked-area corrections, not by the injected component. Recovery is
therefore reported baseline-subtracted: (injected recomputed excess -
uninjected excess over the same valid bins, same corrections) / Finj,
with the raw ratio also tabulated. Integration uses the control's valid
bins (Rstart_c-Rvc) only. No cluster pass/fail uses injection recovery.
### A5 — 2026-12-12 ~14:50 UTC (allow skipping masked central bin; after A4 1062 test rebuild, before any other cluster)
Seen on A4 1062: bin 0 (0-15 arcsec) masked_frac = 0.995 (central bright
source mask radius 20 arcsec covers the bin), so the frozen contiguous-
from-centre Rvalid is 0 even though bins 1+ are populated. Amendment:
Rvalid integration may start at bin 1 if bin 0 is invalid and bins 1+
form a contiguous valid run; the skipped central area is excluded from
both Fexc and Fgal (fraction is over the valid annulus Rstart-Rvalid,
stated per cluster). No other cluster had been measured; the same rule
applies to all. Pass criteria otherwise unchanged.
### A4 — 2026-12-12 ~14:35 UTC (mask radii reduced for faint sources; AFTER A3 rebuild of the 1062 test cluster only)
Seen on the A3 1062 rebuild (still the only cluster measured; no excess
signal involved): sample2 density is 3,700-5,400 sources per 275-arcsec
tile in this deep field; A3 union mask coverage is still 48-73% of area
(usable superpixels 12-28%), inner-bin masked fractions exceed the 0.7
validity cut and Rvalid=0. Faint sources (m>=22, ~90% by number) carry a
small share of total galaxy flux but most of the masked area. Radii are
therefore reduced for faint sources only (bright radii stay generous):
m<17:20", 17-18:12", 18-19:8", 19-20:5", 20-21:3", 21-22:2", 22-24:1.2",
>=24:0.8". Leakage from faint-galaxy outskirts beyond these masks is a
stated limitation, bounded by the field controls. 1062 cache/accumulators
discarded and rebuilt under A4; no other program measured yet.
### A3 — 2026-12-12 ~14:20 UTC (masking redesign; AFTER the first test cluster 1062 was measured, BEFORE any other cluster)
Seen on 1062 (the only cluster measured so far; excesses were ~0 and no
pass-relevant result is taken from this test): (i) the merged catalogue is
NOT position-deduplicated (14,432 rows inside one 275-arcsec tile; total
mask area 12x the tile area), so frozen masks covered ~100% of
superpixels (usable fraction 0.1%) and most inner bins were empty;
(ii) superpixel means included masked pixels (up to 50% of a "usable"
superpixel could be galaxy light) — wrong for a masking measurement.
Fixes (pass criteria thresholds unchanged except the masked-validity cut
noted below):
- Mask source list = wave-1 deduped sample2_<prog> (17<=m158<=26.5) PLUS
  merged-catalogue sources with m158<17 (bright; duplicate rows stamp the
  same discs). Sources fainter than sample2 are unmasked (stated: their
  individual flux is negligible; field leakage is captured by controls).
- Mask radii by m158: <17:25", 17-18:15", 18-19:10", 19-20:8", 20-21:5",
  21-22:3.5", 22-24:2", >=24:1.2" (generous for the bright sources that
  carry most galaxy flux; small for the numerous faint sources).
- Superpixel SB = mean over finite AND unmasked native pixels only;
  maskf = masked-and-finite native fraction; a superpixel is usable if
  finite>=0.5 and masked/finite<=0.9, weighted by the unmasked-finite
  fraction. Bin masked_frac = masked-finite/finite pixels (as before).
- Bin validity masked_frac cut relaxed 0.5 -> 0.7 (with the unmasked-mean
  definition and masked-area correction, bins up to 0.7 remain usable;
  >0.7 excluded). All other frozen cuts unchanged.
1062 cache/accumulators/profiles from the test are discarded and rebuilt
under A3. No other program had been measured at amendment time.
### A2 — 2026-12-12 ~13:55 UTC (fallback/error implementation detail; before mosaic accumulation profiles are computed)
Accumulators store usable superpixel SB values only for the background
annulus, not per bin. Therefore (a) the bg fallback uses the outermost
valid bin's weighted MEAN (not median), flagged bg_fallback=1 as frozen;
(b) the ctrl_poor pixel-scatter error uses the annulus usable-SB MAD as
sigma_sp, sigma_bin = sigma_sp/sqrt(n_fin_sp_bin/25). No profile SB had
been computed at this point.
### A1 — 2026-12-12 ~13:45 UTC (mosaic redesign; AFTER geometry/calibration checks only, BEFORE any profile SB was measured)
Seen: the frozen single-cell choice (best of 6 nearest-meta cells by edge
distance) gives centre-to-edge distances of only 6-114 arcsec for the 19
clusters (setup output clusters_chosen.csv; Abell best 8 arcsec). A
single 275-arcsec tile would truncate most profiles before the first
ICL-relevant bins. No surface-brightness profile had been measured.
Replacement (all other frozen rules unchanged unless stated):
- Stitched mosaic per program: candidate tiles = cells_<prog> rows with
  meta centre within bg_outer+300 arcsec of any frozen cluster centre in
  that program. Headers fetched for candidates; actual tile centre =
  WCS pix2world(2499.5,2499.5). Tiles deduped by actual centre rounded to
  5 arcsec (keep max exposure_time, tie-break first key), and kept if the
  actual centre lies within bg_outer+250 arcsec of a cluster centre.
- Each superpixel is assigned to the kept tile whose actual centre is
  nearest in a per-program tangent plane (no double counting across the
  overlapping tiles/visits). Mosaic radius per cluster = bg_outer.
- Radii shortened so the mosaic is feasible: others bins end at 290 arcsec
  (0-15,15-30,30-50,50-75,75-105,105-140,140-180,180-230,230-290), bg
  annulus 320-450 arcsec; Abell bins end at 450 arcsec (0-30,30-60,60-100,
  100-150,150-210,210-280,280-360,360-450), bg annulus 550-700 arcsec.
- Controls: 8 offset centres per cluster at radius 360 arcsec (others) /
  560 arcsec (Abell), every 45 degrees. Their profiles/bgs use the same
  radii relative to themselves and may extend beyond the mosaic; per-bin
  coverage validity (frozen) governs which bins count. Quadrant profiles
  unchanged.
- Superpixel products (SB, finite frac, masked frac, sky centres) are
  cached per tile on disk during the first pass (deleted after injections)
  so injection recovery reuses exactly the same mosaic/masks without
  re-downloading.
- Second filter: measured (same mosaic method, same tile names where keys
  exist) for Abell 3128 and for any cluster whose F158 integrated excess
  to Rvalid is positive (selection on F158 only, stated here before any
  second-filter pixel is examined); otherwise recorded NOT_MEASURED_SCOPE.
  Pass criterion 4 applies where a second-filter profile exists; where it
  does not, criterion 4 is recorded as not_applicable and cannot by itself
  create a PASS claim in the draft (coordinator rule).
- masked_frac per bin = sum(masked native pix) / sum(finite native pix)
  accumulated from superpixel fractions (overlap of mask and non-finite
  pixels is negligible and not separately tracked).
