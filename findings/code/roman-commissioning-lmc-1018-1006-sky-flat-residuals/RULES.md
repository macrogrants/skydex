# muse_lmcskyflat — large-scale sky-flat residual pattern, LMC programs 1018 + 1006 — FROZEN RULES

Frozen 2026-12-14 (kurn clock date), BEFORE any LMC background statistic
was computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md (kurn copy), progress.md /
progress-muse.md tails (kurn copies), and in full the muse_skyflat
entry method (PR1428: its RULES.md and HANDOFF.md on kurn) and the
muse_bulgeskyflat RULES.md/scripts (wave-27 crowded-field adaptation,
read as the template; its measurement had only just started and no
result of it was used). Novelty/dedup checks below. Inventory ONLY of
exposure-index metadata: 1018 index counts by date/filter/exptime,
roll_ref and pointing ranges, segment structure; 1006 counts by
filter/date, exptime and roll_ref range from the CT1 visit index
read-only; file existence in neighbour caches (no reusable 1018/1006
block grids exist: muse_skybg stored scalar levels only, muse_skyslope
grids are deep-fields only); skydex_repo findings file names; the
folder/RULES names of the other skyflat agents. No LMC pixel value,
block median, plane, residual map or pattern statistic has been
computed or viewed.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_skyflat (PR1428, deep fields 1049/1062/1084): post-plane 2D
  mean-pattern reproducibility per (program,filter,detector) across
  dates, 3 of 214 maps pass. Programs 1018 and 1006 are NOT in its
  sample. This entry applies the same estimator family (with the
  crowded-field adaptations frozen below and an epoch-stability gate
  for 1018) to the disjoint LMC programs only.
- Wave-27/28 skyflat agents on disk, each a disjoint program:
  muse_bulgeskyflat (1054), muse_kepskyflat (Kepler field),
  muse_m13skyflat (M13), muse_eclipticskyflat (ecliptic),
  muse_1043skyflat (1043), muse_1061skyflat (1061). None covers 1018
  or 1006; folder and RULES-name sweep 2026-12-14.
- muse_skybg (PR921): scalar sky LEVEL per program/filter/detector
  (deep fields + 1018); secondary gradient magnitude. No 2D pattern,
  no reproducibility test, no 1006.
- muse_skyslope (PR1054): PLANE component (bx,by) per
  detector-exposure on deep fields; first-order term only, no
  post-plane pattern, no LMC programs.
- muse_diffusebg: fluctuation POWER vs scale (scatter, not mean
  pattern), deep fields. Not LMC.
- muse_starflat (PR1076): multiplicative point-source sensitivity
  maps from catalogue photometry, deep fields. Different observable.
- muse_lmcpersistence (LMC 1018+1006): latent/persistence fluxes of
  individual stars at predecessor pixels. Different observable; no
  sky-flat residual pattern, and its inventory metadata (segment
  structure, pointing steps) is cited here only as an index check,
  no number of it is re-measured or pooled.
- skydex_repo findings file names swept for sky-flat/LMC pattern
  entries: no LMC (1018/1006) sky-flat-residual entry exists (the
  PR1428 deep-field entry exists under skydex/muse_skyflat/ and was
  read in full). This is a non-positional instrument measurement, so
  no cone search applies; the index was NOT rebuilt (read-only grep
  of the existing findings listing instead, recorded here).
Minimal possible overlap with PR1428 and with the wave-27/28 skyflat
agents is method, applied to disjoint programs; if the coordinator
judges this duplicative, the STOP rule applies.

## Question (frozen)
After masking sources in L2 exposures of the LMC programs 1018 and
1006 (crowded fields) and removing each detector-exposure's scalar
level and plane (the skybg + skyslope terms), is there a reproducible
large-scale (arcminute-to-detector) residual background PATTERN per
(program,filter,detector) in the DETECTOR frame, repeating across
exposures taken at different pointings and, for 1018, across its two
epochs separated by 12 days and 12.8 deg of roll? Passing maps are
flat-pattern MEASUREMENTS (candidate flat/stray residual
systematics); no astrophysical source, diffuse-background claim, or
cause is claimed under any outcome. No object is claimed; the
UNKNOWN-OBJECTS table is expected empty and the headline is the
per-(program,filter,detector) verdict table.

