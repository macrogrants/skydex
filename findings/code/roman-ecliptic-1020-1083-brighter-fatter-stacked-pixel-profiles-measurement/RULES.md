# RULES — muse_eclipticbfpixel: brighter-fatter stacked pixel-profile measurement, ecliptic fields 1020/1083

Frozen 2026-12-14 (kurn clock, 19:11Z), BEFORE any L2 pixel profile, stacked
width, growth curve or pixel-vs-flux statistic for this task was computed.
Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md (kurn copies),
progress-muse.md tail on kurn (wave-45 launch line for eclipticbfpixel;
deep-field stacked completion line), progress.md, the muse_bfpixelstacksdeep
RULES.md, HANDOFF.md and code (01_audit, 02_planted, 03_measure, 04_analysis,
05_figures, 06_summary, calio, stacklib, gated_run, run_all) on kurn, the
muse_eclipticbf RULES.md, HANDOFF.md, summary numbers and entry head on kurn
(catalogue measurement only), and our own folder-absence / index checks
below. No ecliptic L2 pixel-vs-flux statistic under this task existed at
freeze time. Any later change = dated amendment stating what had been seen.

## Novelty / dedup (checked 2026-12-14T19:11Z on kurn before freezing)
- code/muse_eclipticbfpixel/, work/muse_eclipticbfpixel/ and
  skydex/muse_eclipticbfpixel/ verified absent on kurn before this task.
- Skydex index on kurn (work/skydex_index/findings.csv) grep for
  eclipticbfpixel returned nothing, and grep for a stacked brighter-fatter
  ecliptic product returned nothing. The only stacked pixel-profile
  brighter-fatter product on disk is muse_bfpixelstacksdeep (deep fields
  1049/1062/1084, disjoint programs), whose estimator and gates are frozen
  here by adaptation; its result is quoted as method precedent, not refit.
- muse_eclipticbf measured CATALOGUE ln-fwhm slopes in 1020/1083 per
  exposure-time class (pooled b = -0.195 to -0.111 per mag, 19/19 groups
  passing its frozen catalogue gate; bright-minus-faint catalogue amplitude
  0.323 to 0.642) and its frozen per-star pixel subset P1 FAILED in all
  3 program-class units (1020 120s: n=190, slope -0.0038 per mag, Spearman
  0.163; 1020 307s and 1083 294s: 0 stars kept under its any-DQ central-5x5
  rule). Those catalogue slopes are quoted here as background only and are
  NOT refit (psf_flux is used only to assign magnitude bins). This task is
  a different estimator: flux-binned STACKED radial profiles from L2 cal
  pixels over many exposures, with the saturation-handling rule of
  muse_bfpixelstacksdeep. A stacked result here neither relabels nor
  supersedes either P1 result; both are reported in their own terms.
- Exposure-time classes are NEVER pooled (binding brief): 1020 has two
  classes (120.17 s, 306.76 s) and 1083 one (294.11 s). Every group, stack,
  scramble, split half, slope, gate and figure panel below carries
  (prog, tclass, filt); no cross-class pooled slope, stack or amplitude is
  computed anywhere in this entry. Class comparison is by side-by-side
  per-class tables/figures only. The other wave-45 bfpixel tasks
  (kep/lmc/bulge/m13) cover disjoint fields.

## Resource / load gate (brief, binding)
kurn only, NO Mac compute (scripts authored in the synced tree and copied
to kurn; every execution, including audit, planted, measurement, figures
and the offline validator, runs on kurn; only reading/viewing of copied-back
figures on the Mac). 1 computing worker. Gates: wait while 1-min load
>= 40; never start >= 48 (gated_run.py exits 3 at >= 48 before every step).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy import and in the shell. Own folders only:
code/muse_eclipticbfpixel/, work/muse_eclipticbfpixel/,
skydex/muse_eclipticbfpixel/. No git/PRs/publishing. Other agents files
are read-only inputs. L2 pixels are read by HTTP range requests (calio.py,
adapted from muse_bfpixelstacksdeep); no cal file is retained on disk.

