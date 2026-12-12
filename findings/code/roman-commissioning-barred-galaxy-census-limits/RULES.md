# muse_barfrac - frozen rules

Frozen: 2026-12-12 (wave 8). Written BEFORE any galaxy was ranked for this
search, BEFORE any stamp for this search was rendered, and before any ranked
survivor was inspected. At freeze time only the following had been seen:
AGENTS_COMMON.md, progress-muse.md, README.md, the Skydex index (program
lists for 1049/1062/1084), and the column schema plus aggregate percentiles
of the muse_mergers consolidated parent tables (no barfrac-ranked row).

Novelty check (done before freeze): Skydex program lists for 1049, 1062 and
1084 contain no barred-galaxy or bar-fraction entry. Nearest neighbours:
muse_dustlane (edge-on dust lanes, ellipticity>=0.60, PR 823) - disjoint by
the ellipticity cut below; muse_mergers (merging systems, PR 741) - distinct
morphology; the strong-lens candidate graded tables (skydex_repo
roman-j173416p731800-lens-candidate graded_1049/1084.csv) label some
distractor galaxies "barred spiral/disc" as visual grades for a lens search -
not a census, no sample definition, no fraction. No barred-galaxy census
covers this exact scope (a frozen deep-field galaxy sample in
1062/1084/1049 with a bar classification and a fraction vs magnitude/colour).
Proceeding is not duplication.

## Idea and scope (honest framing)

Barred-galaxy census in Roman deep fields 1062 (EDFS), 1084 (PFAC) and
1049 (COSMOS). This is a census/limits measurement on a stated, capped
inspected subset, NOT a discovery claim for any individual known barred
galaxy. Individual systems classified barred are reported as cases in the
inspected sample with catalogue checks; known barred galaxies are positive
recoveries, not discoveries.

Catalogue schema finding (pre-freeze): the muse_mergers consolidated parents
(work/muse_mergers/parent_<prog>.parquet) carry ellipticity, semimajor,
semiminor, r50, m158, sn08, growth, nn_distance - but NO position angle and
NO colour. A catalogue bar-proxy based on PA residuals is therefore not
available. Per the task brief fallback, ranking uses a frozen
bar-DETECTABILITY proxy (size/brightness/S-N) and the inspected subset is
honestly capped; the resulting fraction applies to the inspected subset,
not extrapolated to the full parent population.

## Parent sample (per field, cached parents, read-only reuse)

Input: work/muse_mergers/parent_<prog>.parquet (medians over f158 rows;
nrows>=3 and >=2 visits already imposed there). A source enters this
search parent iff ALL hold:
- 18.5 <= m158 <= 23.0 (brighter limit: saturation/artefact avoidance at
  the bright end is handled by pixel veto classes; faint limit: a bar of
  length ~0.5-2 arcsec must be above the surface-brightness noise);
- sn08 >= 25;
- extf > 0.5 (note: extf==1.0 for all parent rows in schema inspection);
- semimajor >= 0.8 arcsec and <= 3.0 arcsec; r50 >= 0.4 arcsec
  (resolved disk: PSF FWHM ~0.15-0.2 arcsec, pixel 0.055 arcsec; the
  semimajor cap excludes merged segmentation trails of the kind that
  consumed the dustlane 1084 top ranks);
- ellipticity 0.05 <= e <= 0.55 (inclination proxy: e=1-b/a; b/a>=0.45
  excludes edge-on disks (e>=0.60 is the dustlane domain) where a bar is
  foreshortened into the disk plane and not separable. For a thin disk
  b/a~cos(i), so e<=0.55 corresponds roughly to i<=63 deg; bar
  completeness falls with increasing e and this sample is NOT complete
  for highly inclined disks. Fraction will be reported split by
  ellipticity tertile as a completeness diagnostic);
- nn_distance >= 3.0 arcsec (no close companion inside the bar zone);
- psf_flags == 0. image_flags (incl. OTHER_BAD_PIXEL) is NOT a cut.
- nrows>=3, nvis>=2 inherited.

## Ranking and inspected-subset commitment (frozen)