Stated discrimination limits (from index metadata, pre-freeze):
- 1006 roll angles span only ~0.93 deg per filter (141.48-142.41 deg,
  whole program). Detector-frame reproducibility there rests mainly
  on the pointing changes between exposures (scan steps of 66-330
  arcsec per exposure, cumulative extent ~1 deg), NOT on roll. A
  sky-fixed large-scale pattern cannot be fully separated from a
  detector-fixed one by this test alone in 1006.
- 1018 is two same-pointing stares. Within an epoch the sky content
  on a detector is essentially fixed (centroid drift ~1 arcsec over
  216 exposures in epoch A), so WITHIN-epoch reproducibility cannot
  separate detector-fixed structure from sky-fixed structure or from
  unmasked stellar wings, which also repeat within an epoch. The
  diagnostic for 1018 is CROSS-EPOCH: epoch B (2026-11-29/30) is
  rolled 12.8 deg relative to epoch A (2026-11-17) and offset by
  ~64 arcsec in pointing, so a detector-fixed pattern repeats in
  detector coordinates while a sky-fixed pattern rotates/shifts by
  up to ~450 px at the detector edge. Hence the epoch gate below.
  Within-epoch split correlations are reported descriptively only.

## Sample (frozen algorithm, from exposure indexes only)
### Program 1018 (F146 only; 865 quality-OK exposures in
data/index/exposures_1018.csv)
- Epoch A: the 216 exposures of 2026-11-17 with effective exposure
  time 66.41188 s (segment r0101801003...). Epoch B: the 648
  exposures of 2026-11-29/30 with 66.41188 s (segment
  r0101802001...). The single remaining OK exposure
  r0101801004001001001_0001 (18.97482 s, far-offset pointing, roll
  114.75 deg) is EXCLUDED by this frozen rule (different exposure
  time and pointing regime; recorded, never sampled).
- Per epoch: drop the chronologically first OK exposure of the epoch,
  then pick 6 exposures equally spaced in start order (linspace
  endpoints inclusive over the remaining pool, de-duplicated).
  Total for 1018: 12 exposures (6 per epoch), all F146.
### Program 1006 (8 imaging filters, 93 exposures per filter)
Source: work/transients/followup/CT1_third_roman_visits.csv rows with
prog==1006, de-duplicated by exposure (744 exposures,
2026-11-09..2026-11-10; the same index muse_lmcpersistence verified
against L4 keys). Columns used: exp, filt, start, mjd_mid, exptime,
roll_ref, ra_ref, dec_ref, target_ra, target_dec.
- Per filter: 6 exposures. Dates (start date) sorted; slots allocated
  round-robin by date in chronological order (slot k -> date
  k mod n_dates). Within a (filter,date), drop the chronologically
  FIRST exposure (mechanical first-exposure guard as in the bulge
  adaptation), then pick the allocated number equally spaced in
  start order (linspace endpoints inclusive, de-duplicated; all if
  fewer). Top-up to 6 only if a date pool was short, from the
  remaining pool in start order excluding dropped firsts (mechanical,
  reported by the manifest script).
- Expected: 48 exposures (6 per filter x 8 filters).
### Totals and frame quality
- Expected total: 60 exposures (12 + 48), 60 x 18 = 1080
  detector-exposures, all 18 detectors. Groups: (1018,F146,det) x18
  plus (1006,filt,det) x144 = 162 (program,filter,detector) groups.
  Deviations are reported by the manifest script, not patched.
- Frame quality (mechanical): BADQ if usable fraction after masking
  (pre-clip) < 0.10, or kept blocks < 100, or conversion metadata
  missing. (Crowded-field adaptation frozen in muse_bulgeskyflat and
  adopted here before any fraction was measured.) BADQ frames are
  listed and excluded from aggregates for that exposure/detector.
  No frame is excluded because of its residual values.

## Per-frame estimator (frozen; skyflat estimator with crowded adaptations)
- L2 _cal.asdf range reads (data, dq, dq2) in memory only; L4 bucket
  catalogue per detector-exposure in memory only. Nothing retained.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask (magnitude discs: m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2,
  <24:1.2, else 0.8 arcsec, UNION bbox expanded by 2 px; 1 arcsec =
  1/0.1092 px); then two symmetric 5-sigma robust clipping passes
  (median +/- 5*1.4826*MAD, recomputed per pass).
