# muse_barredgalaxies - frozen rules

Frozen: 2026-12-12 (wave 7). Written BEFORE any galaxy was ranked for this
search, before any stamp for this search was rendered, and before any pixel
was viewed for this search. At freeze time only these had been seen:
AGENTS_COMMON.md, progress.md sections 2/3/7, progress-muse.md (mergers and
dustlane sections and their HANDOFF/RULES files, read-only), the Skydex
program lists for 1049/1062/1084 via `code/skydex/match.py --program`
(index commit fc25b1fdc42d13df8ac9753b7e424c3d38582296, no index rebuild),
and aggregate column schema/percentiles of the muse_mergers consolidated
parent tables (no barredgalaxies-ranked row, no stamp).

Novelty/boundary check before freezing: the Skydex index already contains
`roman-commissioning-barred-galaxy-census-limits` (muse_barfrac: parent
ellipticity 0.05-0.55, detectability ranking by size/magnitude/S-N, a frozen
inner/outer moment classifier as primary with visual veto; 0 clear bars in
its inspected 120). This search is NOT that measurement repeated: it is a
visual-primary pixel census restricted to moderately inclined disks
(ellipticity 0.30-0.60, below), ranked by ellipticity+size, with explicit
bright-star trail masking/awareness for 1084 (see Artefact rules). Positions
will also be deduped read-only against barfrac targets for transparency.
Distinct from muse_spiral (grand-design spiral arms in face-on disks,
ellipticity <=0.40; **no spiral-arm claim is made here**) and from
muse_mergers (disturbed/merging systems, PR 741; disturbed stamps here are
a separate class, never bar candidates) and muse_dustlane (edge-on disks,
ellipticity >=0.60, PR 823; disjoint by the ellipticity cap below).

Idea: barred disk-galaxy census in Roman deep fields 1062 (EDFS/HLTDS),
1084 (PFAC) and 1049 (COSMOS) by ellipticity/size-ranked pixel inspection
for central bars in inclined (not edge-on, not face-on-only) disks.
**Apparent bars only; no distance or redshift is claimed for any object.**

## Parent sample (per field, cached catalogues only, read-only reuse)

Input: the consolidated parent tables built by muse_mergers from the cached
L3-cell L4 catalogues in `work/highz/cat/<prog>/`
(`work/muse_mergers/parent_<prog>.parquet`, read-only; medians over f158
rows per consolidated source, nrows>=3 and nvis>=2 already imposed there).
Columns used: `m158`, `sn08`, `extf`, `ellipticity`, `semimajor`,
`semiminor`, `r50` (fluxfrac_radius_50), `nn_distance`, `segment_area`,
`psf_flags`.

A consolidated source enters this search's parent sample iff ALL hold
(cuts from catalogue schema and Roman WFI scales - pixel 0.055 arcsec,
F158 PSF FWHM ~0.15-0.2 arcsec - not from any survivor distribution):

- magnitude: 18.5 <= m158 <= 23.0 (bright enough that a ~0.7-2 arcsec
  central bar is above surface-brightness noise; bright limit avoids the
  saturated-star halo/trail population);
- signal-to-noise: sn08 >= 20;
- extended: extf > 0.5;
- ellipticity (moderate range for inclined disks): 0.30 <= e <= 0.60
  (b/a 0.40-0.70; for a thin disk b/a~cos(i) gives i roughly 45-66 deg:
  inclined enough that the disk major axis is defined, not so edge-on
  that a bar is foreshortened into the disk plane as in the dustlane
  e>=0.60 domain, and not face-on-only as in the spiral search);
- size: 0.60 <= semimajor <= 2.5 arcsec and r50 >= 0.35 arcsec (resolved
  disk whose centre can host a resolvable bar; the semimajor cap is part
  of the trail masking below);
- neighbour isolation: nn_distance >= 2.5 arcsec (a close companion inside
  the bar zone is excluded at catalogue level; pixel judgement still
  applies);
- not PSF-bad: median psf_flags == 0. `image_flags` (incl.
  OTHER_BAD_PIXEL) is NOT a cut, per AGENTS_COMMON.md.
- repeat detections inherited from the mergers parent: nrows >= 3 f158
  rows over >= 2 visits.

## Trail masking / awareness (1084 lesson, frozen)

muse_mergers found 19/20 of its 1084 top-20 were artefacts and muse_dustlane
found 30/30 of its 1084 stamps were bright-star trails: in 1084, long
merged segmentation trails of saturated/bright stars dominate naïve
ellipticity+size rankings. Frozen countermeasures, applied BEFORE ranking:
(a) semimajor <= 2.5 arcsec (above); (b) ellipticity <= 0.60 (above; trails
are typically e~0.9); (c) segment_area <= pi*semimajor*semiminor*4 (a
segmentation footprint grossly exceeding the fitted ellipse is trail-like;
if this column's units make the cut empty or vacuous that is recorded and
the cut dropped by dated amendment before any pixel viewing, never tuned
after); (d) at pixel level, the artefact rules below. A per-object
`trail_flag` is recorded at classification (see below) so the 1084
artefact rate is reported, not hidden.

