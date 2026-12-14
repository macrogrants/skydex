# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS — frozen rules

Date frozen: 2026-12-14, before any successor-image pixel stamp for this
task is read or stacked. Exposure headers, predecessor catalogues and the
already-published predecessor-pixel aperture brackets of
`muse_eclipticpersistence` (PR1417) were used only to design the sample;
no template stamp statistic of any target has been looked at for this
task. (The predecessor agent's aperture medians at the same pixels are
quoted for comparison, not refitted as the headline.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1417 `roman-ecliptic-persistence-latent-measurement`
  (`muse_eclipticpersistence`, programs 1020/1083): forced aperture
  photometry brackets (diff-of-medians / paired median) at lags 1-3 for
  samples S120 (120.17 s), S294 (294.11 s), S307 and S307Q (both
  306.76 s, never pooled across exposure times), with shifted controls,
  planted stamps (median 0.977) and catalogue positive controls.
  Saturated lag-1 detections in sparse fields, e.g. S120 AB<15
  174.2 +/- 17.5 nJy, S294 125.6 +/- 9.9, S307 203.0 +/- 11.4,
  S307Q 121.8 +/- 14.5 nJy. No 2D template map, radial profile or
  per-detector map amplitude for the ecliptic fields.
- `muse_persistencemapsdeep`: 2D lag-1 latent template maps per
  (program, filter, detector) for deep fields 1049/1062/1084 only,
  frozen mean stack headline, median diagnostic, null population
  AB19-21. No ecliptic (1020/1083) template map exists.
- `muse_bulgepersistencemap`: bulge 1054 template maps only; its
  frozen clipped-mean catalogue-excluded sky estimator, crowding
  splits and detection gate are adopted here by design (stated in
  advance, because the deep-field median ring was shown biased in
  dense fields; ecliptic fields are sparse, so this is the
  conservative common estimator).
- Distinct deliverable here: 2D lag-1 template maps for ecliptic
  1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE, NEVER POOLED across
  samples or exposure times (S120, S294, S307, S307Q are never pooled
  with each other, including the two 306.76 s samples, whose cadence /
  pointing pattern differs: S307 is the 2026-09-15 A-A-B-B
  second-of-pair, S307Q the Oct stepping quadruples). Separated steps
  only: every lag-1 successor is a >60 arcsec separated step. The
  1083 single-pointing stare (120 exposures at 303.187,-19.973, zero
  separated steps) is EXCLUDED and stated as excluded wherever the
  sample is described; no same-pointing repeat is used. No number
  from PR1417, the deep maps, or the bulge maps is pooled or refitted
  as a headline; PR1417 brackets are quoted for comparison.

## Pairs and targets (frozen)
- Pairs: the lag-1 separated steps of the four PR1417 samples
  (read-only target list `work/muse_eclipticpersistence/targets.csv`):
  S120 program-1020 strip 120.17 s quadruples (steps 473 arcsec,
  lag-1 elapsed about 2.9 min start-to-start); S294 program-1083
  strip 294.11 s quadruples (steps 237 arcsec, about 5.5 min);
  S307 program-1020 2026-09-15 field visits 306.76 s, predecessors
  _0002 with successor _0003 at pointing B (about 5.5 min);
  S307Q program-1020 Oct stepping quadruples 306.76 s (about 6 min).
  Lag 1 only. Detector subsets rotate in blocks of six per sample
  (all 18 detectors sampled per sample in PR1417).
- Targets: rows of that file with contam1 == False (no lag-1 successor
  catalogue source within 2.5 px with aper04 > 0.005*pred_kron and
  >10 sigma, the PR1417 frozen exclusion). Samples, by predecessor
  kron AB and saturation flag (`sat`, image_flags bit 2):
  - primary: saturated, 16 <= AB < 18 (same definition as the deep
    and bulge template maps);
  - bright: saturated, AB < 16 (secondary);
  - nullpop: not saturated, 19 <= AB < 21 (frozen null population;
    PR1417 faint-unsaturated brackets predict a small positive
    latent of order a few to ~20 nJy in some bins, so the nullpop
    here is a population template, not assumed zero — stated in
    advance).
  No target enters because of its successor pixel values.

## Crowding covariates (frozen)
Computed in 01_select.py from the successor catxy cache of
`muse_eclipticpersistence` (successor catalogue x/y per detector):
nearest lag-1 successor catalogue distance to the centre pixel and
to each shifted pixel, count of successor catalogue sources within
16 px of centre, symclean3 = all three distances > 3 px. No
predecessor-neighbour covariate exists in the PR1417 target list;
none is invented here.

## Stamp measurement (frozen, stamps_lib.py copied from bulge maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each target and for two
shifted controls at (+37,-29) and (-29,+41) px in the SAME successor
image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 clipping rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-1 successor catalogue
  source (catxy cache);
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, if fewer than 100 ring pixels are usable, if any pixel within
  r <= 3 px of centre is NaN/non-finite, or if >20% of stamp pixels are
  NaN. Centre and each control are judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
For each group (always WITHIN one sample; never pooled across samples):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) — frozen headline estimator, as in the deep/bulge maps;
- signal_median = nanmedian(centre) - nanmedian(controls) — diagnostic;
- A02 = sum of signal over r <= 1.818 px, A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px, for mean and median;
- raw nJy maps and kron-normalised maps (raw / pred_kron) separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets;
- centre raw median A02 tabulated;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on mean
  A02/A04 raw and A02 normalised.