Detectability score per field (percentile ranks 0-1):
score = 0.4*pct(log10 semimajor) + 0.3*pct(-m158) + 0.3*pct(log10 sn08).
Greedy selection with >=3.0 arcsec separation: TOP 30 per field (90 total).
Plus 10 random controls per field (30 total) drawn with seed 20261212 from
the same parent excluding top-30 sources and anything within 3 arcsec of
them, classified identically. Controls estimate the bar-classified rate at
lower detectability (same parent cuts, unranked); they are a lower-
detectability comparison, not a sky-displacement null (a displaced null is
meaningless for a morphology census of detected galaxies).
If a selected source cannot be rendered, the failure is recorded and
counted in denominators as rendered-failed; NO replacement after ranking
(render failures stay in the count). All 120 selected sources are
attempted; truncation, if any, is stated with the cap.

## Stamps

181x181 px (9.96 arcsec) cutouts from family-L L3 sky-cell coadds, copied
stamp machinery from muse_mergers (own copy in code/muse_barfrac/).
F158 primary; second filter F106 where a covering coadd exists, else F062
if present in cell metadata (expected F106 in 1062/1084, F062 in 1049 per
dustlane/mergers experience). Up to 3 visit coadds per filter, catalogue
detection within 0.5 arcsec in that cell/visit/filter, largest exposure
first; mergers Amendment-A2 fallback if no catalogue detection. Each
cutout minus median, inverse-variance combined. nvis per filter recorded
per object. Coadds read by HTTP range requests, not retained.

## Pixel classification (frozen quantitative classifier + visual confirmation)

Primary classifier (applied blind to code/kind, same code path to real,
controls and injections): on the background-subtracted (annulus median
3.0-4.9 arcsec), finite-clipped F158 stamp, intensity-weighted second
moments in two zones scaled by catalogue r50 (clipped to [0.4,1.2] arcsec):
- inner zone r <= 1.2*r50_clipped: e_in, PA_in;
- outer annulus 1.2*r50_clipped < r <= 2.5*r50_clipped (<=2.5 arcsec):
  e_out, PA_out.
Classes:
- bar_clear: e_in >= 0.40 AND ( (e_in - e_out >= 0.15 AND PA_diff >= 20 deg)
  OR (e_out < 0.25 AND e_in >= 0.45) ), PA_diff wrapped to [0,90].
  Rationale: an elongated inner component whose major axis is not the
  outer disk axis (classic bar signature at moderate inclination), or a
  strongly elongated core inside a round face-on disk.
- bar_weak: e_in >= 0.35 but fails one bar_clear condition by a stated
  margin (reported, NOT counted in the headline fraction numerator).
- disk_nobar: disk-like stamp failing bar_weak (e_in < 0.35 or inner
  elongation follows the outer disk with no excess).
- artefact_blend: pixel veto - saturated-star spikes/halo centred or
  crossing the galaxy, coadd coverage edge through the stamp centre,
  detector trail, or a companion within 2.5*r50_clipped carrying >~30%
  of the central flux (visual sheet judgement, recorded per object).
- render_failed / no_stamp: counted, not classified.

Second independent look (frozen): (a) the same moment classifier run on
the second-filter stamp where covering data exist - a bar_clear contradicted
there (e_in2 < 0.30) is downgraded to bar_weak with reason recorded;
(b) blind visual contact-sheet inspection of ALL bar_clear and bar_weak
objects plus any artefact_blend, at asinh and faint-linear stretches -
visual veto can only downgrade bar_clear to artefact_blend/bar_weak,
never upgrade a classifier negative. Rotated control: moments recomputed
on the 180-degree rotated stamp must give identical e_in/e_out and PA
shifted by 180 mod 180 (code sanity, max error reported); left-right
mirror asymmetry sanity as in muse_mergers.

## Headline measurement

Bar fraction = bar_clear / (bar_clear + bar_weak? NO - denominator is
classified disk-like objects: bar_clear + bar_weak + disk_nobar, artefacts
and render failures excluded from denominator but reported). Reported:
per field, pooled, vs magnitude (bright/faint split at the inspected
sample median m158), vs colour (second-filter aperture colour
-2.5log10(f2/f158) within r=max(0.5,r50) arcsec on stamps, split at the
per-field inspected median; fields with different second filters are
split within-field only, never pooled across filters), and vs
ellipticity tertile (inclination completeness diagnostic), each with
Wilson 95% intervals and the controls (random parent) rate for comparison.
Controls-corrected caveats stated wherever a fraction is quoted:
top-30 is detectability-biased (bright/large), so its fraction is an
upper-detectability subset fraction; injection recovery/false-positive
rates bound the classifier regime; no extrapolation to the full parent
or to all deep-field galaxies is claimed.

