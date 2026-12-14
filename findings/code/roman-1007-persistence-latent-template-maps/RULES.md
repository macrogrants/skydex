# Program 1007 persistence latent TEMPLATE MAPS — frozen rules

Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. Exposure headers, the published predecessor
target list and catalogue counts of `muse_1007persistence` were used only
to design the sample and to audit the repeat structure; no template stamp
statistic of any target has been looked at for this task. (The published
bracket medians of PR1425 at the same pixels are quoted for comparison,
not refitted as the headline.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1425 `roman-1007-persistence-latent-measurement`
  (`muse_1007persistence`): forced L2 APERTURE brackets (diff-of-medians,
  paired medians) vs predecessor AB/saturation and lag, Sample A
  (16 same-filter sequences, lags 1-4) + Sample C (7 cross-filter
  boundaries, lag 1), 5,419 targets. It publishes no 2D stacked template
  map, no radial profile of a stacked map, and no per-detector
  template-map amplitude. Its lag-1 bracket amplitudes are quoted here,
  not refit as the headline.
- PR1546 `roman-wfi-persistence-latent-template-maps-deep-fields`
  (`muse_persistencemapsdeep`): the same stamp-template method on
  programs 1049/1062/1084. PR920 decay law (1084/1049) and the other
  per-program bracket agents: aperture measurements, no 1007 template map.
- `muse_bulgepersistencemap` (1054) and `muse_m13persistencemap` (1055):
  same map method, disjoint programs. This entry is program 1007 only.
  No 1049/1055/1062/1084 target or number is re-measured or pooled.
- Own folders `code/muse_1007persistencemap/`,
  `work/muse_1007persistencemap/`, `skydex/muse_1007persistencemap/`
  verified absent before starting. If a 1007 template-map product appears
  in later folders this task stops and says so.

## Repeat-structure audit (frozen, from the published inventory)
Program 1007: 544 science exposures, 136 visits (17 mosaic pointings x
8 filters), 4 repeats per visit; 66.41 s in seven filters, 60.09 s in
F146. Within-visit repeat steps are same-pointing (median shift
0.09 arcsec, 408 such steps): a latent there sits on its own star, so
same-pointing repeat pairs are EXCLUDED by design and stated as excluded.
Separated pairs audited from `work/muse_1007persistence/seqs.csv`:
- Sample A (same filter, pointing jump): 16 sequences, 2 per filter,
  predecessor = repeat 4 of a visit, lag-1 successor = repeat 1 of the
  next visit; header shifts 222-228 arcsec, start-to-start lag-1 gaps
  1.79-2.00 min. Only these lag-1 pairs enter the Sample-A maps.
- Sample C (cross-filter boundaries): 7 sequences, predecessor =
  repeat 4 of the last visit of one filter block, successor = repeat 1
  of the first visit of the next block; shifts about 1353 arcsec,
  gaps 2.11-2.26 min, including the two boundaries into/out of the
  60.09 s F146 block (flagged in the sequence table, never pooled
  with Sample A).
- Lags 2-4 (repeats 2-4 of the successor visit, same successor pointing
  and same detector pixel as lag 1) are EXCLUDED from this map product
  and stated as excluded; the PR1425 bracket decay ratios are quoted.
  Sample A and Sample C are never pooled with each other.

## Targets (frozen)
Read-only rows of `work/muse_1007persistence/targets.csv` with
`contam1_25 == False` (no lag-1 successor catalogue source within
2.5 px above the PR1425 contamination thresholds), for Samples A and C
separately. Samples, by predecessor kron AB and saturation flag
(image_flags bit 2, the `sat` column):
- primary: saturated, 16 <= AB < 18 (deep-maps primary definition);
- bright: saturated, AB < 16 (secondary; largest fluent latent expected);
- nullpop: not saturated, 19 <= AB < 21 (frozen null population).
Pre-freeze catalogue counts (no pixels): Sample A primary 443,
bright 949, nullpop 1145; Sample C primary 161, bright 359,
nullpop 417. No target enters because of its successor pixel values.
Crowding covariates computed in 01_select.py from the successor
catalogue cache of `muse_1007persistence` (catxy): nearest lag-1
successor catalogue distance to centre and to each shifted pixel,
count of successor sources within 16 px of centre, symclean3 = all
three distances > 3 px, plus predecessor `pred_nneigh12`/`pred_nndist`.

## Stamp measurement (frozen, stamps_lib.py copied from muse_persistencemapsdeep)
L2 *_cal.asdf data+dq by HTTP range requests (nothing written to disk);
nJy/pixel = conversion * pixel_area. For each target and for two shifted
controls at (+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky = median of pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite; stamp -= sky; dq!=0 set NaN;
- a stamp is INVALID if it crosses the image edge, fewer than 100
  sky-ring pixels are usable, any pixel within r<=3 px of centre is
  NaN/non-finite, or >20% of stamp pixels are NaN. Judged independently
  for centre and each control.
Raw stamps retained in work/, not staged.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
For each group (batch A/C x sample, never pooled across batch):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) — FROZEN HEADLINE ESTIMATOR, as persistencemapsdeep;
- signal_median = nanmedian(centre) - nanmedian(controls) — diagnostic;
- A02 = sum over r <= 1.818 px, A04 over r <= 3.636 px; peak = max
  within r <= 2 px; radial means in [0,1),[1,2),[2,3),[3,5),[5,8),
  [8,12),[12,20) px, for mean and median stacks;
- raw nJy maps and kron-normalised maps separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets with a valid centre and >=1 valid control;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  mean A02/A04 raw and normalised A02.
A group is MEASURED only if n_valid_centre >= 15. A measured group is
called DETECTED (positive latent template) iff ALL hold: mean A02 > 0;
mean A02 > 3 x bootstrap sigma; control-only mean A02 within 3 sigma
of zero; median-stack A02 > 0; paired-median A02 > 0. For the pooled
overall primary/bright groups, DETECTED additionally requires the
symmetric-clean (symclean3) mean A02 > 0 (crowding gate adopted from
the bulge maps for this sparse field). Groups failing any item are
reported as bracketed template limits (mean +/- sigma, median, paired
median, raw centre median A02), never as detections.

## Groups and crowding controls (frozen; mandatory)
Levels, per batch (A, C) and sample: overall; per-detector pooled;
per-filter pooled (successor filter); per-sequence (quad_id) pooled;
per (filter, detector) pooled. Detector, sequence and filter are
partially confounded (rotating blocks of six; each A sequence has one
filter and one 6-detector block; C sequences are single boundaries),
stated wherever pooled values are quoted; no hardware correction is
recommended from pooled values.
Crowding splits for Sample-A pooled primary and bright: symclean3 vs
not; successor density within 16 px split at its subset median;
predecessor neighbours within 12 px (0 vs >=1); nearest successor
catalogue distance to centre (<=3, 3-5, >5 px). Each split reports the
same mean/median/paired estimators. No latent value is headlined from
a group whose crowding splits disagree in sign without stating so.

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 Sample-A successor detector-images (sorted keys):
empirical stamps scaled to expected A02 of 20/40/80 nJy (frozen set,
4 per image) and, separately labelled, a bright set at
0.001/0.003/0.01/0.03 of the source stamp A02 (4 per image). Source
candidates = top 60 by kron in the same (succ_exp, det) group
regardless of sample, first valid stamp (the mechanics adopted in
muse_m13persistencemap/persistencemapsdeep at freeze here: brightest
saturated stamps fail extract() at their DQ cores; disclosed in
advance, not after seeing a failure). Plants sit at pixels >=30 px
from any successor catalogue source, >=60 px from edges, DQ-clean
within r <= 5 px, >=60 px from each other. Expected A02 recomputed
from the filled (DQ/non-finite -> 0) source stamp. Recovered with the
same extract()/aperture code. PASS (frozen band) iff the frozen-set
median recovered/expected A02 is in [0.80, 1.25]; stack ratio and the
bright-set verdict reported alongside, as run, pass or fail.

## Scope limits stated in advance
Lag-1 only; lags 2-4 and same-pointing within-visit repeats EXCLUDED
(stated above); Samples A and C never pooled; crowded-field caveats
are mild here (sparse Kepler mosaic) but shifted controls can still
land on real sources, so the median/paired diagnostics and null
population are reported alongside every mean amplitude; integer-centre
rounding <0.5 px; predecessor peak fluence not measured (saturation
flag + kron AB, as PR920/PR1425/deep maps); detector/sequence/filter
confounded as above; F146 exposure time differs (60.09 s) and enters
Sample A only through its own filter groups, never corrected pooled.

## Figures (frozen plan)
Fig1 maps: Sample-A pooled mean maps (primary, bright, nullpop),
Sample-A primary median map, Sample-C pooled primary mean and median
maps, Sample-C bright mean map, Sample-A primary symclean mean map
(common scale). Fig2: per-detector mean A02 for Sample A (normalised
primary top; raw primary/bright/nullpop bottom, bootstrap errors).
Fig3: pooled radial profiles (Sample A primary/bright/nullpop mean
signal, Sample A primary control stack, Sample C primary mean).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_1007persistencemap/, work/muse_1007persistencemap/,
skydex/muse_1007persistencemap/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1):
the common colour scale was set by the brightest pixel of the Sample-A
bright MEAN map, which is dominated by smeared trail pixels in a few
successor stamps, compressing the Sample-A primary centre to invisibility.
The scale is now set by the central 5x5 px of the Sample-A primary MEAN
map (times 3.0), so trail-contaminated panels saturate at the top of the
scale. No statistic, threshold, group or headline number changes; all
template tables were complete before this amendment. The entry Measured
text was also amended the same day (wording only, after viewing fig1) to
state that the mean maps show smeared trail pixels from a few successor
stamps while the median maps show the clean central template. No sample,
target, measurement, estimator, gate or threshold changed.