A group is MEASURED only if n_valid_centre >= 15. A measured group is
called DETECTED (positive latent template) iff ALL hold: mean A02 > 0;
mean A02 > 3 x bootstrap sigma; control-only mean A02 within 3 sigma
of zero; median-stack A02 > 0; paired-median A02 > 0. For the overall
per-sample groups, DETECTED additionally requires the symmetric-clean
mean A02 of that sample > 0. Groups failing any item are reported as
bracketed template limits (mean +/- sigma, median, paired median, raw
centre median), never as detections.

## Groups and controls (frozen; mandatory)
Levels, ALWAYS within a single sample (S120/S294/S307/S307Q never
pooled): overall per (sample, mapsample); per-detector pooled within
sample; per-filter pooled within sample; per-item pooled within
sample; per (filter, detector) pooled within sample. Detector items
rotate in blocks of six within each sample and each item has one
filter, so detector/item/filter are partially confounded within a
sample, stated wherever such values are quoted; no hardware
correction is recommended from pooled values. Crowding splits for
primary within each sample: symclean3 vs not; successor density
within 16 px split at that sample's primary median. Each split
reports the same mean/median/paired A02 estimators. Lag >= 2
templates are out of scope (PR1417 decay brackets are quoted, not
refitted). The 1083 stare is not measured in any group.

## Planted latent recovery (frozen, 04_planted.py)
On the first successor detector-image (sorted keys) of EACH sample
(4 images, one per exposure-time class/sample): empirical stamps
(DQ/non-finite pixels filled 0 before scaling, no validity gate on
the source stamp itself as in the bulge v2 amendment; expected A02
computed from the same filled stamp) scaled to expected A02 of
40/80/160 nJy (frozen set, 4 per image) and, separately labelled, a
bright set at 0.001/0.003/0.01/0.03 of the source stamp A02 (4 per
image). Source stamps require >=12 px isolation from other successor
catalogue sources; plants sit at pixels >=25 px from any successor
catalogue source, >=60 px from edges, DQ-clean within r <= 5 px,
>=60 px from each other. Recovered with the same stamp code, plus
the unplanted A02 at the identical pixel recorded for the
differential diagnostic (planted minus unplanted)/expected. PASS
(frozen band) if the frozen-set median recovered/expected A02 is in
[0.80, 1.25]; the stack ratio, bright-set verdict and differential
medians are reported alongside, as run, pass or fail. The frozen
absolute test and its band are kept regardless of the diagnostic.

## Figures (frozen plan)
Fig1 maps: per sample (rows S120/S294/S307/S307Q) primary mean,
primary median and nullpop mean maps (common scale). Fig2:
per-detector mean A02 for primary per sample (with bootstrap errors
where measured) and the per-sample symclean/not-symclean A02 points.
Fig3: pooled-within-sample radial profiles (primary signal mean,
nullpop signal mean, primary control stack per sample).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_eclipticpersistencemap/, work/muse_eclipticpersistencemap/,
skydex/muse_eclipticpersistencemap/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (figures, presentation only, after templates,
planted test and fig1 v1 were run and viewed): per-sample MEAN maps
are dominated at their edges by single-stamp outliers, so at the
mean-map colour scale the central template is invisible in fig1 v1.
Fig1's common colour scale is therefore set from the primary MEDIAN
maps (the already-present diagnostic panels); mean-panel outliers
saturate at the scale ends. No statistic, threshold, group or headline
number changes; the mean stack remains the headline estimator in the
tables and entry text.

Amendment 2026-12-14 v2 (staging-limit mechanics, after the first
staging attempt tripped the 500 KB-per-file limit on tables.txt, which
bundled every radial row for all 867 groups): the staged tables bundle
now carries all template groups with their amplitude columns (rounded)
and radial profiles for the overall and crowding levels only, which
are the profiles the entry and figures quote. Full-precision CSVs are
rebuilt by 03_templates.py in the working folder. No measurement,
threshold or entry number changes.