- Block grid: 32x32 blocks of 128 px. Block value = median of usable
  pixels, valid iff usable count >= 1000 px (ABSOLUTE count; crowded
  adaptation — the deep-field >=50%-of-block rule would discard most
  LMC blocks a priori given source density; a median over >=1000 px
  remains a robust estimator). Coverage counts C retained per block
  and reported in aggregate (usable-fraction distribution is a stated
  limit of this measurement).
- Bright variant (dilation control): same, with disc radii x2 for
  mag<19 sources; own plane and grid (Gb, Cb).
- Plane: least-squares plane a + bx*u + by*v over valid blocks
  (u,v in [-1,1] block-centre coordinates, as skyflat). Fractional
  residual f = (G - plane)/a per block. Grid units G = data*SB
  (skyslope convention); all analysis quantities are per-frame
  fractional, so the per-frame scalar cancels; conversion_megajanskys
  recorded.
- Crowding caveat (frozen statement): catalogue discs+bbox may not
  cover PSF wings of the dense faint-star population; wing leakage is
  bounded by the bright-dilation control and the 5-sigma clip, and any
  map whose pattern is driven by unmasked wings should shrink under
  dilation. For 1018, wing leakage is also sky-fixed within an epoch
  and therefore additionally bounded by the cross-epoch gate (wings
  rotate/shift between epochs; a detector pattern does not).
  Saturation/bleed pixels carry DQ flags and are excluded by dq==0.

## Per-(program,filter,detector) statistics (frozen)
- Exposure set for a group: its selected exposures with non-BADQ
  frames, ordered chronologically. n_exp replaces n_dates (1006:
  n_exp=6 expected; 1018: n_exp=12 expected).
- Arcminute map per exposure: 8x8 bins per detector; bin = median of
  its (up to 16) valid 128-px sub-blocks' f values, valid if >=8
  sub-blocks valid.
- Group-valid bin: arcmin bin valid in >= ceil(2*n_exp/3) exposures
  of the group (n=6: >=4; n=12: >=8). Mean map = mean over valid
  exposures per bin (group-valid bins only). Primary amplitude A8 =
  RMS of the mean arcmin map over group-valid bins (1e-3 units).
  Secondary A32 = RMS of the exposure-mean 32x32 f map over blocks
  valid in >= ceil(2n/3) exposures.
- Split-half reproducibility: early half = first ceil(n/2) exposures,
  late half = rest (chronological). Half-mean bin valid if valid in
  >=2 exposures of that half. r_split = Pearson correlation of the
  two half-mean arcmin maps over bins valid in both halves and
  group-valid. (For 1018 with the balanced 6+6 sample the
  chronological halves are exactly the two epochs; r_epoch below is
  the same partition with stricter per-epoch bin validity.)
- Epoch stability (1018 only): epoch-mean arcmin map per epoch = mean
  over that epoch's valid exposures; an epoch-mean bin is valid if the
  bin is valid in >= ceil(2*n_epoch/3) exposures of that epoch
  (n_epoch=6: >=4). r_epoch = Pearson correlation of the epoch-A and
  epoch-B mean maps over bins valid in both epoch means and
  group-valid. Also reported descriptively (not gated): within-epoch
  split correlations r_split_A and r_split_B (first 3 vs last 3
  exposures of each epoch, >=2-exposure bin validity per sub-half).
- Cross-detector control C2: for each other detector j of the same
  (program,filter), Pearson(mean_i, mean_j) over intersected
  group-valid bins (>=20 bins); r_xdet = median over j.
- Cross-filter C3: for each other filter of the same program,
  Pearson over intersected valid bins; r_xfilt = median over other
  filters (1018 has one filter: r_xfilt is not applicable, reported
  as such).
- Rotation control C4: r_rot = Pearson(mean_map, 180-deg-rotated map).
- Roll/pointing spreads per (program,filter) from the indexes
  (reported; interpretation keys, see limits above).
- Focal-plane observable: per frame, delta = mean of f over valid
  blocks (fractional post-plane level offset per detector). Per
  (program,filter): C_fp = mean pairwise Pearson correlation of the
  18-detector delta vectors across exposure pairs (exposures with all
  18 finite); null = 1000 permutations of detector labels within each
  exposure (seed 20261213), FP-PATTERN iff C_fp > null p99. Slot
  geometry: per-detector median ra/dec from the L4 catalogues fetched
  during measurement (first selected exposure of that program),
  gnomonic-projected; plane fit of the exposure-mean delta pattern on
  slot coordinates reported descriptively against the same permutation
  null (gradient magnitude).