## Inputs (frozen inventories, from 01_audit.py; counts only before measure)
- Slim L4 catalogues read-only from muse_eclipticbf:
  work/muse_eclipticbf/cat_slim/1020 and work/muse_eclipticbf/cat_slim/1083,
  with their selected_exposures.csv (up to 10 evenly spaced exposures per
  (prog, tclass, filt), 19 groups, 190 exposures, all 18 detectors).
  Slim rows carry prog/tclass/filt/exp/det/exptime columns; the audit
  verifies file existence and internal column consistency for the plan
  files and records bin counts under the candidate catalogue cuts. No
  pixel value and no shape-vs-flux statistic is read by the audit.
- Exposure plan (frozen): within each (prog, tclass, filt) group, sort the
  selected exposures by (start, exp) from selected_exposures.csv and take
  the first 3 whose slim files exist for detectors {1, 9, 18}. Expected
  19 groups x 3 exposures x 3 detectors = 171 detector-exposures. If a
  group has fewer than 3 such exposures, all available ones are used and
  the shortfall is stated; no later exposure is substituted after seeing
  results. The plan is written by 01_audit.py to plan_exposures.csv and
  used verbatim thereafter.
- Slims truncate at AB 17.0 (slim window 17.0-21.5): the bright/saturated
  regime AB < 17 is not measured and never extrapolated to.
- Exposure times (from selected_exposures.csv exptime and slim columns):
  1020 120s class 120.17387 s, 1020 307s class 306.75962 s, 1083 294s class
  294.10974 s. tclass labels are those of muse_eclipticbf (120s/307s/294s).

## Sample (frozen; identical to muse_bfpixelstacksdeep)
mag = 31.4 - 2.5*log10(psf_flux), psf_flux>0. Flux bins (frozen):
B1 [17,18), B2 [18,19), B3 [19,20), B4 [20,21.5] (bin centres are the
median mag of kept stars in each group-bin, used as the slope abscissa).
Catalogue cuts: S/N = psf_flux/psf_flux_err > 50, nn_distance > 2 arcsec,
is_extended == False, 25 <= x_psf,y_psf <= 4063. Per (exp,det,bin):
candidates sorted by (x_psf, y_psf) are tested in that order; keep at most
12 per bin per detector-exposure, testing at most 40 candidates per bin
per detector-exposure (no replacement beyond the tested list; all
attempted/kept/excluded counts are recorded per bin).

## Pixel rules (frozen; identical to muse_bfpixelstacksdeep)
Values = L2 cal data * njy_per_pix (nJy/pix). Stamp 41x41 pix centred on
rounded (x_psf, y_psf); pixel radius r from the stamp centre.
- Bad pixels (masked, not star-discarding): non-finite, or DQ bit0
  (value 1, DO_NOT_USE) or bit1 (value 2, SATURATED) set. Other DQ bits
  (including JUMP_DET, value 4) do NOT mask a pixel in this estimator;
  this is the stated difference from P1 any-DQ!=0 rule.
- Neighbour mask: pixels within 4 pix of the centre of any other slim row
  (finite x/y, same detector-exposure) are masked; the target row itself
  is never masked as a neighbour.
- Star exclusions (counted, before its profile enters any stack):
  (a) any SATURATED-bit pixel within r <= 2.5 pix of centre
  ("core-saturated"); (b) any bad pixel within r <= 1.5 pix;
  (c) masked fraction within r <= 12 pix > 0.10; (d) non-finite or
  non-positive stamp total within r <= 14 pix.
- Background per stamp: median of good pixels with 17 <= r <= 20 pix;
  subtracted from every stamp pixel before profiling.
- Radial bin edges (pix): [0, 1.5, 2.5, 3.5, 5, 7, 10, 14, 20].
  Per star: masked mean surface brightness per bin, masked fraction per
  bin, and per-bin quadrant means (aligned, and with a per-star seeded
  rotation of the quadrant assignment; seed 20261214, drawn in star order)
  for the rotation diagnostic. Flux per bin uses bin-mean x full annulus
  pixel count (masked-mean imputation), stated as such.