## Injections (frozen plan)

18 synthetic stamps (181x181, noise matched to typical stamp robust
scatter, PSF ~0.18 arcsec Gaussian convolution): 9 barred (exponential
disk inclined to e_disk 0.1-0.5 + elongated flat-topped bar component,
bar flux fraction 0.25-0.45, bar length 0.6-1.2 x disk scale, bar PA
offset 0-70 deg from disk PA) and 9 unbarred (disk + round bulge).
Rendered blind with codes in the same format, classified by the same
frozen quantitative classifier before the truth key is opened.
Recovery = barred synthetics called bar_clear; false-positive rate =
unbarred synthetics called bar_clear. Measures the classifier on this
stamp format only, not real-field completeness.

## Known-object, novelty, latent checks

- SIMBAD cone (Harvard TAP, mergers 03_checks code path copied) at
  10 arcsec on every bar_clear case, with a must-return control cone
  (NGC 1300, a known barred spiral) through the same path first; failed
  control => all results "not checked" with reason recorded, query date
  recorded.
- Skydex cone via code/skydex/match.py on all bar_clear cases (index not
  rebuilt; other agents work in parallel).
- Dedupe vs muse_mergers clear positions and muse_dustlane border within
  10 arcsec (dustlane is disjoint by ellipticity; any overlap reported).
- A bar_clear matching a known barred galaxy in SIMBAD/Skydex is a known
  recovery (positive control), not a new candidate.
- Latent/persistence test: headline classification rests on multi-visit
  L3 coadds (nvis recorded per stamp). If any reported bar_clear rests
  on a single-visit coadd, the code/transients2/21_latent_check.py test
  must be applied or its non-application stated instead of a pass.
  Morphology of a galaxy in a coadd is not a single-exposure faint-source
  claim, but the stamp visit counts are tabulated regardless.

## Draft rule

Draft only in skydex/muse_barfrac/: a scoped census/limits entry
(roman-commissioning-barred-galaxy-census-limits) reporting the inspected
subset fractions with all caveats above - regardless of whether the
fraction is >0. No discovery claim for individual galaxies. Credit:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by those names
+ Muse Ember 1.1 AI agent (wave-8 Muse-Ember-1.1-only rule).
Staging limits: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/cutout,
short_description <=120 chars. Staging script carries the
"if grep ...; then exit 1; fi" leftover-path test proven by a planted bad
file in a scratch dry run, followed by the offline validator with exit
recorded. No git/PRs/publishing by this agent.

## Amendments
(none yet; any amendment dated here with what had been seen)

Amendment A1, 2026-12-12 (after classifier run and sheet viewing; sequence disclosed). The frozen quantitative classifier was run first (1 bar_clear of 120, BF-1084-35) and blind sheets for all 120 were then viewed (20 sheets, codes only). Visual classes for all 120 are recorded in visual_veto.csv (09_visual.py): bar_weak for 4, artefact_blend for 22, disk_nobar otherwise, and NO visual bar_clear. The sole classifier bar_clear BF-1084-35 is visually a spike-star artefact and is downgraded. Headline fractions use the classifier-plus-veto classes (cls_final2 in 06_summary.py); visual-only counts are reported alongside in the draft. No visual upgrade of a classifier negative is counted in the headline numerator; weak visual cases are tabulated only.

Amendment A2, 2026-12-12 (injection v2 geometry; v1 truth/score already seen: 0/9 barred recovered, 0/9 false positives). Diagnosis: v1 r50 estimator clipped at 1.1 arcsec for all 18 trials, so the inner moment zone was far larger than the bar, and the v1 bar was thin and diluted. v1 is retained as a failed design. v2 (04b_inject_gen2.py, new seed 20261213, truth not yet generated at amendment time) uses curve-of-growth r50, a wider boxy bar (short sigma 0.18-0.28 arcsec, flux fraction 0.30-0.50, PA offset 25-70 deg), with UNCHANGED classifier thresholds. v2 is scored by 05b_inject_score2.py in a separate step. If v2 recovery is also low, the sensitivity statement is restricted accordingly.