## Controls and planted tests (frozen, all computed and reported)
- C1 block-shuffle: per frame permute kept G values among kept block
  positions (seed 20261213 + 1000*frame_index + realisation), refit
  plane, rerun IDENTICAL per-(program,filter,detector) pipeline
  including the >=ceil(2n/3) validity rules and, for 1018, the epoch
  validity rules. 20 realisations per group -> A8_sh distribution and
  r_sh distribution (and r_epoch_sh for 1018). Also the false-positive
  calibration (realisations passing gates 1+2, and for 1018 also the
  epoch gate).
- C2 cross-detector, C3 cross-filter, C4 rotation (above).
- C5 bright-mask dilation: full pipeline on Gb (A8_bright,
  r_split_bright; for 1018 also r_epoch_bright reported).
- C6 leave-one-detector-out: per (program,filter) ensemble median A8
  over REPRODUCIBLE maps recomputed dropping each detector; range
  reported.
- Planted recovery: P(u,v) = 1e-3*(u^2-v^2)/2 added to f grids of ALL
  exposures of ONE group = (1006,F146,wfi07) if measurable, else first
  measurable in sorted (program,filter,detector) order; identical
  aggregation (for a 1018 group, all 12 exposures incl. both epochs).
  PASS iff corr(differential mean map, binned P) >= 0.9 AND
  RMS(differential)/RMS(P) in [0.5, 2.0]. Null plant P=0 reported
  (differential RMS 0 by construction; operative null is C1).
  Planted failure voids any reproducible-pattern claim.
- Pixel-level verification (threshold frozen HERE, before results):
  for each REPRODUCIBLE-PATTERN group, fresh L2 range reads with an
  independent estimator (256-px blocks, per-block 3-pass 4-sigma-
  clipped MEAN, usable >=1000 px per block, same catalogue mask and
  pixel clip, own plane, 2x2 binning to arcmin, >=ceil(2n/3) exposure
  validity; for 1018 the frames span both epochs). PASS iff corr vs
  frozen mean arcmin map >= 0.5 over common valid bins. Maps failing
  pixel verification are reported as FAIL and are not carried as
  verified patterns in the headline count.
- Latent/persistence: no single-date/single-exposure feature is
  claimed; the claimed quantity is a multi-exposure aggregate. Sparse
  latents are bounded by block medians (>=1000 px) + 5-sigma clip +
  dilation variant; for 1018 the cross-epoch gate additionally
  requires the pattern to repeat after a 12.8-deg roll change and
  12-day gap. A direct preceding-exposure pairing is NOT run (NOT
  CHECKED, reason: aggregate measurement; in 1018's same-pointing
  stare latents fall on the same pixels as their stars, and in 1006
  the predecessor of every sampled frame is a crowded-field exposure
  itself). Satellite trails not explicitly masked (stated limitation);
  trail-driven structure is expected to fail split-half/epoch gates.
- Known-object/archive checks: not applicable (no objects/positions
  claimed); stated in the entry.

## Decision rules (frozen thresholds, identical numbers to muse_skyflat)
A (program,filter,detector) group is MEASURABLE iff n_exp >= 4 (with
both split halves having >=2 exposures) and >=40 of 64 arcmin bins are
group-valid.
A measurable map is REPRODUCIBLE-PATTERN iff ALL:
  1. A8 > 2 x median(A8_sh)
  2. r_split >= 0.5 AND r_split > p95(r_sh)
  3. A8_bright/A8 >= 0.5 AND r_split_bright >= 0.5 (bright variant
     itself measurable by the same >=40-bin rule on its own valid bins)
  4. (1018 groups only) r_epoch >= 0.5 (epoch-stability gate; frozen
     adaptation, reason stated above: within-epoch sky is fixed)
Classification: DETECTOR-SPECIFIC if r_split - r_xdet >= 0.2;
FIELD-COMMON if r_xdet >= r_split - 0.05; else ORIGIN-UNRESOLVED.
SYMMETRIC flag if r_rot >= r_split. FILTER-COMMON flag if
r_xfilt >= 0.5 (1006 only).
Ensemble: a (program,filter) has a reproducible large-scale pattern
(majority claim) iff >=5 of 18 detectors are REPRODUCIBLE-PATTERN in
that (program,filter). Everything else is reported as a measured
amplitude/limit with its shuffle floor (quantified nulls per map).
Sensitivity floors quoted: per-group shuffle median A8 and planted
recovery ratio.