## Stacks and estimators (frozen; identical, group = (prog,tclass,filt))
Per star, the normalised profile is bin SB divided by the star total
flux within r <= 14 pix (sum of bin fluxes). Stacks are the MEDIAN across
stars per (prog,tclass,filt,bin) pooled over detectors/exposures and per
(prog,tclass,filt,det,bin) descriptively; mean stacks are a reported
diagnostic. No stack pools exposure-time classes.
- Width: from each stack, <r^2> over bins with outer edge <= 10 pix using
  F_bin = stack_SB x npix_bin and the precomputed mean r^2 of pixels in
  each bin; W = sqrt(<r^2>). Headline slope b_stack = OLS slope of ln W
  vs bin median mag over measured bins (unweighted), per group; per-detector
  slopes descriptive with the same recipe.
- Growth curve: G(r) = cumulative flux(<r)/flux(<14 pix) from the stack at
  r = 1.5, 2.5, 3.5, 5, 7, 10 pix; headline G2.5 and G5 slopes vs bin
  median mag and bright-minus-faint differences.
- A group-bin is measured iff >= 20 kept stars pooled (>= 8 per detector
  for per-detector descriptive stacks). A group slope is reported iff
  >= 3 measured bins spanning >= 1.5 mag in bin-median-mag; otherwise
  NOT_MEASURED with counts. Bright-minus-faint Delta ln W uses the
  brightest and faintest measured bins.
- Uncertainties: 200 bootstrap resamples of stars within each group-bin
  (seed 20261214 series, groups in sorted (prog,tclass,filt) order),
  median stacks recomputed; SEs for ln W per bin, Delta ln W and b_stack.

## Controls (frozen, all reported beside real)
- C1 Label scramble (binding null): 200 permutations of bin labels within
  (tclass-group, det, exp) among kept stars, pooled b_stack recomputed per
  group. Scramble slopes use the frozen REAL bin median mags as design
  points (the muse_bfpixelstacksdeep mechanics amendment, adopted here at
  freeze: recomputing median mag from permuted labels collapses the
  abscissa span to ~0 by construction). SD and 99th percentile of
  |b_scramble| reported.
- C2 Exposure split halves: parity of position in the (start,exp)-ordered
  plan exposure list within (prog,tclass,filt); pooled b_stack per half.
- C3 Faint-star stacks: B4 is the faint control bin in every contrast;
  bright-vs-faint is the headline comparison, never a single-bin profile.
- C4 Offset stacks: stamp at (+60,-60) pix from each kept star centre
  (same masks/background/bins; skipped and counted if the offset centre
  leaves the 25..4063 margin), median offset SB per bin per group-bin,
  normalised by the star total flux. Gate metric: median offset SB in bins
  with outer edge <= 3.5 pix divided by the B4 (faint) stack SB in the
  same bin; attribution requires this ratio < 0.05 in every measured bin
  (implemented as max absolute ratio over measured bins < 0.05, as in
  muse_bfpixelstacksdeep).
- C5 Rotation: quadrant anisotropy RMS (bins outer edge 2.5-7 pix) for
  aligned vs per-star-rotated quadrant assignments on the pooled bright
  (B1+B2) and faint (B4) stacks. Radial widths are rotation-invariant by
  construction; diagnostic, not a gate.
- C6 Planted profile recovery (before trusting the pipeline): noiseless
  synthetic 41x41 stamps, Gaussian sigma(mag) = 1.30 * exp(-0.025*(mag-19))
  pix (planted ln-width slope -0.025/mag), constant background, through the
  identical background/profile/normalisation/width code; plus a null plant
  (constant sigma). Frozen pass: planted slope recovered within
  -0.025 +- 0.0075, null |slope| < 0.0075, and G5 bright-minus-faint has
  the planted sign. Stated as a mechanics check on noiseless stamps.
- C7 Saturation accounting: per group-bin, candidates tested, core-
  saturated exclusions, other exclusions, kept, and median masked fraction
  in r <= 12 pix.