## Ranking (catalogue statistic, frozen)

Per field, percentile ranks (0-1, ties averaged) of three quantities,
fixed weights: score = 0.40*pct(ellipticity) + 0.35*pct(log10 semimajor)
+ 0.25*pct(-m158). No pixel information enters the ranking. Ranked
descending per field, taken greedily with >= 3.0 arcsec minimum separation
between selected sources in a field.

## Ranked subset commitment (frozen number)

**Top 20 per field (60 galaxies), ALL inspected.** Plus **10 random
controls per field (30 total)** drawn with seed 20261212 from this search's
parent sample excluding the top-20 and anything within 3 arcsec of a
top-20 source, rendered and classified identically. Controls estimate the
bar-classified rate at lower rank in the same parent (same cuts, unranked);
they are not a sky-displacement null (meaningless for morphology of
detected galaxies). If a selected source cannot be rendered, the failure
is recorded and counted in denominators; **no replacement after ranking**
(render failures stay in the count). No member is dropped after inspection.
The full committed set in all three fields is inspected; the search does
not stop at the first clear case.

## Stamps

181x181 px (9.96 arcsec) cutouts centred on the catalogue centroid from
family-L L3 sky-cell coadds, F158 primary, up to 3 visit coadds per filter
(catalogue detection within 0.5 arcsec in that cell/visit/filter, largest
exposure first; mergers Amendment-A2 fallback if no catalogue detection:
the cell's largest-exposure visits, stamp kept only if >=50% finite
pixels), each cutout minus its median, inverse-variance combined by robust
pixel scatter. Second filter: F106 where a covering coadd exists (1062/
1084), F062 in 1049 if a covering coadd is present in cell metadata;
absence is recorded per object, not fetched separately. Number of visit
coadds per stamp/filter is recorded. Coadds are read by HTTP range
requests and are not retained. Needed coadds only.

Second-pass zooms: for every galaxy classified bar_clear or bar_weak at
sheet stage, a central zoom (bright and faint stretch, same stamp arrays)
is rendered and re-judged; the zoom decision is the recorded one.

## Visual classification classes (frozen, blind sheets; visual is primary)

Sheets carry only a code (BG-<prog>-<NN>) and field; magnitudes, sizes and
scores are not printed; inspection order shuffled (seed 20261212). Classes:

- `bar_clear`: a linear central elongation (bar) centred on the nucleus,
  distinct from a round central bulge and from the outer disk major axis
  alone: an elongated, roughly constant-width/straight-edged central
  structure extending well beyond the bulge (full length >= ~0.7 arcsec),
  whose PA either differs measurably from the outer-disk PA or, if aligned
  with it, is still separable as a flat-profile central linear feature
  inside a rounder/larger disk. Must be visible in F158 and, where a
  second filter (F106/F062) covering stamp exists, present and not
  contradicted there. Where only F158 exists it is flagged
  `single_filter` in every table. Not a companion, not a merger bridge,
  not a diffraction spike/trail (below), not a dust lane splitting an
  edge-on disk (parent e<=0.60), not spiral arms (no arm claim made).
  PA (deg E of N, from the stamp, N up / E left) and full bar length
  (arcsec) are recorded per clear case, from the zoom.
- `bar_weak`: a central linear elongation plausibly a bar but failing one
  clear condition (short, low contrast, PA ambiguous vs the disk, or
  contradicted/weak in the second filter). Reported, NOT counted in the
  headline clear count.
- `disk_nobar`: a disk (inclined or otherwise) with a round/elliptical
  bulge (following the disk isophotes) and no separable linear central
  bar at either stretch.
- `disturbed`: asymmetric/clumpy/tidal/double-nucleus morphology
  (merger-like); never a bar candidate here (muse_mergers domain).
- `artefact_blend`: see Artefact rules. Includes bright-star trails.

Quantitative characterisation (not the classifier): inner (r<=1.2 arcsec)
vs outer (1.2<r<=2.5 arcsec) intensity-weighted second moments on the
F158 (and second-filter) stamp give e_in, PA_in, e_out, PA_out per object,
reported in tables; visual class remains the evidence. Mirrored-stamp
sanity: asymmetry A recomputed on left-right mirror must agree to <1e-6
relative; mismatch = code fault, reported.

## Artefact rules (frozen)

Class `artefact_blend` (with `trail_flag=1`) if ANY hold: (i) a straight
linear trail/spike crosses the centre and extends to/beyond the stamp
edge or over >2x the disk semimajor, especially aligned through a bright
neighbour/star off-centre; (ii) diffraction spikes (typically 4-armed or
through a saturated core) produce the apparent elongation; (iii) a
companion/blend within ~2 arcsec carries a substantial fraction of the
central light and creates the linear feature; (iv) a coadd coverage edge
or detector artefact crosses the centre; (v) the "bar" is visible in only
one filter/visit in a way inconsistent with a real central structure
(record as artefact_or_single_filter with reason; not bar_clear).
Blends and trails are never upgraded to bar_clear on a zoom.

