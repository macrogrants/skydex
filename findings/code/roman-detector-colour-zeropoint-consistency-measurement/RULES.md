# muse_zpconsist RULES -- frozen BEFORE any colour/offset measurement

Date frozen: 2026-12-12 (UTC, kurn clock via date -u at write time; see HANDOFF).
Written after the COLUMN/COUNT audit only (work/muse_zpconsist/audit.txt:
schemas, row/lab/exposure counts, filter x detector row counts, sn>=20 and
pointlike fractions). No median colour, offset, or magnitude-split statistic
had been computed for any field at freeze time.

## Novelty (checked first, 2026-12-12)
- grep of progress-muse.md/progress.md/README.md for zpconsist / zeropoint
  consistency / per-detector colour offset: no hits.
- No code/muse_zpconsist, work/muse_zpconsist, or skydex/muse_zpconsist existed.
- Skydex index findings.csv: no zp-consistency entry (grep zeropoint/detector
  offset: no hits). This is a NEW measurement entry, not a duplicate.
Boundary entries (not duplicates): wdvar PR842 (within-visit variability;
ensemble PER-EXPOSURE offsets, not per-detector colours), ucdvar PR743
(Kepler per-visit L4 flux-scale ratios, EDFS F062 +16% epoch offset --
field/epoch-wide, not per-detector), faintcounts (galaxy counts; morphology
boundaries). Those motivate this measurement; they do not answer it.

## Scope and fields (frozen)
Measurement only. No candidates claimed. No object is claimed new.
- 1049 COSMOS: read-only work/pm/cosmos/roman_det.parquet (mag) +
  roman_master.parquet. Filters present: F062, F158. Epochs 0,1,2. 48 exposures.
- 1062 EDFS: read-only work/pm/edfs1062/roman_det.parquet (mag) + master.
  Filters: F062,F087,F106,F129,F158,F184. Epochs 0,1. 96 exposures.
- 1084 PFAC (p1084_p00): read-only work/ucd/p1084_p00/det.parquet
  (psf_flux -> AB mag = 31.4 - 2.5*log10(flux_nJy)) + master.parquet.
  Filters: F087,F106,F129,F158,F184. Epochs 0..10. 250 exposures.