## Detection / attribution rule (frozen; group = (prog,tclass,filt))
A group is a STACKED BF-signal iff ALL hold: slope reported (not
NOT_MEASURED); b_stack < 0; |b_stack| > 99th percentile of |C1 scramble b|
and |b_stack| > 3 x scramble SD; Delta ln W (brightest minus faintest
measured bin, span >= 2 mag in bin median mag) > 0.04 and > 3 x its
bootstrap SE; both C2 halves b_stack < 0; C4 offset gate passes; C6 planted
passes globally. Physical brighter-fatter attribution is claimed ONLY for
groups passing every element; all other groups are reported as measured
stacked width/growth trends (or NOT_MEASURED) with the failed element(s)
named. Per-detector results are descriptive; no per-detector attribution.

## Deliverables (measurement entry, no candidate claims)
- work/muse_eclipticbfpixel/: audit.json, audit_bin_counts.csv,
  plan_exposures.csv, star_counts.csv (attempted/kept/excluded per
  group-bin-detector-exposure), per_star_profiles.csv (normalised bin SB +
  masked fractions + mags; rebuilt by run_all.sh, not staged bulk),
  stacks.csv, growth.csv, widths.csv (W, ln W, slopes, bootstrap SEs,
  scramble stats, split halves, offset metric), controls.csv, planted.csv,
  summary_numbers.txt, figures (<=150 KB each), HANDOFF.md, RULES.md.
- Skydex draft skydex/muse_eclipticbfpixel/<id>/, id
  roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement,
  claim_type measurement, viewer figure, images.figure set, reproduce.files
  naming EVERY staged file, batch_count = number of
  (prog,tclass,filt,det) cells with a detector slope (>= 2; omitted if
  < 2), short_description <= 120 chars. House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
  by Muse Ember 1.1 (AI agent) on the public products". Staging script
  enforces <= 95 files, < 4 MB total, <= 500 KB/file, <= 150 KB/image, with
  the if-form leftover-path grep proven by a planted bad file in a scratch
  dry run; offline validator exit 0. No git/PR.

## Limits / not checked (stated in the entry)
Rounded-centre stamps (residual subpixel offsets average across bins but
are not modelled); masked-mean imputation for masked pixels inside r<=14;
slim truncation AB>=17 (no bright-end extrapolation); detectors {1,9,18}
only (pooled-detector stacks within a class, per-detector descriptive);
first-3-exposure subsets per group; exposure-time classes never pooled, so
no single ecliptic stacked slope is quoted; 1083 has one class only;
no latent-image test (no source claimed); no external queries; ecliptic
catalogue slopes and both P1 results quoted not refit and neither
relabelled nor superseded by this estimator.

## Amendment 2026-12-14 (mechanics, before any pixel measurement)
First pipeline run: the audit found 0 plan exposures with 570 missing slim
files, and 03_measure.py then stopped on the empty plan (planted C6 had
already run and passed, independent of the plan). Cause: slim filt values
already carry the leading F (F062), so the filename template adding another
f looked for ff062 files that do not exist. Fix: filename and L2 key
templates use the filt value as-is (lowercased). No exposure plan definition,
sample, estimator, gate or threshold changed, and no pixel-vs-flux statistic
had been computed. The empty audit outputs were overwritten by the rerun.

## Amendment 2026-12-14 (mechanics, analysis stage; measure outputs unchanged)
First 04_analysis.py run stopped immediately on an empty plan lookup for the
exptime of the first group: per_star_profiles.csv and star_counts.csv prog
values were read as integers while plan_exposures.csv prog was read as str,
so the plan filter matched no rows. Fix: read prog as str in both tables.
03_measure.py had already completed (6388 kept stars, 0 failures) and its
outputs are unchanged; the chain was resumed at 04_analysis.py. No sample,
estimator, gate or threshold changed.

## Amendment 2026-12-14 (figure labels only, after viewing first figures)
Panel titles and entry group labels used an extra F prefix, rendering
filter names such as FF062 because the slim filt values already carry the
leading F. Labels fixed to use the filt value as-is, and growth-figure
x ticks set to 2/5/10 pix. No data, table, slope, gate or threshold changed;
05_figures.py and 06_summary.py were rerun on the unchanged measured tables.