## Controls and injections

- Bulk rate: bar_clear fraction among the 30 random controls vs the
  top-20s, with small-N (Wilson) intervals. A top-20 clear rate not
  exceeding controls is not a population excess; individual clear cases
  are still reported with that caveat.
- Mirror sanity as above.
- Blind injections (visual classifier): 12 synthetic stamps in the same
  sheet format (6 inclined disks with a central bar at random PA/length/
  contrast, 6 without), built from smooth disk+bulge models convolved
  with a ~0.18 arcsec Gaussian PSF, noise matched to typical stamp scatter.
  Classified blind before the truth key is opened. Recovery = fraction of
  barred synthetics called bar_clear and fraction of unbarred NOT called
  clear. This measures the visual classifier on this stamp format, not
  field completeness; stated as such wherever used.

## Known-object, dedupe and novelty checks

For every bar_clear (and bar_weak considered as a possible case): SIMBAD
cone (Harvard mirror TAP) at 10 arcsec with a must-return control cone
(known barred galaxy, e.g. NGC 1300 field) through the same code path
FIRST - an empty/failed control makes results "not checked", recorded
plainly. A SIMBAD counterpart is flagged `known_counterpart` (reported as
a known recovery / positive control, not a new discovery; SIMBAD otype/
names rarely encode "barred", so absence of a bar label is not novelty -
the draft says so). Skydex cone via `code/skydex/match.py` per clear case.
Dedupe (read-only) vs muse_mergers clear positions and vs muse_dustlane
target positions within 10 arcsec, and (transparency) vs muse_barfrac
targets; overlaps are reported, not claimed as new. Known-object query
dates recorded (2026-12-12).

## Latent-image test

Candidates rest on multi-visit L3 coadds (visit counts recorded per
stamp). Multi-visit coadd: latent/persistence test stated inapplicable to
a morphology claim on a multi-visit coadd; if any reported candidate
rests on a single visit coadd, the test of
`code/transients2/21_latent_check.py` must be applied or its
non-application stated instead of a pass.

## Draft rule

- If >=1 bar_clear passes the visual criteria (incl. second-filter check
  where available), is not a mergers/dustlane overlap, and rests on
  multi-visit coadds (or passes the latent test), draft a barred-systems
  entry in `skydex/muse_barredgalaxies/` (known counterparts flagged as
  known recoveries; apparent bars only, no distance claimed).
- Else draft a scoped limits entry (coordinator decides).
Staging limits: <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
cutout, short_description <=120 chars. Credit (wave rule, Muse Ember 1.1):
discoverer three names per AGENTS_COMMON.md; found_by/measured_by carry
"Muse Ember 1.1" wording - final coordinator wording at review. Staging
script carries the `if grep ...; then exit 1; fi` leftover-path test,
proven by a planted bad file in a scratch dry run, followed by the offline
validator (`scripts/check_finding.py --offline` in a scratch checkout).

Amendments appended below with date and what had already been seen.

**Amendment A1, 2026-12-12 (before ranking and before any pixel viewing;
only aggregate catalogue quantities seen).** The frozen trail-mask cut (c),
segment_area <= pi*semimajor*semiminor*4, is DROPPED: in the candidate
parent (other cuts applied) the ratio segment_area/(pi*a*b) has median
6.3-8.8 and only 0.5-5.0% of rows pass ratio<=4 in 1049/1062/1084, so the
column's definition/units make that frozen threshold near-empty rather
than a trail discriminator. No replacement threshold is tuned from the
distribution. Trail masking therefore rests on (a) semimajor<=2.5 arcsec,
(b) ellipticity<=0.60, and (d) the pixel artefact rules, exactly as
frozen otherwise. No stamp had been rendered or viewed.
(V1 injection design note, appended 2026-12-12: injection v1 synthetics
were generated and classified blind (all 12 called disk_nobar at sheet
stretch) BEFORE any truth key was opened or scored. Their bar contrast
(0.35-0.70 on a bulge of amplitude 0.9) is not separable in this stamp
format, so v1 is retained as a failed/weak design and will be scored as
such. A v2 design with stronger bars is built blind under Amendment A2;
real classifications above were already recorded and are not revisited
because of either injection version.)

**Amendment A2, 2026-12-12 (injection v2 design only; v1 truth still
unopened, real classifications already recorded).** V2 synthetics use the
same disk model/noise but a smaller bulge (amplitude 0.45), bar lengths
1.4-2.2 arcsec, bar width sigma 0.13 arcsec and bar contrast 0.5-0.85
times a factor 3 - the regime of a visually separable linear bar. V2 is
classified blind before its truth is opened; v1 and v2 are both scored
and reported. This measures sensitivity to strong separable bars only.