## Amendment C1 (dated 2026-12-14, BEFORE any residual-pattern statistic; coverage mechanics only)
Trigger (measured on kurn, first 3 frames of the frozen run, 1006 F062
wfi01/02/03, before any block value, plane, residual map or pattern
statistic was computed or viewed): catalogue sizes 171,445 / 157,969 /
157,665 rows; usable fraction after the frozen discs+bbox mask
frac_usable0 = 0.0 on all three frames; kept blocks 0; all BADQ; ~35 s
per frame. The frozen primary mask saturates completely at LMC source
densities (the same failure muse_bulgeskyflat Amendment C1 records for
1054, independently reproduced here before any pattern statistic).
Amendment, mechanics only, NO threshold/sample/gate change:
- Primary mask: bbox expanded by 2 px ONLY (no magnitude discs).
- Bright variant: bbox+2px UNION magnitude discs for sources with
  AB < 17 only, disc radius CAPPED at 6 arcsec. (Coverage mechanics
  measured 2026-12-14 on three pilot catalogues before the rerun:
  AB<17 discs at frozen radii mask 98.5-99.7% of the detector and
  AB<19 discs >=99.98%, i.e. unmeasurable; bbox+6px dilation of all
  sources leaves 2.6% usable on the densest pilot frame; AB<17 discs
  capped at 6 arcsec leave usable fractions 0.39 (1006 F213), 0.31
  (1018 F146) and 0.27 (1006 F062) over the bbox+2px base. The cap is
  a coverage choice made before any pattern statistic; the dilation
  gate then tests shrinkage when bright-star neighbourhoods out to
  6 arcsec are masked. Wing leakage from AB>=17 stars is NOT tested
  by this control and is a stated limit.)
  The dilation gate (A8_bright/A8 >= 0.5 and r_split_bright >= 0.5)
  is otherwise unchanged.
- Pixel verification (07) uses the amended primary mask; its
  corr >= 0.5 threshold is unchanged.
- Mechanics: the bbox union is computed with an exact int32
  difference array (identical union to the per-source loop, asserted
  bit-identical on a pilot catalogue on kurn before the rerun).
  The 3 pilot frames/grids under the old mask are discarded; the
  measurement restarts from frame 0 under Amendment C1.
Crowding caveat strengthened accordingly: with bbox-only primary
masking, PSF wings of bright (AB<19) stars are masked only in the
bright variant, and wings of fainter stars are in neither variant
except through bbox+2px; the dilation control and, for 1018, the
cross-epoch gate are the bounds on wing leakage.

## Machine discipline (frozen)
kurn only, NO Mac compute. 1 computing worker. Gates: wait while
1-min load >= 40, NEVER start at load >= 48 (the launcher refuses at
>=40: wait and retry later). nice -n 19 ionice -c3; OMP/OPENBLAS/
MKL/NUMEXPR = 1 in shell AND at top of every script before numpy
import. No frame/catalogue retained on disk; retained footprint in
work/muse_lmcskyflat/ <= 2 GB. Own folders only:
code/muse_lmcskyflat/, work/muse_lmcskyflat/,
skydex/muse_lmcskyflat/. No git/PR/publishing.

## Deliverables (frozen)
Scripts in code/muse_lmcskyflat/ (01_manifest, 02_measure,
03_analyze, 04_planted, 05_figs, 06_make_entry, 07_pixelcheck, l3io
copy, run_all.sh, run_gated.sh); outputs in
work/muse_lmcskyflat/; PNG figures <=150 KB each (sizes checked and
printed; figures are NOT viewed by this text-only agent — the
coordinator views them); HANDOFF.md in work/muse_lmcskyflat/ updated
at each stage; draft entry in skydex/muse_lmcskyflat/<slug>/ with
claim:, reproduce: naming EVERY staged file, images.figure (viewer
figure); staging <=95 files, <4 MB total, <=500 KB/file, <=150 KB/
image enforced by the stage script with if-grep-then-exit leftover-
path test, proved with a planted bad file in a scratch dry run;
offline validator (scripts/check_finding.py --offline) in a scratch
copy, exit 0; tables concatenated with ### headers if needed. Credit
exactly: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao,
Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". Progress line
appended to progress-muse.md at major stages (own line only). No
git/PR/publishing by this agent.