- 1087 Kepler: read-only work/pm/kepler1087/roman/*.parquet (988 files),
  F146 ONLY. No filter pair exists, so Kepler has NO colour cell. Kepler
  enters only the secondary single-filter cross-detector estimator (below)
  if its frozen minimum n is met; otherwise reported unmeasurable with counts.
- highz L3 sky-cell catalogues (work/highz/cat/<prog>) have NO detector
  column and are NOT used for detector cells (audit note). No L4 bucket
  downloads are needed: every deep field above already has per-detection
  det/filt on disk. If a field had lacked det, the frozen fallback was
  s3util L4 _cat.parquet per detector-exposure, deleted after use.

## Primary estimator (frozen): epoch-demeaned median colour per detector cell
Filter pairs (frozen): every non-reference filter X vs F158 reference.
1049: F062-F158. 1062: F062,F087,F106,F129,F184 vs F158.
1084: F087,F106,F129,F184 vs F158. (F158-F158 is not a colour.)

Detection cuts (frozen, applied before aggregation):
- finite mag (or psf_flux>0 for 1084), sn>=20 (1084 sn column; pm sn column)
- is_extended == False (point-like detection)
- psf_flags == 0
- edge == False where the edge column exists (all three deep fields)
- 17.0 <= mag <= 22.0 in that detection filter (bright stellar locus;
  same bright window as muse_deepvar AB17-22 sample; avoids saturation
  at the bright end and catalogue noise at the faint end)
- NO image_flags cut (OTHER_BAD_PIXEL lesson, AGENTS_COMMON): the fraction
  of passing detections carrying image_flags!=0 is measured and reported.

Aggregation (frozen):
- Per (field, lab, epoch, filter, detector): median mag over passing
  detections (require >=1). lab is the pm/ucd master source id (same star
  across exposures/filters within a field product).
- Star-epoch colour sample for pair X-F158, detector D: star-epochs having
  an aggregate in X on detector D AND in F158 on the SAME detector D in the
  SAME epoch, both aggregates from detections in [17,22]. Exactly one colour
  per star-epoch: colour = mag_X(D) - mag_F158(D); refmag = mag_F158(D).
- Epoch reference (frozen): for each field x pair x epoch, field median
  colour over ALL star-epochs (all detectors). Adjusted colour =
  colour - epoch_reference. This removes field-wide per-epoch flux-scale
  offsets (the ucdvar EDFS-F062 / Kepler per-visit systematics) from the
  detector comparison; a detector offset must survive within-epoch.
- Cell offset (field x pair x detector D) = median adjusted colour over
  star-epochs in the cell. Reported with:
  n_star_epochs, n_unique_stars, analytic median SE =
  1.2533 * 1.4826 * MAD(adjusted colours) / sqrt(n_star_epochs),
  and the per-epoch cell offsets (cells with epoch n>=20) as a table.
- Minimum n (frozen): a cell is MEASURABLE iff n_star_epochs>=50 AND
  n_unique_stars>=30. Below that: listed as insufficient, never flagged.

Flag rule (frozen a priori, threshold stated here before measurement):
  FLAG iff measurable AND abs(cell offset) > 0.02 mag.
Severity reported alongside: abs>0.05 mag marked strong. The plain list of
flagged cells is a required deliverable.

Controls (frozen, computed for every measurable cell):
1. Split-half stars: halves by lab parity (lab % 2). Epoch reference and
   cell offset recomputed inside each half. Report half offsets and
   abs(half1-half2); a flagged cell is REPRODUCIBLE only if both halves have
   the same sign as the full offset and abs(half diff) <= 0.02 mag.
   Global reproducibility = median abs(half diff) over measurable cells.
2. Magnitude-split (nonlinearity check): bright = refmag < field-pair median
   refmag (over the colour sample), faint = >= median. Epoch reference and
   cell offset recomputed inside each mag half. Report bright/faint offsets
   and their difference per cell; global = median abs(bright-faint) over
   measurable cells. A single global bright-faint difference (median over
   cells, signed) is also reported.
3. Per-epoch offsets for flagged cells (diagnostic, in tables).

## Secondary estimator (frozen): single-filter cross-detector repeat-star zp
Per (field, filter, detector): stars with aggregates on >=2 detectors within
the same epoch+filter contribute delta = mag(det) - median(mag over dets
for that star-epoch-filter). Offset = median delta; measurable iff
n_star_epochs>=50 (unique stars also reported). This is the only estimator
that can separate filter X zp from filter F158 zp, and the only one that
applies to Kepler F146. It is secondary: primary flags come from colours.
If a (field,filter) has too few multi-detector stars, report counts and
"unmeasurable", do not substitute a population median (different sky areas
have different brightness distributions; that is not a zeropoint).

## Errors, caveats (frozen statements)
- Median SE is analytic (MAD-based); split-half and epoch scatter are the
  empirical repeatability estimates and take precedence if larger.
- Spatial confounding: detectors cover different sky; a detector cell median
  colour can differ from the field median because the stellar population /
  extinction differs across the field, not only because of zp. The
  secondary same-star estimator and the epoch-split control are the checks
  on this; flagged cells are "inconsistent at 0.02 mag", NOT claimed zp
  errors, unless they also reproduce in the secondary estimator.
- Blends/crowding: point-like+sn cuts reduce but do not remove blends;
  nn_distance is not cut on (no frozen unit assumption); stated as caveat.
- pm Kepler list preliminary / ucd-var epoch systematics inherited where
  relevant; 1084 product is ucd p1084_p00 (one pointing set), stated.

## Implications section (frozen plan)
After measurement, compare the measured repeatability (split-half median
abs diff, mag-split diff, epoch scatter for flagged cells) with the colour
cut widths actually used in prior muse entries (read-only grep of their
RULES/entry files, cited by path). State plainly which prior colour cuts
are wide compared with 0.02 mag (safe) and which are at/below the measured
repeatability (not safe). No re-analysis of those entries is claimed.

## Draft / staging (frozen)
- Measurement entry only, no candidate claims, no latent test triggered
  (nothing rests on a single-date detection; if the coordinator requires
  it, state NOT_CHECKED with reason: no claimed source).
- Credit: Muse Ember 1.1 (house credit per task brief; entry credit block
  follows the prior muse entry format -- check skydex/muse_wdvar entry).
- Own folders only: code/muse_zpconsist/, work/muse_zpconsist/,
  skydex/muse_zpconsist/. No edits to others/skydex_repo/progress-*.md.
  No git/PRs/publishing. Machine: 1 worker, nice -n 19 ionice -c3,
  threads=1 set before numpy, load gate <27 checked per launch, <20GB.
- Staging: <=95 files, <4MB total, <=500KB/file, <=150KB/image; stage
  script must fail on either limit; leftover-path test as if-grep-then-exit
  (never !grep under set -e); planted-bad-file proof in scratch; offline
  validator on the staged entry. HANDOFF.md current in work folder.

## Amendments
(none at freeze time; any later change gets a dated amendment here with
reason, and pre-amendment results are never silently replaced)

## Amendment A1 (2026-12-12, BEFORE any colour/offset measurement; after Kepler schema audit)
Kepler 1087 handling clarified with counts-only evidence:
- work/pm/kepler1087/obj.parquet has 11,205,030 rows and 11,205,030 unique
  objID values (verified by nunique count): objID is per-detection, NOT a
  master star id. No Kepler roman_det-style lab-linked catalogue exists on
  disk (pm cosmos/1062 and ucd p1084_p00 have lab; Kepler does not).
- Kepler is F146-only, so no colour pair exists (primary estimator N/A).
- Secondary same-star estimator for Kepler would require positional
  re-linking of ~11M detections across 988 exposures in a crowded field;
  cell-based pseudo-ids at arcsec scales would create false links. NOT
  attempted. Kepler outcome is therefore: colour = not measurable
  (single filter); same-star zp = not measurable from on-disk linked
  products (reason stated here and in entry). No population-median
  substitute is used (RULES sec. secondary).
This amendment changes no deep-field rule, threshold, or cut.

## Amendment A2 (2026-12-12, BEFORE any non-empty measurement; column-semantics correction)
The first measure run produced EMPTY aggregates (0 rows kept in all fields,
verified in agg parquets) because the frozen "edge == False" cut assumed a
boolean. Schema/count audit of the edge column shows it is a FLOAT distance
(values 0..~900, i.e. pixels to detector edge; edge==False matched only
edge==0.0 exactly, ~1e-7 of rows). No colour/offset statistic was computed
from the empty run. Correction, applied uniformly and recorded here:
  edge >= 20.0 (pixels from detector edge), replacing edge==False.
All other cuts, pairs, estimator, min-n, and the 0.02 mag flag are unchanged.
Concat guards added in code for empty secondary/epoch frames (no rule change).
